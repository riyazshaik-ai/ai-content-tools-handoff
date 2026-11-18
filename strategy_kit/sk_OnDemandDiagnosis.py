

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

from typing import List,Optional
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


import concurrent.futures
from tqdm import tqdm
executor = concurrent.futures.ThreadPoolExecutor(max_workers=10) 



def update_record_with_utc_datetime2(api_key):
    connection = get_mysql_client()
    cursor = connection.cursor()
    utc_now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    sql = "UPDATE gbg_openai_keys SET modified_date = %s WHERE api_key = %s AND product_name = 'ContentTools_Social_Post' "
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
        + "') as timediffs FROM `gbg_openai_keys` WHERE status = 1 and product_name = 'ContentTools_Social_Post' ORDER BY timediffs DESC limit 1"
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


class SubcategoryCheck(BaseModel):
    Guideline: str = Field(description="Current Guideline within a List of Guidelines.")
    SEVERITY_LEVEL: str = Field(description="The 'SEVERITY LEVEL' to which the current Guideline belongs to. (HARD/SOFT)")
    flag: str = Field(description="Based on the final response after diagnosis, Accurately provide Result flag for the POST CONTENT or CAPTION (as applicable) as per the Guideline based on the conditions, PASS/FAIL/INSUFFICIENT DATA/NOT APPLICABLE")
    reason: str = Field(description="Provide convincing, accurate, and concise reasoning for the Flag.")
    Actionable_Recommendation: str = Field(description="Suggest a Actionable Recommendation based on the Reason of 'FAIL' Flag or 'INSUFFICIENT DATA' FLAG to clear the check.")

    class Config:
        extra = 'forbid'  

class CategoryCheck(BaseModel):
    category: str = Field(description="Current category description.")
    Guidelines: List[SubcategoryCheck] = Field(description=_handoff_omitted_content())

    class Config:
        extra = 'forbid'  


class ContentCheck(BaseModel):
    Post_number: Optional[int] = Field(description="Post number.")
    DiagnosisParameters: List[CategoryCheck] = Field(description="List of Guidelines checks and their guideline.")

    class Config:
        extra = 'forbid'  

class ProcessingQualityCheck(BaseModel):
    content_quality_check: ContentCheck = Field(description="Quality check results for POST CONTENT or CAPTION (as applicable).")

    class Config:
        extra = 'forbid'  


def MajorGrammar_StyleDiagnosis(Post_copy,Payload):

  keyRow = getKey()
  os.environ["OPENAI_API_KEY"] = keyRow["api_key"]
  openai.api_key = os.environ["OPENAI_API_KEY"]
  update_record_with_utc_datetime2(openai.api_key)
  client = OpenAI()

  template=_handoff_omitted_content()
  completion = client.beta.chat.completions.parse(
    model="gpt-4.1",
    temperature=0,
    messages=[{"role": "system",  "content":_handoff_omitted_content()},
        {"role": "user", "content": template}
    ],
  response_format=ContentCheck
  )

  Keywords = completion.choices[0].message.parsed
  response_json=Keywords.model_dump()
  return response_json

def MinorGrammar_StyleDiagnosis(Post_copy,Payload2):

  keyRow = getKey()
  os.environ["OPENAI_API_KEY"] = keyRow["api_key"]
  openai.api_key = os.environ["OPENAI_API_KEY"]
  update_record_with_utc_datetime2(openai.api_key)
  client = OpenAI()


  template=_handoff_omitted_content()
  completion = client.beta.chat.completions.parse(
    model="gpt-4.1",
    temperature=0,
    messages=[{"role": "system",  "content":_handoff_omitted_content()},
        {"role": "user", "content": template}
    ],
  response_format=ContentCheck
  )

  Keywords = completion.choices[0].message.parsed
  response_json=Keywords.model_dump()
  return response_json

def InformationVerificationAgent(Post_copy,Payload3):

  keyRow = getKey()
  os.environ["OPENAI_API_KEY"] = keyRow["api_key"]
  openai.api_key = os.environ["OPENAI_API_KEY"]
  update_record_with_utc_datetime2(openai.api_key)
  client = OpenAI()

  template=_handoff_omitted_content()
  completion = client.beta.chat.completions.parse(
    model="gpt-4.1",
    temperature=0,
    messages=[{"role": "system",  "content":_handoff_omitted_content()},
        {"role": "user", "content": template}
    ],
  response_format=ContentCheck
  )

  Keywords = completion.choices[0].message.parsed
  response_json=Keywords.model_dump()
  return response_json

def BestPracticeDiagnosis(Post_copy,Payload):

  keyRow = getKey()
  os.environ["OPENAI_API_KEY"] = keyRow["api_key"]
  openai.api_key = os.environ["OPENAI_API_KEY"]
  update_record_with_utc_datetime2(openai.api_key)
  client = OpenAI()

  import re

  strategy_kit_content = Payload['OrderLevel'][0]['Strategy_kit']

  template= _handoff_omitted_content()
  completion = client.beta.chat.completions.parse(
    model="gpt-4.1",
    temperature=0,
    messages=[
              {"role": "system",  "content": _handoff_omitted_content()},
        {"role": "user", "content": template}
    ],
  response_format=ContentCheck
  )
  Keywords = completion.choices[0].message.parsed
  response_json=Keywords.model_dump()
  return response_json

def RunSKOndemandDiagnosis(Payload):
    results = []
    payload=Payload

    tasks = [
        executor.submit(MajorGrammar_StyleDiagnosis, adcopy, payload)
        for adcopy in payload['PostLevel']
    ] + [
        executor.submit(MinorGrammar_StyleDiagnosis, adcopy, payload)
        for adcopy in payload['PostLevel']
    ] + [
        executor.submit(InformationVerificationAgent , adcopy, payload)
        for adcopy in payload['PostLevel']
    ] + [
        executor.submit(BestPracticeDiagnosis, adcopy, payload)
        for adcopy in payload['PostLevel']
    ]

    for future in tqdm(concurrent.futures.as_completed(tasks), total=len(tasks), desc='Performing Post-level Diagnoses'):
        try:
            results.append(future.result())
        except Exception as exc:
            import traceback
            traceback.print_exc() 
            print(f"Diagnosis generated an exception: {exc}")

    return results
