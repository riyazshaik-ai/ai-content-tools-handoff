

def _handoff_omitted_content():
    raise NotImplementedError("This branch needs separately approved sanitized content.")


import os
import openai
from datetime import datetime
import time
import math
import sys



from _handoff_external_08 import get_mongo_client, close_mongo_client
from _handoff_external_09 import get_mysql_client, close_mysql_client
from _handoff_external_04 import ObjectId
import traceback 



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
    sql = "UPDATE gbg_openai_keys SET modified_date = %s WHERE api_key = %s AND product_name = 'ContentTools_Website_Cleaning' AND server_type = %s"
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
    sql = "SELECT id, api_key, TIMESTAMPDIFF(SECOND, modified_date , '"+ utc_now +"') as timediffs FROM `gbg_openai_keys` WHERE status = 1 and product_name = 'ContentTools_Website_Cleaning' AND server_type = %s ORDER BY timediffs DESC limit 1"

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

    db = client['godaddy_project']  
    collection = db['llm_newwl_model_logs']  
    data["cr_datetime"] = datetime.utcnow()
    data["cr_timestamp"] = int(time.time())  
    data["_id"] = ObjectId()
    data["env"] = "Staging"


    result = collection.insert_one(data)


    print(f"Inserted document ID: {result.inserted_id}", flush=True)


    close_mongo_client(client)
    return result.inserted_id 





def check_grammar(req_content,reference_id):




    try: 
        keyRow = getKey() 
        print( keyRow['api_key'] )
        os.environ['OPENAI_API_KEY'] = keyRow['api_key']  
        openai.api_key = os.environ['OPENAI_API_KEY'] 
        insertLogs = {}
        negetive_words_check = _handoff_omitted_content() + "\n" + "##CONTENT:" + "\n" + req_content

        completion = openai.chat.completions.create(model="gpt-4.1",temperature = 0.7,max_tokens = 4096, messages=[{"role": "user", "content": negetive_words_check}])
        corrected_content = str(completion.choices[0].message.content)

        grammar_check = '''Check the provided CONTENT for grammartical errors, typos and spellings according to American English only excluding any HASHTAGs like #FoOd, #Travel, #dRiNk, #CoktaIl etc. If you find any such ERRORs, rectify the identified ERRORs ONLY while NOT MODIFYING the provided content. Strictly, if you DO NOT find any ERROR, just give the CONTENT AS IT IS whithout making any CHANGE.
            //Do not add anything on your own.
            //STRICTLY DO NOT rectify the Hashtags Typos, Grammar and Cases
            //The tone should be friendly and accessible for a broad U.S audience;
            //If there are no changes strictly give the CONTENT as it is.
            //Check the CONTENT for gibberish words with random characters that doesn't makes any sense. If you find any such gibberish words please remove. Here are some examples how these giberrish words could look like - asdadasdad, iuhvsovu, nccounecns, kjcnauianc, asdni, dcas, adsinaiunc
            ''' + "\n" + "##CONTENT:" + "\n" + corrected_content
        completion_corrected = openai.chat.completions.create(model="gpt-4.1",temperature = 0.7,max_tokens = 4096, messages=[{"role": "user", "content": grammar_check}])
        final_content = str(completion_corrected.choices[0].message.content)
        insertLogs["api_key"] = openai.api_key
        insertLogs["type"] = "success"        
        insertLogs["website_summary"] = final_content 
        insertLogs["prompt"] = grammar_check 
        insertLogs["review_id"] = reference_id 
        insertLogData(insertLogs)
        update_record_with_utc_datetime(keyRow['id'])
        counter = 0

        while len(final_content) < len(req_content)/2 and counter < 2:
            grammar_check = '''Scan the provided content for grammartical errors, typos and spellings according to American English. If you find any such ERRORS, rectify the identified ERRORS ONLY while NOT MODIFYING the provided content. Strictly, if you DO NOT find any ERROR, just give the CONTENT AS IT IS whithout making any CHANGE.
            //Do not add anything on your own.
            //Stricly Do not rectify the hashtags
            //The tone should be friendly and accessible for a broad U.S audience;
            //If there are no changes strictly give the CONTENT as it is.
        ''' + "\n" + "##CONTENT:" + "\n" + req_content
            completion = openai.chat.completions.create(model="gpt-4.1",temperature = 0.7,max_tokens = 4096, messages=[{"role": "user", "content": grammar_check}])
            final_content = str(completion.choices[0].message.content)
            insertLogs["api_key"] = openai.api_key
            insertLogs["type"] = "success"        
            insertLogs["website_summary"] = final_content 
            insertLogs["prompt"] = grammar_check 
            insertLogs["count"] = counter

            insertLogs["review_id"] = reference_id 
            insertLogData(insertLogs)
            update_record_with_utc_datetime(keyRow['id'])
            counter += 1








        return final_content
    except Exception as e:
        print("router", flush=True )
        print( e , flush=True)
        insertLogs = {}
        insertLogs["review_id"] = reference_id               
        insertLogs["api_key"] = openai.api_key                
        insertLogs["cr_datetime"] = datetime.utcnow()
        insertLogs["cr_timestamp"] = int(time.time())
        insertLogs["type"] = "failed" 
        insertLogs["error"] = "Error:", str(e)  
        insertLogData(insertLogs); 
        update_record_with_utc_datetime2(openai.api_key)
        return "Error:", str(e)
