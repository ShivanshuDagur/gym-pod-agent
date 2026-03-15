import streamlit as st
import streamlit.components.v1 as components
import os
import json
import logging
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Import the nodes and state from our LangGraph setup
from state import AgentState, setup_daily_folder, web_researcher, writer_node, voice_node

load_dotenv()

# Setup Streamlit page configuration
st.set_page_config(page_title="Gym Pod Agent Dashboard", page_icon="🎧", layout="wide")

# --- Main Layout ---
col_title, col_toggle = st.columns([4, 1])
with col_title:
    st.title("🎧 Gym Pod Agent Dashboard")
with col_toggle:
    st.write("") # Spacer
    cyber_theme = st.toggle("⚡️ Cyber Theme", value=True)

if cyber_theme:
    # Custom CSS for Cyber-Athlete Theme
    st.markdown("""
    <style>
        /* Base sharpness */
        .stApp {
            background-color: #050810;
        }
        
        /* Neon Glow on Titles */
        h1, h2, h3 {
            color: #00ffcc !important;
            text-shadow: 0 0 10px #00ffcc40;
            text-transform: uppercase;
            letter-spacing: 2px;
            font-family: 'Courier New', Courier, monospace;
        }
        
        /* Sporty Metric Cards */
        div[data-testid="stMetricValue"] {
            color: #ff0055 !important;
            font-size: 2.2rem !important;
            font-weight: 900 !important;
            text-shadow: 0 0 12px #ff005550;
        }
        
        /* Sharp Containers */
        div[data-testid="stExpander"] {
            border: 1px solid #00ffcc40 !important;
            border-radius: 4px !important;
            background-color: #0a0e17 !important;
        }
        
        /* Neon Buttons */
        div[data-testid="stButton"] button {
            background: linear-gradient(45deg, #00ffcc, #0088ff);
            color: #050810 !important;
            font-weight: 900;
            text-transform: uppercase;
            border: none;
            border-radius: 2px;
            box-shadow: 0 0 15px #00ffcc60;
            transition: all 0.3s ease;
        }
        div[data-testid="stButton"] button:hover {
            transform: scale(1.02);
            box-shadow: 0 0 25px #00ffcc;
        }
        
        /* Accent lines */
        hr {
            border-color: #00ffcc40;
        }
        
        /* Calendar styling */
        div[data-testid="stDateInput"] input {
            border-radius: 2px;
            border: 1px solid #00ffcc80 !important;
            background-color: #0a0e17 !important;
            color: #00ffcc !important;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # --- Javascript Framework: Vanta.js & Three.js Injection ---
    components.html(
        """
        <!DOCTYPE html>
        <html>
        <head>
            <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r134/three.min.js"></script>
            <script src="https://cdn.jsdelivr.net/npm/vanta@latest/dist/vanta.net.min.js"></script>
        </head>
        <body style="margin: 0; padding: 0;">
            <div id="vanta-bg" style="width: 100vw; height: 180px; border: 1px solid #00ffcc40; border-radius: 4px; box-sizing: border-box;"></div>
            <script>
            window.onload = function() {
                VANTA.NET({
                    el: "#vanta-bg",
                    mouseControls: true,
                    touchControls: true,
                    gyroControls: false,
                    minHeight: 180.00,
                    minWidth: 200.00,
                    scale: 1.00,
                    scaleMobile: 1.00,
                    color: 0xff0055,
                    backgroundColor: 0x0a0e17,
                    points: 12.00,
                    maxDistance: 22.00,
                    spacing: 17.00
                })
            }
            </script>
        </body>
        </html>
        """,
        height=185,
    )
    st.write("") # Spacer

# --- Helper Functions ---
@st.cache_data
def get_available_dates():
    """Gets a list of dates that have content folders."""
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

# --- Main Layout ---
tab1, tab2 = st.tabs(["📊 Dashboard & Player", "⚙️ Control Center"])

# --- TAB 1: Dashboard & Player ---
with tab1:
    available_dates = get_available_dates()
    
    if not available_dates:
        st.info("No podcast data found yet. Go to the Control Center to generate one!")
    else:
        col1, col2 = st.columns([1, 3])
        
        with col1:
            st.subheader("🗓 Select Date")
            selected_date = st.date_input(
                "Date", 
                value=datetime.now().date(),
                max_value=datetime.now().date()
            )
            selected_date_str = selected_date.strftime("%Y-%m-%d")
            
            content_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "content", selected_date_str))
            
            if not os.path.exists(content_dir):
                st.warning(f"No podcast data generated for {selected_date_str}.")
                metrics = None
                audio_path = None
            else:
                metrics = load_json_file(os.path.join(content_dir, "metrics.json"))
                audio_path = os.path.join(content_dir, "podcast_final.mp3")
                
            if metrics:
                st.markdown("---")
                st.subheader("💻 System Health")
                health = metrics.get("system_health_start", {})
                st.metric("CPU Usage", f"{health.get('cpu_percent', 0)}%")
                st.metric("RAM Usage", f"{health.get('ram_gb', 0)} GB")
                
                st.markdown("---")
                st.subheader("🧠 LLM Stats")
                llm = metrics.get("llm_stats", {}).get("llm_usage", {})
                st.metric("Model", llm.get("model", "N/A"))
                st.metric("Tokens Built", llm.get("total_tokens", 0))
                # Format to fractions of a cent
                st.metric("Total Cost", f"${llm.get('cost_usd', 0):.6f}")

        with col2:
            st.subheader(f"Podcast for {selected_date_str}")
            
            if os.path.exists(content_dir) and os.path.exists(audio_path):
                st.audio(audio_path, format="audio/mp3")
            elif os.path.exists(content_dir):
                st.info("No audio file found for this date. It may still be generating or was only generated as text.")
                
            if os.path.exists(content_dir):
                with st.expander("View News Sources"):
                    news_data = load_json_file(os.path.join(content_dir, "scraped_news.json"))
                    if news_data:
                        for i, item in enumerate(news_data):
                            st.markdown(f"**{i+1}. {item['title']}**")
                            st.markdown(f"*{item['source']}*")
                    else:
                        st.write("No source data found.")
                        
                with st.expander("View Podcast Script"):
                    script_text = load_text_file(os.path.join(content_dir, "podcast_script.txt"))
                    if script_text:
                        st.text_area("Script", script_text, height=300, label_visibility="collapsed")
                    else:
                        st.write("No script found.")
                        
                with st.expander("View Application Logs"):
                    log_text = load_text_file(os.path.join(content_dir, "app.log"))
                    if log_text:
                        st.code(log_text, language="log")
                    else:
                        st.write("No logs found.")

# --- TAB 2: Control Center ---
with tab2:
    st.header("Manual Generation")
    st.write("Use this tab to manually trigger the agents if you don't want to wait for the midnight schedule.")
    
    # Initialize session state so we preserve data between button clicks
    if "manual_news" not in st.session_state:
        st.session_state.manual_news = None
    if "manual_state" not in st.session_state:
        st.session_state.manual_state = {"news_items": [], "content_dir": "", "podcast_script": "", "audio_path": "", "metrics": {}}

    if st.button("1. Fetch News Now", type="primary"):
        with st.spinner("Scraping the internet for AI news..."):
            # Update state with researcher node
            st.session_state.manual_state = web_researcher(st.session_state.manual_state)
            st.session_state.manual_news = st.session_state.manual_state.get("news_items", [])
            st.success(f"Successfully fetched {len(st.session_state.manual_news)} news items!")
            
    if st.session_state.manual_news:
        st.subheader("Current News Buffer:")
        for i, item in enumerate(st.session_state.manual_news):
            st.markdown(f"- **{item['title']}**")
            
        col3, col4 = st.columns(2)
        
        with col3:
            if st.button("2a. Generate Script (Read Only)"):
                with st.spinner("Writing the script..."):
                    result = writer_node(st.session_state.manual_state)
                    st.session_state.manual_state.update(result)
                    st.success("Script generated safely!")
                    st.text_area("Generated Script", st.session_state.manual_state.get("podcast_script"), height=400)
                    
        with col4:
            if st.button("2b. Generate Full Podcast (Audio)"):
                with st.spinner("Writing script and synthesizing voices (this takes a minute)..."):
                    # We must run the writer first to get the script, then voice
                    st.session_state.manual_state.update(writer_node(st.session_state.manual_state))
                    st.session_state.manual_state.update(voice_node(st.session_state.manual_state))
                    st.success("Podcast fully synthesized!")
                    st.audio(st.session_state.manual_state.get("audio_path"), format="audio/mp3")
