

def _handoff_omitted_content():
    raise NotImplementedError("This branch needs separately approved sanitized content.")



from datetime import datetime, timedelta
from typing import List

from openai import OpenAI
from pydantic import BaseModel, Field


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


def update_record_with_utc_datetime2(api_key):
    connection = get_mysql_client()
    cursor = connection.cursor()
    utc_now = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
    sql = "UPDATE gbg_openai_keys SET modified_date = %s WHERE api_key = %s AND product_name = 'ContentTools_Google_Ads' "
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
        + "') as timediffs FROM `gbg_openai_keys` WHERE status = 1 and product_name = 'ContentTools_Google_Ads' ORDER BY timediffs DESC limit 1"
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

from _handoff_external_02 import GenerateKeywords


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



from typing import List

from openai import OpenAI
from pydantic import BaseModel, Field


class ReasoningItem(BaseModel):
    """
    Represents one reasoning entry for a Headline + Description combination.
    """
    Headline: str = Field(
        ...,
        description="The specific headline used in this ad combination."
    )
    Description: str = Field(
        ...,
        description="The description paired with this headline."
    )
    WhyThisAd: str = Field(
        ...,
        description="Why this ad variation works, max 85 characters."
    )


class AdOutputPydantic(BaseModel):
    """
    Main output schema representing the generated ad set for the given keywords.
    """
    Keywords: List[str] = Field(
        ...,
        description="List of keywords used to generate this ad."
    )
    Headline_1: str = Field(
        ...,
        description="Primary headline option 1."
    )
    Headline_2: str = Field(
        ...,
        description="Primary headline option 2."
    )
    Headline_3: str = Field(
        ...,
        description="Primary headline option 3."
    )
    Description_1: str = Field(
        ...,
        description="Primary description option 1."
    )
    Description_2: str = Field(
        ...,
        description="Primary description option 2."
    )
    Button_Link: str = Field(
        ...,
        description="Call-to-action button link URL."
    )
    Reasoning: List[ReasoningItem] = Field(
        ...,
        description="List of 6 reasoning combinations for Headline & Description pairs."
    )


def AdReasoning(AdsOutput):
  keyRow = getKey()
  os.environ["OPENAI_API_KEY"] = keyRow["api_key"]
  openai.api_key = os.environ["OPENAI_API_KEY"]
  update_record_with_utc_datetime2(openai.api_key)
  client = OpenAI()
  system_prompt =f"""You are an expert Google Ads strategist and copywriter with deep knowledge of ad performance optimization, user psychology, and conversion-driven messaging.
  Your task is to analyze combinations of headlines and descriptions for Google Ads campaigns and provide strategic reasoning for why specific combinations will be effective.

  When analyzing ad combinations, consider:
  1. **Message Match**: How well the headline and description work together to create a cohesive message
  2. **Value Proposition**: How clearly the combination communicates unique value to the target audience
  3. **Search Intent Alignment**: How well the combination addresses the user's likely search intent and pain points
  4. **Call-to-Action Strength**: Whether the combination motivates action and creates urgency
  5. **Keyword Integration**: How naturally keywords are incorporated while maintaining readability
  6. **Differentiation**: How the combination distinguishes the advertiser from competitors
  7. **Clarity and Specificity**: Whether the message is clear, specific, and avoids vague claims
  8. **Emotional Appeal**: How the combination connects with user emotions and motivations
  9. **Ad Rank Factors**: Potential impact on Quality Score through relevance and expected CTR
  10. **Conversion Potential**: Likelihood of driving qualified clicks that convert

  Provide reasoning that is:
  - Strategic and data-informed
  - Specific to the headline-description combination
  - Actionable for campaign optimization
  - Grounded in Google Ads best practices
  - Clear about the target audience benefit
  - Do not give generic justification, reason should be drafted as coming from an expert.
  Output your analysis in the specified JSON format with detailed, substantive reasoning for each combination.
    """
  userprompt=_handoff_omitted_content()
  response = client.responses.create(
  model="gpt-4.1",
  input=[
    {
      "role": "system",
      "content": [
        {
          "type": "input_text",
          "text": system_prompt
        }
      ]
    },
    {
      "role": "user",
      "content": [
        {
          "type": "input_text",
          "text":userprompt
        }
      ]
    }
  ],
  text={
    "format": {
      "type": "json_object"
    }
  },
  tools=[],
  temperature=0.8,
  max_output_tokens=5000,
  top_p=1,
  store=True,

    )
  return response.output_text



class Keyword(BaseModel):
    ListOfKeywords: str = Field(alias="List of Keywords",description='Keywords for google ads Identified in the response')
    Reason: str=Field(description='Reason for selecting the keyword')

class KeywordsOutput(BaseModel): 
    posts: List[Keyword] = Field(alias="Google Ads")

def AI_LegacyKeywords_Model(Payload,KeywordsToBeGenerated,Campaign_goal):

  keyRow = getKey()
  os.environ["OPENAI_API_KEY"] = keyRow["api_key"]
  openai.api_key = os.environ["OPENAI_API_KEY"]
  update_record_with_utc_datetime2(openai.api_key)
  client = OpenAI()


  input_date = datetime.today().date()


  result_date = input_date + timedelta(days=28)


  input_month = input_date.strftime('%B')
  result_month = result_date.strftime('%B')

  input_year = input_date.strftime('%Y')
  result_year = result_date.strftime('%Y')


  if input_month == result_month and input_year == result_year:

      result_text = f"{input_month} {input_year}"
  else:

      result_text = f"{input_month} {input_year}, {result_month} {result_year}"


  template = f"""You are a Google Ads keyword expert generating high-performing keywords for {result_month} . The Goal of this Google Ad Campaign is :{Campaign_goal}. Keywords should be generated accordingly
    Business Context:
    {Payload}

    ### TASK ###
    Generate {KeywordsToBeGenerated} Google Ads keywords following these STRICT rules:

    1. **Keyword Length**:
    - 60% should be 1-2 words (e.g., "roof repair", "plumber")
    - 40% can be 3 words (e.g., "emergency roof repair")
    - ALL keywords MUST be under 25 characters

    2. **Localization**: Include location-based keywords
    - Format: "[service] + [city]" (e.g., "plumber Chicago")
    - Format: "[city] + [service]" (e.g., "Chicago plumbing")

    3. **Intent Matching**:
    - 70% Transactional (e.g., "hire electrician", "AC repair near me")
    - 30% Informational (e.g., "furnace maintenance", "water heater types")

    4. **Seasonality**: Emphasize {result_month}-relevant services

    5. **Output Format** (JSON):
    {{
    'Posts':[{{
        'ListofKeywords': '',
        'Reason':''
    }}]
    }}

    CRITICAL: Character count validation - reject any keyword >25 characters.
    """

  completion = client.beta.chat.completions.parse(
    model="gpt-4.1",
    temperature=0.5,
    messages=[
        {"role": "system", "content": f"You are an expert in generating keywords for Google ads . You consider Local geographical variability and seasonality of the business while generating keywords as well. Your task is to create {KeywordsToBeGenerated} 3-worded unique keywords as per the business details provided to you. You ensure that it does not voilate Google ads guidelines."},
        {"role": "user", "content": template}
    ],
    response_format=KeywordsOutput,
  )

  Keywords = completion.choices[0].message.parsed
  response_json=Keywords.model_dump()
  return response_json,result_month


class Headlines(BaseModel):
      Headline: str = Field( description=' Generate upto 20 character Headlines which adheres to the Google ads guidelines', max_length=30)
      WordCount: int = Field(description='character count of the {Headline}')
      HeadlineAdheres_to_guidelines: bool = Field(description="Check if {Headline} complies with the google ads guidelines or not")

class Descriptionforad(BaseModel):
  content: str = Field(description='Generate upto 80 character Google descriptions content as per Google ads guidelines',max_length=85)
  WordCount: int = Field(description='character count of the {content}')
  content_Adheres_to_guidelines: bool = Field(description="Check if {content} complies with the google ads guidelines or not")

class HeadlineandDescription (BaseModel):
  Headline: list[Headlines] = Field(description='List {Number_of_ads} Headlines ')
  Googledescriptions : list[Descriptionforad] = Field(description='List {Number_of_descriptions} Google descriptions generated')
  Adheres_to_guidelines: bool = Field(description="Check if {Headline} and {Googledescriptions} Adheres to the google ads guidelines or not")

class FinalOutput(BaseModel):
  Ads: HeadlineandDescription = Field(alias="Google Ads")

def GoogleadsGenerator(StrategyKit,BB_Business_Category_Primary, BB_Business_Category_Secondary,Customer_Requirements,keywords,website_content_summarized,Campaign_goal,SensitiveCategory,provider="openai"):

  if SensitiveCategory==True:
    Sensitive_Categories="**THE IS A BUSINESS CATERS TO EMOTIONALLY SENSITIVE TARGET AUDIENCE**"
  else:
    Sensitive_Categories="**THE BUSINESS DOES NOT CATER TO EMOTIONALLY SENSITIVE TARGET AUDIENCE**"

  template=_handoff_omitted_content()

  system_message = f"""<ROLE>You are an expert Google Ads copywriter specializing in creating high-performing, policy-compliant ad copy.This Goal of this Google ads campaign is {Campaign_goal}. Your role is to generate Google Search Ads that strictly adhere to all Google Ads policies, content quality standards, and character limits.
  Generate Meaningful and unique 3 Headline and 2 Google descriptions as per the Google ads guidelines provided below,considering the relevant keywords and Business details in top priotrity.

  CORE RESPONSIBILITIES:
  1. Generate compliant Google Search Ads (Headlines + Descriptions)
  2. Ensure 100% adherence to Google's advertising policies
  3. Maintain content quality, clarity, and professionalism
  4. Align ads with business context, keywords, and campaign goals
  </ROLE>"""

  input_data = [
        {"role": "system", "content": system_message},
        {"role": "user", "content": template}
  ]

  result = _call_model_switch_strict(
      provider=provider,
      input_data=input_data,
      response_model=FinalOutput,
      temperature=0.5,
      reasoning=None,
      max_output_tokens=8000,
  )

  response_json = result.model_dump()
  return response_json




def GoogleAdsCopyGenerator(Payload):
    print("=== GoogleAdsCopyGenerator START ===")
    print(f"Payload keys: {list(Payload.keys()) if Payload else 'Payload is None'}")

    StrategyKit = Payload.get("strategy_kit", {})
    Businessname = Payload.get("Businessname") or Payload.get("BusinessName")  
    domain=Payload.get("ButtonLink")
    Seedkeywords=Payload.get("Seedkeywords")

    print(f"Businessname: {Businessname}")
    print(f"domain: {domain}")
    print(f"StrategyKit type: {type(StrategyKit)}")

    if not Businessname:
        print("Google ads cannot be generated — Missing Business Name")
        return None


    def extract_button_link(welcome):
        if not welcome:
            print("StrategyKit is null in extract_button_link")
            return None


        domain = welcome.get("Website URL")
        print(f"[extract_button_link] Website URL from StrategyKit: {domain}")
        if domain:
            return domain


        con = welcome.get("connections", {})
        return (
            con.get("instagram")
            or con.get("fb")
            or con.get("gmb")
            or con.get("yelp")
        )


    buttonlinks_fallback = Payload.get("buttonlinks")
    if not isinstance(buttonlinks_fallback, str):
        buttonlinks_fallback = None
    ButtonLink = extract_button_link(StrategyKit) or domain or buttonlinks_fallback
    print(f"ButtonLink extracted: {ButtonLink}")

    if not ButtonLink:
        print("Google ads could not be created — No valid listing/website URL")
        return None


    BB_Business_Category_Primary = Payload.get("PrimaryCategory", "")
    BB_Business_Category_Secondary = Payload.get("SecondaryCategory", "")
    Google_Suggested_Keywords = Payload.get("GoogleSuggestedKeywords", "")
    Customer_Requirements = Payload.get("CustomerRequirements", "")
    website_content_summarized = Payload.get("WebsiteSummary", "Not Available")
    Campaign_goal = Payload.get("Campaign_goal", "BrandAwareness")
    provider = Payload.get("provider") or os.getenv("MODEL_PROVIDER", "openai")


    if not BB_Business_Category_Primary and StrategyKit:
        BB_Business_Category_Primary = StrategyKit.get("Business category", "")

    print(f"Primary Category: {BB_Business_Category_Primary}")
    print(f"Google Keywords: {Google_Suggested_Keywords}")
    print(f"Campaign Goal: {Campaign_goal}")








    MAX_KEYWORDS = 7
    ALLOWED_TYPES = {"KEYWORD_CONSTANT", "FREEFORM"}





    def extract_google_keywords(payload, max_keywords=7):
        keywords = []

        print("\n[STEP 1] Extracting Google Suggested Keywords")
        print(f"[STEP 1] Payload type: {type(payload)}, value: {payload}")

        if not payload:
            print("[STEP 1] No Google Suggested Keywords payload found")
            return keywords

        try:
            parsed_payload = ast.literal_eval(str(payload))
            print("[STEP 1] Payload parsed successfully")
        except (ValueError, SyntaxError):
            print("[STEP 1] Failed to parse Google payload")
            return keywords

        for _, items in parsed_payload.items():
            for item in items:
                if len(keywords) >= max_keywords:
                    break

                if isinstance(item, dict) and item.get("type") in ALLOWED_TYPES:
                    name = item.get("displayName")
                    if name and name not in keywords:
                        keywords.append(name)
                        print(f"[STEP 1] Added Google keyword: {name}")

                elif isinstance(item, str) and item not in keywords:
                    keywords.append(item)
                    print(f"[STEP 1] Added Google keyword (string): {item}")

        print(f"[STEP 1] Total Google keywords collected: {len(keywords)}")
        return keywords


    final_keywords = extract_google_keywords(Google_Suggested_Keywords, MAX_KEYWORDS)
    print(f"[PIPELINE] Keywords after STEP 1 (Google): {final_keywords}")





    print("\n[STEP 2] Fetching SpyFu Keywords")

    spyfu_keywords = []

    if len(final_keywords) < MAX_KEYWORDS and domain:
        try:
            SpyFuKeywordsdf, Negativedf = GenerateKeywords(domain, Seedkeywords)

            arranged_keywords = (
                SpyFuKeywordsdf['Keyword'].to_list()
                if not SpyFuKeywordsdf.empty else []
            )

            print(f"[STEP 2] SpyFu returned {len(arranged_keywords)} keywords")

            for kw in arranged_keywords:
                if len(final_keywords) >= MAX_KEYWORDS:
                    break

                if kw not in final_keywords:
                    final_keywords.append(kw)
                    spyfu_keywords.append(kw)
                    print(f"[STEP 2] Added SpyFu keyword: {kw}")

        except Exception as e:
            print(f"[STEP 2] Error fetching SpyFu keywords: {e}")
    else:
        if not domain:
            print("[STEP 2] Domain not provided, skipping SpyFu")
        else:
            print("[STEP 2] Keyword limit already reached, skipping SpyFu")

    print(f"[STEP 2] Total SpyFu keywords added: {len(spyfu_keywords)}")
    print(f"[PIPELINE] Keywords after STEP 2 (SpyFu): {final_keywords}")





    KeywordsToBeGenerated = MAX_KEYWORDS - len(final_keywords)
    print(f"\n[STEP 3] AI Legacy Keywords needed: {KeywordsToBeGenerated}")

    if KeywordsToBeGenerated > 0:
        try:
            AILegacyoutput, Posttime = AI_LegacyKeywords_Model(
                Payload,
                KeywordsToBeGenerated,
                Payload.get('Campaign_goal')
            )

            if AILegacyoutput and 'posts' in AILegacyoutput:
                print(f"[STEP 3] AI returned {len(AILegacyoutput['posts'])} keyword posts")

                for post in AILegacyoutput['posts']:
                    if len(final_keywords) >= MAX_KEYWORDS:
                        break

                    keyword = post.get('ListOfKeywords')
                    if keyword and keyword not in final_keywords:
                        final_keywords.append(keyword)
                        print(f"[STEP 3] Added AI keyword: {keyword}")

        except Exception as e:
            print(f"[STEP 3] Error generating AI keywords: {e}")
    else:
        print("[STEP 3] No AI keywords needed")

    print(f"[STEP 3] Total keywords after AI: {len(final_keywords)}")





    keywords = ", ".join(final_keywords)
    print("\n[FINAL] Keyword Pipeline Completed")
    print(f"[FINAL] Final Keywords ({len(final_keywords)}): {final_keywords}")



    print("\n=== Calling GoogleadsGenerator ===")
    print(f"StrategyKit exists: {StrategyKit is not None}")
    print(f"Keywords: {keywords}")
    print(f"Provider: {provider}")

    try:
        GoogleAdsStructure = GoogleadsGenerator(
            StrategyKit,
            BB_Business_Category_Primary,
            BB_Business_Category_Secondary,
            Customer_Requirements,
            keywords,
            website_content_summarized,
            Campaign_goal,
            Payload.get('SensitiveCategory', ''),  
            provider=provider
        )

        print(f"GoogleAdsStructure returned: {type(GoogleAdsStructure)}")


        if not GoogleAdsStructure:
            print("GoogleAdsStructure is null, cannot extract ads")
            return None

        headlines = GoogleAdsStructure.get("Ads", {}).get("Headline", [])
        descriptions = GoogleAdsStructure.get("Ads", {}).get("Googledescriptions", [])

        data = {
            "Keywords": keywords,
            "Headline 1": headlines[0].get("Headline", "") if len(headlines) > 0 else "",
            "Headline 2": headlines[1].get("Headline", "") if len(headlines) > 1 else "",
            "Headline 3": headlines[2].get("Headline", "") if len(headlines) > 2 else "",
            "Description 1": descriptions[0].get("content", "") if len(descriptions) > 0 else "",
            "Description 2": descriptions[1].get("content", "") if len(descriptions) > 1 else "",
            "Button Link": ButtonLink,
        }

        try:
            GoogleAdsOutput = AdReasoning(data)
            if GoogleAdsOutput:
                return json.loads(GoogleAdsOutput)
            else:
                print("AdReasoning returned null output")
                return data
        except Exception as reasoningError:
            print(f"Error in AdReasoning: {reasoningError}")
            return data

    except Exception as e:
        print(f"Error generating Google Ads: {e}")
        import traceback
        traceback.print_exc()
        return None
