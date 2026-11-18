

def _handoff_omitted_content():
    raise NotImplementedError("This branch needs separately approved sanitized content.")


import pandas as pd
import openai
from openai import OpenAI
import json
import os
from pydantic import BaseModel, Field
import concurrent.futures
import openai
import pandas as pd

import traceback 

import os
import ast
import openai
from langchain.chat_models import ChatOpenAI
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.embeddings.openai import OpenAIEmbeddings
from langchain.vectorstores import FAISS
from langchain.document_loaders import TextLoader
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS, Chroma
from langchain.document_loaders import TextLoader
from _handoff_external_08 import get_mongo_client, close_mongo_client
from _handoff_external_09 import get_mysql_client, close_mysql_client
from _handoff_external_04 import ObjectId

from datetime import datetime, date
import re
import time





from typing import Union  
import time
import sys

import pydantic
from pydantic import BaseModel, Field

start_time = time.time()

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
    sql = "UPDATE gbg_openai_keys SET modified_date = %s WHERE api_key = %s AND product_name = 'ContentTools_Reputation_Management' AND server_type = %s"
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
    sql = "SELECT id, api_key, TIMESTAMPDIFF(SECOND, modified_date , '"+ utc_now +"') as timediffs FROM `gbg_openai_keys` WHERE status = 1 and product_name = 'ContentTools_Reputation_Management' AND server_type = %s ORDER BY timediffs DESC limit 1"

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

    db = client["godaddy_project"]  
    collection = db[
        "llm_msp_logs"
    ]  
    data["cr_datetime"] = datetime.utcnow()
    data["cr_timestamp"] = int(time.time())
    data["_id"] = ObjectId()
    data["env"] = "Staging"  


    result = collection.insert_one(data)


    print(f"Inserted document ID: {result.inserted_id}", flush=True)


    close_mongo_client(client)
    return result.inserted_id



from typing import Union  


keyRow = getKey()
os.environ["OPENAI_API_KEY"] = keyRow["api_key"]
openai.api_key = os.environ["OPENAI_API_KEY"]




class NewBrandKitFields(BaseModel):
    LongDescription: str = Field(
        alias="Long Description", description="Long Description upto 400 characters"
    )
    POV: str = Field(alias="Point of View")
    Image_Recommendations: list[str] = Field(alias="Image Recommendations")


class BrandKitFields(BaseModel):
    LongDescription: str = Field(
        alias="Long Description", description="Long Description upto 400 characters"
    )
    POV: str = Field(alias="Point of View")
    Image_Recommendations: list[str] = Field(alias="Image Recommendations")


def Brand_Kit_new_field_generation_infused(
    StratDoc, PostConsultationInputs, WelcomeCall, WebsiteSummary
):
    try:

        System_Message = f""" <ROLE>You are an Expert in drafting Accurate and Useful business information. You will be provided Post Consulatation inputs provided by the Business which must be used to gather the following 3 fields:
        1. Long Description
        2. Point of View
        3. Image Recommendations
        </ROLE>
        <TASK>
        Your Task is to Read, Understand and Assess the  Post Consulatation inputs to extract relevant information about the business and generate Long Description, Point of View and Image Recommendations as a part of BrandGuide .
        1. Long Description :Ensure that Long description should be upto 400 characters.
            // Add business Name.
            // Check for grammatical errors.
            // Create this in lines of how a facebook About us should be in the same POV selected for the business.
            // The Detailed Business Description should be unique and not just a restatement of the Short Business Description.
            // In instances of conflicting information, consider the value as stated in the Welcome call to be the definitive value.
            // Do not use "welcome"
            2. Point of View: Provide Point of View based on How Do You Refer Your Business.
            // It will be between: We/Our/Us, I/Me/Myself or They/them
            3. Image Recommendation:  Give me A LIST OF ATLEAST 5 recommendations for building image library for this business. This image can be used for any of their marketing activities including promoting this business on social media. Each recommendation should be described in four to five sentences so as to make it easy to build creatives.


        </TASK>
        <Information>
        Post Consultation Inputs:
        {PostConsultationInputs}
        Welcome Call:
        {WelcomeCall}
        Website Summary:
        {WebsiteSummary}
        Strategy Doc:
        {StratDoc}
        </Information>
        <Ultimate Instructions>
        1.The Post Consultation Inputs can contain irrelevant information, Comments,entries which might make no sense for generating the necessary fields, Hence Ignore them.
        2.Image Recommendation:  Give me A LIST OF ATLEAST 5 recommendations for building image library for this business. This image can be used for any of their marketing activities including promoting this business on social media. Each recommendation should be described in four to five sentences so as to make it easy to build creatives.
        3.Specifically Search if Post Consultation Inputs contains any reference to POV , if not, provide from WelcomeCall or Website Summary. If POV field is still not identified, Then provide as empty string
        4.If no field related to Long Description of the business is present in the Post Consultation Inputs, provide from WelcomeCall or Website Summary
        5. Ensure that Long description should be upto 400 characters.
            // Add business Name.
            // Check for grammatical errors.
            // Create this in lines of how a facebook About us should be in the same POV selected for the business.
            // The Detailed Business Description should be unique and not just a restatement of the Short Business Description.
            // In instances of conflicting information, consider the value as stated in the Welcome call to be the definitive value.
            // Do not use "welcome"
        6.  6. Point of View: Provide Point of View based on How Do You Refer Your Business.
            // It will be between: We/Our/Us, I/Me/Myself or They/them
        </Ultimate Instructions>
            """
        User_Message = _handoff_omitted_content()


        completion = openai.beta.chat.completions.parse(
            model="gpt-4.1",
            temperature=0.8,
            messages=[
                {"role": "system", "content": System_Message},
                {"role": "user", "content": User_Message},
            ],
            response_format=NewBrandKitFields,
        )

        update_record_with_utc_datetime2(openai.api_key)
        insertLogs = {};
        insertLogs["api_key"] = openai.api_key
        insertLogs["type"] = "infused"  
        insertLogs["System_Message"] = System_Message
        insertLogs["User_Message"] = User_Message
        insertLogs["response"] = completion.choices[0].message.content
        insertLogData(insertLogs)

        generated_text = completion.choices[0].message.content
        generated_json = json.loads(generated_text)


        print(generated_json)


        BrandGuide = {
            "Short Business Description": StratDoc["Short description"],
            "Long Description": generated_json["Long Description"],
            "Area of Focus": StratDoc["Area of focus"],
            "Website Font": StratDoc["Typography"]["Used on website font"][
                "Website body font"
            ],
            "Recommended Font": StratDoc["Typography"]["Recommended font"][
                "Recommended body font"
            ],
            "Website Colors": StratDoc["Brand colors"]["Used on website colors"],
            "Recommended Colors": StratDoc["Brand colors"]["Recommended colors"],
            "Point of View": generated_json["Point of View"],
            "Voice": StratDoc["Voice"],
            "Brand Personality Traits": StratDoc["Brand attributes"],
            "Hashtags": {
                "Primary hashtags": StratDoc["Primary hashtags"],
                "Branded hashtags": StratDoc["Branded hashtags"],
                "Event-specific hashtags": StratDoc["Event-specific hashtags"],
            },
            "Image Recommendation": generated_json["Image Recommendations"],
        }

        return BrandGuide

    except Exception as e:
        print("router", flush=True)
        traceback.print_exc() 
        print(e, flush=True)
        return "Error:", str(e)


def StratDocRevisionModel(PostConsultationInputs, StratDoc):
    try:
        from openai import OpenAI

        client = OpenAI()
        System_Prompt = f"""You are an AI assistant skilled in strategy and business document editing. When provided with a "Strategy Document" in a structured format and "Post consultation notes" containing client feedback (such as comments, requests, specific edits, or reviews), your primary task is to make relevant edits only in the specific and related sections of the document as indicated by the feedback. You should not change or rewrite any other unrelated part of the document unless directly requested by the consultation notes. If feedback is ambiguous, make only minimal changes necessary, clearly focus on the stated areas, and do not alter unrelated content. Return the updated Strategy Document in the original structure, showing only the necessary modifications as requested.
    Ensure Sectionwise guidelines are not breached:
    Note: Section may or maynot be present in the Strategy Document Report input
    1.** Situation Analysis**
    Guidelines:
      Strictly separate Facebook, Instagram, and Google My Business with their stats/URLs; do not merge or omit any platform details if required in output.
      Always provide correct numerical values for follower counts, post counts, reviews, ratings, and URLs; do NOT estimate or generalize.
      "Observations" must include:
        *Posting Schedule line for both Facebook/Instagram and a GMB status note ("claimed or not"); NO explanations or extra info.
        *Hashtags comment with specific types and quality, giving an example (maximum 100 characters, do not exceed).
        *Do not add analysis, context, or unnecessary text outside formatting (no welcoming, summarizing, or closing statements).
        *Only include this section if required by the scenario rules based on post/follower/review counts.
    2.** Post Analysis **
    Guidelines:
      Provide both "Text" and "Image" subsections. Each has "Good" and "Improvements" lists.
      Each list ("Good"/"Improvements" under Text/Image) must have exactly 3 bullet points.
      Each bullet:
        *Has a heading, followed by a colon and an explanation.
        *Explanation MUST be 120-140 characters.
        *Do not exceed or fall under the point or character requirements. No extra or missing points allowed.
        *This section should only be present when Facebook/Instagram have more than 10 posts and 10 followers, per output rules.
    3.** Customer Voice Analysis (for Google Reviews)**:
    Guidelines:
      Answer the four specified questions exactly as listed in the template; do not add/remove questions.
      Each question MUST have exactly 3 points.
      Each bullet/point MUST be 100-115 characters.
      No actual customer reviews should be quoted or included; synthesize insights in your own wording.
      Only include if GMB has at least 5 reviews, following the scenario output requirements.
    4.** Format and Output Compliance**
    Guidelines:
      Output only the required sections based on Facebook/Instagram and GMB thresholds:
        *All three if thresholds met (see your rules above).
        *Only Situation and Post Analysis, or Situation and Customer Voice Analysis, per the rules.
        *Do not add any explanation or summary at the end or between sections.
        *Strictly follow all output order, headings, and structure as shown; no rearrangement or extraneous formatting.
        *Where the template says to "not add explanation" or restrict content, absolutely respect this (especially for hashtags, schedules, etc.).
    5. Character, Point, and Content Integrity
    Guidelines:
      *Strict character counts for each bullet as specified: do not understate or over-write.
      *Never add more or fewer points than requested in each list or answer.
      *All analysis and writing must be objective and concise, offering meaningful and section-appropriate insights only.
      *Do not deviate by adding contextual information, creative flourishes, conclusions, or personal advice.

    """
        User_Prompt = f"""<Inputs>You will be given:
      1. A “Strategy Document” in structured format (for example, with section headers/fields)
      2. “Post consultation notes” containing feedback or edit requests after the client reviewed the Strategy Document
      </Inputs>
      <Task>
      Your task:Carefully review the Post consultation notes. Identify specific comments or requests for changes, and edit relevant sections of the Strategy Document accordingly. Make changes only to sections that are explicitly referenced or implied in the feedback, and keep all other sections exactly as they are. Return the revised Strategy Document in its full original format.
      </Task>
      Here is the information:
      Strategy Document:
      {StratDoc}
      Post consultation notes:
      {PostConsultationInputs}


      <Instructions>
      1.Edit Only Relevant Sections:Make changes only in the sections of the Strategy Document that are referenced or implied by the Post consultation notes.
      2.Regenerate Related content: Edit the other related part of the Content so that they aline with the required changes.For Eg: Changes in Target Audience should be reflected in the AREA OF FOCUS etc, Changes in POV should be reflected in ALL THE CONTENT etc.
      3.Adhere to Specific Client Requests:When the client provides precise corrections (e.g., terminology updates, list additions, typo fixes), implement those changes exactly as stated.
      4.Address Ambiguous Feedback Cautiously:If feedback is vague or lacks specifics (e.g., “the tone feels too corporate”), make minimal, thoughtful adjustments in the most relevant section, without overhauling unrelated content.
      5.Retain Original Document Structure:Ensure the format, headers, and section order of the Strategy Document remain unchanged, except where modification is required by the notes.
      6.Retain original Word count: While editing, make sure to not alter the original word/character count.
      5.Highlight or Enhance as Instructed:If the notes request making a section more prominent (e.g., “pop-up events felt buried”), reformat or reposition only that section as needed.
      6.Clarify or Expand as Requested:Where the client asks for clarification or added details (e.g., specifying cities in “Service areas,” extra usage details for photos), update only the specified fields to reflect the new information.
      7.Correct Errors/Fix Typos:If typos or factual errors (like misspelled locations or incorrect business categories) are identified, correct only those in the specified sections.
      8.Incorporate Tone or Personality Adjustments:When asked to revise sections for tone (e.g., to add warmth, fun, or brand personality), apply the new style only to the mentioned section(s) or content type(s).
      9.Integrate New Data or Keywords:If feedback includes requests to add new keywords, trends, or demographic details, update only the targeted lists or segments.
      10.If user flags any incorrect usage of information in the document, Remove that information and provide an empty string in it's place or reframe the content to avoid that usage.
      </Instructions>
      """
        completion = openai.beta.chat.completions.parse(
            model="gpt-4.1",
            temperature=0.8,
            messages=[
                {"role": "system", "content": System_Prompt},
                {"role": "user", "content": User_Prompt},
            ],
        )

        update_record_with_utc_datetime2(openai.api_key)
        insertLogs = {};
        insertLogs["api_key"] = openai.api_key
        insertLogs["type"] = "starategy_doc_revision"  
        insertLogs["System_Prompt"] = System_Prompt
        insertLogs["User_Prompt"] = User_Prompt
        insertLogs["response"] = completion.choices[0].message.content
        insertLogData(insertLogs)
        final_generated_text = completion.choices[0].message.content

        return final_generated_text

    except Exception as e:
        print("router", flush=True)
        traceback.print_exc() 
        print(e, flush=True)
        return "Error:", str(e)


def Brand_Kit(PostConsultationInputs, WelcomeCall, WebsiteSummary):
    try:
        System_Message = f""" <ROLE>You are an Expert in drafting Accurate and Useful business information. You will be provided Post Consulatation inputs provided by the Business which must be used to gather the following 3 fields:
      1. Long Description
      2. Point of View
      3. Image Recommendations
      </ROLE>
      <TASK>
      Your Task is to Read, Understand and Assess the  Post Consulatation inputs to extract relevant information about the business and generate Long Description, Point of View and Image Recommendations as a part of BrandGuide .
      1. Long Description :Ensure that Long description should be upto 400 characters.
          // Add business Name.
          // Check for grammatical errors.
          // Create this in lines of how a facebook About us should be in the same POV selected for the business.
          // The Detailed Business Description should be unique and not just a restatement of the Short Business Description.
          // In instances of conflicting information, consider the value as stated in the Welcome call to be the definitive value.
          // Do not use "welcome"
          2. Point of View: Provide Point of View based on How Do You Refer Your Business.
          // It will be between: We/Our/Us, I/Me/Myself or They/them
          3. Image Recommendation:  Give me A LIST OF ATLEAST 5 recommendations for building image library for this business. This image can be used for any of their marketing activities including promoting this business on social media. Each recommendation should be described in four to five sentences so as to make it easy to build creatives.


      </TASK>
      <Information>
      Post Consultation Inputs:
      {PostConsultationInputs}
      Welcome Call:
      {WelcomeCall}
      Website Summary:
      {WebsiteSummary}
      </Information>
      <Ultimate Instructions>
      1.The Post Consultation Inputs can contain irrelevant information, Comments,entries which might make no sense for generating the necessary fields, Hence Ignore them.
      2.Image Recommendation:  Give me A LIST OF ATLEAST 5 recommendations for building image library for this business. This image can be used for any of their marketing activities including promoting this business on social media. Each recommendation should be described in four to five sentences so as to make it easy to build creatives.
      3.Specifically Search if Post Consultation Inputs contains any reference to POV , if not, provide from WelcomeCall or Website Summary. If POV field is still not identified, Then provide as empty string
      4.If no field related to Long Description of the business is present in the Post Consultation Inputs, provide from WelcomeCall or Website Summary
      5. Ensure that Long description should be upto 400 characters.
          // Add business Name.
          // Check for grammatical errors.
          // Create this in lines of how a facebook About us should be in the same POV selected for the business.
          // The Detailed Business Description should be unique and not just a restatement of the Short Business Description.
          // In instances of conflicting information, consider the value as stated in the Welcome call to be the definitive value.
          // Do not use "welcome"
      6.  6. Point of View: Provide Point of View based on How Do You Refer Your Business.
          // It will be between: We/Our/Us, I/Me/Myself or They/them
      </Ultimate Instructions>
          """
        User_Message = _handoff_omitted_content()


        completion = openai.beta.chat.completions.parse(
            model="gpt-4.1",
            temperature=0.8,
            messages=[
                {"role": "system", "content": System_Message},
                {"role": "user", "content": User_Message},
            ],
            response_format=BrandKitFields,
        )

        insertLogs = {};
        insertLogs["api_key"] = openai.api_key
        insertLogs["type"] = "brand_kit"  
        insertLogs["User_Message"] = User_Message
        insertLogs["System_Message"] = System_Message
        insertLogs["response"] = completion.choices[0].message.content
        insertLogData(insertLogs)
        final_generated_text = completion.choices[0].message.content

        return final_generated_text

    except Exception as e:
        print("router", flush=True)
        traceback.print_exc() 
        print(e, flush=True)
        return "Error:", str(e)


def Brand_Kit_new_field_generation(
    StratDoc, PostConsultationInputs, WelcomeCall, WebsiteSummary
):
    try:
        System_Message = f""" <ROLE>You are an Expert in drafting Accurate and Useful business information. You will be provided Post Consulatation inputs provided by the Business which must be used to gather the following 3 fields:
      1. Long Description
      2. Point of View
      3. Image Recommendations
      </ROLE>
      <TASK>
      Your Task is to Read, Understand and Assess the  Post Consulatation inputs to extract relevant information about the business and generate Long Description, Point of View and Image Recommendations as a part of BrandGuide .
      1. Long Description :Ensure that Long description should be upto 400 characters.
      // Add business Name.
      // Check for grammatical errors.
      // Create this in lines of how a facebook About us should be in the same POV selected for the business.
      // The Detailed Business Description should be unique and not just a restatement of the Short Business Description.
      // In instances of conflicting information, consider the value as stated in the Welcome call to be the definitive value.
      // Do not use "welcome"
      2. Point of View: Provide Point of View based on How Do You Refer Your Business.
      // It will be between: We/Our/Us, I/Me/Myself or They/them
      3. Image Recommendation:  Give me A LIST OF ATLEAST 5 recommendations for building image library for this business. This image can be used for any of their marketing activities including promoting this business on social media. Each recommendation should be described in four to five sentences so as to make it easy to build creatives.


      </TASK>
      <Information>
      Post Consultation Inputs:
      {PostConsultationInputs}
      Welcome Call:
      {WelcomeCall}
      Website Summary:
      {WebsiteSummary}
      Strategy Doc:
      {StratDoc}
      </Information>
      <Ultimate Instructions>
      1.The Post Consultation Inputs can contain irrelevant information, Comments,entries which might make no sense for generating the necessary fields, Hence Ignore them.
      2.Image Recommendation:  Give me A LIST OF ATLEAST 5 recommendations for building image library for this business. This image can be used for any of their marketing activities including promoting this business on social media. Each recommendation should be described in four to five sentences so as to make it easy to build creatives.
      3.Specifically Search if Post Consultation Inputs contains any reference to POV , if not, provide from WelcomeCall or Website Summary. If POV field is still not identified, Then provide as empty string
      4.If no field related to Long Description of the business is present in the Post Consultation Inputs, provide from WelcomeCall or Website Summary
      5. Ensure that Long description should be upto 400 characters.
          // Add business Name.
          // Check for grammatical errors.
          // Create this in lines of how a facebook About us should be in the same POV selected for the business.
          // The Detailed Business Description should be unique and not just a restatement of the Short Business Description.
          // In instances of conflicting information, consider the value as stated in the Welcome call to be the definitive value.
          // Do not use "welcome"
      6.  6. Point of View: Provide Point of View based on How Do You Refer Your Business.
          // It will be between: We/Our/Us, I/Me/Myself or They/them
      </Ultimate Instructions>
      """

        User_Message = _handoff_omitted_content()


        completion = openai.beta.chat.completions.parse(
            model="gpt-4.1",
            temperature=0.8,
            messages=[
                {"role": "system", "content": System_Message},
                {"role": "user", "content": User_Message},
            ],
            response_format=NewBrandKitFields,
        )

        insertLogs = {};
        insertLogs["api_key"] = openai.api_key
        insertLogs["type"] = "customer_requirements"  
        insertLogs["User_Message"] = User_Message
        insertLogs["System_Message"] = System_Message
        insertLogs["response"] = completion.choices[0].message.content
        insertLogData(insertLogs)

        final_generated_text = completion.choices[0].message.content

        return final_generated_text

    except Exception as e:
        print("router", flush=True)
        traceback.print_exc() 
        print(e, flush=True)
        return "Error:", str(e)


def generate_brand_guide_with_revision(
    PostConsultationInputs, StratDoc, WelcomeCall, WebsiteSummary
):

  try:

      MSPDoc = ast.literal_eval(StratDocRevisionModel(PostConsultationInputs, StratDoc))


      NewGeneratedFields = ast.literal_eval(
          Brand_Kit_new_field_generation(
              MSPDoc, PostConsultationInputs, WelcomeCall, WebsiteSummary
          )
      )


      BrandGuide = {
          "Short Business Description": MSPDoc["Short description"],
          "Long Description": NewGeneratedFields["Long Description"],
          "Area of Focus": MSPDoc["Area of focus"],
          "Website Font": MSPDoc["Typography"]["Used on website font"][
              "Website body font"
          ],
          "Recommended Font": MSPDoc["Typography"]["Recommended font"][
              "Recommended body font"
          ],
          "Website Colors": MSPDoc["Brand colors"]["Used on website colors"],
          "Recommended Colors": MSPDoc["Brand colors"]["Recommended colors"],
          "Point of View": NewGeneratedFields["Point of View"],
          "Voice": MSPDoc["Voice"],
          "Brand Personality Traits": MSPDoc["Brand attributes"],
          "Hashtags": {
              "Primary hashtags": MSPDoc["Primary hashtags"],
              "Branded hashtags": MSPDoc["Branded hashtags"],
              "Event-specific hashtags": MSPDoc["Event-specific hashtags"],
          },
          "Image Recommendation": NewGeneratedFields["Image Recommendations"],
      }

      return BrandGuide

  except Exception as e:
      print("router", flush=True)
      print(e, flush=True)
      return "Error:", str(e)
