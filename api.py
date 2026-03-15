import os
import json
from datetime import datetime
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Import existing LangGraph nodes
from state import web_researcher, writer_node, voice_node, setup_daily_folder

app = FastAPI(title="Gym Pod Agent API")

# Setup CORS for the React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow all origins for local dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AgentStateRequest(BaseModel):
    news_items: list = []
    content_dir: str = ""
    podcast_script: str = ""
    audio_path: str = ""
    metrics: dict = {}

# --- Helpers ---
def get_available_dates():
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "content"))
    if not os.path.exists(base_dir):
        return []
    
    dates = []
    for folder_name in os.listdir(base_dir):
        try:
            datetime.strptime(folder_name, "%Y-%m-%d")
            dates.append(folder_name)
        except ValueError:
            pass
    return sorted(dates, reverse=True)

def load_json_file(file_path):
    if os.path.exists(file_path):
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return None
    return None

def load_text_file(file_path):
    if os.path.exists(file_path):
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read()
        except Exception:
            return None
    return None

# --- API Endpoints ---

@app.get("/dates")
def get_dates():
    return {"dates": get_available_dates()}

@app.get("/podcast/{date}")
def get_podcast_data(date: str):
    content_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "content", date))
    if not os.path.exists(content_dir):
        raise HTTPException(status_code=404, detail="Podcast data not found for this date.")
        
    metrics = load_json_file(os.path.join(content_dir, "metrics.json"))
    news = load_json_file(os.path.join(content_dir, "scraped_news.json"))
    script = load_text_file(os.path.join(content_dir, "podcast_script.txt"))
    logs = load_text_file(os.path.join(content_dir, "app.log"))
    
    return {
        "metrics": metrics,
        "news": news,
        "script": script,
        "logs": logs,
        "has_audio": os.path.exists(os.path.join(content_dir, "podcast_final.mp3"))
    }

@app.get("/audio/{date}")
def get_audio(date: str):
    audio_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "content", date, "podcast_final.mp3"))
    if not os.path.exists(audio_path):
        raise HTTPException(status_code=404, detail="Audio file not found.")
    return FileResponse(audio_path, media_type="audio/mpeg")

@app.post("/generate/news")
def generate_news(state: AgentStateRequest):
    new_state = web_researcher(state.model_dump())
    return new_state

@app.post("/generate/script")
def generate_script(state: AgentStateRequest):
    new_state = writer_node(state.model_dump())
    return new_state

@app.post("/generate/audio")
def generate_audio(state: AgentStateRequest):
    new_state = voice_node(state.model_dump())
    return new_state
