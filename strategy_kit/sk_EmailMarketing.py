

def _handoff_omitted_content():
    raise NotImplementedError("This branch needs separately approved sanitized content.")



from datetime import datetime, timedelta

from openai import OpenAI
from pydantic import BaseModel, Field

from typing import Any, Dict, Optional, Type, List, Union
import string
import os
import openai
import math
from datetime import datetime, timedelta
import json
import re
from pydantic import BaseModel, Field, ValidationError
from openai import OpenAI
import pandas as pd
import requests
import zipfile
import io
import ast
from datetime import date
import csv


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
    sql = "UPDATE gbg_openai_keys SET modified_date = %s WHERE api_key = %s AND product_name = 'ContentTools_Email_Marketing' "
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
        + "') as timediffs FROM `gbg_openai_keys` WHERE status = 1 and product_name = 'ContentTools_Email_Marketing' ORDER BY timediffs DESC limit 1"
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






class Email(BaseModel):
    Logo: str = Field(alias="Logo")
    Subject_line: str = Field(alias="Subject_line")
    Email_body: str = Field(alias="Email_body")
    CTA_sentence: str = Field(alias="CTA_sentence")
    CTA: str = Field(alias="CTA")
    Website_sentence: str = Field(alias="Website_sentence")
    Website: str = Field(alias="Website")
    Social_media_urls: str = Field(alias="Social_media_urls")
    Body_images: str = Field(alias="Body_images")

    class Config:
        populate_by_name = True





def pydantic_json_schema(model_cls: Type[BaseModel]) -> Dict[str, Any]:
    if hasattr(model_cls, "model_json_schema"):  
        return model_cls.model_json_schema()
    return model_cls.schema()  


def pydantic_validate_obj(model_cls: Type[BaseModel], obj: Any) -> BaseModel:
    if hasattr(model_cls, "model_validate"):  
        return model_cls.model_validate(obj)
    return model_cls.parse_obj(obj)  


def pydantic_dump_alias(model_obj: BaseModel) -> Dict[str, Any]:
    if hasattr(model_obj, "model_dump"):  
        return model_obj.model_dump(by_alias=True)
    return model_obj.dict(by_alias=True)  





class BaseProvider:
    def generate_structured(self, *, prompt: str, schema_model: Type[BaseModel], model: str,
                            temperature: float, max_tokens: int) -> BaseModel:
        raise NotImplementedError

    def generate_text(self, *, prompt: str, model: str, temperature: float, max_tokens: int) -> str:
        raise NotImplementedError


class OpenAIProvider(BaseProvider):
    def __init__(self, api_key: str):

        from openai import OpenAI
        self.client = OpenAI(api_key=api_key)

    def generate_structured(self, *, prompt: str, schema_model: Type[BaseModel], model: str,
                            temperature: float, max_tokens: int) -> BaseModel:
        completion = self.client.beta.chat.completions.parse(
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}],
            response_format=schema_model
        )
        return completion.choices[0].message.parsed

    def generate_text(self, *, prompt: str, model: str, temperature: float, max_tokens: int) -> str:
        completion = self.client.chat.completions.create(
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}],
        )
        return completion.choices[0].message.content or ""


class AnthropicProvider(BaseProvider):
    """
    Uses tool-schema forcing to get structured JSON arguments.
    """
    def __init__(self, api_key: str):
        from anthropic import Anthropic
        self.client = Anthropic(api_key=api_key)

    def generate_structured(self, *, prompt: str, schema_model: Type[BaseModel], model: str,
                            temperature: float, max_tokens: int) -> BaseModel:
        schema = pydantic_json_schema(schema_model)

        tools = [{
            "name": "emit_email_json",
            "description": "Return the final email payload as JSON arguments matching the schema exactly.",
            "input_schema": schema,
        }]

        resp = self.client.messages.create(
            model=model,
            max_tokens=max_tokens,
            temperature=temperature,
            tools=tools,
            tool_choice={"type": "tool", "name": "emit_email_json"},
            messages=[{"role": "user", "content": prompt}],
        )


        tool_blocks = [b for b in resp.content if getattr(b, "type", None) == "tool_use"]
        if tool_blocks:
            obj = tool_blocks[0].input
            return pydantic_validate_obj(schema_model, obj)


        text_out = "".join(b.text for b in resp.content if getattr(b, "type", None) == "text")
        obj = json.loads(text_out)
        return pydantic_validate_obj(schema_model, obj)

    def generate_text(self, *, prompt: str, model: str, temperature: float, max_tokens: int) -> str:
        resp = self.client.messages.create(
            model=model,
            max_tokens=max_tokens,
            temperature=temperature,
            messages=[{"role": "user", "content": prompt}],
        )
        return "".join(b.text for b in resp.content if getattr(b, "type", None) == "text")



import re
import json
from typing import Any, Dict

def _strip_code_fences(s: str) -> str:
    s = s.strip()

    s = re.sub(r"^\s*```(?:json)?\s*", "", s, flags=re.IGNORECASE)
    s = re.sub(r"\s*```\s*$", "", s)
    return s.strip()

def _extract_first_json_object(s: str) -> str:
    s = s.strip()
    start = s.find("{")
    end = s.rfind("}")
    if start != -1 and end != -1 and end > start:
        return s[start:end + 1]
    return s

def _escape_control_chars_inside_json_strings(s: str) -> str:
    """
    Fix invalid JSON where the model placed literal newline/tab characters inside quoted strings.
    Converts them to \\n, \\r, \\t *only when inside a string*.
    """
    out = []
    in_str = False
    esc = False

    for ch in s:
        if in_str:
            if esc:
                out.append(ch)
                esc = False
                continue

            if ch == "\\":
                out.append(ch)
                esc = True
                continue

            if ch == '"':
                out.append(ch)
                in_str = False
                continue

            if ch == "\n":
                out.append("\\n")
                continue
            if ch == "\r":
                out.append("\\r")
                continue
            if ch == "\t":
                out.append("\\t")
                continue

            out.append(ch)
        else:
            out.append(ch)
            if ch == '"':
                in_str = True

    return "".join(out)

def safe_json_loads_llm(s: str) -> Dict[str, Any]:
    s = _strip_code_fences(s)
    s = _extract_first_json_object(s)

    try:
        return json.loads(s)
    except json.JSONDecodeError:

        s2 = _escape_control_chars_inside_json_strings(s)
        return json.loads(s2)

class GeminiProvider(BaseProvider):
    """
    Uses response_json_schema + response_mime_type=application/json.
    """
    def __init__(self, api_key: str):
        from google import genai
        self.client = genai.Client(api_key=api_key)

    def generate_structured(self, *, prompt: str, schema_model: Type[BaseModel], model: str,
                            temperature: float, max_tokens: int) -> BaseModel:
        schema = pydantic_json_schema(schema_model)

        def _call(p: str):
            return self.client.models.generate_content(
                model=model,
                contents=p,
                config={
                    "temperature": temperature,
                    "max_output_tokens": max_tokens,
                    "response_mime_type": "application/json",
                    "response_json_schema": schema,
                },
            )

        resp = _call(prompt)
        raw = resp.text or ""


        try:
            obj = safe_json_loads_llm(raw)
            return pydantic_validate_obj(schema_model, obj)
        except Exception:

            repair_prompt = (
                "Re-output the content below as STRICT, VALID JSON ONLY (no commentary, no markdown).\n"
                "Rules:\n"
                "- Output MUST be a single JSON object that matches the schema exactly.\n"
                "- Do NOT include code fences.\n"
                "- IMPORTANT: inside JSON string values, represent line breaks as \\n (two characters), "
                "do not include literal newlines.\n"
                "- Ensure all quotes inside strings are escaped properly.\n\n"
                "INVALID/UNPARSABLE CONTENT TO FIX:\n"
                f"{raw}"
            )

            resp2 = _call(repair_prompt)
            raw2 = resp2.text or ""

            obj2 = safe_json_loads_llm(raw2)
            return pydantic_validate_obj(schema_model, obj2)

    def generate_text(self, *, prompt: str, model: str, temperature: float, max_tokens: int) -> str:
        resp = self.client.models.generate_content(
            model=model,
            contents=prompt,
            config={
                "temperature": temperature,
                "max_output_tokens": max_tokens,
            },
        )
        return resp.text or ""


def get_provider(provider: str, api_key: str) -> BaseProvider:
    p = provider.lower().strip()
    if p == "openai":
        return OpenAIProvider(api_key)




    raise ValueError("provider must be one of: openai, anthropic, gemini")





class EmailMarketingModel:
    @staticmethod
    def Email_marketing(
        json_data: Dict[str, Any],
        provider: str = "openai",
        model: Optional[str] = "gpt-4.1",
        temperature: float = 1.0,
        max_tokens: int = 8126,
        max_retries: int = 3,
        retry_sleep_seconds: float = 1.5,
    ) -> Optional[str]:
        """
        Generate marketing email from JSON data using OpenAI/Anthropic/Gemini.

        NOTE: To keep schema-consistent structured output, the prompt expects a SINGLE JSON OBJECT
        matching Email schema (not a list).
        """

        keyRow = getKey()
        os.environ["OPENAI_API_KEY"] = keyRow["api_key"]
        openai.api_key = os.environ["OPENAI_API_KEY"]
        update_record_with_utc_datetime2(openai.api_key)

        llm = get_provider(provider, keyRow["api_key"])



        if model is None:
            if provider.lower() == "openai":
                model = "gpt-4.1"




            else:
                raise ValueError("Unsupported provider")

        data = json_data


        website_content = data.get("website_content", "")
        brand_guide = data.get("brand_guide", {})  
        requirement = data.get("description", "")
        logo = data.get("logo_image", {})
        business_name = data.get("business_name", "")
        website_URL = data.get("business_website_url", "")
        colors = data.get("color_bg", "")
        fonts = data.get("font_bg", "")



        if (not brand_guide) and isinstance(data.get("Strategy_kit", None), dict):
            brand_guide = data["Strategy_kit"]


        if isinstance(brand_guide, dict):
            brand_guide_str = json.dumps(brand_guide, indent=2, ensure_ascii=False)
        else:
            brand_guide_str = str(brand_guide)


        if isinstance(logo, dict):
            logo_str = json.dumps(logo, ensure_ascii=False) if logo else ""
        else:
            logo_str = str(logo)


        input_date = datetime.today().date().strftime("%Y-%m-%d")
        input_datetime = datetime.strptime(input_date, "%Y-%m-%d")
        result_datetime = input_datetime + timedelta(days=28)
        input_month = input_datetime.strftime("%B")
        result_month = result_datetime.strftime("%B")
        input_year = input_datetime.strftime("%Y")
        result_year = result_datetime.strftime("%Y")

        if input_month == result_month:
            result_month = result_month + result_year
        else:
            result_month = input_month + input_year + "," + result_month + result_year


        template = (
            """//This email will be sent out in the month of """ + result_month + _handoff_omitted_content()
        )

        final_prompt = (
            """ Strictly generate an email using the point of view (POV) provided in the Brand guidelines.
        Extract the relevant POV mentioned and strictly use it as the perspective for crafting the email. For example - I/Me/My, We/Our/Us, They/Them. Ensure that the generated email aligns with the business's unique voice and point of view.
        //Draft emails in American English at the high school level.
        //Emails should strictly follows the provided **Requirements**.
        //Make it at least more than 1000 words for each email body generated
        //The email should convey a warm greeting or wish. Do not create an event on your own.
        //The email should be engaging, conversational, and free from jargon or overly formal language.
        //The email body content should be strictly more than 1000 words.
        //Do not include Hashtags
        //Check the length of each email and make sure each email has more than 1000 words
        //The SUBJECT LINE should strictly be in **Title Case**, ending with appropriate punctuations.
        //If there is a promotion or offer then the subject line should include that.
        //Strictly use the content provided, Do not add anything on your own, else you will be PENALIZED.
        //Follow the Implementation Guidelines given below."""
            + "\n" + "Ask: " + "\n"
            + "Business Name: " + str(business_name) + "\n"
            + "LOGO: " + str(logo_str) + "\n"
            + "Requirements: " + str(requirement) + "\n"
            + "Website content: " + str(website_content) + "\n"
            + "Website_URL: " + str(website_URL) + "\n"
            + "Brand Guidelines:" + "\n" + str(brand_guide_str) + "\n"
            + "Color: " + str(colors) + "\n"
            + "Fonts: " + str(fonts) + "\n"
            + template
        )

        last_err: Optional[Exception] = None

        for attempt in range(1, max_retries + 1):
            try:

                draft = llm.generate_structured(
                    prompt=final_prompt,
                    schema_model=Email,
                    model=model,
                    temperature=temperature,
                    max_tokens=max_tokens,
                )


                refinement_prompt = (
                    "Email Marketing Instructions:" + "\n"
                    + str(requirement) + "\n"
                    + json.dumps(pydantic_dump_alias(draft), ensure_ascii=False, indent=2)
                    + _handoff_omitted_content()
                )

                refined = llm.generate_structured(
                    prompt=refinement_prompt,
                    schema_model=Email,
                    model=model,
                    temperature=temperature,
                    max_tokens=max_tokens,
                )

                email_dict = pydantic_dump_alias(refined)
                return json.dumps(email_dict, indent=2, ensure_ascii=False)

            except (ValidationError, ValueError, json.JSONDecodeError, Exception) as e:
                last_err = e
                if attempt < max_retries:
                    time.sleep(retry_sleep_seconds * attempt)
                else:
                    print(f"Max retries reached. Unable to generate valid output. Last error: {type(last_err).__name__}: {last_err}")
                    return None

    @staticmethod
    def check_grammar_email(
        generated_email: str,
        api_key: str,
        provider: str = "openai",
        model: Optional[str] = None,
        temperature: float = 0.1,
        max_tokens: int = 10000,
        max_retries: int = 3,
        retry_sleep_seconds: float = 1.5,
    ) -> Optional[str]:
        llm = get_provider(provider, api_key)

        if model is None:
            if provider.lower() == "openai":
                model = "gpt-4.1"




            else:
                raise ValueError("Unsupported provider")

        negative_words_check = _handoff_omitted_content()

        grammar_check = '''
            Check the provided EMAIL CONTENT for grammatical errors, typos, and spelling mistakes according to American English. If you find any such ERRORS, rectify them ONLY while NOT MODIFYING the rest of the content. Strictly, if you DO NOT find any ERRORS, just give the EMAIL CONTENT AS IT IS without making any CHANGE.

            // Do not add anything on your own.
            // **Ultimate Rule:** Strictly Do Not change the **POINT OF VIEW**. It should be consistent throughout the EMAIL CONTENT.
            // The content should be for a broad U.S. audience and follow AP style English.
            // Make sure **business name should be unchanged**.
            // Do not include hashtags.
            // If there are no changes, strictly give the EMAIL CONTENT as it is.

            **```Output should STRICTLY be in the same Format as given```**
            // Your response should include json as it appear in the input and strictly avoid using code block markers like ```json or ``` in the output.
            // **Output guideline**: Please avoid using code block markers like ```json or ``` in the output.

            ## EMAIL CONTENT:
            '''

        last_err: Optional[Exception] = None
        for attempt in range(1, max_retries + 1):
            try:
                corrected_content = llm.generate_text(
                    prompt=negative_words_check,
                    model=model,
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
                final_content = llm.generate_text(
                    prompt=grammar_check + "\n" + corrected_content,
                    model=model,
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
                return final_content
            except Exception as e:
                last_err = e
                if attempt < max_retries:
                    time.sleep(retry_sleep_seconds * attempt)
                else:
                    print(f"Max retries reached. Unable to grammar-check. Last error: {type(last_err).__name__}: {last_err}")
                    return None
