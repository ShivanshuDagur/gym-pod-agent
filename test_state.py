import os
import json
import pytest
from unittest.mock import patch, MagicMock
from state import (
    setup_daily_folder,
    scrape_news_from_sites,
    fetch_tavily_news,
    web_researcher,
    dummy_researcher,
    writer_node,
    voice_node,
    AgentState
)

# Test setup_daily_folder
def test_setup_daily_folder(mocker):
    # Mock datetime to always return a specific date
    import datetime
    mock_datetime = mocker.patch('state.datetime')
    fake_now = datetime.datetime(2024, 1, 1)
    mock_datetime.now.return_value = fake_now
    mock_datetime.strptime = datetime.datetime.strptime
    
    # Mock os.makedirs and os.listdir so we don't actually change the filesystem
    mock_makedirs = mocker.patch('os.makedirs')
    mock_listdir = mocker.patch('os.listdir', return_value=[])
    
    folder_path = setup_daily_folder()
    
    assert "2024-01-01" in folder_path
    assert mock_makedirs.called

# Test dummy_researcher
def test_dummy_researcher():
    state = AgentState(news_items=[], content_dir="", podcast_script="", audio_path="")
    result = dummy_researcher(state)
    
    assert "news_items" in result
    assert len(result["news_items"]) == 2
    assert result["news_items"][0]["title"] == "New AI Model Breaks Reasoning Records"

# Test scrape_news_from_sites
def test_scrape_news_from_sites(mocker):
    # Mock the newspaper build process
    mock_build = mocker.patch('newspaper.build')
    
    mock_article = MagicMock()
    mock_article.title = "Test Article"
    mock_article.url = "http://test.com/article"
    mock_article.text = "This is test content."
    
    mock_paper = MagicMock()
    mock_paper.articles = [mock_article]
    mock_build.return_value = mock_paper
    
    # Mock the sites.txt read
    mocker.patch('builtins.open', mocker.mock_open(read_data="http://test.com\n"))
    mocker.patch('os.path.exists', return_value=True)
    
    result = scrape_news_from_sites()
    
    assert len(result) == 1
    assert result[0]["title"] == "Test Article"
    assert result[0]["source"] == "http://test.com/article"
    assert result[0]["content"] == "This is test content."

# Test fetch_tavily_news
def test_fetch_tavily_news_success(mocker):
    mocker.patch('os.getenv', return_value="real_key")
    
    mock_client = MagicMock()
    mock_client.search.return_value = {
        "results": [
            {"title": "Tavily News 1", "url": "url1", "content": "content1"}
        ]
    }
    mocker.patch('state.TavilyClient', return_value=mock_client)
    
    result = fetch_tavily_news()
    assert len(result) == 1
    assert result[0]["title"] == "Tavily News 1"

def test_fetch_tavily_news_no_key(mocker):
    mocker.patch('os.getenv', return_value=None)
    result = fetch_tavily_news()
    assert result == []

# Test web_researcher
def test_web_researcher_scraping_success(mocker):
    state = AgentState(news_items=[], content_dir="", podcast_script="", audio_path="")
    
    # Mock scraping to succeed
    mocker.patch('state.scrape_news_from_sites', return_value=[{"title": "Scraped"}])
    mocker.patch('state.setup_daily_folder', return_value="/tmp/test_dir")
    
    # Mock json saving so we don't write to disk
    mocker.patch('builtins.open', mocker.mock_open())
    mocker.patch('json.dump')
    
    result = web_researcher(state)
    assert len(result["news_items"]) == 1
    assert result["news_items"][0]["title"] == "Scraped"
    assert result["content_dir"] == "/tmp/test_dir"

def test_web_researcher_fallback_to_dummy(mocker, caplog):
    state = AgentState(news_items=[], content_dir="", podcast_script="", audio_path="")
    
    # Mock scraping and tavily to fail
    mocker.patch('state.scrape_news_from_sites', return_value=[])
    mocker.patch('state.fetch_tavily_news', return_value=[])
    mocker.patch('state.setup_daily_folder', return_value="/tmp/test_dir")
    
    mocker.patch('builtins.open', mocker.mock_open())
    mocker.patch('json.dump')
    
    result = web_researcher(state)
    assert len(result["news_items"]) == 2 # 2 dummy items
    assert result["news_items"][0]["title"] == "New AI Model Breaks Reasoning Records"

# Test writer_node
def test_writer_node_no_news():
    state = AgentState(news_items=[], content_dir="", podcast_script="", audio_path="")
    result = writer_node(state)
    assert result["podcast_script"] == "No news to report today."

def test_writer_node_success(mocker):
    state = AgentState(
        news_items=[{"title": "T", "source": "S", "content": "C"}],
        content_dir="/tmp/test_dir",
        podcast_script="",
        audio_path=""
    )
    
    mocker.patch('os.getenv', return_value="google")
    
    mock_llm = MagicMock()
    mock_llm.invoke.return_value = MagicMock(content="Joe: Hello!\nJamie: Hi!")
    mocker.patch('state.ChatGoogleGenerativeAI', return_value=mock_llm)
    
    mocker.patch('builtins.open', mocker.mock_open())
    
    result = writer_node(state)
    assert "Joe: Hello!" in result["podcast_script"]

# Test voice_node
def test_voice_node_no_script():
    state = AgentState(news_items=[], content_dir="", podcast_script="", audio_path="")
    result = voice_node(state)
    assert result["audio_path"] == ""

def test_voice_node_success(mocker):
    state = AgentState(
        news_items=[],
        content_dir="/tmp/test_dir",
        podcast_script="Joe: Test\nJamie: Test 2",
        audio_path=""
    )
    
    mock_subprocess = mocker.patch('subprocess.run')
    mock_exists = mocker.patch('os.path.exists', return_value=True)
    mocker.patch('builtins.open', mocker.mock_open(read_data=b'audio_bytes'))
    
    result = voice_node(state)
    assert result["audio_path"] == os.path.join("/tmp/test_dir", "podcast_final.mp3")
    assert mock_subprocess.call_count == 2 # Called twice, once for Joe, once for Jamie
