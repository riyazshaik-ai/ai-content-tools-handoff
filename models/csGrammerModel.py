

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
    collection = db['llm_wl_model_logs']  
    data["cr_datetime"] = datetime.utcnow()
    data["cr_timestamp"] = int(time.time())  
    data["_id"] = ObjectId()
    data["env"] = "Live"


    result = collection.insert_one(data)


    print(f"Inserted document ID: {result.inserted_id}", flush=True)


    close_mongo_client(client)
    return result.inserted_id 


def GrammerChecking(req_content, reference_id):  

    try: 

        keyRow = getKey() 
        print( keyRow['api_key'] )
        os.environ['OPENAI_API_KEY'] = keyRow['api_key']  
        openai.api_key = os.environ['OPENAI_API_KEY'] 

        insertLogs = {}
        insertLogs["review_id"] = reference_id 
        grammar_check = _handoff_omitted_content() + "\n" + req_content


        completion =  openai.chat.completions.create(model="gpt-4",temperature = 0.8,max_tokens = 1000, messages=[{"role": "user", "content": grammar_check}])
        generated_reply = completion.choices[0].message.content

        while len(generated_reply) < len(req_content)/2 and counter < 2:
            grammar_check = _handoff_omitted_content() + "\n" + req_content
            completion = openai.chat.completions.create(model="gpt-4",temperature = 0.8,max_tokens = 1000, messages=[{"role": "user", "content": grammar_check}])
            generated_reply = completion.choices[0].message.content
            insertLogs["api_key"] = openai.api_key
            insertLogs["type"] = "success"        
            insertLogs["website_summary"] = generated_reply  
            insertLogs["prompt"] = grammar_check 
            insertLogData(insertLogs)
            update_record_with_utc_datetime(keyRow['id'])
            counter += 1


        return generated_reply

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
