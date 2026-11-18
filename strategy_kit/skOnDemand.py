

def _handoff_omitted_content():
    raise NotImplementedError("This branch needs separately approved sanitized content.")




import subprocess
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

from typing import List, Optional, Union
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
import re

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
    POV = default_pov


    hashtags = []
    for field in ['Primary hashtags', 'Branded hashtags', 'Event-specific hashtags']:
        hashes = strategy_kit.get(field, [])
        hashtags.extend([tag if tag.startswith('#') else f"#{tag.strip()}" for tag in hashes if tag.strip()])

    def extract_hashtags(text) -> List:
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


    Implementation_Guidelines = ""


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




class ImageRecommendation(BaseModel):
    description: str = Field(alias="description")

class SocialPost(BaseModel):
    post_number: int = Field(alias="Post number")
    post: str = Field(alias="Post")
    image_recommendations: List[ImageRecommendation] = Field(alias="Image Recommendations")
    caption: str = Field(alias="Caption")

class SocialPosts(BaseModel):
    posts: List[SocialPost] = Field(alias="posts")

def Social_Post(website_content, strategy_kit,Requirements,AdditionalGuidelines):

  keyRow = getKey()
  os.environ["OPENAI_API_KEY"] = keyRow["api_key"]
  openai.api_key = os.environ["OPENAI_API_KEY"]
  update_record_with_utc_datetime2(openai.api_key)
  from _handoff_external_01 import model_switch as _model_switch

  global model_switch
  model_switch = _model_switch
  provider = (os.getenv("MODEL_PROVIDER") or "openai").strip().lower()


  situation = strategy_kit.get("Situation Analysis", {})
  for key in ["Instagram", "Google My Business", "Customer Voice Analysis"]:
      situation.pop(key, None)

  ExtractPPFields=pre_processing_strategy(strategy_kit)
  AOF=ExtractPPFields['AOF']
  POV=ExtractPPFields['POV']
  HashtagList=ExtractPPFields['HashtagList']
  Implementation_Guidelines=ExtractPPFields['Implementation_Guidelines']
  result_month=ExtractPPFields['result_month']
  Min_char_limit=Requirements['Post_length']-25
  Max_char_limit=Requirements['Post_length']-10
  number_of_post=Requirements['number_of_post']
  Channel=Requirements['Channel']
  Goal=Requirements['Goal']


  template = '''//As these posts will be scheduled in the month of '''+ result_month + _handoff_omitted_content()

  final = f''' Strictly generate the requested number of posts using the point of view (POV) provided in the strategy kit.
  Extract the relevant POV mentioned and strictly use it as the perspective for crafting the post. For example -  I/Me/My, We/Our/Us, They/Them.
  Ensure that the generated post aligns with the business’s unique voice and point of view.
  //Draft posts in American English at the high school level.
  //The post should be a generic wish post. Do not create a event on your own.
  //The post should be engaging, conversational, and free from jargon or overly formal language.
  //Ensure Post follows strict character count :
    * Maximum Post length  : {Max_char_limit}
    * Minimum Post length  : {Max_char_limit}
  //The Post should strictly have website as a CTA.
  //Strictly give at least 2 hashtags from the strategy kit with each post, in the post section.
  //With each post strictly give three descriptive image concepts each with more than ten words. Do not add image concepts like collage or screenshots for the post.
  //If there is an offer then the caption should include that offer.
  //Strictly use the content provided, Do not add anything on your own.
  //Follow the Implementation Guidelines :{Implementation_Guidelines}
  // Follow the Secondary Guidelines : {AdditionalGuidelines}.
  [ULTIMATE Note : Priority :Implementation Guidelines> Secondary Guidelines . In case on contradiction, disregard contradicting Secondary Guidelines.]
  // Follow the guidelines while creating the Post Caption:
    // Add one engaging and creative caption of Three to Five words for each post which can connect the image to the post. It will be used on the Image creatives of the post.
    // Ensure that the POST CAPTION in the final output for each post is in Sentence Case and ends with an period.
    ''' +"\n" +"Ask:" +"\n" + str(Requirements) + "\n" + "Website content:"+"\n"+str(website_content)+"\n"+"strategy kit:"+"\n"+ str(strategy_kit) + "\n" + template

  posts = model_switch(
    provider=provider,
    input_data=[{"role": "user", "content": final}],
    temperature=0.6,
    reasoning=None,
    max_output_tokens=None,
  )


  final = "Ask:" +"\n" + str(Requirements) + "\n" + str(posts) + f'''
  If needed, transform the posts generated to make sure they align with the guidelines below -
  //Strictly provide only the number of posts requested above.
  //The post should be a generic wish post. Do not create a event on your own.
  //Follow the Implementation Guidelines :{Implementation_Guidelines}
  //Follow the Secondary Guidelines : {AdditionalGuidelines}.
  [ULTIMATE Note : Priority :Implementation Guidelines> Secondary Guidelines . In case on contradiction, disregard contradicting Secondary Guidelines.]
  //Check the posts and caption for grammar, typos, punctuations, spellings, capitalizations, and the above instructions.
  //Make sure the post is free from the below Phrases and Words:
  **List of  BANNED WORDS:**
  [1. Endows, 2. Swift, 3. Pleasurable, Pleasure, 4. Avail, 5. Outlook, 6. Top-most / topmost, 7. Resplendent, 8. Ardent, 9. Homely, 10. Stride, 11. Supremacy, 12. Endeavor, 13. Unarguably, 14. Fantasies, 15. Apt, 16. Vigorous, 17. Revel, 18. Ever-Ready, 19. Accomplice, 20. Abounding, 21. Revelation, 22. Escapade, 23. Hamper, 24. Embark, 25. Top-Notch, 26. Delight, 27. Cherish, 28. Solace, 29. Venture, 30. Expressed, 31. Fancy, 32. Realm, 33. Narrate, 34. Eager, 35. Impactful, 36. Flaunt, 37. Manifests, 38. Resolve, 39. Superiority, 40. Desires, 41. Advisory, 42. Tale, 43. Strive, 44. Account, 45. Evoke, 46. Indeed, 47. Abide, 48. Thus, 49. Savor, 50. Compiled, 51. Enthralled, 52. Endearing, 53. Awaits, 54. Immerse, 55. Servicing, 56. Surreal, 57. Relish, 58. Readily, 59. Gratifying, 60. Keen, 61. Plethora],
  **List of  of BANNED PHRASES:**
  [1. Running condition, 2. Pour out your heart, 3. Spoiled for choice, 4. Let the curiosity kick in, 5. Has been acknowledged by our customers, 6. Do recollect, 7. Do _____, 8. With an experience, 9. Thinking of shifting?, 10. Commenced our voyage, 11. [Artist] is coming live, 12. Ensure to, 13. Experience holder, 14. Baseball park, 15. Afford us another opportunity, 16. Your anticipations, 17. Key features here]
  //Ensure Post follows strict character count :
    * Maximum Post length  : {Max_char_limit}
    * Minimum Post length  : {Max_char_limit}

  //The caption length should be of strictly between Three to Five words for each caption.
  //Make sure there are atleast two Hashtags with each post.
  //With each post strictly give three descriptive image concepts each with more than ten words. Do not add image concepts like collage or screenshots for the post.
  //Do not add any double quotation or single quotation mark at the start and end of the content.
  //Do not add exclamamtion marks in consecutive sentences.
  //Do not use any form of "welcome" in any form in the posts.
  //The Post should strictly have website as a CTA.
  //Use Business Names as mentioned in the strategy kit.
  //Single dash is not allowed, make it double dash.
  //Capitialize the Proper Noun.
  //Do not add anything other than what is requested.
  //DO not add any instructions with the post.
  //Strictly ensure that the POST CAPTION in the final output for each post is in Sentence Case and ends with an period.
  //Check the posts for grammar, typos, punctuations, spellings, capitalizations, and the above instructions.
  //Check the caption for grammar, typos, sentence casing, and a period at the end of the caption.
  //Give the output in Json format with these keys: Post number, Category, Post, Image Recommendations, Caption
  //Here is the expected JSON format:
  [
  {{
    "Post number": "",
    "Post": "<Re-Generated Post content in {Min_char_limit} to {Max_char_limit} characters including 2 hashtags. >",
    "Image Recommendations": ["", "", ""],
    "Caption": ["Caption 1 : 3-5 words in length, in sentence case with a period at the end", "Caption 2 : 3-5 words in length, in sentence case with a period at the end", "Caption 3 : 3-5 words in length, in sentence case with a period at the end"]
    }}
  ]
  '''

  generated_text = model_switch(
    provider=provider,
    input_data=[{"role": "user", "content": final}],
    temperature=1.0,
    reasoning=None,
    max_output_tokens=None,
  )

  print('Before JSON', generated_text)
  final = str(generated_text) + "\n" + f'''If needed, transform the above post by considering the following aspects:
  //The tone should be friendly and accessible for a broad U.S audience;
  //It should be engaging, conversational, and free from jargon or overly formal language;
  //It communicates the unique benefits of our business without presuming common knowledge or overreaching;
  //When referring to diverse aspects (people or products), it uses culturally sensitive terms;
  //The information presented flows logically and without interruption;
  //Any industry-specific features or services are explained in a way that's easy to understand;
  //Follow the Implementation Guidelines :{Implementation_Guidelines}
  //Follow the Secondary Guidelines : {AdditionalGuidelines}.
  [ULTIMATE Note : Priority :Implementation Guidelines> Secondary Guidelines . In case on contradiction, disregard contradicting Secondary Guidelines.]
  //The sentences are clear, concise, and easy to digest.
  //Ensure Post follows strict character count :
    * Maximum Post length  : {Max_char_limit}
    * Minimum Post length  : {Max_char_limit}

  //Make sure the post is free from the below Phrases and Words:
 **List of  BANNED WORDS:**
 [1. Endows, 2. Swift, 3. Pleasurable, Pleasure, 4. Avail, 5. Outlook, 6. Top-most / topmost, 7. Resplendent, 8. Ardent, 9. Homely, 10. Stride, 11. Supremacy, 12. Endeavor, 13. Unarguably, 14. Fantasies, 15. Apt, 16. Vigorous, 17. Revel, 18. Ever-Ready, 19. Accomplice, 20. Abounding, 21. Revelation, 22. Escapade, 23. Hamper, 24. Embark, 25. Top-Notch, 26. Delight, 27. Cherish, 28. Solace, 29. Venture, 30. Expressed, 31. Fancy, 32. Realm, 33. Narrate, 34. Eager, 35. Impactful, 36. Flaunt, 37. Manifests, 38. Resolve, 39. Superiority, 40. Desires, 41. Advisory, 42. Tale, 43. Strive, 44. Account, 45. Evoke, 46. Indeed, 47. Abide, 48. Thus, 49. Savor, 50. Compiled, 51. Enthralled, 52. Endearing, 53. Awaits, 54. Immerse, 55. Servicing, 56. Surreal, 57. Relish, 58. Readily, 59. Gratifying, 60. Keen, 61. Plethora],
  **List of  of BANNED PHRASES:**
  [1. Running condition, 2. Pour out your heart, 3. Spoiled for choice, 4. Let the curiosity kick in, 5. Has been acknowledged by our customers, 6. Do recollect, 7. Do _____, 8. With an experience, 9. Thinking of shifting?, 10. Commenced our voyage, 11. [Artist] is coming live, 12. Ensure to, 13. Experience holder, 14. Baseball park, 15. Afford us another opportunity, 16. Your anticipations, 17. Key features here]
    // Follow the guidelines while creating the Post Caption:
      // Add one engaging and creative caption of Three to Five words for each post which can connect the image to the post. It will be used on the Image creatives of the post.
      // Ensure that the POST CAPTION in the final output for each post is in Sentence Case and ends with an period.
  //Here is the expected JSON format:
  [
  {{
    "Post number": "",
    "Post": "<Re-Generated Post content in {Min_char_limit} to {Max_char_limit} characters. >",
    "Image Recommendations": ["", "", ""],
    "Caption": ["Caption 1 : 3-5 words in length, in sentence case with a period at the end", "Caption 2 : 3-5 words in length, in sentence case with a period at the end", "Caption 3 : 3-5 words in length, in sentence case with a period at the end"]
    }}
  ]

  //Strictly give three captions, separated by "," as provided in the expected JSON format:
 '''


  pre_generated_text = model_switch(
            provider=provider,
            input_data=[{"role": "user", "content": final}],
            temperature=0.6,
            reasoning=None,
            max_output_tokens=None,
        )
  print('After JSON: ', pre_generated_text)



  final = f'''Posts: \n\n {pre_generated_text} ''' + f'''

  Format the above post in below format:
  [
  {{
    "Post number": "",
    "Post": "< Post content in {Min_char_limit} to {Max_char_limit} characters including 2 hashtags. >",
    "Image Recommendations": ["", "", ""],
    "Caption": ["Caption 1 : 3-5 words in length, in sentence case with a period at the end", "Caption 2 : 3-5 words in length, in sentence case with a period at the end", "Caption 3 : 3-5 words in length, in sentence case with a period at the end"]
    }}
  ]
  //Strictly give three captions, separated by "," as provided in the expected JSON format
  //Ensure Post follows strict character count :
    * Maximum Post length  : {Max_char_limit}
    * Minimum Post length  : {Max_char_limit}
  :
   '''

  max_tokens = int(os.getenv("SOCIAL_POSTS_MAX_TOKENS", "8000"))
  social_posts = _call_model_switch_strict(
            provider=provider,
            input_data=[{"role": "user", "content": final}],
            response_model=SocialPosts,
            temperature=0.6,
            reasoning={"effort": "none", "summary": "auto"},
            max_output_tokens=max_tokens,
        )

  if isinstance(social_posts, SocialPosts):
    posts_dict = (
      social_posts.model_dump(by_alias=True)
      if hasattr(social_posts, "model_dump")
      else social_posts.dict(by_alias=True)
    )
  elif isinstance(social_posts, dict):
    social_posts = SocialPosts(**social_posts)
    posts_dict = (
      social_posts.model_dump(by_alias=True)
      if hasattr(social_posts, "model_dump")
      else social_posts.dict(by_alias=True)
    )
  else:
    posts_data = json.loads(social_posts)
    social_posts = SocialPosts(**posts_data)
    posts_dict = (
      social_posts.model_dump(by_alias=True)
      if hasattr(social_posts, "model_dump")
      else social_posts.dict(by_alias=True)
    )

  social_posts = posts_dict.get('posts', [])

  for post in social_posts:
    post["Image Recommendations"] = [img["description"] for img in post["Image Recommendations"]]

  final_json = json.dumps(social_posts)

  return final_json
