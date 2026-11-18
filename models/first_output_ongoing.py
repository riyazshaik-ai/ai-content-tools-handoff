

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
from _handoff_external_08 import get_mongo_client, close_mongo_client
from _handoff_external_09 import get_mysql_client, close_mysql_client
from _handoff_external_04 import ObjectId
import traceback 
import json

from pydantic import BaseModel, Field, ValidationError
from typing import List





def update_record_with_utc_datetime2(api_key):
    connection = get_mysql_client()
    cursor = connection.cursor()
    utc_now = datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')
    sql = "UPDATE gbg_openai_keys SET modified_date = %s WHERE api_key = %s AND product_name = 'GoDaddy-SP' "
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
    sql = "SELECT id, api_key,  org_id, TIMESTAMPDIFF(SECOND, modified_date , '"+ utc_now +"') as timediffs FROM `gbg_openai_keys` WHERE status = 1 and product_name = 'GoDaddy-SP' ORDER BY timediffs DESC limit 1"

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
    collection = db['llm_sp_model_logs']  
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



class ImageRecommendation(BaseModel):
    description: str = Field(alias="description")

class SocialPost(BaseModel):
    post_number: int = Field(description='The Post Number of the Current Post')
    category: str = Field(description='The Post Category of the current post as provided, Do not make changes in this, provide as is in the input')
    objective: str = Field(description='The Objective of the current Post category,Do not make changes in this, provide as is in the input')
    post: str = Field(description='The Post content as per Post Objective and Instructions provided.')
    image_recommendations: List[ImageRecommendation] = Field(description='List of 3 image recommendations based on the Post Content')
    caption: str = Field(description='The Caption for the Post')
    WhyThisPost: str = Field(description='The Reason why this post is part of this set,Frame it in max 180 characters.')
    post_date: str = Field(description='The Date of the Post')

class SocialPosts(BaseModel):
    Theme :str = Field(alias="Theme",description='The Theme of the Current Social Posts Campaign')
    posts: List[SocialPost] = Field(alias="posts",description='All Posts as per the List of categories provided to you, Do not skip any post')


class OdImageRecommendation(BaseModel):
    description: str = Field(alias="description")

class OdSocialPost(BaseModel):
    post_number: int = Field(alias="Post number")
    post: str = Field(alias="Post")
    image_recommendations: List[OdImageRecommendation] = Field(alias="Image Recommendations")
    caption: str = Field(alias="Caption")

class OdSocialPosts(BaseModel):
    posts: List[OdSocialPost] = Field(alias="posts")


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

class PostCategoryGeneration(BaseModel):
  Category:str = Field(description='The Post Category of the current post as per provided list. Format as  <PARENT CATEGORY>- <CHILD CATEGORY>')
  description: str = Field(description='The Description of the Post Category')
class DynamicPostCategoryGeneration(BaseModel):
  posts:list[PostCategoryGeneration] = Field(description='All 12 Posts as per the List of categories provided to you, Do not skip any post')
class Postdetails(BaseModel):
    post_number: int = Field(alias="Post Number",description='The Post Number of the Current Post')
    category: str = Field(alias="Category",description='The Post Category of the current post as per provided list')
    description:str= Field(alias='Post Objective',description='The Description of the current post category as provided')
    Boosting:bool = Field(alias="Boosting",description='YES/NO')
    whythispost: str = Field(description='Provide a reason for what is the benifit of using this post category in the current cadance,in max 10 characters')
    schedule: str = Field(alias="Schedule",description='The Schedule of the Current Social Post ')

class Cadance(BaseModel):
    Theme :str = Field(alias="Theme",description='The Theme of the Current Social Posts Campaign')
    posts: List[Postdetails] = Field(alias="posts",description='All Posts as per the List of categories provided to you, Do not skip any post')

def FormattingModel(brandguide_content):
  try:      
    keyRow = getKey()
    os.environ["OPENAI_API_KEY"] = keyRow["api_key"]
    openai.api_key = os.environ["OPENAI_API_KEY"]
    update_record_with_utc_datetime2(openai.api_key)
    from openai import OpenAI
    client = OpenAI()
    import re

    regex_pattern = r"(?<=Implementation Guidelines:)(.*)"


    match = re.search(regex_pattern, brandguide_content, re.DOTALL)
    if match:
        Implementation_Guidelines = match.group(0).strip()
    else:
        Implementation_Guidelines=""


    template=_handoff_omitted_content()
    completion = client.beta.chat.completions.parse(
        model="gpt-4.1",
        temperature=0.8,
        messages=[
            {"role": "system",  "content": f""" You are a Content Writing Expert working on a Compliance Diagnostic project. Your task is to preprocess Implementation Guidelines (IG) to identify which ones can be automatically checked against social media post content.
    The challenge: Implementation Guidelines vary widely - some are actionable rules, others are informational statements, and some contain conditions that make automated checking difficult."""},
            {"role": "user", "content": template}
        ],
    response_format=RelevantIG
    )
    FormattingModelparsed = completion.choices[0].message.parsed


    import json
    cleaned_json_str = json.dumps(FormattingModelparsed.model_dump())  
    FormattingModelresponse_json = json.loads(cleaned_json_str)  

    return FormattingModelresponse_json
  except Exception as e:
    print("model.....", flush=True )
    print( e , flush=True)  
    traceback.print_exc() 
    return "Error:", str(e) 


def OnGoingSpOutputFirst(website_content, brand_guide, requirement, reference_id):  
    try: 
        insertLogs = {}
        insertLogs["review_id"] = reference_id 
        keyRow1 = []
        keyRow2 = []
        keyRow = getKey() 
        print( keyRow['api_key'] )
        os.environ['OPENAI_API_KEY'] = keyRow['api_key']  
        openai.api_key = os.environ['OPENAI_API_KEY'] 


        input_date = datetime.today().date()
        input_date = input_date.strftime('%Y-%m-%d')

        input_datetime = datetime.strptime(input_date, '%Y-%m-%d')


        result_datetime = input_datetime + timedelta(days=28)


        input_month = input_datetime.strftime('%B')  
        result_month = result_datetime.strftime('%B')  
        input_year = input_datetime.strftime('%Y')  
        result_year = result_datetime.strftime('%Y')  
        if input_month == result_month:
            result_month = result_month + result_year
        else:
            result_month = input_month + input_year +","+ result_month + result_year

        template = '''//As these posts will be scheduled in the month of '''+ result_month + _handoff_omitted_content()
        final = f'''Strictly generate the requested number of posts using the point of view (POV) provided in the Brand guidelines.
        Extract the relevant POV mentioned and strictly use it as the perspective for crafting the post. For example -  I/Me/My, We/Our/Us, They/Them.
        Ensure that the generated post aligns with the business’s unique voice and point of view.
        //Draft posts in American English at the high school level. The language should be American. Also, make the tone more colloquial and informal.
        //The post should be engaging, conversational, and free from jargon or overly formal language.
        //The post content should be strictly more than 150 characters and less than 300 characters.
        //Strictly give at least 2 hashtags from the brand guide with each post, in the post section.
        //With each post strictly give three descriptive image concepts each with more than ten words. Do not add image concepts like collage or screenshots for the post.
        //Strictly use the category names as is.
        //Strictly use the content provided, Do not add anything on your own.
        //Strictly follow the content implementation guidelines mentioned below.
        // Follow the guidelines while creating the Post Caption:
            // Add one engaging and creative caption of Three to Five words for each post which can connect the image to the post. It will be used on the Image creatives of the post.
            // Ensure that the POST CAPTION in the final output for each post is in Sentence Case and ends with an period.
        //Provide a Scheduled date for each post with a simple logic of 2x Posts/week.These posts are to be posted in {result_month} . Start the Post from {input_datetime}
        //Provide a reason under the tab: "Why this Post" to justify how this Social media post would help the business.Give in maximum 180 characters.
        //Each Post Must contain the following fields:
            1. post_number: int = Field(description='The Post Number of the Current Post')
            2. category: str = Field(description='The Post Category of the current post as provided, Do not make changes in this, provide as is in the input')
            3. objective: str = Field(description='The Objective of the current Post category,Do not make changes in this, provide as is in the input')
            4. post: str = Field(description='The Post content as per Post Objective and Instructions provided.')
            5. image_recommendations: List[ImageRecommendation] = Field(description='List of 3 image recommendations based on the Post Content')
            6. caption: str = Field(description='The Caption for the Post')
            7. WhyThisPost: str = Field(description='The Reason why this post is part of this set,Frame it in max 180 characters.')
            8. post_date: str = Field(description='The Date of the Post')
        ''' +"\n" + "Ask:" +"\n" + str(requirement) + "\n" + "Website content:"+"\n"+str(website_content)+"\n"+"Brand Guidelines:"+"\n"+ str(brand_guide) + "\n" + template

        completion = openai.chat.completions.create(model="gpt-4.1",temperature = 1.0,max_tokens = 6000, messages=[{"role": "user", "content": final}])
        posts = completion.choices[0].message.content




        final = "Ask:" +"\n" + str(requirement) + "\n" + str(posts) + _handoff_omitted_content()

        completion = openai.chat.completions.create(model="gpt-4.1",temperature = 1.0,max_tokens = 6000, messages=[{"role": "user", "content": final}])

        generated_text = completion.choices[0].message.content  


        final = str(generated_text) + "\n" + _handoff_omitted_content()


        completion = openai.chat.completions.create(model="gpt-4.1",temperature = 0.8,max_tokens = 6000, messages=[{"role": "user", "content": final}])
        pre_generated_text = completion.choices[0].message.content  

        print('pre_generated_text', pre_generated_text )



        final = f'''Posts: \n\n {pre_generated_text} ''' + _handoff_omitted_content()

        completion = openai.beta.chat.completions.parse(
            model="gpt-4.1",
            temperature=0.6,
            max_tokens=6000,
            messages=[{"role": "user", "content": final}],
            response_format=SocialPosts
        )
        final_generated_text = completion.choices[0].message.content


        posts_data = json.loads(final_generated_text)


        social_posts = SocialPosts(**posts_data)


        posts_dict = social_posts.dict(by_alias=True)


        for post in posts_dict['posts']:
            post["Image Recommendations"] = [img["description"] for img in post["image_recommendations"]]

        posts_dict = json.dumps(posts_dict)
        return posts_dict

    except Exception as e:
        print("model.....", flush=True )
        print( e , flush=True)  
        traceback.print_exc() 
        return "Error:", str(e) 

def pre_processing(brand_guide):
    """Extracts Area of Focus, POV, hashtags, and date information from a brand guide string."""
    try:

        AOF = brand_guide.get('Area of Focus', [])  


        default_pov = (_handoff_omitted_content())

        POV = brand_guide.get('Point of View', default_pov).strip()
        if POV.lower() in ('', 'undefined', 'not provided'):  
            POV = default_pov


        raw_hashtags = brand_guide.get('Hashtags', [])
        hashtags = [f"#{tag}" if not tag.startswith("#") else tag for tag in raw_hashtags]


        Implementation_Guidelines = brand_guide.get('Implementation Guidelines', "")

        def extract_hashtags(post):
            hashtag_pattern = r"#\w+"
            return re.findall(hashtag_pattern, post)


        regex_pattern = r"(?<=Implementation Guidelines:)(.*)"



        list_a=extract_hashtags(str(hashtags))

        if Implementation_Guidelines:
            if extract_hashtags(Implementation_Guidelines):
                for i in extract_hashtags(Implementation_Guidelines):

                    list_a.append(i)
        HashtagList=list_a
        print(f"User provided list of Hashtags: {HashtagList}")

        input_date = datetime.today().date()
        input_date = input_date.strftime('%Y-%m-%d')

        input_datetime = datetime.strptime(input_date, '%Y-%m-%d')


        result_datetime = input_datetime + timedelta(days=28)


        input_month = input_datetime.strftime('%B')  
        result_month = result_datetime.strftime('%B')  
        input_year = input_datetime.strftime('%Y')  
        result_year = result_datetime.strftime('%Y')  
        if input_month == result_month:
            result_month = result_month + result_year
        else:
            result_month = input_month + input_year +","+ result_month + result_year

        return {
            'AOF': AOF,
            'POV': POV,
            'HashtagList': HashtagList,
            'Implementation_Guidelines': Implementation_Guidelines,
            'result_month': result_month
        }

    except Exception as e:
        print("model.....", flush=True )
        print( e , flush=True)  
        traceback.print_exc() 
        return "Error:", str(e) 


def FormattingModel(brandguide_content):
  try:
    keyRow = getKey()
    os.environ["OPENAI_API_KEY"] = keyRow["api_key"]
    openai.api_key = os.environ["OPENAI_API_KEY"]
    update_record_with_utc_datetime2(openai.api_key)
    from openai import OpenAI
    client = OpenAI()
    import re

    regex_pattern = r"(?<=Implementation Guidelines:)(.*)"


    match = re.search(regex_pattern, brandguide_content, re.DOTALL)
    if match:
        Implementation_Guidelines = match.group(0).strip()
    else:
        Implementation_Guidelines=""

    template=_handoff_omitted_content()
    completion = client.beta.chat.completions.parse(
        model="gpt-4.1",
        temperature=0.8,
        messages=[
            {"role": "system",  "content": f""" You are a Content Writing Expert working on a Compliance Diagnostic project. Your task is to preprocess Implementation Guidelines (IG) to identify which ones can be automatically checked against social media post content.
    The challenge: Implementation Guidelines vary widely - some are actionable rules, others are informational statements, and some contain conditions that make automated checking difficult."""},
            {"role": "user", "content": template}
        ],
    response_format=RelevantIG
    )
    FormattingModelparsed = completion.choices[0].message.parsed


    import json
    cleaned_json_str = json.dumps(FormattingModelparsed.model_dump())  
    FormattingModelresponse_json = json.loads(cleaned_json_str)  

    return FormattingModelresponse_json

  except Exception as e:
        print("model.....", flush=True )
        print( e , flush=True)  
        traceback.print_exc() 
        return "Error:", str(e) 


def OnGoingEditedSpOutputFirst(Currentset,PostCategoryInput,EditRequest,website_content, brand_guide,Published_Posts,Welcomecall,Requirements, reference_id):
  try:


    class ImageRecommendationEdited(BaseModel):
        description: str = Field(alias="description")

    class SocialPostEdited(BaseModel):
        post_number: int = Field(description='The Post Number of the Current Post')
        category: str = Field(description=f'{PostCategoryInput}')
        objective: str = Field(description='The description of the current Post category.')
        boosting: bool = Field(description='YES/NO as provided in the input')
        post: str = Field(description='Re-Draft The Post content as suggested by description and Instructions provided in character limit including hashtags', min_length=Requirements['Post_length']-25)
        source: str = Field(description='Provide Exact Source of the Facts used in Post Content.Can be from the following list: BRAND GUIDE, WEBSITE , WELCOME CALL,EDIT REQUEST')
        why_this_post: str = Field(description='Reason on how this post helps support this Post Campaign and Theme, Frame it in max 180 characters.')
        schedule_date: str = Field(description='Date of the current post to be scheduled as per US Standards')
        image_recommendations: List[ImageRecommendationEdited] = Field(description='List of 3 image recommendations based on the Post Content')
        caption: str = Field(description='The Caption for the Post')

    keyRow = getKey() 
    print( keyRow['api_key'] )
    os.environ['OPENAI_API_KEY'] = keyRow['api_key']  
    openai.api_key = os.environ['OPENAI_API_KEY'] 
    IG_Guidelines = FormattingModel(str(brand_guide))
    if website_content:
      website_content=website_content
    else:
      website_content=''
    from openai import OpenAI
    client = OpenAI()
    ExtractPPFields=pre_processing(brand_guide)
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


    System_message = _handoff_omitted_content()
    final=f"""You are an expert in Editing a perticular Social media Post content based on the Edit requirements requested by the user. You only make changes in the post content while ensuring none of the provided guidelines and instructions are violated. """

    completion = openai.beta.chat.completions.parse(
              model="gpt-4o",
              temperature=0.3,
              messages=[{"role": "system", "content": System_message},
                        {"role": "user", "content": final}],
              response_format=SocialPostEdited
          )
    final_generated_text = completion.choices[0].message.parsed

    print("Editing Done, Formatting the Posts and processing output")

    result =final_generated_text

    print("=== Direct Attribute Access ===")
    print(f"Post Number: {result.post_number}")
    print(f"Category: {result.category}")
    print(f"Objective: {result.objective}")
    print(f"Boosting: {result.boosting}")
    print(f"Post Content: {result.post}")
    print(f"Source: {result.source}")
    print(f"Why this post: {result.why_this_post}")
    print(f"Schedule Date: {result.schedule_date}")
    print(f"Caption: {result.caption}")
    Currentset=json.loads(Currentset)
    for i in Currentset['posts']:
      if i['category']== PostCategoryInput:
        i['post']=result.post
        i['caption']=result.caption
        i['why_this_post']=result.why_this_post
        i['schedule_date']=result.schedule_date
        i['source']=result.source
    return Currentset

  except Exception as e:
    print("model.....", flush=True )
    print( e , flush=True)  
    traceback.print_exc() 
    return "Error:", str(e) 

def DynamicCategoryCreation(WC,BG,Websitesummary):
    try:
        WC=json.loads(WC)
        Businessname = WC.get('businessName', '')
        BusinessAddress = WC.get('businessAddress', '')
        LocalArea = WC.get('localAreas', '')
        BusinessType = WC.get('businessType', '')
        WebsiteURL = WC.get('domain', '')
        TargetAudience=WC.get('targetAudience','')

        input_date = datetime.today().date()
        input_date = input_date.strftime('%Y-%m-%d')

        input_datetime = datetime.strptime(input_date, '%Y-%m-%d')


        result_datetime = input_datetime + timedelta(days=28)


        input_month = input_datetime.strftime('%B')  
        result_month = result_datetime.strftime('%B')  
        input_year = input_datetime.strftime('%Y')  
        result_year = result_datetime.strftime('%Y')  
        if input_month == result_month:
            result_month = result_month + result_year
        else:
            result_month = input_month + input_year +","+ result_month + result_year


        User_Prompt =f"""You are an AI web researcher specializing in social media post creation. Your task is to generate 6 parent post categories with a total of 12 child categories of posts to maximize the clicks,Engagement and outreach of the business.
        Each category must have a short description of what to include in this post category.

        You will be provided with the following information:
        < BUSINESS DETAILS>
        **WELCOME CALL**
        {WC}
        ** BRAND GUIDE **
        {BG}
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

        Use this information to tailor the post categories and descriptions to the specific business industry, incorporate relevant seasonality based on the posting time, and consider the location for localized content.

        Follow these steps to complete the task:

        1. Understand the Business and it's offerings.
        2. Generate 6 parent post categories that are relevant to the given business offerings,Business Industry,Location and Seasonality which ensures Maximum outreach, enhances clicks and Audience engagement and Promotion of Website or Review platforms
        3. For each parent category, create 2 child categories that are more specific subsets of the parent category.
        4. Provide a short description (2-3 sentences) for each child category, explaining what kind of content should be included in posts for that category.
        5. Ensure that the categories and descriptions incorporate elements related to:
        a. The specific business industry - The Business industry of the business is {BusinessType}
        b. Seasonality or time-specific content based on the posting time - These posts are to be published in - <{result_month}>
        c. Location-specific information or cultural references - Consider the Local Area that the business Serves -<{LocalArea}>
        d. Business Information about products & services and offerings.

        6. Make sure the categories and descriptions are diverse and cover a wide range of Business offerings. Never include the facts that are not part of the provided information about the business.

        When creating your categories and descriptions, consider the following:
        - How the business industry might relate to different aspects of customers' lives
        - Seasonal events, holidays, or trends that might be relevant to the posting time
        - Local customs, landmarks, or cultural elements specific to the location
        - Maximizing Reader engagement,Enhance Website clicks and Reach and Business promotion and Build Brand trust.
        - Business information to ensure the claims/offer/description of posts matches what the business can provide. Do not make assumptions.


        <ULTIMATE GUIDELINES FOR DESCRIPTION>
        1. Post descriptions should never claim/offer/promote unless provided in the BrandGuide or Welcomecall or Website summary
        2. Posts must cover USP of the business .
        3. Each post must uniquely cover product & Services across posts
        4. Do not hallucinate.
        5. Ensure the Post categories are relevant to what the business has to offer
        6. Avoid Visual/Before and after images/Terstimonial etc .  Only generate from Welcome call or brandguide or Website summary
        7. Ensure not more than 3 Posts directly mention geographical location
        Format your output as follows:

        <social_media_post_categories>
        1. [Parent Category 1]
        1.1 [Child Category 1]
        Description: [2-3 sentence description]

        1.2 [Child Category 2]
        Description: [2-3 sentence description]

        2. [Parent Category 2]
        2.1 [Child Category 1]
        Description: [2-3 sentence description]

        2.2 [Child Category 2]
        Description: [2-3 sentence description]

        [Continue for all 6 parent categories and their respective child categories]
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
        input=[{
                "role": "system",
                "content": f"""You are an expert in generating Posting Content based on Business offerings, Business Category,Location of the business, Time period of posting . You always ensure that the description is drafted such that it picks details from the Welcome call or Website Summary or Brand Guide of the Business . Never claim/offer/assume outside the provided information. """
            },
            {
                "role": "user",
                "content": User_Prompt
            }
        ],
        reasoning={},
        tools=[
        {
            "type": "web_search_preview",
            "user_location": {
            "type": "approximate"
            },
            "search_context_size": "high"
        }
        ],
        temperature=0.5,
        max_output_tokens=4096,
        top_p=1,
        store=True,
        text_format= DynamicPostCategoryGeneration
        )
        return response.output_text

    except Exception as e:
        print("model.....", flush=True )
        print( e , flush=True)  
        traceback.print_exc() 
        return "Error:", str(e) 

def PostCadance(website_content, brand_guide,Published_Posts,Theme_description,DC):
    try:
        keyRow = getKey()
        os.environ["OPENAI_API_KEY"] = keyRow["api_key"]
        openai.api_key = os.environ["OPENAI_API_KEY"]
        update_record_with_utc_datetime2(openai.api_key)
        from openai import OpenAI
        client = OpenAI()
        ExtractPPFields=pre_processing(brand_guide)
        AOF=ExtractPPFields['AOF']
        POV=ExtractPPFields['POV']
        HashtagList=ExtractPPFields['HashtagList']
        Implementation_Guidelines=ExtractPPFields['Implementation_Guidelines']
        result_month=ExtractPPFields['result_month']
        if website_content:
            website_content=website_content
        else:
            website_content=''
        System_message = f"""**PHASE 1** : Understanding your ROLE and EXPECTATIONS
        Your role is an Expert Social Media Content Strategist, specialized in preparing a Cadance of Social posts along with their schedule,using the Concept of Enhanced 9V Compass Framework to generate **high-performing, locally-relevant, non-repetitive, emotionally resonant, and platform-optimized social media content** that drives both engagement and business results for small businesses.
        These posts are to be scheduled in {result_month}.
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
        How to develop your voice: Refer to the Brand Guide and Welcome Call to identify Brand Personality
        ** 6. Value (Educational Content)**
        What it means: Information, tips, or insights that genuinely help your audience. Do not generate facts without source link.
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
        Monthly themes: Plan content around seasonal campaigns or business goals
        Brand story arc: Where is your business going? What's the bigger picture?
        Campaign consistency: All posts should feel part of the same brand world
        Purpose alignment: Content should reflect your business values and mission

        ** Implementation Roadmap **
        STEP 1: Foundation Setup

        **Audit your current content using the 9V framework <THIS IS THE ULTIMATE CHECK>
        Define your brand voice and create guidelines --> Refer to Brand Guide and Welcome call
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
            1. Business Offerings [Refer to Brand guide, Welcome call, Website Summary and understand business]
            2.the Category/Industry of the Business,
            3.Time period of Posting to consider Seasonal impact on the Business,
            4.Location,
            5.Products & Services etc.
        NOTE : Do not make mention to the Geographical Location in the theme.

        PHASE 4: SEQUENCING THE POSTS IN THE CADANCE:
        In this phase you have to draft a sequence of posts in the current set along with their schedule of posting.
        Step 1: Start with Understanding the pattern and Sequence of Posts published in the Past month
        Step 2: Identify the Flow of information via posts in the Cadance of Past month and Considering the current theme and content objectives,
        Rearrange the sequence of Posts such that the Cadance of current set of posts is logically arranged so that their is no discontinuation or awkward follow up scheduling.
        Step 3 : From all the posts, Select the best fit Post that should be used for Boosting and give the output as "YES" For boosting.
        Note: Boosted posts are ads you create from existing posts on your Facebook Page. Boosting a post can help you get more messages, video views, leads or calls. You may also reach new people who are likely interested in your Page or business, but don't currently follow you.
        Step 4 : For that
        The Posts in the current set are :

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
        **Brand Guide**
        <{brand_guide}>
        **Website Content**
        <{website_content}>
        ** Current Set Posting Time period**
        <{result_month}>

        """

        completion = openai.beta.chat.completions.parse(
                    model="gpt-4.1",
                    temperature=0.6,
                    messages=[{"role": "system", "content": System_message},
                            {"role": "user", "content": final}],
                    response_format=Cadance
                )
        final_generated_text = completion.choices[0].message.content

        print("Generating the Theme and Cadance of This set of Post")
        print(final_generated_text)

        return final_generated_text

    except Exception as e:
        print("model.....", flush=True )
        print( e , flush=True)  
        traceback.print_exc() 
        return "Error:", str(e) 

def Social_Post(website_content, brand_guide,Published_Posts,IG_Guidelines,Welcomecall,CadanceofPosts,requirement):

    try:
        keyRow = getKey()
        os.environ["OPENAI_API_KEY"] = keyRow["api_key"]
        openai.api_key = os.environ["OPENAI_API_KEY"]
        update_record_with_utc_datetime2(openai.api_key)
        if website_content:
            website_content=website_content
        else:
            website_content=''
        from openai import OpenAI
        client = OpenAI()
        ExtractPPFields=pre_processing(brand_guide)
        AOF=ExtractPPFields['AOF']
        POV=ExtractPPFields['POV']
        HashtagList=ExtractPPFields['HashtagList']
        Implementation_Guidelines=ExtractPPFields['Implementation_Guidelines']
        result_month=ExtractPPFields['result_month']


        System_message = _handoff_omitted_content()
        final = f""" Start Phase wise execution and Generate the Current Set of Posts ensuring all Guidelines, Compliance and instructions are Successfully followed.
            The Final Generated Posts must be as per the identified theme of this Social media post campaign.
            Make sure to generate unique content . The Language must be Native american.  Add/replace with Local Dialect where the business is purely local (not national like <Business Name>).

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
        Content types to rotate:<STRICTLY USE CONTENT FROM THE PROVIDED DATA ONLY>
            Educational posts (tips, how-tos, industry insights)
            Promotional content (product launches, sales, offers)
            Behind-the-scenes content (process, team, workspace)
            Social proof (testimonials, reviews, case studies)<**DO NOT CREATE ON YOUR OWN or DO NOT HALLUCINATE.**>
            Entertainment (memes, jokes, relatable content)
            Seasonal/timely content (holidays, events, trends)


        ** 2. Variability (Format & Tone Diversity) **
        What it means: Mixing up your posting rhythms, tones, and formats to prevent predictability.
        Why it matters: Keeps the algorithm engaged and prevents audience fatigue.
        Ways to add variability:
            Post length: Mix short punchy posts with longer storytelling ,Keep length between 150-200 characters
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
        1. Perform phase wise execution and generate the Post Content as per the Content Objectives provided.
        2. Do not hallucinate.
        3. Do not add extra or HALLUCINATED content
        4. Always confirm if the current phase is perfectly executed before moving on to the next phase
        5. Format the final drafted posts in the required format.
        6. Do not claim/Draft information from outside the Already provided data

        """
        completion = openai.beta.chat.completions.parse(
                    model="gpt-4.1",
                    temperature=0.4,
                    messages=[{"role": "system", "content": System_message},
                                {"role": "user", "content": final}],
                    response_format=SocialPosts
                )
        final_generated_text = completion.choices[0].message.content

        print("######### POST ARE DRAFTED, PROCEEDING TO SANITY CHECK -RUN 1")
        print(final_generated_text)


        System_msg=_handoff_omitted_content()
        final = _handoff_omitted_content()+_handoff_omitted_content()


        completion = openai.beta.chat.completions.parse(model="gpt-4.1",temperature = 0.4,max_tokens = 4096,
                                                    messages=[{"role": "system", "content": System_msg},
                                                        {"role": "user", "content": final}],
                                                    response_format=SocialPosts)

        generated_text = completion.choices[0].message.content  

        return generated_text

    except Exception as e:
        print("model.....", flush=True )
        print( e , flush=True)  
        traceback.print_exc() 
        return "Error:", str(e) 

def OnGoingSpOutputFirstNew(Payload, reference_id):
    try:
        Payload = Payload[0]

        DC=DynamicCategoryCreation(Payload['Welcomecall'],Payload['brandguide_content'],Payload['website_content'])
        CadanceofPosts=PostCadance(Payload['website_content'], Payload['brandguide_content'],Payload['Published_Posts'],Payload['Theme_description'],DC)
        IG_Guidelines=FormattingModel(str(Payload['brandguide_content']))
        SP=Social_Post(Payload['website_content'], Payload['brandguide_content'],Payload['Published_Posts'],IG_Guidelines,Payload['Welcomecall'],CadanceofPosts,Payload['Requirements'])
        Spformatted = json.loads(SP)

        for post in Spformatted['posts']:
            post["Image Recommendations"] = [img["description"] for img in post["image_recommendations"]]
        Spformatted = json.dumps(Spformatted)
        return Spformatted

    except Exception as e:
        print("model.....", flush=True )
        print( e , flush=True)  
        traceback.print_exc() 
        return "Error:", str(e) 

def od_pre_processing(brand_guide):
    """Extracts Area of Focus, POV, hashtags, and date information from a brand guide string."""


    AOF = brand_guide.get('Area of Focus', [])  


    default_pov = (_handoff_omitted_content())

    POV = brand_guide.get('Point of View', default_pov).strip()
    if POV.lower() in ('', 'undefined', 'not provided'):  
        POV = default_pov


    raw_hashtags = brand_guide.get('Hashtags', [])
    hashtags = [f"#{tag}" if not tag.startswith("#") else tag for tag in raw_hashtags]


    Implementation_Guidelines = brand_guide.get('Implementation Guidelines', "")

    def extract_hashtags(post):
        hashtag_pattern = r"#\w+"
        return re.findall(hashtag_pattern, post)


    regex_pattern = r"(?<=Implementation Guidelines:)(.*)"



    list_a=extract_hashtags(str(hashtags))

    if Implementation_Guidelines:
      if extract_hashtags(Implementation_Guidelines):
        for i in extract_hashtags(Implementation_Guidelines):

          list_a.append(i)
    HashtagList=list_a
    print(f"User provided list of Hashtags: {HashtagList}")

    input_date = datetime.today().date()
    input_date = input_date.strftime('%Y-%m-%d')

    input_datetime = datetime.strptime(input_date, '%Y-%m-%d')


    result_datetime = input_datetime + timedelta(days=28)


    input_month = input_datetime.strftime('%B')  
    result_month = result_datetime.strftime('%B')  
    input_year = input_datetime.strftime('%Y')  
    result_year = result_datetime.strftime('%Y')  
    if input_month == result_month:
      result_month = result_month + result_year
    else:
      result_month = input_month + input_year +","+ result_month + result_year

    return {
        'AOF': AOF,
        'POV': POV,
        'HashtagList': HashtagList,
        'Implementation_Guidelines': Implementation_Guidelines,
        'result_month': result_month
    }

def on_demand_social_post(website_content, brand_guide,Requirements, AdditionalGuidelines, reference_id):
  keyRow = getKey()
  os.environ["OPENAI_API_KEY"] = keyRow["api_key"]
  openai.api_key = os.environ["OPENAI_API_KEY"]
  update_record_with_utc_datetime2(openai.api_key)
  ExtractPPFields=od_pre_processing(brand_guide)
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

  final = f''' Strictly generate the requested number of posts using the point of view (POV) provided in the Brand guidelines.
  Extract the relevant POV mentioned and strictly use it as the perspective for crafting the post. For example -  I/Me/My, We/Our/Us, They/Them.
  Ensure that the generated post aligns with the business’s unique voice and point of view.
  //Draft posts in American English at the high school level.
  //The post should be a generic wish post. Do not create a event on your own.
  //The post should be engaging, conversational, and free from jargon or overly formal language.
  //Ensure Post follows strict character count :
    * Maximum Post length  : {Max_char_limit}
    * Minimum Post length  : {Max_char_limit}
  //The Post should strictly have website as a CTA.
  //Strictly give at least 2 hashtags from the brand guide with each post, in the post section.
  //With each post strictly give three descriptive image concepts each with more than ten words. Do not add image concepts like collage or screenshots for the post.
  //If there is an offer then the caption should include that offer.
  //Strictly use the content provided, Do not add anything on your own.
  //Follow the Implementation Guidelines :{Implementation_Guidelines}
  // Follow the Secondary Guidelines : {AdditionalGuidelines}.
  [ULTIMATE Note : Priority :Implementation Guidelines> Secondary Guidelines . In case on contradiction, disregard contradicting Secondary Guidelines.]
  // Follow the guidelines while creating the Post Caption:
    // Add one engaging and creative caption of Three to Five words for each post which can connect the image to the post. It will be used on the Image creatives of the post.
    // Ensure that the POST CAPTION in the final output for each post is in Sentence Case and ends with an period.
    ''' +"\n" +"Ask:" +"\n" + str(Requirements) + "\n" + "Website content:"+"\n"+str(website_content)+"\n"+"Brand Guidelines:"+"\n"+ str(brand_guide) + "\n" + template

  completion = openai.chat.completions.create(model="gpt-4.1",temperature = 0.6,max_tokens = 4096, messages=[{"role": "user", "content": final}])
  posts = completion.choices[0].message.content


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
  //Use Business Names as mentioned in the Brand Guide.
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

  completion = openai.chat.completions.create(model=_handoff_omitted_content(),temperature = 1.0,max_tokens = 4096, messages=[{"role": "user", "content": final}])
  completion.choices[0].message.content

  generated_text = completion.choices[0].message.content  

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


  completion = openai.chat.completions.create(
            model="gpt-4.1",
            temperature=0.6,
            max_tokens=4096,
            messages=[{"role": "user", "content": final}]
        )
  pre_generated_text = completion.choices[0].message.content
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

  completion = openai.beta.chat.completions.parse(
            model="gpt-4.1",
            temperature=0.6,
            max_tokens=4096,
            messages=[{"role": "user", "content": final}],
            response_format=OdSocialPosts
        )
  final_generated_text = completion.choices[0].message.content


  posts_data = json.loads(final_generated_text)


  social_posts = posts_data.get('posts', [])

  for post in social_posts:
    post["Image Recommendations"] = [img["description"] for img in post["Image Recommendations"]]

  final_json = json.dumps(social_posts)


  return final_json

def grammar_check(goal, reference_id):
    try:
        keyRow = getKey()
        os.environ["OPENAI_API_KEY"] = keyRow["api_key"]
        openai.api_key = os.environ["OPENAI_API_KEY"]
        update_record_with_utc_datetime2(openai.api_key)
        negetive_words_check = _handoff_omitted_content() + "\n" + "##CONTENT:" + "\n" + goal

        completion = openai.chat.completions.create(model=_handoff_omitted_content(),temperature = 0.7,max_tokens = 1000, messages=[{"role": "user", "content": negetive_words_check}])
        corrected_content = str(completion.choices[0].message.content)

        grammar_check = '''Check the provided CONTENT for grammartical errors, typos and spellings according to American English only excluding any HASHTAGs like #FoOd, #Travel, #dRiNk, #CoktaIl etc. If you find any such ERRORs, rectify the identified ERRORs ONLY while NOT MODIFYING the provided content. Strictly, if you DO NOT find any ERROR, just give the CONTENT AS IT IS whithout making any CHANGE.
            //Do not add anything on your own.
            //STRICTLY DO NOT rectify the Hashtags Typos, Grammar and Cases
            //The tone should be friendly and accessible for a broad U.S audience;
            //If there are no changes strictly give the CONTENT as it is.
            ''' + "\n" + "##CONTENT:" + "\n" + corrected_content
        completion_corrected = openai.chat.completions.create(model=_handoff_omitted_content(),temperature = 0.7,max_tokens = 1000, messages=[{"role": "user", "content": grammar_check}])
        final_content = str(completion_corrected.choices[0].message.content)

        while len(final_content) < len(goal)/2 and counter < 2:
            grammar_check = '''Scan the provided content for grammartical errors, typos and spellings according to American English. If you find any such ERRORS, rectify the identified ERRORS ONLY while NOT MODIFYING the provided content. Strictly, if you DO NOT find any ERROR, just give the CONTENT AS IT IS whithout making any CHANGE.
            //Do not add anything on your own.
            //Stricly Do not rectify the hashtags
            //The tone should be friendly and accessible for a broad U.S audience;
            //If there are no changes strictly give the CONTENT as it is.
        ''' + "\n" + "##CONTENT:" + "\n" + goal
            completion = openai.chat.completions.create(model=_handoff_omitted_content(),temperature = 0.7,max_tokens = 1000, messages=[{"role": "user", "content": grammar_check}])
            final_content = str(completion.choices[0].message.content)
            counter += 1

        remove_return = '''##TASK: I will provide you with a CONTENT that is a paragraph the content is in multiple lines. THe user has used <RETURN or ENTER> to create the paragraph.Your TASK is to convert the paragraph into a single line by removing the <RETURN or ENTER> used by the user. STRICTLY DO NOT MODIFY THE CONTENT AT ANY COST. Just remove the <ENTER or RETURN> and give me the content in one single line. While creating the single line by appending all the lines in the paragraph, ENSURE that there is a <Spacebar> between each line''' + "\n" + '''
        ###EXAMPLES''' + "\n" + "Sample Input Content for example:" + "\n" + '''This is a sample sentence in line one.
        This is a sample sentence in line 2.
        This is a sample sentence in line 3
        THis is a sample sentence in line 4,
        *THis* is a sample sentence in line 5''' + "\n" + "Sample output content for example" + "\n" + "This is a sample sentence in line one. This is a sample sentence in line 2. This is a sample sentence in line 3 THis is a sample sentence in line 4, *THis* is a sample sentence in line" + "\n" + "##CONTENT:" + "\n" + final_content

        completion_corrected = openai.chat.completions.create(model=_handoff_omitted_content(),temperature = 0.7,max_tokens = 1000, messages=[{"role": "user", "content": remove_return}])
        final_singleline_content = str(completion_corrected.choices[0].message.content)

        post_content = '''
        [{
            "Post number": "1",
            "Category": "",
            "Post": "''' + final_singleline_content + '''",
            "Image Recommendations": ["", "", ""],
            "Caption": ["", "", ""]
        }]
        '''

        return post_content


    except Exception as e:
        print("model.....", flush=True )
        print( e , flush=True)  
        traceback.print_exc() 
        return "Error:", str(e) 


def remove_end_hashtags(post):
    """
    Removes all hashtags at the end of the post.
    """

    cleaned = re.sub(r'(\s*#\w+\b\s*)+$', '', post)
    return cleaned.strip()


def ends_with_link(post):
    """
    Checks if the post ends with any type of standard URL, including bare domains.
    """
    url_regex = re.compile(
        _handoff_omitted_content(),
        re.IGNORECASE | re.VERBOSE
    )
    return bool(url_regex.search(post)),

def MissedTerminalPunct(Postcontent):
    Postcontent = remove_end_hashtags(Postcontent).strip()
    if ends_with_link(Postcontent)==True and Postcontent[-1] in ['.',',','-','!','?',';']:
        Reason=f'On deeper analysis ,it is clear that the post content ends with a URL Link and hence there is no Missing terminal punctional error in this Post content'
        return 'PASS',Reason
    elif Postcontent and Postcontent[-1] in ['.',',','-','!','?',';']:
        Reason=f'On deeper analysis ,it is clear that the post content correctly ends with a Terminal punction and hence there is no Missing terminal punctional error in this Post content'
        return 'PASS',Reason
    else:
        Reason=f'On deeper analysis ,it is clear that the post content does not ends with a Terminal punction and hence this Post content is required to have a terminal punctional after the main content ,just before the ending Hashtags.Correctly add a terminal punctuation. '
        action='Correctly insert the Terminal punctuation at the end'
        return 'FAIL',Reason


class Contentfix(BaseModel):
  originalPostContent:str=Field(description='Provide original Input Post Content as provided to you')
  fixedPostContent:str=Field(description='Provide ONLY the final ,Error free version of the POSTCONTENT.')
  Errorsfixed:list[str]=Field(description='Provide the list of all the errors identified and fixed. Return No error if none of the errors are present in the original Post content')

def FixButton(PostContent,Model, reference_id):
  keyRow = getKey()
  os.environ["OPENAI_API_KEY"] = keyRow["api_key"]
  openai.api_key = os.environ["OPENAI_API_KEY"]
  update_record_with_utc_datetime2(openai.api_key)

  os.environ[
    "ANTHROPIC_API_KEY"
  ] = _handoff_require_openai_key()


  from langchain_anthropic import ChatAnthropic

  from openai import OpenAI
  client=OpenAI()
  Missingtermpunct,Reasonofflag=MissedTerminalPunct(PostContent)
  SystemPrompt=f"""You are a veteran Quality Control specialist for social media post content. Your ONLY job is to identify and fix ALL the errors from the provided LIST of ERRORS. You must be extremely conservative in your edits - make NO changes unless there is a clear, identifiable error from the provided list.
  CRITICAL RULE: Preserve the original content's meaning, tone, and style. Only make the minimum changes necessary to fix identified errors."""
  UserPrompt =f'''The user wants the following POST CONTENT to be PUBLISHED: {PostContent}

    Your task is to:
    1. FIRST: Carefully analyze the content for ONLY the specific errors listed below and Correctly identify ALL the errors present in the POST CONTENT
    2. SECOND: List ALL the errors found with their exact location
    3. THIRD: Provide corrected version with MINIMAL changes

  **LIST OF ERRORS **

  ERROR 1.**BANNED WORD /PHRASES**
  Check if any of the BANNED WORD OR PHRASES(Consider their PRESENT, PAST or FUTURE TENSES) ,ARE PRESENT IN THE POST CONTENT:
  **List of  BANNED WORDS:**
  [1. Endows, 2. Swift, 3. Pleasurable, Pleasure, 4. Avail, 5. Outlook, 6. Top-most / topmost, 7. Resplendent, 8. Ardent, 9. Homely, 10. Stride, 11. Supremacy, 12. Endeavor, 13. Unarguably, 14. Fantasies, 15. Apt, 16. Vigorous, 17. Revel, 18. Ever-Ready, 19. Accomplice, 20. Abounding, 21. Revelation, 22. Escapade, 23. Hamper, 24. Embark, 25. Top-Notch, 26. Delight, 27. Cherish, 28. Solace, 29. Venture, 30. Expressed, 31. Fancy, 32. Realm, 33. Narrate, 34. Eager, 35. Impactful, 36. Flaunt, 37. Manifests, 38. Resolve, 39. Superiority, 40. Desires, 41. Advisory, 42. Tale, 43. Strive, 44. Account, 45. Evoke, 46. Indeed, 47. Abide, 48. Thus, 49. Savor, 50. Compiled, 51. Enthralled, 52. Endearing, 53. Awaits, 54. Immerse, 55. Servicing, 56. Surreal, 57. Relish, 58. Readily, 59. Gratifying, 60. Keen, 61. Plethora],
  **List of  of BANNED PHRASES:**
  [1. Running condition, 2. Pour out your heart, 3. Spoiled for choice, 4. Let the curiosity kick in, 5. Has been acknowledged by our customers, 6. Do recollect, 7. Do _____, 8. With an experience, 9. Thinking of shifting?, 10. Commenced our voyage, 11. [Artist] is coming live, 12. Ensure to, 13. Experience holder, 14. Baseball park, 15. Afford us another opportunity, 16. Your anticipations, 17. Key features here]
  <CONDITION OF EXCLUSION> : If the BANNED word appears as Proper Noun in the Post Content then it is allowed.DO NOT CHANGE IT. </CONDITION OF EXCLUSION>
  ** ERROR 2. **OVER FORMAL WORDS and PHRASES** **
  Check and REPLACE if any of the OVER FORMAL WORDS/PHRASES (Consider their PRESENT, PAST or FUTURE TENSES) are present in the POST CONTENT:

  "**List of OVER FORMAL WORDS and PHRASES to be avoided in content:**
  **Format of the following dictionary: {{""FORMAL WORD/PHRASE to be avoided"" : ""Simple WORD/PHRASE that can be used instead""}}[{{""Greetings of this nature"": ""I hope you’re doing well"",""I trust this message finds you well"": ""I hope you’re doing well"",""Yours sincerely"": ""Best regards"",""Yours faithfully"": ""Best"",""With the utmost respect"": ""Respectfully"",""Commence"": ""Start"", ""Cease"": ""Stop"", ""Terminate"": ""End"", ""Procure"": ""Get"", ""Ascertain"": ""Find out"", ""Facilitate"": ""Help"", ""Endeavor"": ""Try"", ""Render"": ""Give"", ""Articulate"": ""Say"", ""Refrain"": ""Avoid"",""Commencement"": ""Start"", ""Termination"": ""End"", ""Perusal"": ""Review"", ""Assistance"": ""Help"", ""Inquiry"": ""Question"", ""Documentation"": ""Papers"", ""Remuneration"": ""Pay"", ""Residence"": ""Home"", ""Venue"": ""Place"",""In the event that"": ""If"", ""At this juncture"": ""Now"", ""It is incumbent upon"": ""It is necessary for"", ""As per your request"": ""As you requested"", ""Please be advised that"": ""Please note that"", ""With regard to"": ""About"", ""With reference to"": ""About"", ""Notwithstanding the fact that"": ""Although"", ""In light of the fact that"": ""Because"", ""In the near future"": ""Soon"", ""Subsequent to"": ""After"",""Ample"": ""Plenty"", ""Sufficient"": ""Enough"", ""Optimal"": ""Best"", ""Pertinent"": ""Relevant"", ""Expedient"": ""Useful"", ""Exemplary"": ""Outstanding"", ""Verbatim"": ""Word for word"", ""Therewith"": ""With it"", ""Henceforth"": ""From now on"",t would be greatly appreciated if"": ""Please"", ""I remain at your disposal"": ""Let me know if you need anything"", ""I am writing to apprise you of"": ""I’m letting you know about"", ""Kindly revert at your earliest convenience"": ""Please reply when you can"", ""Permit me to convey my sincerest gratitude"": ""Thank you"", ""Your cooperation in this matter is greatly appreciated"": ""Thanks for your help"", ""In the meantime, I trust you will"": ""For now, I hope you will"",""Heretofore"": ""Until now"", ""Forthwith"": ""Immediately"", ""Aforementioned"": ""Mentioned earlier"", ""Hereby"": ""By this"", ""Hereinafter"": ""Later in this document"", ""In accordance with"": ""Under"", ""Pursuant to"": ""According to"", ""The undersigned"": ""I"", ""Be that as it may"": ""However"",""Disseminate"": ""Share"", ""Elucidate"": ""Explain"", ""Augment"": ""Increase"", ""Rectify"": ""Fix"", ""Apprehend"": ""Understand"", ""Contemplate"": ""Think about"", ""Consummate"": ""Complete"", ""Accord"": ""Give"", ""Exhibit"": ""Show"", ""Surmise"": ""Guess"", ""Undertake"": ""Take on"",""Inasmuch as"": ""Because"", ""In the absence of"": ""Without"", ""For the purpose of"": ""To"", ""At this point in time"": ""Now"", ""In the final analysis"": ""In the end"", ""In due course"": ""Soon"",""Obsequious"": ""Overly eager to please"", ""Inordinate"": ""Excessive"", ""Cumbersome"": ""Awkward"", ""Prevalent"": ""Common"", ""Superfluous"": ""Unnecessary"", ""Prominent"": ""Well-known"", ""Imperative"": ""Necessary"", ""Convoluted"": ""Complicated"",""By virtue of"": ""Because of"", ""In order to"": ""To"", ""In like manner"": ""Similarly"", ""It is with great pleasure that"": ""I’m happy to"", ""As such"": ""Therefore"", ""Under separate cover"": ""In another email"", ""In accordance with your instructions"": ""As you instructed"", ""It is my considered opinion that"": ""I think"", ""Attached herewith"": ""Attached"", ""Owing to the fact that"": ""Because"",""Ab initio"": ""From the start"", ""Mutatis mutandis"": ""With changes"", ""Prima facie"": ""At first glance"", ""Abide by"": ""Follow"", ""In toto"": ""Completely"", ""Deem"": ""Consider"", ""Hereto attached"": ""Attached here"", ""Whereupon"": ""After which"",""Expound upon"": ""Explain"", ""Delve into"": ""Explore"", ""Constitutes"": ""Is"", ""Mitigate"": ""Lessen"", ""Implemented"": ""Used"", ""Enumerate"": ""List"", ""Substantiate"": ""Prove"",""Despite the fact that"": ""Although"", ""Due to the fact that"": ""Because"", ""In the majority of cases"": ""Usually"", ""On account of the fact that"": ""Because"", ""It is evident that"": ""Clearly"", ""At an earlier date"": ""Earlier"", ""During the course of"": ""During"", ""Until such time as"": ""Until""}},**LIST OF FORMAL WORDS**[[Commence,Cease,Procure,Facilitate,Ascertain,Render,Articulate,Endeavor,Refrain,Adorn,Elucidate,Exhibit,Perusal (e.g., ""for your perusal""), Remuneration, Documentation, Endeavor, Termination, Commencement, Inquiry, Residence, Venue, Circumstances, Modifications, Accommodations, Adjectives/Adverbs, Pertinent, Ample, Sufficient, Optimal, Exemplary, Expedient, Prominent, Prevalent, Superfluous, Cumbersome, Verbatim, Therewith, Henceforth,Inasmuch as, Notwithstanding, Pursuant to, At this juncture, In the final analysis, Forthwith, Herewith, Hereby, With regard to, Notwithstanding the fact that, In accordance with,Convoluted, Inordinate, Obsequious, Prodigious, Magnanimous, Serendipitous, Ostentatious, Antiquated, Transcendent, Pervasive,It is incumbent upon, Please be advised, Attached herewith, With the utmost respect, By virtue of, In light of the fact that, As per your request, Permit me to, Pursuant to your inquiry, In due course]]"

  ** ERROR 3.**AWKWARD SENTENCES/PHRASES THAT MAY HARM CUSTOMERS OR ARE LIKELY TO RAISE ESCALATION** **
  Check if any of the AWWARD SENTENCES/PHRASES that may harm customer or are likely to raise escalation are present in the POST CONTENT:
  Awkward sentences/phrases that may harm customer or are likely to raise escalation,"1.Contains any Sentences/Phrases that are unclear or the message conveyed in the sentence could be damaging to the Business.?2.IF BUSINESS NAME mentioned, is it FULL BUSINESS NAME with correct SPELLING?3.Contains any Sentences/Phrases that are likely to harm the Business's Reputation.?"

  ** ERROR 4.USING WRONG WORD OR MIXING UP WORDS WITH DIFFERENT MEANING **
  1.Check if there is Incorrect use of words which might convey negative meaning of the sentence or irrelevant meaning of the sentence with respect to the Business and replace them.
  2.Does the Post content mix up similar-sounding words like Homophones or similar ones.Correctly identify and fix the error.

  ** ERROR 5:Organized in an unclear way/disjointed sentences/sentence fragmentation **

  1.Does the POST CONTENT contain any DISJOINTED sentences?
  2.Does it contain any INCOMPLETE sentences that don't make sense.?
  3.Does it contain are organised is an unclear way?
  4.Is there Lack of clear structure in the sentences of the POST CONTENT?
  5.Is the Flow of any sentence in the POST CONTENT causing confusion.?

  ** ERROR 6: Typos / spelling errors **
  1.Is there any GRAMMAR, TYPOS, SPELLINGS Error Present?
  2.Check if the POST CONTENT DOES NOT Follows U.S ENGLISH verbiage?
  3.CHECK IF THE POST CONTENT has any gibberish words like ""aabaSga"" ,""gjkdhae"" which has no meaning.
  NOTE : Identify BUSINESS NAMES and exclude from any of the above CHECKS.<Exclude from This Check>.Do not consider any Business Related Terms, URL, Hashtags present in the PostContent or Caption for this Check </Exclude from Check>

  ** ERROR 7:Subject-verb agreement errors **
  1.CHECK IF THERE IS ANY Disagreement between the SUBJECT and VERB in all the sentences.
  2.Check if the SUBJECT and VERB in each sentence do not agree with in POV ?

  ** ERROR 8: Missing words **
  1.Check if there are any Missing word(s) in POST CONTENT that are causing incomplete sentence(s).?
  2.Check if the Content flows LOGICALLY without any INTERRUPTIONs or abrupt changes.?

  ** ERROR 9:Missing terminal punctuation**
  To accurately perform this check, execute following step:
  NOTE: {Reasonofflag} and For this error, Postcontent is flagged {Missingtermpunct}
  Allowed list with terminal punctuation [ <PERIOD(.) or COMMA(,) or EXCLAIMATION MARK(!) or QUESTION MARK(?) or SINGLE DASH(-) or Semi colon(;)>]

 ** ERROR 10 :Missing spaces between words/sentences **

  1.Check if there are any Missing spaces between the words or sentences leading to improperly formatted text?
  2.Does not end with "".""or ""!"", or "";""  and is not followed by a space before the next sentence.?
  //Exclude this check on :  1.Brand Related words  2.Hashtags"

 ** ERROR 11:Inclusion of AI copy/instructions **

  1.Check if Any WORDS or PHRASES like ""AI-GENERATED TEXT"" or ""INSTRUCTIONS"" or ""PARTS OF PROMPT"" that are not supposed to be the part of CONTENT are present?

  <CONDITION OF EXCLUSION> : If the SPARINGLY word appears as Proper Noun in the Post Content then it is allowed.DO NOT CHANGE IT. </CONDITION OF EXCLUSION>

    Based on above list of Error.,Identify if and all the errors present in the POST CONTENT correcly and Make Logical,Minimalistic changes in the ORIGINAL POST CONTENT to make it error free.

    **ANALYSIS FORMAT:**
    1. **ERRORS FOUND:** [List specific errors with locations]
    2. **CORRECTED VERSION:** [Provide final version with minimal changes]
    3. **CHANGES MADE:** [Explain each change and why it was necessary]

    **CRITICAL RULES:**
    - Make NO changes if no errors from the above list are found
    - Do not hallucinate, Identify the errors correctly.
    - Do NOT improve or enhance content beyond fixing listed errors
    - Do NOT change words that are acceptable synonyms
    - Do NOT alter brand names, hashtags, or URLs
    - Do NOT change content style, tone,  voice or structure.
    - When in doubt, DO NOT change

  '''
  if Model=='OpenAI':
    response = client.responses.create(
        model="gpt-4.1",
        temperature=0.5,
        input=[
            {"role": "system", "content": SystemPrompt},
            {
                "role": "user",
                "content": UserPrompt,
            },
        ],
    )

  else:

    import anthropic
    client = anthropic.Anthropic()
    response = client.messages.create(
        model=_handoff_omitted_content(),
        temperature=0.5,
        max_tokens=6000,
        system=SystemPrompt,
        messages=[
            {
                "role": "user",
                "content": UserPrompt
            }
        ],
        tools=[
        {
            "type": "custom",
            "name": "Output_Schema",
            "description": "Use This tool to format the Output",
            "input_schema": {
                "title": "Contentfix",
                "type": "object",
                "properties": {
                    "originalPostContent": {
                        "title": "Originalpostcontent",
                        "type": "string",
                        "description": "Provide original Input Post Content as provided to you"
                    },
                    "fixedPostContent": {
                        "title": "Fixedpostcontent",
                        "type": "string",
                        "description": "Provide ONLY the final ,Error free version of the POSTCONTENT."
                    },
                    "Errorsfixed": {
                        "title": "Errorsfixed",
                        "type": "array",
                        "items": {
                            "type": "string"
                        },
                        "description": "Provide the list of all the errors identified and fixed. Return No error if none of the errors are present in the original Post content"
                    }
                },
                "required": [
                    "originalPostContent",
                    "fixedPostContent",
                    "Errorsfixed"
                ]
            }
        }
    ]
    )


  result = response.model_dump()

  if Model=='OpenAI':
    UserPrompt2 =f''' ReAnalyze  the Final-error free version obtained in the previous step to ensure :
    1. All the errors are correctly handeled and no error remains
    2. No other changes in the original Posts are made unless EXTREMELY necessary.
    3. Do not hallucinate, Identify the errors correctly.
    If there are any errors missed or unecessary changes are made in the POST CONTENT, Please Correct it and
    and Provide the FINAL POST CONTENT and the ORGINAL POST CONTENT in the Structured output as provided
    '''
    response2 = client.responses.parse(
        model="gpt-4.1",
        temperature=0.5,
        input=[
            {
                "role": "user",
                "content": UserPrompt,
            },
        ],
        text_format=Contentfix,
        previous_response_id=response.id
    )


    data = {
    "originalPostContent": response2.output_parsed.originalPostContent,
    "fixedPostContent": response2.output_parsed.fixedPostContent,
    "Errorsfixed": response2.output_parsed.Errorsfixed
    }

    print(data)

    return data
  else:
    UserPrompt2 =f''' ReAnalyze  the Final-error free version obtained in the previous step to ensure :
    1. All the errors are correctly handeled and no error remains
    2. No other changes in the original Posts are made unless EXTREMELY necessary.

    If there are any errors missed or unecessary changes are made in the POST CONTENT, Please Correct it and
    and Provide the FINAL POST CONTENT and the ORGINAL POST CONTENT in the Structured output as provided
    Here is the Post Content:
    {result['content'][1]['input']['fixedPostContent']}

    Your task is to:
    1. FIRST: Carefully analyze the content for ONLY the specific errors listed below and Correctly identify ALL the errors present in the POST CONTENT
    2. SECOND: List ALL the errors found with their exact location
    3. THIRD: Provide corrected version with MINIMAL changes

    **LIST OF ERRORS **

    ERROR 1.**BANNED WORD /PHRASES**
    Check if any of the BANNED WORD OR PHRASES(Consider their PRESENT, PAST or FUTURE TENSES) ,ARE PRESENT IN THE POST CONTENT:
    **List of  BANNED WORDS:**
    [1. Endows, 2. Swift, 3. Pleasurable, Pleasure, 4. Avail, 5. Outlook, 6. Top-most / topmost, 7. Resplendent, 8. Ardent, 9. Homely, 10. Stride, 11. Supremacy, 12. Endeavor, 13. Unarguably, 14. Fantasies, 15. Apt, 16. Vigorous, 17. Revel, 18. Ever-Ready, 19. Accomplice, 20. Abounding, 21. Revelation, 22. Escapade, 23. Hamper, 24. Embark, 25. Top-Notch, 26. Delight, 27. Cherish, 28. Solace, 29. Venture, 30. Expressed, 31. Fancy, 32. Realm, 33. Narrate, 34. Eager, 35. Impactful, 36. Flaunt, 37. Manifests, 38. Resolve, 39. Superiority, 40. Desires, 41. Advisory, 42. Tale, 43. Strive, 44. Account, 45. Evoke, 46. Indeed, 47. Abide, 48. Thus, 49. Savor, 50. Compiled, 51. Enthralled, 52. Endearing, 53. Awaits, 54. Immerse, 55. Servicing, 56. Surreal, 57. Relish, 58. Readily, 59. Gratifying, 60. Keen, 61. Plethora],
    **List of  of BANNED PHRASES:**
    [1. Running condition, 2. Pour out your heart, 3. Spoiled for choice, 4. Let the curiosity kick in, 5. Has been acknowledged by our customers, 6. Do recollect, 7. Do _____, 8. With an experience, 9. Thinking of shifting?, 10. Commenced our voyage, 11. [Artist] is coming live, 12. Ensure to, 13. Experience holder, 14. Baseball park, 15. Afford us another opportunity, 16. Your anticipations, 17. Key features here]
    Usage of words/phrases that are to be 'sparingly used',"**List of SPARINGLY USED Words to be avoided in content:**[Delight, Cherish, Solace, Venture, Expressed, Fancy, Realm, Narrate, Eager, Impactful, Flaunt, Manifests, Resolve, Superiority, Desires, Advisory, Tale, Strive, Account, Evoke, Indeed, Abide, Thus, Savor, Compiled, Enthralled, Endearing, Awaits, Immerse, Servicing, Surreal, Relish, Readily, Gratifying, Keen, Plethora]**List of SPARINGLY USED Phrases to be avoided in content:**[Beam with pride, Deeply personal, Their own home comfort, Our credential / our greatest credential, A balance in taste, Your __ is our ___, Not many know, It is a lesser-known fact, An astonishing fact, Destination experience, Take out time, diverse vehicular needs, Why not ___, to prevent a recurrence, It will be a delight to hear, We are eagerly waiting to know your story]"

    <CONDITION OF EXCLUSION> : If the BANNED word appears as Proper Noun in the Post Content then it is allowed.DO NOT CHANGE IT. </CONDITION OF EXCLUSION>
    ** ERROR 2. **OVER FORMAL WORDS and PHRASES** **
    Check and REPLACE if any of the OVER FORMAL WORDS/PHRASES (Consider their PRESENT, PAST or FUTURE TENSES) are present in the POST CONTENT:

    "**List of OVER FORMAL WORDS and PHRASES to be avoided in content:**
    **Format of the following dictionary: {{""FORMAL WORD/PHRASE to be avoided"" : ""Simple WORD/PHRASE that can be used instead""}}[{{""Greetings of this nature"": ""I hope you’re doing well"",""I trust this message finds you well"": ""I hope you’re doing well"",""Yours sincerely"": ""Best regards"",""Yours faithfully"": ""Best"",""With the utmost respect"": ""Respectfully"",""Commence"": ""Start"", ""Cease"": ""Stop"", ""Terminate"": ""End"", ""Procure"": ""Get"", ""Ascertain"": ""Find out"", ""Facilitate"": ""Help"", ""Endeavor"": ""Try"", ""Render"": ""Give"", ""Articulate"": ""Say"", ""Refrain"": ""Avoid"",""Commencement"": ""Start"", ""Termination"": ""End"", ""Perusal"": ""Review"", ""Assistance"": ""Help"", ""Inquiry"": ""Question"", ""Documentation"": ""Papers"", ""Remuneration"": ""Pay"", ""Residence"": ""Home"", ""Venue"": ""Place"",""In the event that"": ""If"", ""At this juncture"": ""Now"", ""It is incumbent upon"": ""It is necessary for"", ""As per your request"": ""As you requested"", ""Please be advised that"": ""Please note that"", ""With regard to"": ""About"", ""With reference to"": ""About"", ""Notwithstanding the fact that"": ""Although"", ""In light of the fact that"": ""Because"", ""In the near future"": ""Soon"", ""Subsequent to"": ""After"",""Ample"": ""Plenty"", ""Sufficient"": ""Enough"", ""Optimal"": ""Best"", ""Pertinent"": ""Relevant"", ""Expedient"": ""Useful"", ""Exemplary"": ""Outstanding"", ""Verbatim"": ""Word for word"", ""Therewith"": ""With it"", ""Henceforth"": ""From now on"",t would be greatly appreciated if"": ""Please"", ""I remain at your disposal"": ""Let me know if you need anything"", ""I am writing to apprise you of"": ""I’m letting you know about"", ""Kindly revert at your earliest convenience"": ""Please reply when you can"", ""Permit me to convey my sincerest gratitude"": ""Thank you"", ""Your cooperation in this matter is greatly appreciated"": ""Thanks for your help"", ""In the meantime, I trust you will"": ""For now, I hope you will"",""Heretofore"": ""Until now"", ""Forthwith"": ""Immediately"", ""Aforementioned"": ""Mentioned earlier"", ""Hereby"": ""By this"", ""Hereinafter"": ""Later in this document"", ""In accordance with"": ""Under"", ""Pursuant to"": ""According to"", ""The undersigned"": ""I"", ""Be that as it may"": ""However"",""Disseminate"": ""Share"", ""Elucidate"": ""Explain"", ""Augment"": ""Increase"", ""Rectify"": ""Fix"", ""Apprehend"": ""Understand"", ""Contemplate"": ""Think about"", ""Consummate"": ""Complete"", ""Accord"": ""Give"", ""Exhibit"": ""Show"", ""Surmise"": ""Guess"", ""Undertake"": ""Take on"",""Inasmuch as"": ""Because"", ""In the absence of"": ""Without"", ""For the purpose of"": ""To"", ""At this point in time"": ""Now"", ""In the final analysis"": ""In the end"", ""In due course"": ""Soon"",""Obsequious"": ""Overly eager to please"", ""Inordinate"": ""Excessive"", ""Cumbersome"": ""Awkward"", ""Prevalent"": ""Common"", ""Superfluous"": ""Unnecessary"", ""Prominent"": ""Well-known"", ""Imperative"": ""Necessary"", ""Convoluted"": ""Complicated"",""By virtue of"": ""Because of"", ""In order to"": ""To"", ""In like manner"": ""Similarly"", ""It is with great pleasure that"": ""I’m happy to"", ""As such"": ""Therefore"", ""Under separate cover"": ""In another email"", ""In accordance with your instructions"": ""As you instructed"", ""It is my considered opinion that"": ""I think"", ""Attached herewith"": ""Attached"", ""Owing to the fact that"": ""Because"",""Ab initio"": ""From the start"", ""Mutatis mutandis"": ""With changes"", ""Prima facie"": ""At first glance"", ""Abide by"": ""Follow"", ""In toto"": ""Completely"", ""Deem"": ""Consider"", ""Hereto attached"": ""Attached here"", ""Whereupon"": ""After which"",""Expound upon"": ""Explain"", ""Delve into"": ""Explore"", ""Constitutes"": ""Is"", ""Mitigate"": ""Lessen"", ""Implemented"": ""Used"", ""Enumerate"": ""List"", ""Substantiate"": ""Prove"",""Despite the fact that"": ""Although"", ""Due to the fact that"": ""Because"", ""In the majority of cases"": ""Usually"", ""On account of the fact that"": ""Because"", ""It is evident that"": ""Clearly"", ""At an earlier date"": ""Earlier"", ""During the course of"": ""During"", ""Until such time as"": ""Until""}},**LIST OF FORMAL WORDS**[[Commence,Cease,Procure,Facilitate,Ascertain,Render,Articulate,Endeavor,Refrain,Adorn,Elucidate,Exhibit,Perusal (e.g., ""for your perusal""), Remuneration, Documentation, Endeavor, Termination, Commencement, Inquiry, Residence, Venue, Circumstances, Modifications, Accommodations, Adjectives/Adverbs, Pertinent, Ample, Sufficient, Optimal, Exemplary, Expedient, Prominent, Prevalent, Superfluous, Cumbersome, Verbatim, Therewith, Henceforth,Inasmuch as, Notwithstanding, Pursuant to, At this juncture, In the final analysis, Forthwith, Herewith, Hereby, With regard to, Notwithstanding the fact that, In accordance with,Convoluted, Inordinate, Obsequious, Prodigious, Magnanimous, Serendipitous, Ostentatious, Antiquated, Transcendent, Pervasive,It is incumbent upon, Please be advised, Attached herewith, With the utmost respect, By virtue of, In light of the fact that, As per your request, Permit me to, Pursuant to your inquiry, In due course]]"

    ** ERROR 3.**AWKWARD SENTENCES/PHRASES THAT MAY HARM CUSTOMERS OR ARE LIKELY TO RAISE ESCALATION** **
    Check if any of the AWWARD SENTENCES/PHRASES that may harm customer or are likely to raise escalation are present in the POST CONTENT:
    Awkward sentences/phrases that may harm customer or are likely to raise escalation,"1.Contains any Sentences/Phrases that are unclear or the message conveyed in the sentence could be damaging to the Business.?2.IF BUSINESS NAME mentioned, is it FULL BUSINESS NAME with correct SPELLING?3.Contains any Sentences/Phrases that are likely to harm the Business's Reputation.?"

    ** ERROR 4.USING WRONG WORD OR MIXING UP WORDS WITH DIFFERENT MEANING **
    1.Check if there is Incorrect use of words which might convey negative meaning of the sentence or irrelevant meaning of the sentence with respect to the Business and replace them.
    2.Does the Post content mix up similar-sounding words like Homophones or similar ones.Correctly identify and fix the error.

    ** ERROR 5:Organized in an unclear way/disjointed sentences/sentence fragmentation **

    1.Does the POST CONTENT contain any DISJOINTED sentences?
    2.Does it contain any INCOMPLETE sentences that don't make sense.?
    3.Does it contain are organised is an unclear way?
    4.Is there Lack of clear structure in the sentences of the POST CONTENT?
    5.Is the Flow of any sentence in the POST CONTENT causing confusion.?

    ** ERROR 6: Typos / spelling errors **
    1.Is there any GRAMMAR, TYPOS, SPELLINGS Error Present?
    2.Check if the POST CONTENT DOES NOT Follows U.S ENGLISH verbiage?
    3.CHECK IF THE POST CONTENT has any gibberish words like ""aabaSga"" ,""gjkdhae"" which has no meaning.
    NOTE : Identify BUSINESS NAMES and exclude from any of the above CHECKS.<Exclude from This Check>.Do not consider any Business Related Terms, URL, Hashtags present in the PostContent or Caption for this Check </Exclude from Check>

    ** ERROR 7:Subject-verb agreement errors **
    1.CHECK IF THERE IS ANY Disagreement between the SUBJECT and VERB in all the sentences.
    2.Check if the SUBJECT and VERB in each sentence do not agree with in POV ?

    ** ERROR 8: Missing words **
    1.Check if there are any Missing word(s) in POST CONTENT that are causing incomplete sentence(s).?
    2.Check if the Content flows LOGICALLY without any INTERRUPTIONs or abrupt changes.?

    ** ERROR 9:Missing terminal punctuation**
    To accurately perform this check, execute following step:
    NOTE: {Reasonofflag} and For this error, Postcontent is flagged {Missingtermpunct}
    Allowed list with terminal punctuation [ <PERIOD(.) or COMMA(,) or EXCLAIMATION MARK(!) or QUESTION MARK(?) or SINGLE DASH(-) or Semi colon(;)>]

    ** ERROR 10 :Missing spaces between words/sentences **

    1.Check if there are any Missing spaces between the words or sentences leading to improperly formatted text?
    2.Does not end with "".""or ""!"", or "";""  and is not followed by a space before the next sentence.?
    //Exclude this check on :  1.Brand Related words  2.Hashtags"

    ** ERROR 11:Inclusion of AI copy/instructions **

    1.Check if Any WORDS or PHRASES like ""AI-GENERATED TEXT"" or ""INSTRUCTIONS"" or ""PARTS OF PROMPT"" that are not supposed to be the part of CONTENT are present?


    <CONDITION OF EXCLUSION> : If the SPARINGLY word appears as Proper Noun in the Post Content then it is allowed.DO NOT CHANGE IT. </CONDITION OF EXCLUSION>
    Based on above list of Error.,Identify if and all the errors present in the POST CONTENT correcly and Make Logical,Minimalistic changes in the ORIGINAL POST CONTENT to make it error free.

    **ANALYSIS FORMAT:**
    1. **ERRORS FOUND:** [List specific errors with locations]
    2. **CORRECTED VERSION:** [Provide final version with minimal changes]
    3. **CHANGES MADE:** [Explain each change and why it was necessary]

    **CRITICAL RULES:**
    - Make NO changes if no errors from the above list are found
    - Do not hallucinate, Identify the errors correctly.
    - Do NOT improve or enhance content beyond fixing listed errors
    - Do NOT change words that are acceptable synonyms
    - Do NOT alter brand names, hashtags, or URLs
    - Do NOT change content style, tone,  voice or structure.
    - When in doubt, DO NOT change
    '''
    response2 = client.messages.create(
            model=_handoff_omitted_content(),
            temperature=0.5,
            max_tokens=6000,
            system=SystemPrompt,
            messages=[
                {
                    "role": "user",
                    "content": UserPrompt
                }
            ],
            tools=[
            {
                "type": "custom",
                "name": "Output_Schema",
                "description": "Use This tool to format the Output",
                "input_schema": {
                    "title": "Contentfix",
                    "type": "object",
                    "properties": {
                        "originalPostContent": {
                            "title": "Originalpostcontent",
                            "type": "string",
                            "description": "Provide original Input Post Content as provided to you"
                        },
                        "fixedPostContent": {
                            "title": "Fixedpostcontent",
                            "type": "string",
                            "description": "Provide ONLY the final ,Error free version of the POSTCONTENT."
                        },
                        "Errorsfixed": {
                            "title": "Errorsfixed",
                            "type": "array",
                            "items": {
                                "type": "string"
                            },
                            "description": "Provide the list of all the errors identified and fixed. Return No error if none of the errors are present in the original Post content"
                        }
                    },
                    "required": [
                        "originalPostContent",
                        "fixedPostContent",
                        "Errorsfixed"
                    ]
                }
            }
        ]
        )

  result = response.model_dump()

  data = {
    "originalPostContent": result['content'][1]['input']['originalPostContent'],
    "fixedPostContent": result['content'][1]['input']['fixedPostContent'],
    "Errorsfixed": result['content'][1]['input']['Errorsfixed']
    }

  print(data)
  return data
