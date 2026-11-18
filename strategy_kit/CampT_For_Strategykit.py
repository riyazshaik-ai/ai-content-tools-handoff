

def _handoff_omitted_content():
    raise NotImplementedError("This branch needs separately approved sanitized content.")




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
    """Convert input to dict via JSON or literal_eval as fallback. Return empty dict if input is empty/None."""
    if obj is None or (isinstance(obj, str) and obj.strip() == ""):
        return {}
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

    if obj in ("{}", "None"):
        return {}
    raise ValueError(f"{varname} cannot be converted to a dict.")

def ensure_json(obj, varname="object"):
    """
    Ensure obj is a dict or list, using JSON or literal_eval if needed.
    Return empty dict or list if input is empty.
    """
    if obj is None or (isinstance(obj, str) and obj.strip() == ""):
        return {}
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

    if obj == "{}":
        return {}
    if obj == "[]":
        return []
    if obj == "None":
        return {}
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
    Extracts Area of Focus, POV, hashtags, Implementation Guidelines, and a month-period string from a strategy kit dict.
    """

    AOF = strategy_kit.get('Area of focus', [])




    owner = strategy_kit.get('Owner/Contact name') or strategy_kit.get('Founders/Owners')
    business_name = strategy_kit.get('Business name') or ''


    default_pov = (_handoff_omitted_content())
    POV=strategy_kit.get('Point of View') or default_pov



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


    Implementation_Guidelines = strategy_kit.get('social_implementation_notes_for_content', '')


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

class Guidelinelist(BaseModel):
  Guideline: str = Field(description="The GUIDELINE which is being Assessed")
  class Config:
    extra = 'forbid'  

class SubcategoryCheck(BaseModel):
    AllPosts: str = Field(description="All implementation Guidelines that should be valid for All the posts")
    AtleastonePost: str = Field(description="All the ImplementationGuidelines that should be valid for Atleast one post which does not fall under ALL POSTS or CONDITIONAL IG")

    class Config:
        extra = 'forbid'  

class Productwiseclassification(BaseModel):
    ON_GOING: SubcategoryCheck = Field(description="""List containing all the Implementation guidelines as provided in the Implementation Guidelines List without skipping any guideline.""")
    class Config:
        extra = 'forbid'  

class CatehygoryCheck(BaseModel):
    ACTIONABLE_IG: Productwiseclassification = Field(description="""Each of the Extracted Actionable Guideline from the original list of guidelines provided """)
    class Config:
        extra = 'forbid'  
    INFORMATIONAL_IG: str= Field(description="""Each of the text containing INFORMATION/STATEMENTS from the original list of guidelines provided. """)
    class Config:
        extra = 'forbid'  

class RelevantIG(BaseModel):
    ImplementationGuideline: CatehygoryCheck= Field(description="""Original List containing all the Implementation guidelines as provided in the Implementation Guidelines List without skipping any guideline.Return Empty string if NO IMPLEMENTATION GUIDELINE is found.""")
    class Config:
        extra = 'forbid'  

def FormattingModel(strategy_kit):
  Implementation_Guidelines = strategy_kit.get('social_implementation_notes_for_content', '')
  keyRow = getKey()
  os.environ["OPENAI_API_KEY"] = keyRow["api_key"]
  openai.api_key = os.environ["OPENAI_API_KEY"]
  update_record_with_utc_datetime2(openai.api_key)
  from openai import OpenAI
  client = OpenAI()
  import re

  template=_handoff_omitted_content()
  completion =client.responses.parse(
    model="gpt-4.1",
    temperature=0,
    input=[
        {"role": "system",  "content": f""" You are a Content Writing Expert working on a Compliance Diagnostic project. Your task is to preprocess Implementation Guidelines (IG) to identify which ones can be automatically checked against social media post content.
  The challenge: Implementation Guidelines vary widely - some are actionable rules, others are informational statements, and some contain conditions that make automated checking difficult."""},
          {"role": "user", "content": template}
    ],
  text_format=RelevantIG
  )
  FormattingModelparsed = completion.output_text
  FormattingModelparsed=json.loads(FormattingModelparsed)
  return FormattingModelparsed

pass

class PostCategoryGeneration(BaseModel):
  Category:str = Field(description='The Post Category of the current post as per provided list. Format as  <PARENT CATEGORY>- <SUB CATEGORY>')
  description: str = Field(description='The Description of the Post Category')
  source:str=Field(description='Provide the Source of data points used from the following i.e STRATEGY KIT or Website URL or External URL link ')

class DynamicPostCategoryGeneration(BaseModel):
  posts:list[PostCategoryGeneration] = Field(description='All 12 Posts as per the List of categories provided to you, Do not skip any post')


def DynamicCategoryCreation(strategy_kit,Websitesummary,Requirements,IG_Guidelines,SensitiveBusiness):

  def extract_from_strategy(strategy_kit):

      if not isinstance(strategy_kit, dict):
          raise ValueError("strategy_kit must be a dictionary")


      Businessname = strategy_kit.get('Business name', '')
      BusinessAddress = strategy_kit.get('Business address', '')


      ServiceAreas = strategy_kit.get('Service areas', '')
      if isinstance(ServiceAreas, str):

          local_areas = [area.strip() for area in ServiceAreas.split(';') if area.strip()]
      elif isinstance(ServiceAreas, list):
          local_areas = [str(area) for area in ServiceAreas]
      else:
          local_areas = []


      BusinessType = strategy_kit.get('Business category', '')


      WebsiteURL = strategy_kit.get('Website URL') or strategy_kit.get('domain', '')

      WebsiteDomain = WebsiteURL
      if isinstance(WebsiteURL, str) and WebsiteURL.startswith('http'):
          WebsiteDomain = WebsiteURL.split('//', 1)[-1].strip('/')


      TargetAudience = strategy_kit.get('Target audience', '')


      today = datetime.today().date()
      after_28_days = today + timedelta(days=28)
      if today.month == after_28_days.month and today.year == after_28_days.year:
          result_month = today.strftime('%B%Y')
      else:
          result_month = f"{today.strftime('%B%Y')},{after_28_days.strftime('%B%Y')}"


      return {
          'Businessname': Businessname,
          'BusinessAddress': BusinessAddress,
          'LocalArea': local_areas,
          'BusinessType': BusinessType,
          'WebsiteDomain': WebsiteDomain,
          'TargetAudience': TargetAudience,
          'result_month': result_month
      }

  extracted = extract_from_strategy(strategy_kit)
  LocalArea=extracted['LocalArea']
  BusinessType=extracted['BusinessType']
  result_month=extracted['result_month']

  if SensitiveBusiness==True:
      print("This is a sensitive business")
      User_Prompt =f"""You are an AI web researcher specializing in social media post creation. Your task is to generate 6 parent post categories with a total of 12 sub categories of posts to maximize the clicks,Engagement and outreach of the business.
    Each category must have a short description of what to include in this post category.ALWAYS REMEMBER : You are creating content for a business that serves people during vulnerable life events. Your primary responsibility is to prioritize human dignity and emotional safety over commercial objectives.

  You will be provided with the following information:
  < BUSINESS DETAILS>
  **STRATEGY KIT **
  {strategy_kit}
  ** WEBSITE SUMMARY **
  {Websitesummary}
  <business_industry>
  {BusinessType}
  </business_industry>

  <posting_time>
  {result_month}
  </posting_time>

  <location>
  {LocalArea}
  </location>

  <Content implementation guidelines [Highest priority]>
  {IG_Guidelines}
  THIS TAKES HIGHEST PRIORITY OVER ANY OTHER INFORMATION THAT CONTRADICT WITH THIS.

  Use this information to tailor the post categories and descriptions to the specific business industry, incorporate relevant business demand cycles based on the posting time, and consider the location for localized content.

  Follow these steps to complete the task:

  1. Understand the Business and it's Product & Services. You are creating content for a business that serves people during vulnerable life events. Your primary responsibility is to prioritize human dignity and emotional safety over commercial objectives.
  2. Generate 6 parent post categories that are relevant to the given business Product & Services,Business Industry,Location and business-specific demand cycles which ensures Maximum outreach, enhances clicks and Audience engagement and Promotion of Website or Review platforms
  3. For each parent category, create 2 sub categories that are more specific subsets of the parent category.
  4. Provide a short description for each sub category, drawing the outline of the content that must be included in posts for that category.Ensure no abrupt changes inthe idea/flow for content across sentences in the description.Ensure smooth flow of the content.
  5. Ensure that the categories and descriptions aline with the following:
    a. The specific business industry - The Business industry of the business is {BusinessType}
    b. Business demand cycles or time-specific content based on the posting time - "Seasonality" means the demand cycle specific to this business's industry — NOT weather seasons or generic spring/summer/fall/winter themes. Ask: does the time of year affect demand, urgency, or relevance for THIS business's services? If so, reference that business-demand pattern. If no clear business-specific seasonal demand exists, use the posting month only for local events, community happenings, or time-sensitive offers from the strategy kit. These posts are to be published in - <{result_month}>
    c. Location-specific information or cultural references  -<{LocalArea}>
    d. Business Information about products & services.
    e .Target Audience.
    f. Prioritize human dignity and emotional safety over commercial objectives.
  6. Make sure the categories and descriptions are diverse and cover a wide range of Products and Services offered by the business.
  7. All the post category and sub-category should be relevant to the business Product & Services and target audience STRICTLY.
  8. Do not create Community engagement, Team spotlight and similar Category or sub-categories unless and untill specifically instructed to use.

  STRICTLY INCLUDE FACTS ONLY FROM STRATEGY KIT OR WEBSITE SUMMARY in the Categories. NO OUTSIDE INFORMATION IS ALLOWED TO BE USED.

  When creating your categories and descriptions, consider the following:
  - How the business industry might relate to different aspects of customers' lives
  - Local events, community happenings, or time-sensitive offers relevant to the posting time. Do NOT use generic weather-based or calendar-season themes (Spring, Summer, Fall, Winter) unless that season directly drives demand for this specific business's services AND is supported by the strategy kit or website summary.
  - Local customs, landmarks, or cultural elements specific to the location
  - Maximizing Reader engagement,Enhance Website clicks and Reach and Business promotion and Build Brand trust.
  - Business information to ensure the claims/offer/description of posts matches what the business can provide. Do not make assumptions.
  - Would this comfort someone currently in crisis?
  - Does this respect existing practices without dismissing them?
  - Is commercial language appropriately softened?
  - Does this validate rather than minimize their experience?
  - Does the Categories and description aline with business Product & Services?

  <ULTIMATE GUIDELINES FOR DESCRIPTION>
  You are creating content for a business that serves people during vulnerable life events. Your primary responsibility is to prioritize human dignity and emotional safety over commercial objectives.
  1. Post descriptions should never claim/offer/promote unless provided in the STRATEGY KIT or Website summary.
  2. Each post must uniquely cover product & Services across posts
  3. Do not hallucinate.
  4. Ensure the Post categories are relevant to what the business has to offer
  5. STRICTLY Avoid Visual/Before and after images/Terstimonial etc .  Only generate from STRATEGY KIT or Website summary
  6. STRICTLY Avoid Back-to-school ,Community engagment posts unless and untill specifically instructed to use.
  7. STRICTLY Ensure not more than 3 Posts directly mention geographical location.
  8. The description should have natural flow of information. There should be no abrupt changes across sentences.
  9. None of the Post category or sub-category must be unsupported by the Business.
  10. Do not create Community engagement, Team spotlight and similar Category or sub-categories unless and untill specifically instructed to create.
  11. STRICTLY AVOID categories themed around weather or calendar seasons (Spring, Summer, Fall, Winter) unless that season directly drives demand for this specific business's services AND is supported by the strategy kit or website summary.
  <Before Finalizing Check each Category,Sub-Category and description>
  1.  All Categories, subcategories and descriptions are inline with business Product & Services and Target audience.
  2.  None of the Category,Subcategory or desciption claim to promote/offer any fact that is not present in the STRATEGY KIT  or Website summary.
  3.  All the Facts used in the Description are supported by correct SOURCE as STRATEGY KIT  or WEBSITE SUMMARY
  4. **STRICTLY AVOID Post Categories types related to Visuals,Before /after image,Testimonials,Real life Stories,Case studies,Community engagement,Partnerships,Collaboration,Team member spotlight etc. **< NON NEGOTIABLE>

  <Format your output as follows>:

  <social_media_post_categories>
  1. [Parent Category 1]
    1.1 [sub Category 1]
    Description: [Short description in 150 characters]
    Source : [Provide source of the FACT used in the description . Ensure the FACT belongs to either STRATEGY KIT  or WEBSITE SUMMARY ]
    1.2 [sub Category 2]
    Description: [Short description in 150 characters]
    Source : [Provide source of the FACT used in the description . Ensure the FACT belongs to either STRATEGY KIT or WEBSITE SUMMARY]
  2. [Parent Category 2]
    2.1 [sub Category 1]
    Description: [Short description in 150 characters]
    Source : [Provide source of the FACT used in the description . Ensure the FACT belongs to either STRATEGY KIT or WEBSITE SUMMARY]
    2.2 [sub Category 2]
    Description: [Short description in 150 characters]
    Source : [Provide source of the FACT used in the description . Ensure the FACT belongs to either STRATEGY KIT  or WEBSITE SUMMARY]
  [Continue for all 6 parent categories and their respective sub categories]
  </social_media_post_categories>
  Your final output should only include the content within the <social_media_post_categories> tags. Do not include any additional commentary or explanations outside of these tags.
    """
  else:
      print("Generating Dynamic Content Objectives")
      print('This is not a Sensitive business')
      User_Prompt =f"""You are an AI web researcher specializing in social media post creation. Your task is to generate 6 parent post categories with a total of 12 sub categories of posts to maximize the clicks,Engagement and outreach of the business.
    Each category must have a short description of what to include in this post category.
  You will be provided with the following information:
  < BUSINESS DETAILS>
  **STRATEGY KIT **
  {strategy_kit}
  ** WEBSITE SUMMARY **
  {Websitesummary}
  <business_industry>
  {BusinessType}
  </business_industry>

  <posting_time>
  {result_month}
  </posting_time>

  <location>
  {LocalArea}
  </location>
  <Content implementation guidelines [Highest priority]>
  {IG_Guidelines}
  THIS TAKES HIGHEST PRIORITY OVER ANY OTHER INFORMATION THAT CONTRADICT WITH THIS.

  Use this information to tailor the post categories and descriptions to the specific business industry, incorporate relevant business demand cycles based on the posting time, and consider the location for localized content. Ensure each of the Content objective is suitable for the Target audience of this business, do not generate generic/irrelevant content objective.

  Follow these steps to complete the task:

  1. Understand the Business and it's Product & Services.
  2. Generate 6 parent post categories that are relevant to the given business Product & Services,Business Industry,Location and business-specific demand cycles which ensures Maximum outreach, enhances clicks and Audience engagement and Promotion of Website or Review platforms
  3. For each parent category, create 2 sub categories that are more specific subsets of the parent category.
  4. Provide a short description for each sub category, drawing the outline of the content that must be included in posts for that category.Ensure no abrupt changes inthe idea/flow for content across sentences in the description.Ensure smooth flow of the content.
  5. Ensure that the categories and descriptions aline with the following:
    a. The specific business industry - The Business industry of the business is {BusinessType}
    b. Business demand cycles or time-specific content based on the posting time - "Seasonality" means the demand cycle specific to this business's industry — NOT weather seasons or generic spring/summer/fall/winter themes. Ask: does the time of year affect demand, urgency, or relevance for THIS business's services? If so, reference that business-demand pattern. If no clear business-specific seasonal demand exists, use the posting month only for local events, community happenings, or time-sensitive offers from the strategy kit. These posts are to be published in - <{result_month}>
    c. Location-specific information or cultural references - Consider the Local Area that the business Serves -<{LocalArea}>
    d. Business Information about products & services .
    e. Target Audience of the business.
  6. Make sure the categories and descriptions are diverse and cover a wide range of Business Product & Services.
  STRICTLY INCLUDE FACTS FROM STRATEGY KIT OR WEBSITE SUMMARY in the Categories. NO OUTSIDE INFORMATION IS ALLOWED TO BE USED.

  When creating your categories and descriptions, consider the following:
  - Business information to ensure the claims/offer/description of posts matches what the business can provide. Do not make assumptions.
  - Is this content appropriate as per the Target audience?
  - How the business industry might relate to different aspects of customers' lives
  - Local events, community happenings, or time-sensitive offers relevant to the posting time. Do NOT use generic weather-based or calendar-season themes (Spring, Summer, Fall, Winter) unless that season directly drives demand for this specific business's services AND is supported by the strategy kit or website summary.
  - Local customs, landmarks, or cultural elements specific to the location
  - Maximizing Reader engagement,Enhance Website clicks and Reach and Business promotion and Build Brand trust.
  - Business information to ensure the claims/offer/description of posts matches what the business can provide. Do not make assumptions.


  <ULTIMATE GUIDELINES FOR DESCRIPTION>
  You are creating content for a business that serves people during vulnerable life events. Your primary responsibility is to prioritize human dignity and emotional safety over commercial objectives.
  1. Post descriptions should never claim/offer/promote unless provided in the STRATEGY KIT or Website summary.
  2. Each post must uniquely cover product & Services across posts
  3. Do not hallucinate.
  4. Ensure the Post categories are relevant to what the business has to offer
  5. STRICTLY Avoid Visual/Before and after images/Terstimonial etc .  Only generate from STRATEGY KIT or Website summary
  6. STRICTLY Avoid Back-to-school ,Community engagment posts unless and untill specifically instructed to use.
  7. STRICTLY Ensure not more than 3 Posts directly mention geographical location.
  8. The description should have natural flow of information. There should be no abrupt changes across sentences.
  9. None of the Post category or sub-category must be unsupported by the Business.
  10. Do not create Community engagement, Team spotlight and similar Category or sub-categories unless and untill specifically instructed to create.
  11. STRICTLY AVOID categories themed around weather or calendar seasons (Spring, Summer, Fall, Winter) unless that season directly drives demand for this specific business's services AND is supported by the strategy kit or website summary.
  <Before Finalizing Check each Category,Sub-Category and description>
  1.  All Categories, subcategories and descriptions are inline with business Product & Services and Target audience.
  2.  None of the Category,Subcategory or desciption claim to promote/offer any fact that is not present in the STRATEGY KIT  or Website summary.
  3.  All the Facts used in the Description are supported by correct SOURCE as STRATEGY KIT  or WEBSITE SUMMARY
  4. **STRICTLY AVOID Post Categories types related to Visuals,Before /after image,Testimonials,Real life Stories,Case studies,Community engagement,Partnerships,Collaboration,Team member spotlight etc. **< NON NEGOTIABLE>

  <Format your output as follows>:

  <social_media_post_categories>
  1. [Parent Category 1]
    1.1 [sub Category 1]
    Description: [Short description in 150 characters]
    Source : [Provide source of the FACT used in the description . Ensure the FACT belongs to either STRATEGY KIT  or WEBSITE SUMMARY ]
    1.2 [sub Category 2]
    Description: [Short description in 150 characters]
    Source : [Provide source of the FACT used in the description . Ensure the FACT belongs to either STRATEGY KIT or WEBSITE SUMMARY]
  2. [Parent Category 2]
    2.1 [sub Category 1]
    Description: [Short description in 150 characters]
    Source : [Provide source of the FACT used in the description . Ensure the FACT belongs to either STRATEGY KIT or WEBSITE SUMMARY]
    2.2 [sub Category 2]
    Description: [Short description in 150 characters]
    Source : [Provide source of the FACT used in the description . Ensure the FACT belongs to either STRATEGY KIT  or WEBSITE SUMMARY]
  [Continue for all 6 parent categories and their respective sub categories]
  </social_media_post_categories>
  Your final output should only include the content within the <social_media_post_categories> tags. Do not include any additional commentary or explanations outside of these tags.
    """

  keyRow = getKey()
  os.environ["OPENAI_API_KEY"] = keyRow["api_key"]
  openai.api_key = os.environ["OPENAI_API_KEY"]
  update_record_with_utc_datetime2(openai.api_key)
  from openai import OpenAI
  client = OpenAI()
  response = client.responses.parse(
    model="gpt-4.1",
    temperature=0.5,
    input=[{
              "role": "system",
              "content": f"""You are an expert in generating Posting Content based on Business Product & Services, Business Category,Location of the business, Time period of posting and Target audience. You always ensure that the description is drafted such that it picks details from the STRATEGY KIT or Website Summary of the Business . Never claim/offer/assume outside the provided information. Use Web research tool at your disposal to perform relevant webresearch and gather relevant data"""
          },
            {
              "role": "user",
              "content": User_Prompt
          }
      ],

    tools=[
      {
        "type": "web_search_preview",
        "user_location": {
          "type": "approximate"
        },
        "search_context_size": "medium"
      }
    ],
    max_output_tokens=6000,
    top_p=1,
    store=True,
    text_format=DynamicPostCategoryGeneration
  )
  return response.output_text

class Postdetails(BaseModel):
    post_number: int = Field(alias="Post Number",description='The Post Number of the Current Post')
    category: str = Field(alias="Category",description='The Post Category of the current post as per provided list')
    description:str= Field(alias='Post Objective',description='The Description of the current post category as provided')
    source:str= Field(alias='Source',description='The Source of the FACTS used in the description as provided')
    Boosting:bool = Field(alias="Boosting",description='YES/NO')
    whythispost: str = Field(description='Provide a reason for what is the benifit of using this post category in the current cadance,in max 10 characters')
    schedule: str = Field(alias="Schedule",description='The Schedule of the Current Social Post ')

class Cadance(BaseModel):
    Theme :str = Field(alias="Theme",description='The Theme of the Current Social Posts Campaign')
    posts: List[Postdetails] = Field(alias="posts",description='All Posts as per the List of categories provided to you, Do not skip any post')

def PostCadance(website_content,strategy_kit,Published_Posts,Theme_description,DC,Requirements,AdditionalGuidelines,IG_Guidelines,SensitiveBusiness):

  keyRow = getKey()
  os.environ["OPENAI_API_KEY"] = keyRow["api_key"]
  openai.api_key = os.environ["OPENAI_API_KEY"]
  update_record_with_utc_datetime2(openai.api_key)
  from openai import OpenAI
  client = OpenAI()

  ExtractPPFields=pre_processing_strategy(strategy_kit)
  AOF=ExtractPPFields['AOF']
  POV=ExtractPPFields['POV']
  HashtagList=ExtractPPFields['HashtagList']
  Implementation_Guidelines=ExtractPPFields['Implementation_Guidelines']
  result_month=ExtractPPFields['result_month']
  if website_content:
    website_content=website_content
  else:
    website_content=''
  number_of_post=Requirements['number_of_post']
  Channel=Requirements['Channel']
  Goal=Requirements['Goal']
  if SensitiveBusiness==True:
    print("Generating Post Cadance")
    print('this is a sensitive business')
    System_message = _handoff_omitted_content()
    final = f""" Start Phase wise execution and Generate a logical Sequence and Schedule of the current cadance of Posts along with their respective Content Objective, Schedule date and "Why this post". Additionally , From all the 12 posts, pick the best fit post that should be used for Boosting.
    Use your reasoning as a Social Media content strategist

    Here are the :
    ** Sequence of Posts Published in Last 3 month**
    <{Published_Posts}>
    **STRATEGY KIT**
    {strategy_kit}
    **Website Content**
    <{website_content}>
    ** Current Set Posting Time period**
    <{result_month}>
    <Content implementation guidelines [Highest priority]>
    {IG_Guidelines}
    THIS TAKES HIGHEST PRIORITY OVER ANY OTHER INFORMATION THAT CONTRADICT WITH THIS.
  """
  else:
    print("Generating Post Cadance")
    print('This is not a Sensitive business')
    System_message = f"""**PHASE 1** : Understanding your ROLE and EXPECTATIONS
  Your role is an Expert Social Media Content Strategist, specialized in preparing a Cadance of Social posts along with their schedule,using the Concept of Enhanced 9V Compass Framework to generate **high-performing, locally-relevant, non-repetitive, emotionally resonant, and platform-optimized social media content** that drives both engagement and business results for small businesses.
  These posts are to be scheduled in {result_month}. The goal of this campaign is to {Goal}
  ** PHASE 2** : Learn from the 9V Framework Guide
  Learn the 9 V Framework for Content generation and use the learning in generating final Posts:

  **The 9V Compass: Complete Guide to High-Performing Social Media Content**
  What You'll Learn
  This guide will teach you how to create social media content that drives real business results using the 9V Compass framework. By the end, you'll have a systematic approach to planning, creating, and evaluating posts that consistently engage your audience and grow your business.
  Understanding the 9V Framework
  The 9V Compass organizes content creation into 10 key attributes across three strategic layers. Think of it as your content GPS – it shows you exactly where to focus your efforts for maximum impact.
  The Three-Ring System :

  ** Ring 1: Core 4 (Your Creative Engine) **
  These must be in your content consistently – they drive immediate post performance.
  **  Ring 2: Brand Trust Layer **
  These build long-term relationships and credibility with your audience.
  ** Ring 3: Strategic Layer **
  These ensure your content aligns with bigger business goals and brand consistency.

  ** Ring 1: The Core 4 - Your Creative Engine **

  Rule: Every post must include at least 2 of these 4 elements

  ** 1. Variety (Content Mix) **

  What it means: Different types of content that serve various purposes and appeal to different audience preferences.
  Why it matters: Keeps your feed interesting and gives followers multiple reasons to engage with your brand.

  ** 2. Variability (Format & Tone Diversity) **
  What it means: Mixing up your posting rhythms, tones, and formats to prevent predictability.
  Why it matters: Keeps the algorithm engaged and prevents audience fatigue.
  Ways to add variability:
    Tone: Alternate between professional, casual, humorous, inspirational
    Format: Rotate between images, carousels, videos, stories, reels
  ** 3. Virality (Shareability Factor) **
  What it means: Content designed to be shared, commented on, and remembered.
  Why it matters: Increases organic reach without paid promotion, driving growth through word-of-mouth.
  Viral elements to include:
    Emotional hooks: Content that makes people feel something strong
    Relatable moments: Situations your audience commonly experiences
    Trending topics: Current events, memes, popular discussions
    Interactive elements: Polls, questions, challenges
    Share-worthy value: Tips so good people want to save and share them
  4. Visuality (Visual Brand Consistency)
  What it means: Strong, recognizable visual identity that builds brand memory.
  Why it matters: Social media is visual-first – good design builds trust and makes your content instantly recognizable.

  ** Ring 2: Brand Trust Layer **
  Rule: Include at least 1 of these in 60% of your posts
  ** 5. Voice (Brand Personality) **
  What it means: Consistent tone and personality that makes your brand feel human and relatable.
  How to develop your voice: Refer to the STRATEGY KIT to identify Brand Personality
  ** 6. Value (Educational Content)**
  What it means: Information, tips, or insights that genuinely help your audience. Do not generate facts without source hyperlink.
  Types of value to provide:
    Industry insights: Trends, news, expert opinions
    Problem-solving: Addressing common customer pain points and linking it to a business specific solution

  ** 7. Validation (Social Proof)**<
  What it means: Evidence that other people trust and love your brand.
  Including a Testimonial post in the cadance.

  **  Ring 3: Strategic Layer **
  Rule: Review these monthly, not per post. Use in long-term planning.

  ** 8. Veracity (Authentic Truthfulness) **
  What it means: Honest, genuine content that shows the real side of your business.
  Ways to add authenticity:
    Founder stories: Personal journey and motivations
    Failures and lessons: What didn't work and what you learned
    Real moments: Unpolished, genuine interactions<NON HALLUCINATED CONTENT>
    Transparent communication: Honest about challenges and changes
  ** 9. Vision (Long-term Narrative) **
  What it means: Coherent themes and campaigns that tell your brand story over time.
  How to maintain vision:
    Monthly themes: Plan content around business demand cycles or specific business goals — NOT generic weather/calendar seasons (Spring, Summer, Fall, Winter) unless that season directly drives demand for this specific business's services.
    Brand story arc: Where is your business going? What's the bigger picture?
    Campaign consistency: All posts should feel part of the same brand world
    Purpose alignment: Content should reflect your business values and mission

  ** Implementation Roadmap **
  STEP 1: Foundation Setup

    **Audit your current content using the 9V framework <THIS IS THE ULTIMATE CHECK>
    Define your brand voice and create guidelines --> Refer to STRATEGY KIT
    Refer to the Cadance of posts for Content variety
  STEP 3: Content Creation
    Create content using 9V framework
    Cross check all guidelines are followed
    Ensure the Posts are of high quality,Reader friendly

  STEP 4: Launch and Optimize
    Launch your 9V content strategy
    Track performance metrics for each V category
    Gather audience feedback and adjust approach


  -- Measuring Success --
  ***Key Performance Indicators (KPIs) by V Category***
  Core 4 Performance:

  Variety: Engagement rate across different content types
  Variability: Reach and impression consistency
  Virality: Shares, saves, and comments per post
  Visuality: Brand recognition and visual engagement

  Trust Layer Performance:
  Voice: Brand sentiment and audience connection
  Value: Saves, shares, and educational content engagement
  Validation: Social proof content performance and conversions

  Strategic Layer Performance:
  Velocity: Follower growth and consistent engagement
  Veracity: Audience trust metrics and authentic engagement
  Vision: Campaign cohesion and long-term brand building

  Quick Reference Tools
  Pre-Post Checklist
  Before Finalizing any post, ask:
  1.Does this include at least 2 Core 4 Vs?
  2.Is the visual on-brand and high-quality?
  3.Does the copy match our brand voice?
  4.Is there a clear value or engagement hook?
  5.Does this fit our theme/vision?
  6.Does it follow all the guidelines?

  Conclusion:

  The 9V Compass isn't just a framework – it's your roadmap to creating social media content that actually works. By systematically applying these 10 principles, you'll create posts that not only look professional but drive real business results.
  Remember: start with the Core 4, build trust through the Brand Layer, and tie everything together with strategic vision. Your audience will notice the difference, and your business will see the results.
  Ready to get started? Pick your first 2 Vs and create your first 9V post today.

  PHASE 3: Design a Theme-based Post Cadance and Schedule:

  In this Phase act as a Expert content strategist that generates a Post cadance while following 10V framework.
  Step 1: Decide a Theme of the Posts :
    i. The Theme of This current set of posts must be as described by the user :{Theme_description}
    ii.If NO Description is provided by the user,Generate a theme that must be followed by Each posts in the Current set. Theme must be appropriate to :
      1.Business Product & Services [Refer to Strategy kit and Website Summary and understand business]
      2.the Category/Industry of the Business,
      3.Time period of Posting to consider business demand cycles — "Seasonal impact" means how the time of year affects demand, urgency, or relevance for THIS business's services specifically. Do NOT theme posts around weather seasons (Spring, Summer, Fall, Winter) or generic seasonal imagery unless that season directly drives demand for this business AND is supported by the strategy kit or website summary. If no business-specific demand cycle applies, anchor the theme to the business's core value proposition or a time-sensitive offer from the strategy kit.
      4.Location,
      5.Products & Services etc.
      6.Target Audience.

  NOTE : Do not make mention to the Geographical Location in the theme.
  NOTE: Do not include Theme which is not relevant to business or Target audience.
  NOTE: STRICTLY AVOID themes built around weather or calendar seasons (Spring, Summer, Fall, Winter) unless that season directly drives demand for this specific business's services AND is supported by the strategy kit or website summary.
  <NON-NEGOTIABLE>
  Ensure non repetitive content across posts. Do not use the same product/service/information about the Product service and quality across multiple posts.

  PHASE 4: SEQUENCING THE POSTS IN THE CADANCE:
  In this phase you have to draft a sequence of posts in the current set along with their schedule of posting.
  Step 1: Start with Understanding the pattern and Sequence of Posts published in the Past month
  Step 2: Identify the Flow of information via posts in the Cadance of Past month and Considering the current theme and content objectives,
  Rearrange the sequence of Posts such that the Cadance of current set of posts is logically arranged so that their is no discontinuation or awkward follow up scheduling.
  Step 3 : From all the posts, Select the best fit Post that should be used for Boosting and give the output as "YES" For boosting.
  Note: Boosted posts are ads you create from existing posts on your Facebook Page. Boosting a post can help you get more messages, video views, leads or calls. You may also reach new people who are likely interested in your Page or business, but don't currently follow you.

  <LIST OF POST CATEGORIES>
  {DC}
  </LIST OF POST CATEGORIES>
  Step 3: After arranging the posts in previous step,Now consider the date of Last Post and Provide a Scheduling date for Each post with a simple logic of 2x Posts/week.These posts are to be posted in {result_month}
  Step 4: Provide a reason under the tab: "Why this Post" to justify the post in this cadance and theme.It should be generated in less than 180 characters
  Step 5: Format the final output :

  {{
    "Theme" : <The Theme of Current Set of Posts>,
    "PostCadance" : [{{
      'Post Category': <The Post Category goes here>,
      'Description' : <The description of content objective of the current Post category as provided to you>,
      'Why this post': <Reason on how this post helps support this Post Campaign and Theme,Frame it in max 180 characters.>,
      'Schedule Date': <Date of the current post to be scheduled as per US Standards>,
      'Boosting' :<YES/NO>
    }},{{
      'Post Category': <The Post Category goes here>,
      'Description' : <The description of content objective of the current Post category as provided to you>,
      'Why this post': <Reason on how this post helps support this Post Campaign and Theme,Frame it in max 180 characters.>,
      'Schedule Date': <Date of the current post to be scheduled as per US Standards>,
      'Boosting' :<YES/NO>
    }},{{
      'Post Category': <The Post Category goes here>,
      'Description' : <The description of content objective of the current Post category as provided to you>,
      'Why this post': <Reason on how this post helps support this Post Campaign and Theme,Frame it in max 180 characters.>,
      'Schedule Date': <Date of the current post to be scheduled as per US Standards>,
      'Boosting' :<YES/NO>
    }}....
  }}


  """
    final = f""" Start Phase wise execution and Generate a logical Sequence and Schedule of the current cadance of Posts along with their respective Content Objective, Schedule date and "Why this post". Additionally , From all the 12 posts, pick the best fit post that should be used for Boosting.
  Use your reasoning as a Social Media content strategist

  Here are the :
  ** Sequence of Posts Published in Last 3 month**
  <{Published_Posts}>

  **STRATEGY KIT**
  {strategy_kit}
  **Website Content**
  <{website_content}>
  ** Current Set Posting Time period**
  <{result_month}>
  <Content implementation guidelines [Highest priority]>
  {IG_Guidelines}
  THIS TAKES HIGHEST PRIORITY OVER ANY OTHER INFORMATION THAT CONTRADICT WITH THIS.
    """

  completion = client.responses.parse(
           model="gpt-4.1",
            temperature=0.6,
            input=[{"role": "system", "content": System_message},
                      {"role": "user", "content": final}],
            text_format=Cadance
        )
  final_generated_text = completion.output_text

  print("Generating the Theme and Cadance of This set of Post")
  print(final_generated_text)


  return final_generated_text

def Social_Post(website_content, strategy_kit,Published_Posts,IG_Guidelines,CadanceofPosts,Requirements,AdditionalGuidelines,SensitiveBusiness):


  class ImageRecommendation(BaseModel):
      model_config = ConfigDict(populate_by_name=True)
      description: str = Field(alias="description")

  class SocialPost(BaseModel):
      model_config = ConfigDict(populate_by_name=True)
      post_number: int = Field(alias="Post Number",description='The Post Number of the Current Post')
      category: str = Field(alias="Category",description='The Post Category of the current post as per provided list')
      description: str = Field(alias="Objective",description='The description of the current Post category.')
      Boosting: bool = Field(alias="Boosting",description='YES/NO as provided in the input')
      post: str = Field(alias="Post",description='Draft The Post content as suggested by description and Instructions provided in character limit including hashtags')
      source:str= Field(alias="Source",description='Provide Exact Source of the Facts used in Post Content.')
      Why_this_post: Optional[str] = Field(default='',alias="Why this post",description='Reason on how this post helps support this Post Campaign and Theme,Frame it in max 180 characters.')
      schedule_date: str = Field(alias="Schedule Date",description='Date of the current post to be scheduled as per US Standards')
      image_recommendations: List[ImageRecommendation] = Field(alias="Image Recommendations",description='List of 3 image recommendations based on the Post Content')
      caption: str = Field(alias="Caption",description='The Caption for the Post')


  class SocialPosts(BaseModel):
      model_config = ConfigDict(populate_by_name=True)
      theme:str = Field(alias="Theme",description='The Theme of the Current Social Posts Campaign')
      posts: List[SocialPost] = Field(alias="posts",description='All Posts as per the List of categories provided to you, Do not skip any post')


  if website_content:
    website_content=website_content
  else:
    website_content=''  
  keyRow = getKey()
  os.environ["OPENAI_API_KEY"] = keyRow["api_key"]
  openai.api_key = os.environ["OPENAI_API_KEY"]
  update_record_with_utc_datetime2(openai.api_key)
  from openai import OpenAI
  client = OpenAI()
  ExtractPPFields=pre_processing_strategy(strategy_kit)
  AOF=ExtractPPFields['AOF']
  POV=ExtractPPFields['POV']
  HashtagList=ExtractPPFields['HashtagList']
  Implementation_Guidelines=ExtractPPFields['Implementation_Guidelines']
  result_month=ExtractPPFields['result_month']
  char_limit=f'up to {Requirements["Post_length"]}'
  Channel=Requirements['Channel']
  Goal=Requirements['Goal']

  if SensitiveBusiness==True:
    print("Generating Social Posts")
    print("Drafting for Sensitive Business")
    System_message = _handoff_omitted_content()
  else:
    print("Generating Social Posts")
    print("Drafting for Non-Sensitive Business")

    System_message = _handoff_omitted_content()


  final = f""" **THE 9-V Framework**

  **The 9V Compass: Complete Guide to High-Performing Social Media Content**
  What You'll Learn
  This guide will teach you how to create social media content that drives real business results using the 9V Compass framework. By the end, you'll have a systematic approach to planning, creating, and evaluating posts that consistently engage your audience and grow your business.
  Understanding the 9V Framework
  The 9V Compass organizes content creation into 10 key attributes across three strategic layers. Think of it as your content GPS – it shows you exactly where to focus your efforts for maximum impact.
  The Three-Ring System :

  ** Ring 1: Core 4 (Your Creative Engine) **
  These must be in your content consistently – they drive immediate post performance.
  **  Ring 2: Brand Trust Layer **
  These build long-term relationships and credibility with your audience.
  ** Ring 3: Strategic Layer **
  These ensure your content aligns with bigger business goals and brand consistency.

  ** Ring 1: The Core 4 - Your Creative Engine **

  Rule: Every post must include at least 2 of these 4 elements

  ** 1. Variety (Content Mix) **

  What it means: Different types of content that serve various purposes and appeal to different audience preferences.
  Why it matters: Keeps your feed interesting and gives followers multiple reasons to engage with your brand.
  Content types to rotate:<STRICTLY USE CONTENT FROM THE PROVIDED DATA ONLY>
    Educational posts (tips, how-tos, industry insights)
    Promotional content (product launches, sales, offers)<**DO NOT CREATE ON YOUR OWN or DO NOT HALLUCINATE.**>
    Behind-the-scenes content (process, team, workspace)<**DO NOT CREATE ON YOUR OWN or DO NOT HALLUCINATE.**>
    Social proof (testimonials, reviews, case studies)<**DO NOT CREATE ON YOUR OWN or DO NOT HALLUCINATE.**>
    Entertainment (memes, jokes, relatable content)<**DO NOT CREATE ON YOUR OWN or DO NOT HALLUCINATE.**>
    Seasonal/timely content (holidays, events, trends)


  ** 2. Variability (Format & Tone Diversity) **
  What it means: Mixing up your posting rhythms, tones, and formats to prevent predictability.
  Why it matters: Keeps the algorithm engaged and prevents audience fatigue.
  Ways to add variability:
    Post length: Mix short punchy posts with longer storytelling ,Keep length {char_limit}characters
    Tone: Alternate between professional, casual, humorous, inspirational
    Format: Rotate between images, carousels, videos, stories, reels
    Timing: Vary posting times and frequency strategically


  ** 3. Virality (Shareability Factor) **
  What it means: Content designed to be shared, commented on, and remembered.
  Why it matters: Increases organic reach without paid promotion, driving growth through word-of-mouth.
  Viral elements to include:
    Emotional hooks: Content that makes people feel something strong
    Relatable moments: Situations your audience commonly experiences
    Trending topics: Current events, memes, popular discussions
    Interactive elements: Polls, questions, challenges
    Share-worthy value: Tips so good people want to save and share them


  4. Visuality (Visual Brand Consistency)
  What it means: Strong, recognizable visual identity that builds brand memory.
  Why it matters: Social media is visual-first – good design builds trust and makes your content instantly recognizable.
  Visual elements to standardize:

    Color palette: 3-5 brand colors used consistently
    Typography: 2-3 fonts that reflect your brand personality
    Logo placement: Consistent positioning and sizing
    Photo style: Consistent lighting, angles, and editing
    Template designs: Reusable layouts for quotes, tips, promotions


  ** Ring 2: Brand Trust Layer **
  Rule: Include at least 1 of these in 60% of your monthly posts

  ** 5. Voice (Brand Personality) **
  What it means: Consistent tone and personality that makes your brand feel human and relatable.
  How to develop your voice:
    Define your brand personality: Are you friendly, professional, quirky, wise, playful?
    Create voice guidelines: How do you speak to customers? What words do you use/avoid?
    Train your team: Everyone posting should sound like the same brand


  ** 6. Value (Educational Content)**
  What it means: Information, tips, or insights that genuinely help your audience.
  Types of value to provide:
    How-to guides: Step-by-step instructions
    Industry insights: Trends, news, expert opinions
    Problem-solving: Addressing common customer pain points
    Entertainment value: Content that brightens someone's day
    Exclusive information: Behind-the-scenes knowledge

  ** 7. Validation (Social Proof)**<
  What it means: Evidence that other people trust and love your brand.


  **  Ring 3: Strategic Layer **
  Rule: Review these monthly, not per post. Use in long-term planning.


  ** 8. Veracity (Authentic Truthfulness) **
  What it means: Honest, genuine content that shows the real side of your business.
  Ways to add authenticity:
    Behind-the-scenes content: Show the process, not just the results
    Founder stories: Personal journey and motivations
    Failures and lessons: What didn't work and what you learned
    Real moments: Unpolished, genuine interactions<NON HALLUCINATED CONTENT>
    Transparent communication: Honest about challenges and changes

  ** 9. Vision (Long-term Narrative) **
  What it means: Coherent themes and campaigns that tell your brand story over time.
  How to maintain vision:
    Monthly themes: Plan content around seasonal campaigns or business goals
    Brand story arc: Where is your business going? What's the bigger picture?
    Campaign consistency: All posts should feel part of the same brand world
    Purpose alignment: Content should reflect your business values and mission


  ** Implementation Roadmap **
  STEP 1: Foundation Setup

    **Audit your current content using the 9V framework --> Refer to Past Month's Published Posts**<THIS IS THE ULTIMATE CHECK>
    Define your brand voice and create guidelines --> Refer to Strategy Document
    Set up visual templates for consistent branding
    Choose your content variety types (6-8 categories) --> Refer to POST TYPE and FREQUENCY of POSTING

  STEP 3: Content Creation

    Create content using 9V framework
    Build template library for quick content creation
    Set up social proof collection system


  STEP 4: Launch and Optimize
    Launch your 9V content strategy
    Track performance metrics for each V category
    Gather audience feedback and adjust approach


  ** Content Creation Workflows **
  ** Daily Content Creation Process **

    Choose your V focus: Which 2-4 V's will this post include?
    Select format: Based on Variability and Virality goals
    Create content: Following Voice and Value guidelines
    Design visuals: Using Visuality brand standards
    Add engagement hooks: Questions, CTAs, shareable elements

  ** Weekly Content Planning **

    Review last week's performance by V category
    Plan content variety for each POST
    Check monthly theme alignment (Vision)
    Prepare social proof content (Validation)


  -- Measuring Success --
  ***Key Performance Indicators (KPIs) by V Category***
  Core 4 Performance:

  Variety: Engagement rate across different content types
  Variability: Reach and impression consistency
  Virality: Shares, saves, and comments per post
  Visuality: Brand recognition and visual engagement

  Trust Layer Performance:

  Voice: Brand sentiment and audience connection
  Value: Saves, shares, and educational content engagement
  Validation: Social proof content performance and conversions

  Strategic Layer Performance:

  Velocity: Follower growth and consistent engagement
  Veracity: Audience trust metrics and authentic engagement
  Vision: Campaign cohesion and long-term brand building

  Monthly Performance Review Template
  Top Performing Posts:

  Which V's did they include?
  What made them successful?
  How can we replicate this success?

  Underperforming Content:

  Which V's were missing?
  What can we improve?
  Should we discontinue this content type?

  Audience Insights:

  What content types do they engage with most?
  When are they most active?
  What topics resonate best?


  Quick Reference Tools
  Pre-Post Checklist
  Before Finalizing any post, ask:

  1.Does this include at least 2 Core 4 Vs?
  2.Is the visual on-brand and high-quality?
  3.Does the copy match our brand voice?
  4.Is there a clear value or engagement hook?
  5.Does this fit our theme/vision?

  ** Content Idea Generator **
  When stuck for ideas, pick 2 Vs and combine:
    Variety + Virality: Educational meme or trending tip
    Visuality + Value: Beautiful infographic with useful info
    Voice + Validation: Customer story told in brand voice
    Veracity + Vision: Behind-the-scenes content tied to brand mission

  ** Emergency Content Templates **
  Keep these ready for quick posting:

    Customer spotlight (Validation + Voice)
    Behind-the-scenes moment (Veracity + Visuality)
    Quick tip or hack (Value + Variety)
    Trending topic reaction (Virality + Voice)
    Product in action (Visuality + Value)

  Conclusion
  The 9V Compass isn't just a framework – it's your roadmap to creating social media content that actually works. By systematically applying these 10 principles, you'll create posts that not only look professional but drive real business results.
  Remember: start with the Core 4, build trust through the Brand Layer, and tie everything together with strategic vision. Your audience will notice the difference, and your business will see the results.
  Ready to get started? Pick your first 2 Vs and create your first 9V post today.


  < WORKING INSTRUCTION>
  **Format the JSON in the Format as provided.Remove Special encoding characters**
  1. Perform phase wise execution and generate the Post Content as per the Content Objectives provided.
  2. Do not hallucinate.
  3. Do not add extra or HALLUCINATED content
  4. Always confirm if the current phase is perfectly executed before moving on to the next phase
  5. Format the final drafted posts in the required format.
  6. Do not claim/Draft information from outside the Already provided data
  7. Ensure post content character count is within the range provided.
  8. Generate content as if written by human. It should be error free but natural and free from formal jargons.
  9. Social media post must sound human and relatable — not like an AI or corporate press release.

  """

  completionMain = client.responses.parse(
              model="gpt-5.2",
            temperature=0.6,
              input=[{"role": "system", "content": System_message},
                        {"role": "user", "content": final}],
                reasoning={
                  "effort": "none",
                  "summary": "auto"
                  },
              text_format=SocialPosts
          )
  FirstDraftText = completionMain.output_text
  print("######### POST ARE DRAFTED, PROCEEDING TO VALIDATE")
  print(FirstDraftText)


  if SensitiveBusiness:
    print("Check 1 for Sensitive business")
    System_msg=_handoff_omitted_content()
    final = _handoff_omitted_content()
  else:
    print('Check 1 for Non-Sensitive business')
    System_msg=_handoff_omitted_content()
    final = _handoff_omitted_content()




  Validationcompletion = client.responses.parse(model="gpt-5.2",
            temperature=0.6,
            input=[{"role": "system", "content": System_msg},
                  {"role": "user", "content": final}],
                  reasoning={
                  "effort": "none",
                  "summary": "auto"
                  },
              text_format=SocialPosts)

  ValidationCheckText = Validationcompletion.output_text  
  print("""
  ##########################################################################
  #              AWKWARDNESS DETECTOR AGENT                                #
  ############################################################################
  """)

  class ProblemSegment(BaseModel):
      span: str
      issue_tags: List[str]
      suggested_fix: str

  class PostFeedback(BaseModel):
      overall_label: str
      issue_tags: List[str]
      rationale: str
      problem_segments: List[ProblemSegment]

  class PostOutput(BaseModel):
      post_number: int
      category: str
      objective: str
      boosting: bool
      post: str
      source: str
      WhyThisPost: str
      post_date: str
      image_recommendations: str
      caption: str
      feedback: PostFeedback

  class InputWithFeedback(BaseModel):
      theme: str
      posts: List[PostOutput]

  System_Awkward=_handoff_omitted_content()
  final = _handoff_omitted_content()


  Detectorcompletion = client.responses.parse(model="gpt-5.2",
            temperature=0.6,
            input=[{"role": "system", "content": System_Awkward},
                  {"role": "user", "content": final}],
                  reasoning={
                  "effort": "none",
                  },
              text_format=InputWithFeedback)

  DetectorReport_text = Detectorcompletion.output_text  



  print("""
  # ##########################################################################
  # #              AWKWARDNESS FIXER AGENT                                #
  # ############################################################################
  """)

  System_Awkward_fix=f"""<ROLE>You are an AWKWARDNESS AND BACKWARD PHRASING FIXER for short social media posts written for US small businesses.

  Your job:
  - Check the Feedback received against each Post Content in the provided set of 12 posts
  - If no issues flagged, Do not make any edits in the Post Content and return as is.
  - If there are issues Flgged, Make edits with surgical precision only in the relevant part of post content to eliminate any Awkwardness or Backwardphrasing.
  - Repeat the process for All 12 Posts
  - Do not change the Structure of the Post content only fix the Awkwardness [if any]
  - Return Output in the Json Format as Provided.

  - NOTE:
  * Do not make unecessary changes.
  * Do not make any changes in post content with overall_label as "OK"
    </ROLE>

          """
  final_Awkaward_fix = _handoff_omitted_content()


  completion_fix = client.responses.parse(model="gpt-5.2",
            temperature=0.6,
            input=[{"role": "system", "content": System_Awkward_fix},
                  {"role": "user", "content": final_Awkaward_fix}],
                  reasoning={
                  "effort": "none"},
              text_format=SocialPosts)

  DetectorAgentFix_text = completion_fix.output_text  

  return DetectorAgentFix_text



custom_mapping = {
    "Post Number": "post_number",
    "Category": "category",
    "Objective": "objective",
    "Post": "post",
    "Image Recommendations": "image_recommendations",
    "Caption": "caption",
    "Why this post": "WhyThisPost",   
    "Schedule Date": "post_date"
}


def OnGoingStrategyKit(Payload):
  strategy_kit = ensure_dict(Payload['strategy_kit'], "strategy_kit")
  SensitiveBusiness=Payload['SensitiveBusiness']
  Payload['strategy_kit']=strategy_kit
  Payload['strategy_kit'].pop('Competitor analysis', None)
  Payload['strategy_kit']['Phone number']=PhoneNumberFormatting(Payload['strategy_kit']['Phone number'])
  print( Payload['strategy_kit']['Phone number'])
  Payload['Requirements']=ensure_dict(Payload['Requirements'], "Requirements")
  IG_Guidelines=FormattingModel(Payload['strategy_kit'])
  DC=DynamicCategoryCreation(Payload['strategy_kit'],Payload['website_content'],Payload['Requirements'],IG_Guidelines,SensitiveBusiness)
  CadanceofPosts=PostCadance(Payload['website_content'],Payload['strategy_kit'],Payload['Published_Posts'],Payload['Theme_description'],DC,Payload['Requirements'],Payload.get('AdditionalGuidelines',''),IG_Guidelines,SensitiveBusiness)
  SP=Social_Post(Payload['website_content'], Payload['strategy_kit'],Payload['Published_Posts'],IG_Guidelines,CadanceofPosts,Payload['Requirements'],Payload.get('AdditionalGuidelines',''),SensitiveBusiness)
  Spformatted = json.loads(SP)

  def to_snake_case(text):
        """Convert generic keys to snake_case."""
        text = re.sub(r"[\s\-]+", "_", text)  
        return text.lower()

  def format_image_recommendations(image_recs):
        """Format image recommendations to numbered list string."""
        if isinstance(image_recs, list):

            if all(isinstance(item, dict) and "description" in item for item in image_recs):
                return "\n".join(f"{i+1}. {item['description']}" for i, item in enumerate(image_recs))

            elif all(isinstance(item, str) for item in image_recs):
                return "\n".join(f"{i+1}. {item}" for i, item in enumerate(image_recs))
            else:
                return str(image_recs)
        else:

            return str(image_recs)



  def transform_post(post):
        new_post = {}
        for key, value in post.items():
            if key in custom_mapping:
                new_key = custom_mapping[key]
            else:
                new_key = to_snake_case(key)


            if new_key == "image_recommendations":
                new_post[new_key] = format_image_recommendations(value)
            else:
                new_post[new_key] = value
        return new_post


  transformed_data = {
      "theme": Spformatted["Theme"],   
      "posts": [transform_post(post) for post in Spformatted["posts"]]
  }
  transformed_data = json.dumps(transformed_data)
  return transformed_data
  return Spformatted
