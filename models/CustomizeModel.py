

def _handoff_require_openai_key():
    import os

    value = os.environ.get("OPENAI_API_KEY", "").strip()
    if not value:
        raise RuntimeError("Set OPENAI_API_KEY outside source control before using this integration.")
    return value


from flask import jsonify, request 
import os
import openai
import sys 
import random
from datetime import datetime
import time
from langchain.text_splitter import CharacterTextSplitter, RecursiveCharacterTextSplitter
from langchain.vectorstores import FAISS


from langchain_community.document_loaders import TextLoader

from langchain.chains import RetrievalQA

from langchain_community.chat_models import ChatOpenAI


from langchain.prompts import PromptTemplate

from _handoff_external_08 import get_mongo_client, close_mongo_client
from _handoff_external_09 import get_mysql_client, close_mysql_client








sys.path.append('../data')

api_keys = [ _handoff_require_openai_key() ] 

current_key_index = 0  

from _handoff_external_03 import ENVIRONMENT

server_type = 0

if ENVIRONMENT.lower() == "staging":
    server_type = 2
elif ENVIRONMENT.lower() == "prelive":
    server_type = 1
else:
    server_type = 0

def update_record_with_utc_datetime2(api_key):
    connection = get_mysql_client()
    cursor = connection.cursor()
    utc_now = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
    sql = "UPDATE gbg_openai_keys SET modified_date = %s WHERE api_key = %s AND product_name = 'ContentTools_Reputation_Management' AND server_type = %s"
    values = (utc_now, api_key, server_type)
    cursor.execute(sql, values)
    connection.commit()
    close_mysql_client(cursor, connection)


def update_record_with_utc_datetime(record_id):
    connection = get_mysql_client()
    cursor = connection.cursor()
    utc_now = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
    sql = "UPDATE gbg_openai_keys SET modified_date = %s WHERE id = %s AND server_type = %s"
    values = (utc_now, record_id, server_type)
    cursor.execute(sql, values)
    connection.commit()
    close_mysql_client(cursor, connection)

def getKey():

    connection = get_mysql_client()
    cursor = connection.cursor()
    utc_now = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
    sql = "SELECT id, api_key, TIMESTAMPDIFF(SECOND, modified_date , '"+ utc_now +"') as timediffs FROM `gbg_openai_keys` WHERE status = 1 and product_name = 'ContentTools_Reputation_Management' AND server_type = %s ORDER BY timediffs DESC limit 1"

    cursor.execute(sql, (server_type,))
    rows = cursor.fetchall()

    columns = [desc[0] for desc in cursor.description]

    records = []
    for row in rows:

        record = dict(zip(columns, row))
        records.append(record)
    print(records)
    close_mysql_client(cursor, connection)
    return records[0]

def insertLogData(data):

    client = get_mongo_client()

    db = client['godaddy_project']  
    collection = db['llm_rm_custom_model_logs']  


    result = collection.insert_one(data)


    print(f"Inserted document ID: {result.inserted_id}")


    close_mongo_client(client)
    return result.inserted_id 





def get_current_api_key():
    global current_key_index
    key = api_keys[current_key_index]
    current_key_index = (current_key_index + 1) % len(api_keys)  
    return key

def get_current_api_key2(type = 1 ):     
    ln = len(api_keys) - 1 
    random_number = random.randint(0, ln)
    key = api_keys[random_number]      
    if(type == 2):
        if(openai.api_key == key):
            api_keys2 =  list(api_keys)  
            api_keys2.remove(openai.api_key)
            ln = len(api_keys2) - 1 
            random_number = random.randint(0, ln)
            key = api_keys2[random_number]

    return key


class csCustomizeModel:
    @staticmethod
    def createVectorIndexing(question, model_name="gpt-4", temperature=1.2, max_tokens=4096, hipaa_complaint = False, top_p= 0.7, n = 2, review_id = ''):
        try: 

            keyRow = getKey() 
            print( keyRow['api_key'] )
            os.environ['OPENAI_API_KEY'] = keyRow['api_key'] 
            openai.api_key = os.environ['OPENAI_API_KEY'] 

            llm = ChatOpenAI(model_name=model_name, temperature= temperature,  max_tokens=4096)


            current_directory = os.getcwd()
            absolute_path = current_directory + "/data/Model_Data.txt"        
            loader = TextLoader(absolute_path)
            documents = loader.load()     


            text_splitter = RecursiveCharacterTextSplitter(chunk_size=1024, chunk_overlap=150)
            docs = text_splitter.split_documents(documents)


            from langchain.embeddings.openai import OpenAIEmbeddings
            embeddings = OpenAIEmbeddings()


            db = FAISS.from_documents(docs, embeddings)


            retriever = db.as_retriever(search_type="similarity", search_kwargs={"k": 2})


            template = """Create a Reply which can be posted on online for the Review received taking into consideration the existing Reviews responses to understand the style of writing and the tone and point of view mentioned.
                        {context}
                        As an AI model trained to respond to prompts, ensure your reply includes:
                        // Use AP Style Writing.
                        // Use Active Voice only.
                        // Do not say Thank you for the rating or review.
                        // Do not repeat the gratefulness again and again in the response.
                        // Clearly acknowledge and address every aspect of the Review.
                        // For 1- and 2-star no-text reviews, apologize and ask for another chance.
                        // For 3-star reviews with no text, assume things went OK. Stay positive and let them know you'll improve without apologizing for anything you don't need to apologize for.
                        // For 4- and 5-star reviews, show gratitude and include an invitation to return.
                        // If needed, Pick only a single guideline from the Guidelines list that is most relevant to the review.
                        // For rating 1,2 or 3 do not pick the review guidelines or promote anything.
                        // Do not use any form of the word "Thrill" while replying
                        // Start the response directly without the use of any formal salutations or greetings at the beginning
                        // If there is no content in the Review field then always respond with one or two sentences only. Talk only about the star rating received.
                        // If the Review has just a rating then always respond with one or two sentences only. Talk only about the star rating received.
                        // If the Review is less than 40 words keep to less than two sentences.
                        // If required, issue an appropriate apology only once.
                        // Do not repeat sentences from the Review.
                        // Do not promote or try to sell any product or service if the rating for the Review is 3 or less.
                        // If the rating for a Review is 3 or less do not ask the customer to return.
                        // Do not refer to the business name in the reply at all.
                        Question: {question}
                        Response:"""



            if(hipaa_complaint == True):
                template = """You are replying to a review received on social/local platform about a medical appointment experience at a clinic.Use the following pieces of information to reply.
                            Instructions:
                            Remember to adhere to HIPAA Instructions as follows:
                            1.Avoid using any language that could identify the reviewer as a patient, such as their name, date of birth, or medical condition. Instead, use general language that could apply to any patient.
                            2.Do not discuss the reviewer's medical history or provide them with medical advice. This is confidential information that you are not authorized to share. If the reviewer asks a question about their medical history or treatment, you can offer to schedule a time to speak with them in person or over the phone.
                            3.Do not ask the reviewer any questions that could reveal their medical history. This includes questions about their symptoms, diagnosis, or treatment. If you need more information from the reviewer, you can ask them to contact you directly.
                            4.Focus on the business rather than the individual. When you are responding to a review, talk about the business's policies, procedures, and commitment to providing quality care. Avoid making any personal comments about the reviewer or their experience.
                            5.Please State that you cannot discuss medical information online due to HIPAA regulations.

                            As an AI model trained to respond to prompts, ensure your reply includes:
                            // Use AP Style Writing.
                            // Use Active Voice only
                            // Do not say Thank you for the rating or review.
                            // Do not repeat the gratefulness again and again in the response.
                            // Clearly acknowledge and address every aspect of the Review.
                            // If needed, Pick only a single guideline from the Guidelines list that is most relevant to the review.
                            // For rating 1,2 or 3 do not pick the review guidelines or promote anything.
                            // Strictly do not use any form of the word "thrill" while replying
                            // Start the response directly without the use of any formal salutations or greetings at the beginning
                            // If there is no text in the Review field then always respond with one or two sentences only. Talk only about the star rating received.
                            // If the Review has just a rating then always respond with one or two sentences only. Talk only about the star rating received.
                            // If the Review is less than 40 words keep to less than two sentences.
                            // If required, issue an appropriate apology only once.
                            // Do not repeat sentences from the Review.
                            // Do not promote or try to sell any product or service if the rating for the Review is 3 or less.
                            // If the rating for a Review is 3 or less do not ask the customer to return.
                            // Do not refer to the business name in the reply at all.
                            {context}
                            Question: {question}
                            Response:"""


            QA_CHAIN_PROMPT = PromptTemplate.from_template(template)


            qa_chain = RetrievalQA.from_chain_type(
                llm,
                retriever=retriever,
                chain_type_kwargs={"prompt": QA_CHAIN_PROMPT}
            )

            result = qa_chain({"query": question})
            generated_reply = result["result"]
            insertLogs = {}
            insertLogs["review_id"] = review_id 
            insertLogs["api_key"] = openai.api_key
            insertLogs["type"] = "success" 
            insertLogs["template"] = template 
            insertLogs["prompt"] = question 
            insertLogs["cr_datetime"] = datetime.utcnow()
            insertLogs["cr_timestamp"] = int(time.time())
            insertLogs["ai_response_1"] = generated_reply
            insertLogData(insertLogs); 

            update_record_with_utc_datetime(keyRow['id'])
            keyRow2 = getKey() 
            os.environ['OPENAI_API_KEY'] = keyRow2['api_key'] 
            openai.api_key = os.environ['OPENAI_API_KEY'] 

            group_0 = '''Please transform the reply based on the below guidelines:
            //Check for grammar errors, rephrase any sentences with grammatical errors, and make the reply more concise while preserving its meaning and sentiment.
            //Please generate responses that adhere to proper formatting and accuracy standards, especially when dealing with specific terms like restaurant dishes, brand, or product names, even if the input contains errors in formatting or spelling.
            //We don't want to tell a reviewer that the business is going to change their recipes based on a review.
            //Refrain from assuming action based on feedback.
            //Do not try to sell, upsell or cross-sell.
            //Address specific points raised by reviewers instead of generic responses.
            //Respond firmly to safety concerns, emphasizing the steps taken to ensure safety.
            //Exclude irrelevant information from responses for conciseness.
            //Acknowledge feedback without promising changes.''' + "\n" + generated_reply
            completion = openai.chat.completions.create(model="gpt-4",temperature = 0.8,max_tokens = 1000, messages=[{"role": "user", "content": group_0}])
            generated_reply_group_0 = completion.choices[0].message.content

            insertLogs = {}
            insertLogs["review_id"] = review_id 
            insertLogs["api_key"] = openai.api_key
            insertLogs["type"] = "success" 
            insertLogs["prompt"] = group_0  
            insertLogs["cr_datetime"] = datetime.utcnow()
            insertLogs["cr_timestamp"] = int(time.time())
            insertLogs["ai_response_1"] = generated_reply_group_0
            insertLogData(insertLogs); 

            update_record_with_utc_datetime(keyRow['id'])
            keyRow2 = getKey() 
            os.environ['OPENAI_API_KEY'] = keyRow2['api_key'] 
            openai.api_key = os.environ['OPENAI_API_KEY'] 

            group_1 = ''' Please transform the reply based on the below guidelines:
            //Do not add any content on your own.
            //Use customer names naturally and sparingly in responses.
            //Use consistent formatting for credibility and professionalism.
            //Vary your language, Sound genuine, and do not use formulaic responses.
            //Do not use any form of the word "Thrill".
            '''  + "\n" + generated_reply_group_0

            completion = openai.chat.completions.create(model="gpt-4",temperature = 0.8,max_tokens = 1000, messages=[{"role": "user", "content": group_1}])
            generated_reply_group_1 = completion.choices[0].message.content

            insertLogs = {}
            insertLogs["review_id"] = review_id 
            insertLogs["api_key"] = openai.api_key
            insertLogs["type"] = "success" 
            insertLogs["prompt"] = group_1 
            insertLogs["cr_datetime"] = datetime.utcnow()
            insertLogs["cr_timestamp"] = int(time.time())
            insertLogs["ai_response_1"] = generated_reply_group_1
            insertLogData(insertLogs); 

            update_record_with_utc_datetime(keyRow['id'])
            keyRow2 = getKey() 
            os.environ['OPENAI_API_KEY'] = keyRow2['api_key'] 
            openai.api_key = os.environ['OPENAI_API_KEY'] 

            group_2 = '''Please transform the reply based on the below guidelines:
            //Check for grammar errors, rephrase any sentences with grammatical errors, and make the reply more concise while preserving its meaning and sentiment.
            //Please generate responses that adhere to proper formatting and accuracy standards, especially when dealing with specific terms like restaurant dishes, brand, or product names, even if the input contains errors in formatting or spelling.
            //We don't want to tell a reviewer that the business is going to change their recipes based on a review.
            //Refrain from assuming action based on feedback.
            //Do not try to sell, upsell or cross-sell.
            //Address specific points raised by reviewers instead of generic responses.
            //Respond firmly to safety concerns, emphasizing the steps taken to ensure safety.
            //Exclude irrelevant information from responses for conciseness.
            //Acknowledge feedback without promising changes.''' + "\n" + generated_reply_group_1
            completion = openai.chat.completions.create(model="gpt-4",temperature = 0.8,max_tokens = 1000, messages=[{"role": "user", "content": group_2}])
            generated_reply_group_2 = completion.choices[0].message.content

            insertLogs = {}
            insertLogs["review_id"] = review_id 
            insertLogs["api_key"] = openai.api_key
            insertLogs["type"] = "success" 
            insertLogs["prompt"] = group_2 
            insertLogs["cr_datetime"] = datetime.utcnow()
            insertLogs["cr_timestamp"] = int(time.time())
            insertLogs["ai_response_1"] = generated_reply_group_2
            insertLogData(insertLogs); 

            return generated_reply_group_2

        except Exception as e:
            print("An exception occurred:", str(e))
            insertLogs = {}
            traceback.print_exc()  
            insertLogs["review_id"] = review_id       
            insertLogs["api_key"] = openai.api_key       
            insertLogs["prompt"] = question 
            insertLogs["cr_datetime"] = datetime.utcnow()
            insertLogs["cr_timestamp"] = int(time.time())
            insertLogs["type"] = "failed" 
            insertLogs["error"] = "Error:", str(e)  
            insertLogData(insertLogs); 
            print(insertLogs)
            update_record_with_utc_datetime2(openai.api_key)
            return "Error:", str(e)
