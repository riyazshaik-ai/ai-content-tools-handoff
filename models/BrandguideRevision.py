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
from _handoff_external_05 import is_valid_json_and_counts, is_valid_json_and_keys

from pydantic import BaseModel, Field
from typing import List
import json
import os

from _handoff_external_08 import get_mongo_client, close_mongo_client
from _handoff_external_09 import get_mysql_client, close_mysql_client
from _handoff_external_04 import ObjectId
import traceback 
import json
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
    sql = "UPDATE gbg_openai_keys SET modified_date = %s WHERE api_key = %s AND product_name = 'ContentTools_Brand_Guide' AND server_type = %s"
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
    sql = "SELECT id, api_key, TIMESTAMPDIFF(SECOND, modified_date , '"+ utc_now +"') as timediffs FROM `gbg_openai_keys` WHERE status = 1 and product_name = 'ContentTools_Brand_Guide' AND server_type = %s ORDER BY timediffs DESC limit 1"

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
    collection = db['llm_bg_revision_logs']  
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

def edit_social_post_bg(existing_content, instructions,reference_id):
    system_message = """
    You are an AI assistant specialized in editing content based on specific instructions given to you. Your task is to:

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
            max_tokens=4096,
            n=1,
            stop=None
        )
        insertLogs = {};
        insertLogs["api_key"] = openai.api_key
        insertLogs["type"] = "success"  
        insertLogs["reference_id"] = reference_id
        insertLogs["prompt"] = user_message
        insertLogs["response"] = response.choices[0].message.content.strip()
        insertLogs["stage"] = "revision"
        insertLogData(insertLogs)
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"An error occurred: {str(e)}"





class Font(BaseModel):
    Title: str = Field(alias="Title")
    Body: str = Field(alias="Body")

class Voice(BaseModel):
    Primary: str = Field(alias="Primary")
    Secondary: str = Field(alias="Secondary")

class HexName(BaseModel):
    hex_code: str = Field(alias="Hex Code")
    name: str = Field(alias="Color name")

class ColorsStructure(BaseModel):
    Primary_color: HexName = Field(alias="Primary_color")
    Secondary_color: HexName = Field(alias="Secondary_color")
    Accent_color: List[HexName] = Field(alias="Accent_color")

class BrandGuide(BaseModel):
    Short_Business_Description: str = Field(alias="Short Business Description")
    Detailed_Business_Overview: str = Field(alias="Detailed Business Overview")
    Area_focus: List[str] = Field(alias="Area of Focus")
    Website_Font: List[Font] = Field(alias="Website Font")
    Recommended_Font: List[Font] = Field(alias="Recommended Font")
    Website_Colors: List[str] = Field(alias="Website Colors")
    Recommended_Color: ColorsStructure = Field(alias="Recommended Color")
    Point_of_View: str = Field(alias="Point of View")
    voice: List[Voice] = Field(alias="Voice")
    Brand_Personality_Traits: List[str] = Field(alias="Brand Personality Traits")
    Hashtags: List[str] = Field(alias="Hashtags")
    Image_Recommendation: List[str] = Field(alias="Image Recommendation")

class Keys(BaseModel):
    keys: List[str] = Field(alias="keys")


def identify_fields(existing_content, instruction):
    try:
        system_message = """
        You are a smart AI that receives an instruction and a JSON object (as a dictionary).
        Your job is to identify which key(s) from the JSON are most relevant for editing based on the instruction.
        Return a list of exact JSON keys that need to be edited. Return only a Python list like ["Key1", "Key2"].
        """
        user_message = f"""
        Instruction:
        {instruction}

        Available Fields:
        {list(existing_content.keys())}

        Existing Content:
        {existing_content}
        """
        from openai import OpenAI
        client = OpenAI()
        keyRow = getKey() 
        os.environ['OPENAI_API_KEY'] = keyRow['api_key']  
        openai.api_key = os.environ['OPENAI_API_KEY']
        update_record_with_utc_datetime2(openai.api_key)
        response = client.responses.parse(
            model="gpt-4.1",
            input=[
                {"role": "system", "content": system_message},
                {"role": "user", "content": user_message}
            ],
            text_format=Keys
        )
        return response.output_text

    except Exception as e:
        raise ValueError(f"Field identification failed: {str(e)}")



def edit_selected_fields(existing_content, instruction, selected_keys):
    try:
        system_message = """
        You are an expert AI assistant that edits structured JSON content based on specific user instructions.

        Your job is to:
        1. Apply the user's instructions ONLY to the specified fields in the JSON.
        2. Maintain all other fields exactly as-is — do not alter untouched fields.
        3. Preserve the JSON structure, formatting, indentation, and keys.
        4. Preserve the tone and style of the original content unless the instructions explicitly request changes.

        Guidelines:
        - Only make changes explicitly requested.
        - Ensure spelling, grammar, and factual edits match the instructions.
        - Do not alter formatting, labels, or keys unless told to.
        - For hashtags, business names, or calls-to-action — update exactly as instructed and maintain their placement.
        - Never return explanations, comments, or additional content — only return the updated JSON object.
        """

        user_message = f"""
        Instruction:
        {instruction}

        Fields to update:
        {selected_keys}

        Existing Content:
        {json.dumps(existing_content, indent=2)}
        """
        keyRow = getKey() 
        os.environ['OPENAI_API_KEY'] = keyRow['api_key']  
        openai.api_key = os.environ['OPENAI_API_KEY']
        update_record_with_utc_datetime2(openai.api_key)
        from openai import OpenAI
        client = OpenAI()
        response = client.responses.parse(
            model="gpt-4.1",
            input=[
                {"role": "system", "content": system_message},
                {"role": "user", "content": user_message}
            ],
            text_format=BrandGuide
        )
        return response.output_text
    except Exception as e:
        raise ValueError(f"Structured content editing failed: {str(e)}")


def brand_guide_edit(existing_content, instruction, reference_id):
    try:
        raw_fields = identify_fields(existing_content, instruction)
        if isinstance(raw_fields, str):
            raw_fields = json.loads(raw_fields)

        selected_keys = raw_fields.get("keys", [])
        print("Fields to edit:", selected_keys)

        edited = edit_selected_fields(existing_content, instruction, selected_keys)
        edited = json.loads(edited)
        return edited

    except Exception as e:
        print("Error:", str(e))
        return {"error": str(e)}
