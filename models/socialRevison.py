import os
import openai
import math
import sys 
import random
import requests
from datetime import datetime
from datetime import timedelta
import time
from bs4 import BeautifulSoup
import _handoff_external_07 as _handoff_external_07_module
import logging
import re
import math
from difflib import SequenceMatcher
import _handoff_external_11 as _handoff_external_11_module
from langchain.text_splitter import CharacterTextSplitter, RecursiveCharacterTextSplitter
from _handoff_external_06 import is_valid_json_and_keys

from _handoff_external_08 import get_mongo_client, close_mongo_client
from _handoff_external_09 import get_mysql_client, close_mysql_client
from _handoff_external_04 import ObjectId
import traceback 
import json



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
    sql = "UPDATE gbg_openai_keys SET modified_date = %s WHERE api_key = %s AND product_name = 'ContentTools_Social_Post' AND server_type = %s"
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
    sql = "SELECT id, api_key, TIMESTAMPDIFF(SECOND, modified_date , '"+ utc_now +"') as timediffs FROM `gbg_openai_keys` WHERE status = 1 and product_name = 'ContentTools_Social_Post' AND server_type = %s ORDER BY timediffs DESC limit 1"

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
    collection = db['llm_socialpost_revision_logs']  
    data["cr_datetime"] = datetime.utcnow()
    data["cr_timestamp"] = int(time.time())  
    data["_id"] = ObjectId()
    data["env"] = "Staging" 


    result = collection.insert_one(data)


    print(f"Inserted document ID: {result.inserted_id}", flush=True)


    close_mongo_client(client)
    return result.inserted_id 

sys.path.append('../data') 


_handoff_external_07_module.log.setLevel(logging.CRITICAL)


def edit_social_post(existing_content, instructions, reference_id):
    system_message = """
    You are an AI assistant specialized in editing social media content based on specific instructions. Your task is to:

    1. Carefully read the original content and the provided editing instructions.
    2. Apply the editing instructions precisely to the original content.
    3. Maintain the original tone and style unless explicitly instructed otherwise.
    4. Ensure changes are seamlessly integrated into the existing content.
    5. Provide only the modified content as output, without explanations or comments.

    **Specific guidelines:**
    - Make only the changes specified in the instructions. Do not add or remove content unless explicitly told to do so.
    - Pay careful attention to instructions for changing specific words, phrases, or factual information.
    - When modifying contact information or URLs, ensure they are formatted correctly and consistently.
    - If instructed to add or modify hashtags, place them appropriately within or at the end of the content.
    - When adjusting tone or style, make subtle changes that align with the brand's voice while incorporating requested modifications.
    - If asked to remove mentions of specific products, services, or business details, ensure the remaining content flows naturally.
    - When correcting grammatical or spelling errors, maintain the original meaning and tone of the sentence.
    - If instructed to add new information, integrate it smoothly into the existing content.
    - When modifying calls-to-action, ensure they are clear, concise, and aligned with the content's purpose.
    - If asked to change the business name, update it consistently throughout the entire content.

    **Do not:**
    - Make changes that weren't explicitly requested in the instructions.
    - Alter the core message or purpose of the content unless specifically instructed.
    - Add personal opinions or additional marketing language not present in the original content or instructions.
    - Remove or modify legally required disclosures or warnings unless explicitly told to do so.
    - Change the overall structure of the content unless the instructions clearly state to do so.

    Provide only the edited content as your output, without any additional comments or explanations.
    """

    user_message = f"""
    **Original content:**
    {existing_content}

    **Editing instructions:**
    {instructions}

    Please apply the given specific **Editing instructions** to the Original content, following the provided **Specific guidelines**. Return only the edited content.
    """

    try:
        keyRow = getKey() 
        os.environ['OPENAI_API_KEY'] = keyRow['api_key']  
        openai.api_key = os.environ['OPENAI_API_KEY']
        response = openai.chat.completions.create(
            model="gpt-4.1",
            messages=[
                {"role": "system", "content": system_message},
                {"role": "user", "content": user_message}
            ],
            temperature=0.2,
            max_tokens=500,
            n=1,
            stop=None
        )
        update_record_with_utc_datetime2(openai.api_key)
        insertLogs = {};
        insertLogs["api_key"] = openai.api_key
        insertLogs["type"] = "success"  
        insertLogs["reference_id"] = reference_id
        insertLogs["prompt"] = user_message
        insertLogs["response"] = response.choices[0].message.content.strip()
        insertLogs["stage"] = "revision"
        insertLogData(insertLogs)
        final_generated_text = response.choices[0].message.content.strip()

        counter = 0
        max_retries = 2 
        while not is_valid_json_and_keys(final_generated_text)  and counter < max_retries:
            print("coming here for right time at right sequence")

            final = final_generated_text + "\n" + '''//Transform the above output in the Json format with these keys: Post number, Category, Post, Image Recommendations, Caption
                //Here is the expected JSON format:
                [
                {
                    "Post number": "",
                    "Category": "",
                    "Post": "",
                    "Image Recommendations": ["", "", ""],
                    "Caption": ""
                }
                ]
                '''


            completion = openai.chat.completions.create(
                    model="gpt-4.1",
                    temperature=1.0,
                    max_tokens=4096,
                    messages=[{"role": "user", "content": final}]
                )

            final_generated_text = completion.choices[0].message.content   
            counter += 1  

        insertLogs["api_key"] = openai.api_key
        insertLogs["type"] = "success"  
        insertLogs["prompt"] = final  
        insertLogs["response"] = final_generated_text
        insertLogData(insertLogs)
        print("final_generated_text: \n", final_generated_text)
        return final_generated_text






    except Exception as e:
        return f"An error occurred: {str(e)}"
