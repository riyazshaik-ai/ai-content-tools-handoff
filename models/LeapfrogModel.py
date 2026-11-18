

def _handoff_require_openai_key():
    import os

    value = os.environ.get("OPENAI_API_KEY", "").strip()
    if not value:
        raise RuntimeError("Set OPENAI_API_KEY outside source control before using this integration.")
    return value


def _handoff_omitted_content():
    raise NotImplementedError("This branch needs separately approved sanitized content.")


import os
import openai
import math
import sys 
import random
import requests
from datetime import datetime
import time
from bs4 import BeautifulSoup
import _handoff_external_07 as _handoff_external_07_module
import logging
import re
import math
from difflib import SequenceMatcher
import _handoff_external_11 as _handoff_external_11_module
from langchain.text_splitter import CharacterTextSplitter, RecursiveCharacterTextSplitter

from langchain_community.vectorstores import DocArrayInMemorySearch
from langchain_community.vectorstores.chroma import Chroma


from langchain_community.document_loaders import TextLoader

from langchain.chains import RetrievalQA




from langchain.chat_models import ChatOpenAI


from langchain.embeddings.openai import OpenAIEmbeddings
from langchain.embeddings.openai import OpenAIEmbeddings

from langchain.prompts import PromptTemplate

from _handoff_external_08 import get_mongo_client, close_mongo_client
from _handoff_external_09 import get_mysql_client, close_mysql_client
from _handoff_external_04 import ObjectId
def update_record_with_utc_datetime2(api_key):
    connection = get_mysql_client()
    cursor = connection.cursor()
    utc_now = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
    sql = "UPDATE gbg_openai_keys SET modified_date = %s WHERE api_key = %s AND product_name = 'GoDaddy-BG' "
    values = (utc_now, api_key)
    cursor.execute(sql, values)
    connection.commit()
    close_mysql_client(cursor, connection)


def update_record_with_utc_datetime(record_id):
    connection = get_mysql_client()
    cursor = connection.cursor()
    utc_now = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
    sql = "UPDATE gbg_openai_keys SET modified_date = %s WHERE id = %s"
    values = (utc_now, record_id)
    cursor.execute(sql, values)
    connection.commit()
    close_mysql_client(cursor, connection)

def getKey():

    connection = get_mysql_client()
    cursor = connection.cursor()
    utc_now = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
    sql = "SELECT id, api_key, TIMESTAMPDIFF(SECOND, modified_date , '"+ utc_now +"') as timediffs FROM `gbg_openai_keys` WHERE status = 1 and product_name = 'GoDaddy-BG' ORDER BY timediffs DESC limit 1"

    cursor.execute(sql)
    rows = cursor.fetchall()

    columns = [desc[0] for desc in cursor.description]

    records = []
    for row in rows:

        record = dict(zip(columns, row))
        records.append(record)
    print(records, flush=True)
    close_mysql_client(cursor, connection)
    return records[0]

def insertLogData(data):
    client = get_mongo_client()

    db = client['godaddy_project']  
    collection = db['llm_bg_lf_model_logs']  
    data["cr_datetime"] = datetime.utcnow()
    data["cr_timestamp"] = int(time.time())  
    data["_id"] = ObjectId()
    data["env"] = "Live" 


    result = collection.insert_one(data)


    print(f"Inserted document ID: {result.inserted_id}", flush=True)


    close_mongo_client(client)
    return result.inserted_id 

sys.path.append('../data') 
def extract_font_families(url):

    font_families = set()


    hex_color_pattern = r'#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})\b'


    def similarity(a, b):
        return SequenceMatcher(None, a, b).ratio()


    def extract_and_clean_font_families(style_string):
        font_families = []

        declarations = style_string.split(";")
        for declaration in declarations:

            parts = declaration.split(":")
            if len(parts) == 2:
                property_name = parts[0].strip()
                property_value = parts[1].strip()
                if property_name == "font-family" and not property_value.startswith("var("):

                    names = property_value.split(",")
                    for name in names:
                        clean_name = name.strip().strip('"').strip("'")

                        if re.match(r'^[a-zA-Z\s]+$', clean_name):
                            font_families.append(clean_name)
        return font_families


    def is_similar_to_existing_font(font, existing_fonts, threshold=0.9):
        for existing_font in existing_fonts:
            if similarity(font, existing_font) > threshold:
                return True
        return False


    response = requests.get(url)


    if response.status_code == 200:

        soup = BeautifulSoup(response.text, "html.parser")


        css_parser = _handoff_external_07_module.CSSParser()


        style_tags = soup.find_all('style')
        for style_tag in style_tags:
            css = style_tag.string
            if css:
                try:
                    sheet = css_parser.parseString(css)
                    for rule in sheet:
                        if isinstance(rule, _handoff_external_07_module.css.CSSStyleRule):
                            style = rule.style
                            font_family_list = extract_and_clean_font_families(style.cssText)
                            for font_family in font_family_list:
                                if not is_similar_to_existing_font(font_family, font_families):
                                    font_families.add(font_family)
                except _handoff_external_07_module.CSSException as e:
                    pass  

        font_families = "Website Font Families: " + str(font_families)

        return font_families

    else:
        print(f"Failed to retrieve the webpage. Status code: {response.status_code}")
        return None
def get_color_names_from_url(url):
    _handoff_external_07_module.log.setLevel(logging.CRITICAL)
    colors = set()
    hex_color_pattern = r'#[a-fA-F0-9]{3}(?:[a-fA-F0-9]{3})?|\b(?:rgb|hsl)a?\(.+?\)'
    color_properties = ['color', 'background-color', 'border-color', 'outline-color']

    response = requests.get(url)
    if response.status_code == 200:
        soup = BeautifulSoup(response.text, "html.parser")
        css_parser = _handoff_external_07_module.CSSParser()

        def extract_color(color_string):
            matches = re.findall(hex_color_pattern, color_string, re.IGNORECASE)
            if matches:
                return matches
            return None

        def find_colors_from_styles(styles):
            for style_tag in styles:
                try:
                    css = style_tag.string
                    if css:
                        sheet = css_parser.parseString(css)
                        if sheet:
                            for rule in sheet:
                                if isinstance(rule, _handoff_external_07_module.css.CSSStyleRule):
                                    style = rule.style
                                    for property_name in color_properties:
                                        color_string = style.getPropertyValue(property_name)
                                        color_matches = extract_color(color_string)
                                        if color_matches:
                                            colors.update(color_matches)
                except _handoff_external_07_module.CSSException:
                    pass

        for style in soup.find_all('style'):
            find_colors_from_styles([style])

        for elem in soup.select('[style]'):
            find_colors_from_styles([elem])


        color_names = set()
        for color_hex in colors:
            try:
                color_name = _handoff_external_11_module.hex_to_name(color_hex)
            except ValueError:
                color_name = color_hex
            color_names.add(color_name)
        return color_names

    else:
        print(f"Unable to retrieve webpage. Status code: {response.status_code}")
        return None
def Parse_Response(response) :
  openai.api_key = _handoff_require_openai_key()

  template = '''Here is a TASK for you. Use the QUESTIONS, OUTPUT and CONTENT which I have provided to complete the TASK.
  ##TASK:
  I will provide you CONTENT. This CONTENT is a basically a long piece of text which is a combination of RESPONSEs to some specific QUESTIONs, appended together to construct the CONTENT. I will provide you the QUESTIONs below.
  Your task is to take each of the QUESTION from the list of QUESTIONs I have provided below and do the below steps to give me an OUTPUT in the format which I have provided.
  1. Scan the CONTENT, analyse it.
  2. Based on the QUESTION and identify its RESPONSE which is basically a part of the CONTENT.
  3. Add it as the RESPONSE to the QUESTION in the OUTPUT as it is without changing anything or adding anyting on your own.

  ##QUESTIONS:
  // While scanning the content, try looking for RESPONSEs to each the following QUESTIONs while doing your task.
  Question 1:  How did the business get started?
  Question 2:  What products or services do they offer?
  Question 3:  How would they describe their typical customer?
  Question 4:  What sets them apart from competitors?

  //Strictly follow this output format in your response.
  // The idea of this Text Parsing TASK is identifing and adding RESPONSEs to the QUESTIONs in the following OUTPUT from the provided CONTENT.
  // STRICTLY ensure that the RESPONSEs should not be modified at all. Give the identified response as it is written in the CONTENT I provided. Do not add anything on your own to the RESPONSEs.


  ##OUTPUT:
  Question 1: How did the business get started?
  Response 1: <Identified RESPONSE for Question 1 from the CONTENT>

  Question 2: What products or services do they offer?
  Response 2: <Identified RESPONSE for Question 2 from the CONTENT>

  Question 3: How would they describe their typical customer?
  Response 3: <Identified RESPONSE for Question 3 from the CONTENT>

  Question 4: What sets them apart from competitors?
  Response 4: <Identified RESPONSE for Question 4 from the CONTENT>

  CONTENT:''' + "\n" + str(response)

  final = '''You are a helpful assistant. You will help me complete simple TASKS.
  // SRTICTLY complete the TASK as instructed to you. DO NOT change or do anything on your own.
  // Before doing the task, read and analyse all the information I have provided like TASK, QUESTIONS, OUTPUT and CONTENT.
  // STRICTLY ensure that the OUTPUT is in the format I have provided at any cost.''' + "\n" + "\n" + template

  completion = openai.chat.completions.create(model="gpt-4",temperature = 1.0,max_tokens = 4096, messages=[{"role": "user", "content": final}])
  parsed_response = str(completion.choices[0].message.content)

  return parsed_response
def loadtheTrainingData():
    os.environ['OPENAI_API_KEY'] = _handoff_require_openai_key()

    openai.api_key = os.environ['OPENAI_API_KEY']

    llm = ChatOpenAI(model_name="gpt-4-1106-preview", temperature=1, max_tokens=4096)





    print("Current Working Directory:", os.getcwd())

    loader = TextLoader("bg_instruction.text") 
    documents = loader.load()


    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1024, chunk_overlap=150)
    docs = text_splitter.split_documents(documents)


    embeddings = OpenAIEmbeddings()


    db = Chroma.from_documents(docs, embeddings)


    retriever = db.as_retriever(search_type="similarity", search_kwargs={"k": 4})




    template = _handoff_omitted_content()
    QA_CHAIN_PROMPT = PromptTemplate.from_template(template)


    qa_chain = RetrievalQA.from_chain_type(
        llm,
        retriever=retriever,
        chain_type_kwargs={"prompt": QA_CHAIN_PROMPT}
    )
    return qa_chain 


def Brand_Guide(text, question, url,reference_id):
    openai.api_key = _handoff_require_openai_key()
    url = url.rstrip('/')
    if len(url) > 0:
        if not url.startswith("https://"):
            url_new = "https://" + url
            font_families = str(extract_font_families(url_new))
            hex_colors = str(get_color_names_from_url(url_new))
        else:
            font_families = str(extract_font_families(url))
            hex_colors = str(get_color_names_from_url(url))
    else:
        font_families = "No Website found"
        hex_colors = "No Website found"


    response = question



    if response["leapfrog"] == "yes":
      def Read_JSON(variable):




        result = variable.get("business_description")


        final_result =  Parse_Response(result)



        return final_result
      new_response = Read_JSON(response)

      if "business_description" in  response:
        del  response["business_description"]




      response = str(response)



      response += ("\n" + new_response)



    else:
      response = question


    qa_chain = loadtheTrainingData() 

    BGquery = "Welcome Call:" + "\n" + str(response) +"\n" + "Website Font family:" +"\n" + font_families +"\n" + "Website Colors:" +"\n" + hex_colors +"\n"+"Website content:"+"\n"+text

    result = qa_chain({"query": BGquery})


    content_generated_reply = result["result"]

    insertLogs = {};
    insertLogs["api_key"] = openai.api_key
    insertLogs["type"] = "success"  
    insertLogs["review_id"] = reference_id
    insertLogs["prompt"] = question  
    insertLogs["response"] = content_generated_reply          
    insertLogs["stage"] = 2
    insertLogData(insertLogs)


    content_generated_reply = result["result"]


    check_content = _handoff_omitted_content() + "\n" + content_generated_reply
    content_completion = openai.chat.completions.create(model="gpt-4-1106-preview",temperature = 1.0,max_tokens = 4096, messages=[{"role": "user", "content": check_content}])
    content_generated_reply = content_completion.choices[0].message.content


    insertLogs["api_key"] = openai.api_key
    insertLogs["type"] = "success"  
    insertLogs["review_id"] = reference_id
    insertLogs["prompt"] = check_content  
    insertLogs["response"] = content_generated_reply 
    insertLogs["stage"] = 3
    insertLogData(insertLogs)




    final = str(content_generated_reply) + "\n" + _handoff_omitted_content() + "\n" + "##CONTENT" + "\n" + content_generated_reply
    content_completion = openai.chat.completions.create(model="gpt-4-1106-preview",temperature = 1.0,max_tokens = 4096, messages=[{"role": "user", "content": check_content}])
    content_generated_reply = content_completion.choices[0].message.content

    insertLogs["api_key"] = openai.api_key
    insertLogs["type"] = "success"  
    insertLogs["review_id"] = reference_id
    insertLogs["prompt"] = check_content  
    insertLogs["response"] = content_generated_reply 
    insertLogs["stage"] = 3
    insertLogData(insertLogs)

    final = str(content_generated_reply) + "\n" + _handoff_omitted_content()


    completion = openai.chat.completions.create(
            model="gpt-4",
            temperature=0.8,
            max_tokens=int(8000 - (len(final) / 4)),
            messages=[{"role": "user", "content": final}]
        )
    final_generated_text = completion.choices[0].message.content
    insertLogs["api_key"] = openai.api_key
    insertLogs["type"] = "success"  
    insertLogs["review_id"] = reference_id
    insertLogs["prompt"] = final 
    insertLogs["response"] = final_generated_text
    insertLogs["stage"] = 3
    insertLogData(insertLogs)

    image_template = """Give me at least five recommendations for building image library for this business. This image can be used for any of their marketing activities including promoting this business on social media. Each recommendation should be described in four to five sentences so as to make it easy to build creatives."""
    image_question = str(response) +"\n"+"Website content:"+"\n"+text +"\n" + image_template
    image_completion = openai.chat.completions.create(model="gpt-4-1106-preview",temperature = 1.0,max_tokens =4096, messages=[{"role": "user", "content": image_question}])
    image_generated_reply = image_completion.choices[0].message.content

    final_generated_text+=('''

    Image Recommendations:'''+"\n"+image_generated_reply)


    insertLogs["api_key"] = openai.api_key
    insertLogs["type"] = "success"  
    insertLogs["prompt"] = image_template  
    insertLogs["review_id"] = reference_id
    insertLogs["response"] = image_generated_reply 
    insertLogs["stage"] = 5
    insertLogData(insertLogs)
    return final_generated_text

def find_service_areas(summary, reference_id):
  openai.api_key = _handoff_require_openai_key()

  prompt = _handoff_omitted_content() + "\n" + "SUMMARY OF BUSINESS" + "\n" + summary + "\n" + "INSTRUCTIONS:" + "\n"+ '''// STRICYLY DO NOT add anything on your own.
  // STRICTLY give me the SERVICE AREAS which you identified in the SUMMARY OF BUSINESS. If you dont identify the SERVICE AREAS in the SUMMARY OF BUSINESS then simply give me 'Not Found'.
  // Read throughly the Short Description, Long Description, Target Audience and Local Areas details in the SUMMARY OF BUSINESS to identify the SERVICE AREAS before giving the final response
  // Give me only the Identified Service Areas in a Sentence format with comma separated locations you identified in the SUMMARY OF BUSINESS. Do not add anything else in the response.
  // If the SUMMARY OF BUSINESS says the BUSINESS operates online as well then include Online in the list of Service areas.
  // Dont include the Business's location in the list of Service areas. Only include it if you identified it as an SERVICE AREA in the SUMMARY OF BUSINESS.
  // If the Business offers services in it's premises then include the Business's location in the list of Service areas. This is applicable for Hotels, Restaurants, Theme Parks, Shops, Medical/Activity Centre or similar places which provide services in their Premises.
  // If your identify any ZIP CODES as SERVICE AREAs then STRICYLY use this format in the response: ZIP CODE - <Identified ZIP CODEs>
  // Just give me the location/area names, dont add any other words like OUTSIDE, INSIDE, or similar terms along with the location/area names
  // Give me the complete Addresses found as Service Area, DOnt give me just the Street Name or Locality Name unless it's mentioned like that in the SUMMARY OF BUSINESS
  '''

  completion = openai.chat.completions.create(model=_handoff_omitted_content(),temperature = 0.7, max_tokens = 200, messages=[{"role": "user", "content": prompt}])

  service_areas = completion.choices[0].message.content

  insertLogs = {}
  insertLogs["api_key"] = openai.api_key
  insertLogs["type"] = "success"  
  insertLogs["review_id"] = reference_id
  insertLogs["prompt"] = prompt  
  insertLogs["response"] = service_areas      
  insertLogData(insertLogs)

  return service_areas
