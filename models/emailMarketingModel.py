

def _handoff_omitted_content():
    raise NotImplementedError("This branch needs separately approved sanitized content.")


from flask import jsonify, request 
import os
import openai
import json
from datetime import datetime, timedelta
from pydantic import BaseModel, Field, ValidationError
from _handoff_external_08 import get_mongo_client, close_mongo_client
from _handoff_external_09 import get_mysql_client, close_mysql_client
from _handoff_external_04 import ObjectId
import time
import sys


sys.path.append('..')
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
    sql = "UPDATE gbg_openai_keys SET modified_date = %s WHERE api_key = %s AND product_name = 'ContentTools_Email_Marketing' AND server_type = %s"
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
    sql = "SELECT id, api_key, TIMESTAMPDIFF(SECOND, modified_date , '"+ utc_now +"') as timediffs FROM `gbg_openai_keys` WHERE status = 1 and product_name = 'ContentTools_Email_Marketing' AND server_type = %s ORDER BY timediffs DESC limit 1"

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
    collection = db['llm_ContentTools_em_model_logs']  

    data["cr_datetime"] = datetime.utcnow()
    data["cr_timestamp"] = int(time.time())  
    data["_id"] = ObjectId()
    data["env"] = "Staging" 


    result = collection.insert_one(data)


    print(f"Inserted document ID: {result.inserted_id}", flush=True)


    close_mongo_client(client)
    return result.inserted_id 



class Email(BaseModel):

    Logo : str = Field(alias="Logo" )
    Subject_line: str = Field(alias="Subject_line")
    Email_body: str = Field(alias="Email_body")
    CTA_sentence: str = Field(alias="CTA_sentence")
    CTA: str = Field(alias="CTA")
    Website_sentence: str = Field(alias="Website_sentence")
    Website: str = Field(alias="Website")
    Social_media_urls: str = Field(alias="Social_media_urls")
    Body_images: str = Field(alias="Body_images")

    class Config:
        populate_by_name = True

class EmailMarketingModel:
    @staticmethod
    def Email_marketing(json_data):

        data = json_data


        model_1 = data['data'][0]
        website_content = model_1['website_content']
        brand_guide = model_1['brand_guide']
        requirement = model_1['description']
        logo = model_1['logo_image']
        business_name = model_1['business_name']
        website_URL = model_1['business_website_url']
        colors = model_1['color_bg']
        fonts = model_1['font_bg']
        subscriber_list = model_1['subscriber_list']
        emailer_images = model_1['emailer_images']
        sender_email = model_1['sender_email']


        retries=0
        max_retries=3


        input_date = datetime.today().date()
        input_date = input_date.strftime('%Y-%m-%d')
        input_datetime = datetime.strptime(input_date, '%Y-%m-%d')
        result_datetime = input_datetime + timedelta(days=28)
        input_month = input_datetime.strftime('%B')
        result_month = result_datetime.strftime('%B')
        input_year = input_datetime.strftime('%Y')
        result_year = result_datetime.strftime('%Y')
        if input_month == result_month:
            result_month = result_month + result_year
        else:
            result_month = input_month + input_year + "," + result_month + result_year

        template = '''//This email will be sent out in the month of ''' + result_month + _handoff_omitted_content()

        final = ''' Strictly generate an email using the point of view (POV) provided in the Brand guidelines.
        Extract the relevant POV mentioned and strictly use it as the perspective for crafting the email. For example - I/Me/My, We/Our/Us, They/Them. Ensure that the generated email aligns with the business’s unique voice and point of view.
        //Draft emails in American English at the high school level.
        //Emails should strictly follows the provided **Requirements**.
        //Make it at least more than 1000 words for each email body generated
        //The email should convey a warm greeting or wish. Do not create an event on your own.
        //The email should be engaging, conversational, and free from jargon or overly formal language.
        //The email body content should be strictly more than 1000 words.
        //Do not include Hashtags
        //Check the length of each email and make sure each email has more than 1000 words
        //The SUBJECT LINE should strictly be in **Title Case**, ending with appropriate punctuations.
        //If there is a promotion or offer then the subject line should include that.
        //Strictly use the content provided, Do not add anything on your own, else you will be PENALIZED.
        //Follow the Implementation Guidelines given below.''' + "\n" + "Ask: " + "\n" + "Business Name: "+ str(business_name) + "\n" + "LOGO: "+ str(logo) + "\n" + "Requirements: "+ str(requirement) + "\n" + "Website content: " + str(website_content) + "\n" + "Website_URL: " + str(website_URL)+ "\n" + "Brand Guidelines:" + "\n" + str(brand_guide) + "\n" + "Color: "+ str(colors)+"\n"+ "Fonts: "+ str(fonts)+ "\n" + template

        try:

            keyRow = getKey() 
            os.environ['OPENAI_API_KEY'] = keyRow['api_key']  
            openai.api_key = os.environ['OPENAI_API_KEY']
            update_record_with_utc_datetime2(openai.api_key)

            completion = openai.beta.chat.completions.parse(
                model="gpt-4.1",
                temperature=1.0,
                max_tokens=4096,
                messages=[{"role": "user", "content": final}],
                response_format=Email
            )
            posts = completion.choices[0].message.parsed
            insertLogs = {}
            insertLogs["api_key"] = openai.api_key
            insertLogs["type"] = "success"  
            insertLogs["prompt"] = str(final)
            insertLogs["response"] = str(posts)
            insertLogs["stage"] = "template"
            insertLogData(insertLogs)

            final = "Email Marketing Instructions:" + "\n" + str(requirement) + "\n" + str(posts) + _handoff_omitted_content()

            keyRow = getKey() 
            os.environ['OPENAI_API_KEY'] = keyRow['api_key']  
            openai.api_key = os.environ['OPENAI_API_KEY']
            update_record_with_utc_datetime2(openai.api_key)

            completion = openai.beta.chat.completions.parse(
                model="gpt-4.1",
                temperature=1.0,
                max_tokens=4096,
                messages=[{"role": "user", "content": final}],
                response_format=Email
            )
            final_generated_text = completion.choices[0].message.content

            insertLogs = {}
            insertLogs["api_key"] = openai.api_key
            insertLogs["type"] = "success"  
            insertLogs["prompt"] = final
            insertLogs["response"] = final_generated_text
            insertLogs["stage"] = "final"
            insertLogData(insertLogs)

            final_generated_text = completion.choices[0].message.parsed


            email_dict = final_generated_text.dict(by_alias=True)


            final_json = json.dumps(email_dict, indent=2, ensure_ascii=False)  
            return final_json
        except (ValidationError, ValueError) as e:
            print(f"Error: {e}")
            if retries < max_retries:
                print(f"Retrying... ({retries + 1}/{max_retries})")
                return EmailMarketingModel.Email_marketing(json_data)
            else:
                print("Max retries reached. Unable to generate valid output.")
                return None

    def check_grammar_email(generated_email):
        try:        
            keyRow = getKey() 
            os.environ['OPENAI_API_KEY'] = keyRow['api_key']  
            openai.api_key = os.environ['OPENAI_API_KEY']
            update_record_with_utc_datetime2(openai.api_key)
            counter = 0
            negative_words_check = _handoff_omitted_content()

            completion = openai.chat.completions.create(model="gpt-4o",temperature = 0.1,max_tokens = 10000, messages=[{"role": "user", "content": negative_words_check}])
            corrected_content = str(completion.choices[0].message.content)

            grammar_check = f'''
            Check the provided EMAIL CONTENT for grammatical errors, typos, and spelling mistakes according to American English. If you find any such ERRORS, rectify them ONLY while NOT MODIFYING the rest of the content. Strictly, if you DO NOT find any ERRORS, just give the EMAIL CONTENT AS IT IS without making any CHANGE.

            // Do not add anything on your own.
            // **Ultimate Rule:** Strictly Do Not change the **POINT OF VIEW**. It should be consistent throughout the EMAIL CONTENT.
            // The content should be for a broad U.S. audience and follow AP style English.
            // Make sure **business name should be unchanged**.
            // Do not include hashtags.
            // If there are no changes, strictly give the EMAIL CONTENT as it is.

            **```Output should STRICTLY be in the same Format as given```**
            // Your response should include json as it appear in the input and strictly avoid using code block markers like ```json or ``` in the output.
            // **Output guideline**: Please avoid using code block markers like ```json or ``` in the output.

            ## EMAIL CONTENT:
            {corrected_content}
            '''

            completion_corrected = openai.chat.completions.create(model="gpt-4o",temperature = 0.1,max_tokens = 10000, messages=[{"role": "user", "content": grammar_check}])
            final_content = str(completion_corrected.choices[0].message.content)

            while len(final_content) < len(generated_email) / 2 and counter < 2:
                completion = openai.chat.completions.create(model="gpt-4o",temperature = 0.1,max_tokens = 10000, messages=[{"role": "user", "content": grammar_check}])
                final_content = str(completion.choices[0].message.content)
                counter += 1

            return final_content


        except (ValidationError, ValueError) as e:
            print(f"Error: {e}")
            if retries < max_retries:
                print(f"Retrying... ({retries + 1}/{max_retries})")
                return EmailMarketingModel.Email_marketing(json_data)
            else:
                print("Max retries reached. Unable to generate valid output.")
                return None
