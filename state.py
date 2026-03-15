import os
import subprocess
import tempfile
import re
import shutil
import json
import logging
from datetime import datetime, timedelta
from typing import TypedDict, List
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from pydub import AudioSegment

load_dotenv()

# This is the "Schema" for your agent's memory
class AgentState(TypedDict):
    # 1. The Researcher will fill this list with news stories
    news_items: List[dict] 
    
    # 2. Daily content folder path
    content_dir: str
    
    # 3. The Writer will take news_items and save the script here
    podcast_script: str 
    
    # 4. The Voice agent will save the final file path here
    audio_path: str
    
    # 5. Dict to store useful telemetry and token costs
    metrics: dict

logger = logging.getLogger(__name__)

def setup_daily_folder() -> str:
    """Creates a daily content folder and cleans up folders older than 30 days."""
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "content"))
    os.makedirs(base_dir, exist_ok=True)
    
    # Cleanup old folders (> 30 days)
    cutoff_date = datetime.now() - timedelta(days=30)
    for folder_name in os.listdir(base_dir):
        folder_path = os.path.join(base_dir, folder_name)
        if os.path.isdir(folder_path):
            try:
                folder_date = datetime.strptime(folder_name, "%Y-%m-%d")
                if folder_date < cutoff_date:
                    logger.info(f"🧹 Cleaning up old content folder: {folder_name}")
                    shutil.rmtree(folder_path)
            except ValueError:
                pass # Not a date folder
                
    # Create today's folder
    today_str = datetime.now().strftime("%Y-%m-%d")
    today_dir = os.path.join(base_dir, today_str)
    os.makedirs(today_dir, exist_ok=True)
    return today_dir

from tavily import TavilyClient

import requests
from bs4 import BeautifulSoup
from datetime import datetime

import newspaper

def scrape_news_from_sites() -> list:
    """Attempts to scrape the latest AI news from URLs provided in sites.txt."""
    news_items = []
    sites_file = "sites.txt"
    
    if not os.path.exists(sites_file):
        logger.warning(f"Warning: {sites_file} not found. Creating it with default tech sites.")
        with open(sites_file, "w") as f:
            f.write("https://techcrunch.com/category/artificial-intelligence/\n")
            f.write("https://www.theverge.com/ai-artificial-intelligence\n")
            f.write("https://www.wired.com/tag/artificial-intelligence/\n")
            
    with open(sites_file, "r") as f:
        urls = [line.strip() for line in f.readlines() if line.strip() and not line.startswith("#")]
        
    for url in urls:
        logger.info(f"Scraping category URL: {url}...")
        try:
            # Build the newspaper source object
            # memoize_articles=False ensures we get fresh articles every time we run
            paper = newspaper.build(url, memoize_articles=False, language='en')
            
            # Print how many articles it found on the category page
            logger.info(f"  Found {len(paper.articles)} articles on {url}")
            
            # We will just grab the first 2 articles from each site to keep the podcast short
            count = 0
            for article in paper.articles:
                if count >= 2:
                    break
                    
                article.download()
                article.parse()
                
                # Check if it parsed successfully and has a title
                if not article.title or not article.text:
                    continue
                    
                # We use the article's summary (if NLP is available) or just the first 400 chars of text
                # to keep the context window small for the LLM
                content = article.text[:400] + "..." if len(article.text) > 400 else article.text
                
                news_items.append({
                    "title": article.title,
                    "source": article.url,
                    "content": content
                })
                count += 1
                
        except Exception as e:
            logger.error(f"  Error scraping {url}: {e}")
            
    # Return at most the top 5 stories combined
    return news_items[:5]

def fetch_tavily_news():
    """Fetches AI news using the Tavily API."""
    try:
        tavily_key = os.getenv("TAVILY_API_KEY")
        if not tavily_key or tavily_key == "your_tavily_api_key_here":
            logger.warning("Warning: TAVILY_API_KEY is missing or invalid.")
            return []
            
        client = TavilyClient(api_key=tavily_key)
        response = client.search(
            query="Latest breakthroughs and major news in Artificial Intelligence this week",
            search_depth="advanced",
            max_results=3
        )
        
        news_items = []
        for result in response.get("results", []):
            news_items.append({
                "title": result.get("title", "Unknown Title"),
                "source": result.get("url", "Unknown Source"),
                "content": result.get("content", "No content available.")
            })
            
        return news_items
    except Exception as e:
        logger.info(f"Tavily error: {e}")
        return []

def web_researcher(state: AgentState) -> dict:
    """A Researcher node that tries scraping first, defaults to Tavily, then dummy data."""
    logger.info("Attempting to scrape the latest AI news from sites.txt...")
    news_items = scrape_news_from_sites()
    
    # Determine save directory
    content_dir = setup_daily_folder()
    
    if not news_items:
        logger.warning("⚠️ Scraping failed or returned no results. Falling back to Tavily API...")
        news_items = fetch_tavily_news()
        
    if not news_items:
        logger.error("❌ Tavily API also failed or no key provided. Falling back to dummy data.")
        news_items = dummy_researcher(state)["news_items"]
        
    # Save the raw news data
    news_path = os.path.join(content_dir, "scraped_news.json")
    with open(news_path, "w", encoding="utf-8") as f:
        json.dump(news_items, f, indent=4)
    logger.info(f"💾 Saved scraped news to {news_path}")
        
    return {"news_items": news_items, "content_dir": content_dir}

def dummy_researcher(state: AgentState) -> dict:
    """A dummy Researcher node that adds fake AI news stories."""
    fake_news = [
        {
            "title": "New AI Model Breaks Reasoning Records",
            "source": "AI Weekly",
            "content": "A newly released AI model has shattered previous benchmarks in logical reasoning and complex problem-solving tasks."
        },
        {
            "title": "Robotics Startup Integrates LLMs for Home Assistants",
            "source": "TechCrunch",
            "content": "A promising startup is combining large language models with household robots to create general-purpose home assistants."
        }
    ]
    
    # Returning a dict with the same keys as AgentState updates those fields in LangGraph
    return {"news_items": fake_news}

def writer_node(state: AgentState) -> dict:
    """Takes the news stories and writes a podcast script."""
    news = state.get("news_items", [])
    if not news:
        return {"podcast_script": "No news to report today."}
        
    # Format news for the LLM
    news_text = "\n\n".join([f"Title: {item.get('title')}\nSource: {item.get('source')}\nContent: {item.get('content')}" for item in news])
    
    prompt = f"""You are writing a podcast script in the style of the Joe Rogan Experience. 
There are two speakers: "Joe" (the host) and "Jamie" (the producer/co-host).
They are discussing the following AI news stories casually, with Joe being amazed/curious and Jamie providing the facts.

News Stories:
{news_text}

CRITICAL RULES FOR REALISM:
1. Make it sound extremely natural and conversational. 
2. Use constant filler words: "uh", "um", "like", "you know", "I mean".
3. Add dramatic pauses using ellipses (...) constantly where a human would normally take a breath or think.
4. Keep the sentences short and occasionally interrupt each other.
5. Do NOT include any stage directions like [laughs] or [sighs], only the spoken words and ellipses (...).

Return exactly the formatted conversation.
"""
    
    # Initialize the LLM based on provider
    provider = os.getenv("LLM_PROVIDER", "google").lower()
    
    if provider == "openai":
        model_name = os.getenv("LLM_MODEL", "gpt-4o-mini")
        llm = ChatOpenAI(model=model_name)
    elif provider == "anthropic":
        model_name = os.getenv("LLM_MODEL", "claude-3-haiku-20240307")
        llm = ChatAnthropic(model=model_name)
    else:  # default to google
        model_name = os.getenv("LLM_MODEL", "gemini-2.5-flash")
        llm = ChatGoogleGenerativeAI(model=model_name)
        
    # Generate the script
    response = llm.invoke(prompt)
    
    # Calculate tokens and cost
    metrics = state.get("metrics", {})
    if metrics is None:
        metrics = {}
        
    input_tokens = 0
    output_tokens = 0
    if hasattr(response, "usage_metadata") and response.usage_metadata:
        input_tokens = response.usage_metadata.get("input_tokens", 0)
        output_tokens = response.usage_metadata.get("output_tokens", 0)
        
    # Standard API pricing per 1M tokens
    model_pricing = {
        "gemini-2.5-flash": {"input": 0.075 / 1000000, "output": 0.30 / 1000000},
        "gpt-4o-mini": {"input": 0.150 / 1000000, "output": 0.600 / 1000000},
        "claude-3-haiku-20240307": {"input": 0.250 / 1000000, "output": 1.25 / 1000000}
    }
    rates = model_pricing.get(model_name, {"input": 0, "output": 0})
    cost = (input_tokens * rates["input"]) + (output_tokens * rates["output"])
    
    metrics["llm_usage"] = {
        "model": model_name,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": input_tokens + output_tokens,
        "cost_usd": round(cost, 6)
    }
    
    # Update the state with the generated script
    content_dir = state.get("content_dir", setup_daily_folder())
    script_path = os.path.join(content_dir, "podcast_script.txt")
    with open(script_path, "w", encoding="utf-8") as f:
        f.write(response.content)
    logger.info(f"💾 Saved podcast script to {script_path}")
        
    return {"podcast_script": response.content, "metrics": metrics}

def voice_node(state: AgentState) -> dict:
    """Takes the podcast script and generates an audio file with two voices."""
    script = state.get("podcast_script", "")
    if not script:
        return {"audio_path": ""}
        
    logger.info("Generating audio for the podcast (this may take a minute)...")
    lines = script.strip().split('\n')
    
    content_dir = state.get("content_dir", setup_daily_folder())
    output_path = os.path.join(content_dir, "podcast_final.mp3")
    
    # Define voices for our two speakers using the next-generation highly expressive models
    voices = {
        "Joe": "en-US-AndrewMultilingualNeural",     # Warm, Confident, Realistic Conversational
        "Jamie": "en-US-BrianMultilingualNeural"     # Approachable, Casual, Sincere
    }
    
    last_speaker = "Joe"
    
    with tempfile.TemporaryDirectory() as temp_dir:
        with open(output_path, "wb") as outfile:
            for i, line in enumerate(lines):
                line = line.strip()
                if not line:
                    continue
                    
                text = line
                # Match formats like Joe:, **Joe:**, Jamie:, etc.
                speaker_match = re.match(r'^\*?\*?(Joe|Jamie)\*?\*?:\s*(.*)', line, re.IGNORECASE)
                
                if speaker_match:
                    last_speaker = speaker_match.group(1).title() # Joe or Jamie
                    text = speaker_match.group(2)
                    
                # Clean up asterisks from the text (markdown bolding)
                text = text.replace('*', '').strip()
                if not text:
                    continue
                    
                voice = voices.get(last_speaker, voices["Joe"])
                temp_file = os.path.join(temp_dir, f"segment_{i}.mp3")
                
                try:
                    # Call edge-tts to generate the audio block
                    subprocess.run([
                        "edge-tts", 
                        "--voice", voice, 
                        "--text", text, 
                        "--rate", "+10%", # Slightly faster for podcast vibe
                        "--write-media", temp_file
                    ], check=True, capture_output=True)
                    
                    # Simply append the MP3 binary data to the final file
                    if os.path.exists(temp_file):
                        with open(temp_file, "rb") as infile:
                            outfile.write(infile.read())
                except Exception as e:
                    logger.error(f"Error generating TTS for line {i}: {e}")
        
        return {"audio_path": output_path}