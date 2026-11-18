

def _handoff_omitted_content():
    raise NotImplementedError("This branch needs separately approved sanitized content.")


from ast import Str
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from openai import OpenAI
import os
import json
from typing_extensions import TypedDict
import logging
import pandas as pd
from datetime import datetime
from _handoff_external_09 import get_mysql_client, close_mysql_client

class ErrorResponse(TypedDict):
    error: str
    status: str
    details: Optional[str]

class SuccessResponse(TypedDict):
    data: Any
    status: str

class GAModel:
    @staticmethod
    def create_google_ads_model():
        pass
server_type = os.environ.get('SERVER_TYPE', '1')

def update_record_with_utc_datetime2(api_key):
    connection = get_mysql_client()
    cursor = connection.cursor()
    utc_now = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
    sql = "UPDATE gbg_openai_keys SET modified_date = %s WHERE api_key = %s AND product_name = 'ContentTools_Google_Ads' "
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
    sql = "SELECT id, api_key, TIMESTAMPDIFF(SECOND, modified_date , '"+ utc_now +"') as timediffs FROM `gbg_openai_keys` WHERE status = 1 and product_name = 'ContentTools_Google_Ads' AND server_type = %s ORDER BY timediffs DESC limit 1"
    cursor.execute(sql, (server_type,))
    rows = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]
    records = []
    for row in rows:
        record = dict(zip(columns, row))
        records.append(record)
    close_mysql_client(cursor, connection)
    return records[0]

class Headlines(BaseModel):
    headline: str = Field(description='Generate Revised, 20-30 character Headlines which adheres to the Google ads guidelines')
    word_count: int = Field(description='character count of the headline')
    headline_adheres_to_guidelines: bool = Field(description="Check if Revised headline adheres to the google ads guidelines")


class DescriptionForAd(BaseModel):
    content: str = Field(description='Generate Revised, 80-90 character Google descriptions content as per Google ads guidelines')
    word_count: int = Field(description='character count of the content')
    content_adheres_to_guidelines: bool = Field(description="Check if content complies with the google ads guidelines")


class HeadlineAndDescription(BaseModel):
    headline: List[Headlines] = Field(description='List of Headlines')
    google_descriptions: List[DescriptionForAd] = Field(description='List of Google descriptions generated')
    adheres_to_guidelines: bool = Field(description="Check if headlines and descriptions adhere to the google ads guidelines")



class FinalOutput(BaseModel):
    ads: HeadlineAndDescription = Field(alias="Revised Google Ads")



def edit_social_post(existing_content, instructions):
    system_message = f"""You are an Content writing specialist . Your task is to:
Please Read,Understand and carefully apply the given specific **Editing instructions** to the Headlines and Descriptions in the  Original content,while following the provided **Specific guidelines**. Return only the edited content.
**Original content:**
{existing_content}

**Editing instructions:**
{instructions}
"""
    user_message = _handoff_omitted_content()

    key_record = getKey()
    api_key = key_record['api_key']
    update_record_with_utc_datetime(key_record['id'])
    client = OpenAI(api_key=api_key)

    completion = client.beta.chat.completions.parse(
    model="gpt-4.1",
    temperature=0.7,
    messages=[
          {"role": "system", "content": system_message},
          {"role": "user", "content": user_message}
      ],
    response_format=FinalOutput,
    )

    Keywords = completion.choices[0].message.parsed
    response_json=Keywords.model_dump_json()
    return response_json 

def process_google_ads_request(payload):
    try:
        print("payload",payload)
        existing_content = payload['existing_content']
        instructions = payload['instructions']
        google_ads_response = edit_social_post(existing_content, instructions)
        print("google_ads_response",google_ads_response)

        GoogleAdsStructure = json.loads(google_ads_response)
        print("GoogleAdsStructure",GoogleAdsStructure)


        if 'ads' not in GoogleAdsStructure:
            return {
                "error": "Invalid response structure: 'Ads' key not found",
                "status": "Failed"
            }

        ads = GoogleAdsStructure['ads']
        headlines = ads.get('headline', [])
        descriptions = ads.get('google_descriptions', [])

        print("headlines\n\n\n", headlines)
        print("descriptions\n\n\n", descriptions)


        Headline1 = headlines[0].get('headline', '')
        Headline2 = headlines[1].get('headline', '')
        Headline3 = headlines[2].get('headline', '')
        Description1 = descriptions[0].get('content', '')
        Description2 = descriptions[1].get('content', '')


        return {"data": {
            "headline1": Headline1,
            "headline2": Headline2,
            "headline3": Headline3,
            "description1": Description1,
            "description2": Description2,
            "keywords": payload['existing_content'].get('Keywords', [])
            }
            , "success": True}

    except Exception as e:
        import traceback
        error_info = traceback.format_exc()
        logging.error(f"Error processing Google Ads request: {str(e)}\nTraceback:\n{error_info}")
        return {
            "error": f"Failed to process Google Ads request: {str(e)}",
            "status": "Failed"
        }
