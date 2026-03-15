import pytest
from streamlit.testing.v1 import AppTest

def test_app_tabs_rendering():
    """Test that the application loads and renders the two main tabs."""
    at = AppTest.from_file("app.py", default_timeout=30).run()
    
    assert not at.exception
    assert at.title[0].value == "🎧 Gym Pod Agent Dashboard"
    
    # We should have two tabs
    tabs = at.tabs
    assert len(tabs) == 2

def test_dashboard_tab_rendering():
    """Test the dashboard tab defaults."""
    at = AppTest.from_file("app.py", default_timeout=30).run()
    
    # Check that we have a subheader for date selection
    # (Assuming there's at least one date from our previous runs)
    assert at.subheader[0].value == "Select Date"
    
    # Selectbox should exist for dates
    assert len(at.selectbox) > 0

def test_control_center_manual_generation(mocker):
    """Test the Control Center buttons using mocks so we don't trigger real Scraping/LLMs."""
    
    # We must mock the heavy nodes from state.py imported into app.py
    mocker.patch('app.web_researcher', return_value={"news_items": [{"title": "Mock Title", "source": "Mock Source"}], "content_dir": "/tmp"})
    mocker.patch('app.writer_node', return_value={"podcast_script": "Mock Script"})
    mocker.patch('app.voice_node', return_value={"audio_path": "/tmp/mock.mp3"})

    at = AppTest.from_file("app.py", default_timeout=30).run()
    
    # Initialize session state for the test environment
    at.session_state["manual_news"] = None
    at.session_state["manual_state"] = {"news_items": [], "content_dir": "", "podcast_script": "", "audio_path": "", "metrics": {}}
    
    # Find and click the "Fetch News Now" button
    # It's the first button in the app
    fetch_btn = at.button[0]
    assert fetch_btn.label == "1. Fetch News Now"
    
    # Simulate a user clicking it
    fetch_btn.click().run()
    
    # It should have updated the session state and shown a success message
    assert len(at.success) > 0
    assert "Successfully fetched 1 news items!" in at.success[0].value
    
    # Now there should be two more buttons available (Read & Audio)
    assert len(at.button) == 3
    
    read_btn = at.button[1]
    assert "2a. Generate Script" in read_btn.label
    
    audio_btn = at.button[2]
    assert "2b. Generate Full Podcast" in audio_btn.label
    
    # Click generating full podcast
    audio_btn.click().run()
    
    # Wait for completion success message
    assert "Podcast fully synthesized!" in at.success[-1].value
