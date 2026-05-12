from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pymongo import MongoClient
from bson import ObjectId
from pydantic import BaseModel
from datetime import datetime
import uvicorn
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Voice Teleprompter")

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
client = MongoClient(MONGO_URI)
db = client["teleprompter"]
scripts_collection = db["scripts"]

templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")


class ScriptCreate(BaseModel):
    title: str
    content: str


def serialize_script(script):
    return {
        "_id": str(script["_id"]),
        "title": script["title"],
        "content": script["content"],
        "words": script.get("words", script["content"].split()),
        "created_at": script["created_at"].isoformat() if isinstance(script["created_at"], datetime) else script["created_at"],
        "updated_at": script["updated_at"].isoformat() if isinstance(script["updated_at"], datetime) else script["updated_at"],
    }


# ---- Page routes ----

@app.get("/", response_class=HTMLResponse)
async def home_page(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/new", response_class=HTMLResponse)
async def new_script_page(request: Request):
    return templates.TemplateResponse("new.html", {"request": request})


@app.get("/teleprompter/{script_id}", response_class=HTMLResponse)
async def teleprompter_page(request: Request, script_id: str):
    return templates.TemplateResponse("teleprompter.html", {"request": request, "script_id": script_id})


# ---- API routes ----

@app.get("/api/scripts")
async def list_scripts():
    scripts = list(scripts_collection.find().sort("created_at", -1))
    return [serialize_script(s) for s in scripts]


@app.post("/api/scripts")
async def create_script(script: ScriptCreate):
    doc = {
        "title": script.title,
        "content": script.content,
        "words": script.content.split(),
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
    }
    result = scripts_collection.insert_one(doc)
    return {"id": str(result.inserted_id)}


@app.get("/api/scripts/{script_id}")
async def get_script(script_id: str):
    script = scripts_collection.find_one({"_id": ObjectId(script_id)})
    if not script:
        raise HTTPException(404, "Script not found")
    return serialize_script(script)


@app.delete("/api/scripts/{script_id}")
async def delete_script(script_id: str):
    result = scripts_collection.delete_one({"_id": ObjectId(script_id)})
    if result.deleted_count == 0:
        raise HTTPException(404, "Script not found")
    return {"message": "Deleted"}


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
