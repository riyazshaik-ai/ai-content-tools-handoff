

def _handoff_omitted_content():
    raise NotImplementedError("This branch needs separately approved sanitized content.")




import string
import os
import openai
import math
from datetime import datetime, timedelta
import json
import re
from pydantic import BaseModel, Field, ValidationError
from typing import List
from openai import OpenAI
import pandas as pd
import requests
import zipfile
import io
import ast
from datetime import date
import csv
from typing import List, Optional


import sys
import re


import json
import openai
from openai import OpenAI
import os

from datetime import datetime
from datetime import timedelta
import json
import openai
import math
from datetime import datetime
from datetime import timedelta
import json
from pydantic import BaseModel, Field, ValidationError

from typing import List,Optional, Union
import re
from datetime import datetime, timedelta
import json
import ast
import json
import ast
from pydantic import BaseModel, Field, ConfigDict

from _handoff_external_08 import get_mongo_client, close_mongo_client
from _handoff_external_09 import get_mysql_client, close_mysql_client
from _handoff_external_04 import ObjectId
import traceback
from datetime import datetime
import time



import json
import openai
from openai import OpenAI
import os

from datetime import datetime
from datetime import timedelta
import json
import openai
import math
from datetime import datetime
from datetime import timedelta
import json
from pydantic import BaseModel, Field, ValidationError

from typing import List,Optional

import re
from datetime import datetime, timedelta

from _handoff_external_01 import model_switch

import concurrent.futures
from tqdm import tqdm
executor = concurrent.futures.ThreadPoolExecutor(max_workers=50) 


def update_record_with_utc_datetime2(api_key):
    connection = get_mysql_client()
    cursor = connection.cursor()
    utc_now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    sql = "UPDATE gbg_openai_keys SET modified_date = %s WHERE api_key = %s AND product_name = 'ContentTools_Meta_Ads' "
    values = (utc_now, api_key)
    cursor.execute(sql, values)
    connection.commit()
    close_mysql_client(cursor, connection)


def update_record_with_utc_datetime(record_id):
    connection = get_mysql_client()
    cursor = connection.cursor()
    utc_now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    sql = "UPDATE gbg_openai_keys SET modified_date = %s WHERE id = %s"
    values = (utc_now, record_id)
    cursor.execute(sql, values)
    connection.commit()
    close_mysql_client(cursor, connection)


def getKey():

    connection = get_mysql_client()
    cursor = connection.cursor()
    utc_now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    sql = (
        "SELECT id, api_key,  org_id, TIMESTAMPDIFF(SECOND, modified_date , '"
        + utc_now
        + "') as timediffs FROM `gbg_openai_keys` WHERE status = 1 and product_name = 'ContentTools_Meta_Ads' ORDER BY timediffs DESC limit 1"
    )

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

    db = client["godaddy_project"]  
    collection = db["llm_sp_model_logs"]  
    data["cr_datetime"] = datetime.utcnow()
    data["cr_timestamp"] = int(time.time())
    data["_id"] = ObjectId()
    data["env"] = "Staging"  


    result = collection.insert_one(data)


    print(f"Inserted document ID: {result.inserted_id}", flush=True)


    close_mongo_client(client)
    return result.inserted_id



class ImageRecommendation(BaseModel):
    description: str = Field(alias="description")

class SocialAd(BaseModel):
    Ad_number: int = Field(alias="Ad",description='The Ad number')
    Ad_headline: str = Field(alias="Ad Headline",description='The Headline for Current Ad STRICTLY upto 28 characters(Aim for maximum utilization)')
    Ad_primary_text: str = Field(alias="Ad Primary Text",description='The Primary Text for the Current Ad strictly upto 115 characters(Aim for maximum utilization)')
    Ad_secondary_text: str = Field(alias="Ad Secondary Text",description='The Secondary Ad Text for the Current Ad strictly upto 45 characters(Aim for maximum utilization)')
    Button_label: str = Field(alias="Button Label")
    Button_link: str = Field(alias="Button Link")
    image_recommendations: List[ImageRecommendation] = Field(alias="Image Recommendations")

class SocialAds(BaseModel):
    posts: List[SocialAd] = Field(alias="Ads")

    class Config:
        populate_by_name = True

def pre_processing_strategy(strategy_kit):
    """
    Extracts Area of Focus, POV, hashtags, and a month-period string from a strategy kit dict.
    """

    AOF = strategy_kit.get('Area of focus', [])




    owner = strategy_kit.get('Owner/Contact name') or strategy_kit.get('Founders/Owners')
    business_name = strategy_kit.get('Business name') or ''


    default_pov = (_handoff_omitted_content())
    POV = default_pov


    hashtags = []
    for field in ['Primary hashtags', 'Branded hashtags', 'Event-specific hashtags']:
        hashes = strategy_kit.get(field, [])
        hashtags.extend([tag if tag.startswith('#') else f"#{tag.strip()}" for tag in hashes if tag.strip()])

    def extract_hashtags(text) -> list:
        """Extract hashtags from text/list"""
        hashtag_pattern = r'#\w+'
        found = []
        if isinstance(text, str):
            found = re.findall(hashtag_pattern, text)
        elif isinstance(text, list):
            for item in text:
                if isinstance(item, str):
                    found.extend(re.findall(hashtag_pattern, item))
        return found
    HashtagList = sorted(set(extract_hashtags(hashtags)))



    Implementation_Guidelines = strategy_kit.get('social_implementation_notes_for_content') or ""


    today = datetime.today().date()
    after_28_days = today + timedelta(days=28)
    if today.month == after_28_days.month and today.year == after_28_days.year:
        result_month = today.strftime('%B%Y')
    else:
        result_month = f"{today.strftime('%B%Y')},{after_28_days.strftime('%B%Y')}"


    return {
        'AOF': AOF,
        'POV': POV,
        'HashtagList': HashtagList,
        'Implementation_Guidelines': Implementation_Guidelines,
        'result_month': result_month
    }


def _call_model_switch_strict(
    *,
    provider: str,
    input_data: List[dict],
    response_model,
    temperature: float,
    reasoning: Union[dict, None],
    max_output_tokens: int,
    attempts: int = 3,
):
    last_exc = None
    base_input = input_data
    for attempt in range(1, attempts + 1):
        try:
            temp = temperature if attempt == 1 else min(temperature, 0.2)
            token_growth = float(os.getenv("SOCIAL_POSTS_MAX_TOKENS_GROWTH", "1.5"))
            token_mult = 1.0 if attempt == 1 else token_growth ** (attempt - 1)
            max_tokens = int(max_output_tokens * token_mult)
            input_data = base_input
            if attempt > 1:
                retry_note = (
                    "IMPORTANT: Return ONLY valid JSON. Do not include double quotes inside values. "
                    "Avoid quotation marks in text. Do not add any commentary."
                )
                input_data = input_data + [{"role": "user", "content": retry_note}]
            return model_switch(
                provider=provider,
                input_data=input_data,
                response_model=response_model,
                temperature=temp,
                reasoning=reasoning,
                max_output_tokens=max_tokens,
            )
        except Exception as exc:
            last_exc = exc
            print(f"Model call failed (attempt {attempt}/{attempts}): {exc}")
    raise last_exc




def Social_Ad(website_content, strategy_kit,AdditionalGuidelines,Description,number_of_ads):
    provider = (os.getenv("MODEL_PROVIDER") or "openai").strip().lower()
    ExtractPPFields=pre_processing_strategy(strategy_kit)
    AOF=ExtractPPFields['AOF']
    POV=ExtractPPFields['POV']
    HashtagList=ExtractPPFields['HashtagList']
    Implementation_Guidelines=ExtractPPFields['Implementation_Guidelines']
    result_month=ExtractPPFields['result_month']

    System_prompt = _handoff_omitted_content()

    final = _handoff_omitted_content()

    posts = model_switch(
        provider=provider,
        input_data=[
            {"role": "system", "content": System_prompt},
            {"role": "user", "content": final}
        ],
        temperature=0.6,
        reasoning=None,
        max_output_tokens=None,
    )


    final = str(posts) + "\n\n" + _handoff_omitted_content()

    max_tokens = int(os.getenv("SOCIAL_ADS_MAX_TOKENS", "8000"))
    social_ads = _call_model_switch_strict(
        provider=provider,
        input_data=[{"role": "user", "content": final}],
        response_model=SocialAds,
        temperature=0.5,
        reasoning={"effort": "none", "summary": "auto"},
        max_output_tokens=max_tokens,
    )

    if isinstance(social_ads, str):

        ads_data = json.loads(social_ads)
        ads_data = ads_data.get('Ads', ads_data)


        for post in ads_data:
            if "Image Recommendations" in post and isinstance(post["Image Recommendations"], list):
                post["Image Recommendations"] = [img.get("description", "") for img in post["Image Recommendations"]]

        final_json = json.dumps(ads_data, indent=2, ensure_ascii=False)
        return final_json
    elif isinstance(social_ads, SocialAds):

        ads_dict = (
            social_ads.model_dump(by_alias=True)
            if hasattr(social_ads, "model_dump")
            else social_ads.dict(by_alias=True)
        )


        if "Ads" in ads_dict:
            ads_data = ads_dict["Ads"]

            for post in ads_data:
                if "Image Recommendations" in post and isinstance(post["Image Recommendations"], list):
                    post["Image Recommendations"] = [img.get("description", "") for img in post["Image Recommendations"]]
            final_json = json.dumps(ads_data, indent=2, ensure_ascii=False)
        else:
            final_json = json.dumps(ads_dict, indent=2, ensure_ascii=False)

        return final_json
    elif isinstance(social_ads, dict):

        ads_data = social_ads.get('Ads', social_ads)


        for post in ads_data:
            if "Image Recommendations" in post and isinstance(post["Image Recommendations"], list):
                post["Image Recommendations"] = [img.get("description", "") for img in post["Image Recommendations"]]

        final_json = json.dumps(ads_data, indent=2, ensure_ascii=False)
        return final_json
    else:

        try:
            ads_data = json.loads(social_ads)
            ads_data = ads_data.get('Ads', ads_data)


            for post in ads_data:
                if "Image Recommendations" in post and isinstance(post["Image Recommendations"], list):
                    post["Image Recommendations"] = [img.get("description", "") for img in post["Image Recommendations"]]

            final_json = json.dumps(ads_data, indent=2, ensure_ascii=False)
            return final_json
        except:

            return json.dumps(social_ads, indent=2, ensure_ascii=False)
