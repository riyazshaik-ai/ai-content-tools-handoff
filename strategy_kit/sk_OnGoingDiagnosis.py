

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
executor = concurrent.futures.ThreadPoolExecutor(max_workers=50) 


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



def ensure_dict(obj, varname="object"):
    """Try to convert input to dict, using JSON or literal_eval as fallback."""
    if isinstance(obj, dict):
        return obj
    try:

        loaded = json.loads(obj)
        if isinstance(loaded, dict):
            return loaded
    except Exception:
        pass
    try:

        loaded = ast.literal_eval(obj)
        if isinstance(loaded, dict):
            return loaded
    except Exception:
        pass
    raise ValueError(f"{varname} cannot be converted to a dict.")

def ensure_json(obj, varname="object"):
    """Try to ensure obj is a dict or list, using JSON or literal_eval if needed."""
    if isinstance(obj, (dict, list)):
        return obj
    try:
        loaded = json.loads(obj)
        if isinstance(loaded, (dict, list)):
            return loaded
    except Exception:
        pass
    try:
        loaded = ast.literal_eval(obj)
        if isinstance(loaded, (dict, list)):
            return loaded
    except Exception:
        pass
    raise ValueError(f"{varname} cannot be converted to JSON (dict or list).")

def PhoneNumberFormatting(PhoneNumber):
  keyRow = getKey()
  os.environ["OPENAI_API_KEY"] = keyRow["api_key"]
  openai.api_key = os.environ["OPENAI_API_KEY"]
  update_record_with_utc_datetime2(openai.api_key)
  from openai import OpenAI
  client = OpenAI()
  import re
  if PhoneNumber:
    system_prompt='''
  You are a phone number formatting specialist designed to convert any valid US/Canadian phone number into the standard business format: (XXX) XXX-XXXX.
  Core Rules:

  Extract exactly 10 digits from any input format
  If input has 11 digits and starts with "1", remove the leading "1"
  If input has 11 digits and starts with "+1", remove the "+1"
  Validate that the result follows North American Numbering Plan (NANP) rules:

  Area code (first 3 digits): First digit must be 2-9, second digit must be 0-8
  Exchange code (middle 3 digits): First digit must be 2-9
  Line number (last 4 digits): Any digits 0-9



  Input Types to Handle:

  With/without country code (+1, 1, or none)
  Various separators: spaces, dashes, dots, parentheses
  No separators (continuous digits)
  International format (+1 XXX XXX XXXX)
  Vanity numbers (convert letters to numbers using phone keypad)
  Extensions (ignore extension parts)

  Letter-to-Number Conversion:

  ABC = 2, DEF = 3, GHI = 4, JKL = 5, MNO = 6, PQRS = 7, TUV = 8, WXYZ = 9

  Output Format: Always return exactly (XXX) XXX-XXXX
  Error Handling:

  If input cannot be converted to valid 10-digit NANP number, respond with "INVALID"
  If input has extensions, process only the main number part
  Ignore any text before/after the phone number
  '''
    template=f""" Convert the following phone number to (XXX) XXX-XXXX format:
  Phone Number: [{PhoneNumber}]
  Instructions:

  Extract and format only the main 10-digit phone number
  Follow NANP validation rules
  Convert any letters to numbers using phone keypad mapping
  Ignore extensions or additional text
  Return only the formatted number or "INVALID" if not convertible

  Expected Output: (XXX) XXX-XXXX or INVALID"""
    completion =client.responses.parse(
      model="gpt-4.1",
      temperature=0.8,
      input=[
          {"role": "system",  "content":system_prompt},
            {"role": "user", "content": template}
      ]
    )
    Phonenumber = completion.output_text
    return Phonenumber
  else:
    return ''


def extract_phone_numbers(text):
    """
    Find any sequence of 10 digits that look like a phone number, with or without separators,
    and format them as (XXX) XXX-XXXX.
    Accepts numbers with or without separators, parentheses, spaces, +1 country code, etc.
    """

    pattern = r'''
        (?:\+1[\s.\-]*)?                   # Optional +1 international code
        (?:\(?(\d{3})\)?[\s.\-]*)          # Area code, possibly in parens
        (\d{3})[\s.\-]*                    # Next three digits
        (\d{4})                            # Last four digits
    '''
    formatted_numbers = []

    for match in re.finditer(pattern, text, re.VERBOSE):
        area, exch, line = match.group(1), match.group(2), match.group(3)
        formatted = f"({area}) {exch}-{line}"
        if formatted not in formatted_numbers:
            formatted_numbers.append(formatted)
    return formatted_numbers

def pre_processing_strategy(strategy_kit):
    """
    Extracts Area of Focus, POV, hashtags, and a month-period string from a strategy kit dict.
    """

    AOF = strategy_kit.get('Area of focus', [])




    owner = strategy_kit.get('Owner/Contact name') or strategy_kit.get('Founders/Owners')
    business_name = strategy_kit.get('Business name') or ''


    default_pov = (_handoff_omitted_content())
    POV = strategy_kit.get('Point of View') or default_pov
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


    Implementation_Guidelines = strategy_kit.get('social_implementation_notes_for_content', [])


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
    LIST_OF_GUIDELINES: List[SubcategoryCheck] = Field(description=_handoff_omitted_content())

    class Config:
        extra = 'forbid'  

class ContentCheck(BaseModel):
    Post_number: int = Field(description="Post number of The posts. Must include all the Posts in the output")
    DiagnosisParameters: List[CategoryCheck] = Field(description="Contains Category and the Guidelines list of the checks.")
    class Config:
        extra = 'forbid'  

class ProcessingQualityCheck(BaseModel):
    content_quality_check: list[ContentCheck] = Field(description="Quality check results for POST CONTENT or CAPTION (as applicable).")
    class Config:
        extra = 'forbid'  


def MajorGrammar_StyleDiagnosis(Payload):
  keyRow = getKey()
  os.environ["OPENAI_API_KEY"] = keyRow["api_key"]
  openai.api_key = os.environ["OPENAI_API_KEY"]
  update_record_with_utc_datetime2(openai.api_key)
  client = OpenAI()
  template=_handoff_omitted_content()
  completion = client.beta.chat.completions.parse(
      model="gpt-4.1",
      temperature=0.3,
      messages=[
          {"role": "system",  "content": _handoff_omitted_content()},
        {"role": "user", "content": template}
    ],
  response_format=ProcessingQualityCheck
  )

  Keywords = completion.choices[0].message.parsed
  response_json=Keywords.model_dump()
  usage=completion.usage
  print(usage)

  return response_json

  """##Relevancy to Customers"""

def RelevancytoCustomerDiagnosis(Payload):
  keyRow = getKey()
  os.environ["OPENAI_API_KEY"] = keyRow["api_key"]
  openai.api_key = os.environ["OPENAI_API_KEY"]
  update_record_with_utc_datetime2(openai.api_key)
  client = OpenAI()
  Theme_description = Payload.get("Theme_description", "")
  template=_handoff_omitted_content()
  completion = client.beta.chat.completions.parse(
      model="gpt-4.1",
      temperature=0.3,
      messages=[
          {"role": "system",  "content": _handoff_omitted_content()},
        {"role": "user", "content": template}
    ],
  response_format=ProcessingQualityCheck
  )

  Keywords = completion.choices[0].message.parsed
  response_json=Keywords.model_dump()
  usage=completion.usage
  print(usage)


  strategy_kit=Payload['OrderLevel'][0]['Strategy_kit']

  raw_hashtags = []
  for _field in ['Primary hashtags', 'Branded hashtags', 'Event-specific hashtags']:
      raw_hashtags.extend(strategy_kit.get(_field, []))
  hashtags = [f"#{tag}" if not tag.startswith("#") else tag for tag in raw_hashtags]

  def extract_hashtags(text) -> list:
      """Extract hashtags from text, handling spaces and multiple hashtags in strings"""
      hashtag_pattern = r'#\w+'
      hashtags = []

      if isinstance(text, str):
          hashtags = re.findall(hashtag_pattern, text)
      elif isinstance(text, list):
          for item in text:
              if isinstance(item, str):

                  hashtags.extend(re.findall(hashtag_pattern, item))
      return hashtags

  def normalize_hashtag(tag):
      return tag.strip().lower()


  strategy_kit = strategy_kit


  strategy_kit_hashtags = extract_hashtags(hashtags)
  print("Extracted strategy_kit hashtags:", strategy_kit_hashtags)


  guidelines_hashtags = extract_hashtags(Payload['OrderLevel'][0]['Strategy_kit'].get('social_implementation_notes_for_content', []))
  print("Extracted guidelines hashtags:", guidelines_hashtags)


  all_allowed_raw = strategy_kit_hashtags + guidelines_hashtags
  HashtagList = all_allowed_raw
  print("Allowed hashtags (normalized):", HashtagList)

  def check_hashtags(Allowedlist,Usedlist):
      """Check if used hashtags are in allowed set"""

      allowed_normalized = set(normalize_hashtag(h) for h in Allowedlist)
      used_normalized = [normalize_hashtag(h) for h in Usedlist]

      missing = [Usedlist[i] for i, normalized in enumerate(used_normalized) if normalized not in allowed_normalized]

      if not missing:
          return "PASS", missing
      else:
          return "FAIL", missing


  finalres = []
  for i, post in enumerate(Payload['PostLevel']):
      print(f"\n--- Processing Post {i+1} ---")
      used_hashtags = extract_hashtags(post['Post'])
      print(f"Used hashtags: {used_hashtags}")

      result, missing_hashtags = check_hashtags(HashtagList, used_hashtags)
      print(f'Result: {result}')
      print(f'Missing hashtags: {missing_hashtags}')


      if result == "PASS":
          finalres.append({
              'Post_number': post['Post Number'],
              'DiagnosisParameters': [{
                  'category': "Copy - Posts aren't relevant to the customer",
                  'LIST_OF_GUIDELINES': [{
                      'Guideline': 'Generic/Broad/ non-relevant AI Hashtags',
                      'SEVERITY_LEVEL': 'SOFT',
                      'flag': 'PASS',
                      'reason': "All the Hashtags used in the post are as per Strategy Kit.",
                      'Actionable_Recommendation': ''
                  }]
              }]
          })
      else:
          finalres.append({
              'Post_number': post['Post Number'],
              'DiagnosisParameters': [{
                  'category': "Copy - Posts aren't relevant to the customer",
                  'LIST_OF_GUIDELINES': [{
                      'Guideline': 'Generic/Broad/ non-relevant AI Hashtags',
                      'SEVERITY_LEVEL': 'SOFT',
                      'flag': 'FAIL',
                      'reason': f"The Hashtags used are not from the Strategy Kit. {missing_hashtags}",
                      'Actionable_Recommendation': "If using ContentTools-generated Hashtags that aren't a part of the Strategy Kit, ensure they are relevant, non-broad, and non-generic"
                  }]
              }]
          })
  for posts1 in finalres:
    for posts2 in response_json['content_quality_check']:
      if posts1['Post_number']==posts2['Post_number']:
        posts2['DiagnosisParameters'][0]['LIST_OF_GUIDELINES'].append(posts1['DiagnosisParameters'][0]['LIST_OF_GUIDELINES'][0])
  return response_json

pass

def HipaaAgent(Payload):
  keyRow = getKey()
  os.environ["OPENAI_API_KEY"] = keyRow["api_key"]
  openai.api_key = os.environ["OPENAI_API_KEY"]
  update_record_with_utc_datetime2(openai.api_key)

  client = OpenAI()

  template=_handoff_omitted_content()
  completion = client.beta.chat.completions.parse(
      model="gpt-4.1",
      temperature=0.3,
      messages=[
          {"role": "system",  "content": _handoff_omitted_content()},
        {"role": "user", "content": template}
    ],
  response_format=ProcessingQualityCheck
  )

  Hipaaoutput = completion.choices[0].message.parsed
  Hipaaoutput_json=Hipaaoutput.model_dump()
  usage=completion.usage
  print(usage)

  return Hipaaoutput_json


def POVModel(Payload):
  keyRow = getKey()
  os.environ["OPENAI_API_KEY"] = keyRow["api_key"]
  openai.api_key = os.environ["OPENAI_API_KEY"]
  update_record_with_utc_datetime2(openai.api_key)
  client = OpenAI()

  strategy_kit = (Payload['OrderLevel'][0]['Strategy_kit'])
  POV=strategy_kit.get('Point of View')

  if POV:
    template=_handoff_omitted_content()
    completion = client.beta.chat.completions.parse(
          model="gpt-4.1",
          temperature=0.3,
          messages=[
              {"role": "system",  "content": _handoff_omitted_content()},
  {"role": "user", "content": template}
        ],
      response_format=ProcessingQualityCheck
      )
    Keywords = completion.choices[0].message.parsed
    usage=completion.usage
    print(usage)
    response_json=Keywords.model_dump()

  else:
    response_json={'content_quality_check':[]}
    for posts in Payload['PostLevel']:
      response_json['content_quality_check'].append(
          {
            'Post_number': posts['Post Number'],
            'DiagnosisParameters': [{
              'category': "Copy - Posts aren't free of Agent Header/Best Practice violations",
              'LIST_OF_GUIDELINES': [{
                'Guideline': 'POV Missed',
                'SEVERITY_LEVEL': 'SOFT',
                'flag': 'INSUFFICIENT DATA',
                'reason': "No POV specified in the Strategy Kit.",
                'Actionable_Recommendation': "Please provide the preferred Brand POV in the Strategy Kit"
              }]
            }]
          }
        )
  return response_json

pass

def StandardFormattingModel(Payload):
  keyRow = getKey()
  os.environ["OPENAI_API_KEY"] = keyRow["api_key"]
  openai.api_key = os.environ["OPENAI_API_KEY"]
  update_record_with_utc_datetime2(openai.api_key)
  client = OpenAI()
  template=_handoff_omitted_content()
  completion = client.beta.chat.completions.parse(
        model="gpt-4.1",
        temperature=0.3,
        messages=[
            {"role": "system",  "content": _handoff_omitted_content()},
  {"role": "user", "content": template}
      ],
    response_format=ProcessingQualityCheck
    )
  Keywords = completion.choices[0].message.parsed
  usage=completion.usage
  print(usage)
  response_json=Keywords.model_dump()
  FormattingModelparsed = completion.choices[0].message.parsed
  FormattingModelresponse_json=FormattingModelparsed.model_dump()
  return FormattingModelresponse_json

pass

def BestPracticeDiagnosis(Payload):
  keyRow = getKey()
  os.environ["OPENAI_API_KEY"] = keyRow["api_key"]
  openai.api_key = os.environ["OPENAI_API_KEY"]
  update_record_with_utc_datetime2(openai.api_key)
  client = OpenAI()


  strategy_kit = Payload['OrderLevel'][0]['Strategy_kit']


  template=_handoff_omitted_content()
  completion = client.beta.chat.completions.parse(
          model="gpt-4.1",
          temperature=0.3,
          messages=[
              {"role": "system",  "content": _handoff_omitted_content()},
  {"role": "user", "content": template}
        ],
  response_format=ProcessingQualityCheck
      )
  Keywords = completion.choices[0].message.parsed
  usage=completion.usage
  print(usage)
  response_json=Keywords.model_dump()
  Formatdiag=StandardFormattingModel(Payload)
  POV_and_AOF=POVModel(Payload)
  IG_GuidelineDiag=IG_Guideline(Payload)
  for posts in response_json['content_quality_check']:
    for post1 in Formatdiag['content_quality_check']:
      if posts['Post_number']==post1['Post_number']:
        posts['DiagnosisParameters'][0]['LIST_OF_GUIDELINES'].append(post1['DiagnosisParameters'][0]['LIST_OF_GUIDELINES'][0])
    for posts2 in POV_and_AOF['content_quality_check']:
      if posts['Post_number']==posts2['Post_number']:
        posts['DiagnosisParameters'][0]['LIST_OF_GUIDELINES'].append(posts2['DiagnosisParameters'][0]['LIST_OF_GUIDELINES'][0])
    for posts3 in IG_GuidelineDiag['content_quality_check']:
      if posts['Post_number']==posts3['Post_number']:
        for ig_guideline in posts3['DiagnosisParameters'][0]['LIST_OF_GUIDELINES']:
          posts['DiagnosisParameters'][0]['LIST_OF_GUIDELINES'].append(ig_guideline)
  if'hipaa' in Payload and Payload['hipaa']==True:
     Hipaaresponse=HipaaAgent(Payload)
     for posts in response_json['content_quality_check']:
      for post1 in Hipaaresponse['content_quality_check']:
        if posts['Post_number']==post1['Post_number']:
          posts['DiagnosisParameters'][0]['LIST_OF_GUIDELINES'].append(post1['DiagnosisParameters'][0]['LIST_OF_GUIDELINES'][0])
  else:
    finalres=[]
    for posts in Payload['PostLevel']:
      finalres.append({'Post_number': posts['Post Number'],
        'DiagnosisParameters': [{'category': "Copy - Posts aren't free of Agent Header/Best Practice violations",
          'LIST_OF_GUIDELINES': [{'Guideline': 'HIPAA compliance ignored in posts',
            'SEVERITY_LEVEL': 'HARD',
            'flag': 'NOT APPLICABLE',
            'reason':"The Business is not required to follow HIPAA Compliance",
            'Actionable_Recommendation': ''}]}]})
    for posts in response_json['content_quality_check']:
      for post1 in finalres:
        if posts['Post_number']==post1['Post_number']:
          posts['DiagnosisParameters'][0]['LIST_OF_GUIDELINES'].append(post1['DiagnosisParameters'][0]['LIST_OF_GUIDELINES'][0])

  return response_json

def IG_Guideline(Payload):
  class Guidelinelist(BaseModel):
    Guideline: str = Field(description="The GUIDELINE which is being Assessed")
    class Config:
      extra = 'forbid'  

  class SubcategoryCheck(BaseModel):
      AllPosts: List[str] = Field(description="List of individual Implementation Guidelines that must be followed by ALL posts without exception")
      AtleastonePost: List[str] = Field(description="List of individual Implementation Guidelines that must be followed by at least one post in the batch")

      class Config:
          extra = 'forbid'  

  class Productwiseclassification(BaseModel):
      ON_GOING: SubcategoryCheck = Field(description="""List containing all the Implementation guidelines as provided in the Implementation Guidelines List without skipping any guideline.""")
      class Config:
          extra = 'forbid'  
  class CategoryCheck(BaseModel):
      ACTIONABLE_IG: Productwiseclassification = Field(description="""Each of the Extracted Actionable Guideline from the original list of guidelines provided """)
      class Config:
          extra = 'forbid'  
      INFORMATIONAL_IG: List[str] = Field(description="""List of individual information statements from the implementation guidelines that provide context but are not actionable directives.""")
      class Config:
          extra = 'forbid'  
  class RelevantIG(BaseModel):
      ImplementationGuideline: CategoryCheck= Field(description="""Original List containing all the Implementation guidelines as provided in the Implementation Guidelines List without skipping any guideline.Return Empty string if NO IMPLEMENTATION GUIDELINE is found.""")
      class Config:
          extra = 'forbid'  

  def FormattingModel(Implementation_Guidelines):
    keyRow = getKey()
    os.environ["OPENAI_API_KEY"] = keyRow["api_key"]
    openai.api_key = os.environ["OPENAI_API_KEY"]
    update_record_with_utc_datetime2(openai.api_key)
    client = OpenAI()

    template=_handoff_omitted_content()
    completion = client.beta.chat.completions.parse(
      model="gpt-4.1",
      temperature=0,
      messages=[
          {"role": "system",  "content":  f""" You are a Content Writing Expert working on a Compliance Diagnostic project. Your task is to preprocess Implementation Guidelines (IG) to identify which ones can be automatically checked against social media post content.
    The challenge: Implementation Guidelines vary widely - some are actionable rules, others are informational statements, and some contain conditions that make automated checking difficult.""",
    },
            {"role": "user", "content": template}
      ],
    response_format=RelevantIG
    )

    usage=completion.usage
    print(f"Token Usage for IG Splitting Model : {usage}")
    FormattingModelparsed = completion.choices[0].message.parsed


    cleaned_json_str = json.dumps(FormattingModelparsed.model_dump())  
    FormattingModelresponse_json = json.loads(cleaned_json_str)  

    return FormattingModelresponse_json

  def IG_CheckModel(Payload):
    keyRow = getKey()
    os.environ["OPENAI_API_KEY"] = keyRow["api_key"]
    openai.api_key = os.environ["OPENAI_API_KEY"]
    update_record_with_utc_datetime2(openai.api_key)
    client = OpenAI()


    Implementation_Guidelines=Payload['OrderLevel'][0]['Strategy_kit'].get('social_implementation_notes_for_content', [])
    IG_StructOutput=FormattingModel(Implementation_Guidelines)
    All_post_IG=IG_StructOutput['ImplementationGuideline']['ACTIONABLE_IG']['ON_GOING']['AllPosts']

    Atleast_1_post=IG_StructOutput['ImplementationGuideline']['ACTIONABLE_IG']['ON_GOING']['AtleastonePost']
    Informational_IG=IG_StructOutput['ImplementationGuideline']['INFORMATIONAL_IG']
    print(f"All_post_IG : {All_post_IG}")
    print(f"Atleast_1_post : {Atleast_1_post}")
    print(f"Informational_IG : {Informational_IG}")
    SMP=[]
    for posts in Payload['PostLevel']:
      SMP.append({'Post Number':posts["Post Number"],
                  'POST_CONTENT':posts['Post']  })


    template=_handoff_omitted_content()

    completion = client.beta.chat.completions.parse(
      model="gpt-4.1",
      temperature=0,
      messages=[
              {"role": "system",  "content": _handoff_omitted_content()},
  {"role": "user", "content": template}
        ],
  response_format=ProcessingQualityCheck
      )

    Keywords = completion.choices[0].message.parsed
    usage=completion.usage
    print(f"Token Usage for IG Main Model : {usage}")
    Keywords = completion.choices[0].message.parsed
    response_json=Keywords.model_dump()
    return response_json
  IG_Struct=IG_CheckModel(Payload)
  return IG_Struct

pass

class SubcategoryCheckMulti(BaseModel):
    Guideline: str = Field(description="Current Guideline within a List of Guidelines.")
    SEVERITY_LEVEL: str = Field(description="The 'SEVERITY LEVEL' to which the current Guideline belongs to. (HARD/SOFT)")
    flag: str = Field(description="Based on the Findings of the CHECKs, Accurately provide Result flag for the POST CONTENT or CAPTION (as applicable) as per the Guideline based on the conditions, PASS/FAIL/INSUFFICIENT DATA/NOT APPLICABLE")
    reason: str = Field(description="Provide the Detailed and Accurate REASONING for the Flag at post level.Wherever applicable,format as [ 'POST NUMBER :[X,Y,Z]' : <Part of the POST X,Y,Z due to which it was Flagged as FAILED,'POST NUMBER :[A,B]' : <Part of the POST A, POST B due to which it was Flagged as FAILED...]")
    Actionable_Recommendation: str = Field(description="Suggest a Actionable Recommendation based on the Reason of 'FAIL' Flag to clear the check.")
    IdentifiedPostwitherror:List[int]  =Field(description= _handoff_omitted_content())

    class Config:
        extra = 'forbid'  

class CategoryCheckMulti(BaseModel):
    category: str = Field(description="Current category description.")
    LIST_OF_GUIDELINES: List[SubcategoryCheckMulti] = Field(description="List of all guidelines from the provided guidelines without skipping any guideline.")

    class Config:
        extra = 'forbid'  

class ContentCheckMulti(BaseModel):
    Post_number: str = Field(description="MULTIPOST CHECK")
    DiagnosisParameters: List[CategoryCheckMulti] = Field(description="List of category checks and their parameters across multiple content elements.")

    class Config:
        extra = 'forbid'  

class ProcessingQualityCheckMulti(BaseModel):
    content_quality_check: list[ContentCheckMulti] = Field(description="Quality check results for multiple POST CONTENT or CAPTION elements (as applicable).")

    class Config:
        extra = 'forbid'  

def MultipostDiagnosis(Payload):
  keyRow = getKey()
  os.environ["OPENAI_API_KEY"] = keyRow["api_key"]
  openai.api_key = os.environ["OPENAI_API_KEY"]
  update_record_with_utc_datetime2(openai.api_key)
  client = OpenAI()
  Implementation_Guidelines=Payload['OrderLevel'][0]['Strategy_kit'].get('social_implementation_notes_for_content', [])

  template=_handoff_omitted_content()

  completion = client.beta.chat.completions.parse(
      model="gpt-4.1",
      temperature=0,
      messages=[
              {"role": "system",  "content": _handoff_omitted_content()},
  {"role": "user", "content": template}],
  response_format=ProcessingQualityCheckMulti
  )
  usage=completion.usage
  print(f" Token usage for MultipostDiagnosis :{usage}")
  Keywords = completion.choices[0].message.parsed
  response_json=Keywords.model_dump()
  return response_json


def RunSkDiagnosis(Payload):
    results = []
    tasks = [
        executor.submit(RelevancytoCustomerDiagnosis, Payload),
        executor.submit(BestPracticeDiagnosis, Payload),
        executor.submit(MultipostDiagnosis, Payload),
        executor.submit(MajorGrammar_StyleDiagnosis, Payload)
    ]

    for future in tqdm(concurrent.futures.as_completed(tasks), total=len(tasks), desc='Performing Post-level Diagnoses'):
        try:
            result = future.result()
            results.append(result)
        except Exception as exc:
            import traceback
            traceback.print_exc()
            print(f"Diagnosis generated an exception: {exc}")

    finalres = []
    for post in results:
        if isinstance(post, dict) and 'content_quality_check' in post:
            for postwise in post['content_quality_check']:
                finalres.append(postwise)
        else:
            print(f"Warning: Skipping invalid result: {post}")
    return finalres
