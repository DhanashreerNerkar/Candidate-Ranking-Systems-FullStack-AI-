# app/main.py

import os
import json
from typing import Optional
from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import JSONResponse
from dotenv import load_dotenv

#from app.services.mongo_service import insert_json_to_mongo
from app.utils.normalize_json import normalize_list  
from app.routes.excel_to_json import excel_file_to_json
from app.services.rabbitmq_service import publish_to_queue

load_dotenv()
app = FastAPI()

from Backend.app.routes.indexing import router as indexing_router
app.include_router(indexing_router)

@app.post("/upload/")
async def upload(
    event: str = Form(...),
    database: str = Form(...),
    collection: str = Form(...),
    queue: str = Form(...),
    data_type: str = Form(...),   # "candidate" or "job"
    file: Optional[UploadFile] = File(None),
):
    print(f"DEBUG: Endpoint hit for event={event} db={database} coll={collection} queue={queue} data_type={data_type}")

    try:
        if file:
            print("DEBUG: Attempting to read uploaded file...")
            data = excel_file_to_json(file.file)
            print("DEBUG: Data as JSON:", data[:2])
        else:
            return JSONResponse(content={"error": "No file provided."}, status_code=400)

        if not data:
            return JSONResponse(content={"error": "No data found in the file"}, status_code=400)

        # Normalize based on type
        normalized_data = normalize_list(data, mode=data_type)
        print(f"DEBUG: Normalized {data_type} Data:", normalized_data[:2])

        # Send each record to RabbitMQ (you could batch if you want)
        for rec in normalized_data:
            publish_to_queue({"event": event, "database": database, "collection": collection, "data": rec}, queue)
        return {"message": f"{data_type.title()}s enqueued for processing", "count": len(normalized_data)}
    except Exception as e:
        print("DEBUG: Exception occurred:", e)
        return JSONResponse(content={"error": str(e)}, status_code=500)

#commencted 8/7/25
'''# app/api/upload_candidates.py

import os
import json
from typing import Optional
from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import JSONResponse
from dotenv import load_dotenv

from app.services.mongo_service import insert_json_to_mongo
from app.utils.normalize_json import normalize_list  
from app.routes.excel_to_json import excel_file_to_json
from app.services.rabbitmq_service import publish_to_queue

load_dotenv()
app = FastAPI()

@app.post("/upload-candidates/")
async def upload_candidates(
    read_from_ui: bool = Form(...),
    file: Optional[UploadFile] = File(None),
    candidates_ui: Optional[str] = Form(None)
):
    DATABASE_NAME = "Candidatesdb"
    COLLECTION_NAME = "candidates"
    QUEUE_NAME = "candidates"

    print("DEBUG: Endpoint hit")
    if read_from_ui:
        try:
            ui_data = json.loads(candidates_ui)
            if not isinstance(ui_data, list):
                return JSONResponse(content={"error": "UI data must be a list of candidates"}, status_code=400)
            print("DEBUG: UI data received:", ui_data[:2])
            inserted_ids = insert_json_to_mongo(ui_data, DATABASE_NAME, COLLECTION_NAME)
            return {"message": "Candidates inserted from UI", "inserted_ids": inserted_ids}
        except Exception as e:
            return JSONResponse(content={"error": str(e)}, status_code=500)
    else:
        try:
            if file:
                print("DEBUG: Attempting to read uploaded file...")
                data = excel_file_to_json(file.file)
                print("DEBUG: Data as JSON:", data[:2])
            else:
                excel_path = os.getenv("EXCEL_PATH", "./Backend/data/candidates_profiles_cleaned.csv")
                with open(excel_path, "rb") as f:
                    data = excel_file_to_json(f)
                    print("DEBUG: Data as JSON:", data[:2])

            if not data:
                return JSONResponse(content={"error": "No data found in the file"}, status_code=400)

            normalized_data = normalize_list(data)
            print("DEBUG: Normalized Data:", normalized_data[:2])
            
            # Enqueue to RabbitMQ
            for candidate in normalized_data:
                publish_to_queue(candidate, QUEUE_NAME)
            return {"message": "Candidates enqueued for processing", "count": len(normalized_data)}
        except Exception as e:
            print("DEBUG: Exception occurred:", e)
            return JSONResponse(content={"error": str(e)}, status_code=500)


@app.post("/upload-jobs/")
async def upload_jobs(
    read_from_ui: bool = Form(...),
    file: Optional[UploadFile] = File(None),
    jobs_ui: Optional[str] = Form(None)
):
    DATABASE_NAME = "Candidatesdb"
    COLLECTION_NAME = "jobs"
    QUEUE_NAME = "jobs"
 
    print("DEBUG: /upload-jobs Endpoint hit")
    if read_from_ui:
        try:
            ui_data = json.loads(jobs_ui)
            if not isinstance(ui_data, list):
                return JSONResponse(content={"error": "UI data must be a list of jobs"}, status_code=400)
            print("DEBUG: UI data received:", ui_data[:2])
            inserted_ids = insert_json_to_mongo(ui_data, DATABASE_NAME, COLLECTION_NAME)
            return {"message": "Jobs inserted from UI", "inserted_ids": inserted_ids}
        except Exception as e:
            return JSONResponse(content={"error": str(e)}, status_code=500)
    else:
        try:
            if file:
                print("DEBUG: Attempting to read uploaded file...")
                data = excel_file_to_json(file.file)
                print("DEBUG: Data as JSON:", data[:2])
            else:
                excel_path = os.getenv("EXCEL_PATH", "./Backend/data/jobs_profiles_cleaned.csv")
                with open(excel_path, "rb") as f:
                    data = excel_file_to_json(f)
                    print("DEBUG: Data as JSON:", data[:2])

            if not data:
                return JSONResponse(content={"error": "No data found in the file"}, status_code=400)

            normalized_data = normalize_list(data)
            print("DEBUG: Normalized Data:", normalized_data[:2])
            
            # Enqueue to RabbitMQ
            for job in normalized_data:
                publish_to_queue(job, QUEUE_NAME)
            return {"message": "Jobs enqueued for processing", "count": len(normalized_data)}
        except Exception as e:
            print("DEBUG: Exception occurred:", e)
            return JSONResponse(content={"error": str(e)}, status_code=500)

'''
#commencted 8/7/25
'''
# app/api/upload_candidates.py

import os
import json
from typing import Optional
from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import JSONResponse
from dotenv import load_dotenv

from app.services.mongo_service import insert_json_to_mongo as insert_many_to_mongo
from app.utils.normalize_json import normalize_list  
from app.routes.excel_to_json import excel_file_to_json
from app.services.rabbitmq_service import publish_to_queue

load_dotenv()
app = FastAPI()

@app.post("/upload-candidates/")
async def upload_candidates(
    read_from_ui: bool = Form(...),
    file: Optional[UploadFile] = File(None),
    candidates_ui: Optional[str] = Form(None)
):
    print("DEBUG: Endpoint hit")
    if read_from_ui:
        try:
            ui_data = json.loads(candidates_ui)
            if not isinstance(ui_data, list):
                return JSONResponse(content={"error": "UI data must be a list of candidates"}, status_code=400)
            print("DEBUG: UI data received:", ui_data[:2])
            inserted_ids = insert_many_to_mongo(ui_data)
            return {"message": "Candidates inserted from UI", "inserted_ids": inserted_ids}
        except Exception as e:
            return JSONResponse(content={"error": str(e)}, status_code=500)
    else:
        try:
            # Use the utility function for file conversion
            if file:
                print("DEBUG: Attempting to read uploaded file...")
                data = excel_file_to_json(file.file)
                print("DEBUG: Data as JSON:", data[:2])
            else:
                excel_path = os.getenv("EXCEL_PATH", "./Backend/data/candidates_profiles_cleaned.csv")
                with open(excel_path, "rb") as f:
                    data = excel_file_to_json(f)
                    print("DEBUG: Data as JSON:", data[:2])

            if not data:
                return JSONResponse(content={"error": "No data found in the file"}, status_code=400)

            normalized_data = normalize_list(data)
            print("DEBUG: Normalized Data:", normalized_data[:2])
            
            #inserted_ids = insert_many_to_mongo(normalized_data)
            #return {"message": "Candidates inserted", "inserted_ids": inserted_ids}
            for candidate in normalized_data:
                publish_to_queue(candidate)
            return {"message": "Candidates enqueued for processing", "count": len(normalized_data)}
            
        except Exception as e:
            print("DEBUG: Exception occurred:", e)
            return JSONResponse(content={"error": str(e)}, status_code=500)
        
@app.post("/upload-jobs/")
async def upload_jobs(
    read_from_ui: bool = Form(...),
    file: Optional[UploadFile] = File(None),
    jobs_ui: Optional[str] = Form(None)
):
    print("DEBUG: Endpoint hit")
    if read_from_ui:
        try:
            ui_data = json.loads(jobs_ui)
            if not isinstance(ui_data, list):
                return JSONResponse(content={"error": "UI data must be a list of jobs"}, status_code=400)
            print("DEBUG: UI data received:", ui_data[:2])
            inserted_ids = insert_many_to_mongo(ui_data)
            return {"message": "Candidates inserted from UI", "inserted_ids": inserted_ids}
        except Exception as e:
            return JSONResponse(content={"error": str(e)}, status_code=500)
    else:
        try:
            # Use the utility function for file conversion
            if file:
                print("DEBUG: Attempting to read uploaded file...")
                data = excel_file_to_json(file.file)
                print("DEBUG: Data as JSON:", data[:2])
            else:
                excel_path = os.getenv("EXCEL_PATH", "./Backend/data/candidates_profiles_cleaned.csv")
                with open(excel_path, "rb") as f:
                    data = excel_file_to_json(f)
                    print("DEBUG: Data as JSON:", data[:2])

            if not data:
                return JSONResponse(content={"error": "No data found in the file"}, status_code=400)

            normalized_data = normalize_list(data)
            print("DEBUG: Normalized Data:", normalized_data[:2])
            
            #inserted_ids = insert_many_to_mongo(normalized_data)
            #return {"message": "Candidates inserted", "inserted_ids": inserted_ids}
            for candidate in normalized_data:
                publish_to_queue(candidate)
            return {"message": "Candidates enqueued for processing", "count": len(normalized_data)}
            
        except Exception as e:
            print("DEBUG: Exception occurred:", e)
            return JSONResponse(content={"error": str(e)}, status_code=500)
'''

