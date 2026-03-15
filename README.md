# 🎧 Gym Pod Agent

A state-of-the-art AI-driven podcast automation system. Gym Pod Agent automatically scrapes the latest AI news, generates a conversational script in the style of a podcast (Joe Rogan & Jamie), and synthesizes high-quality neural audio files—all served through a modern, theme-able React dashboard.

## 🚀 Features

- **Automated Research**: Automatically scrapes TechCrunch, The Verge, and Wired for the latest AI breakthroughs.
- **AI-Powered Scriptwriting**: Uses LangGraph and Gemini 2.5 Flash to generate natural, conversational podcast scripts with "breath" engineering (filler words, pauses).
- **Next-Gen Neural TTS**: High-fidelity voices utilizing Microsoft's `MultilingualNeural` models for uncannily human narration.
- **Modern Dashboard**: A ReactJS frontend built with Vite, featuring dynamic theming (Light, Dark, Cyberpunk) using Vanilla CSS variables.
- **FastAPI Backend**: A high-performance bridge between the AI logic and the frontend.
- **Daily Scheduling**: Integrated scheduler to run automatically every midnight.

## 🏗 Project Structure

- `agent.py`: The core LangGraph entry point for the AI pipeline.
- `state.py`: Contains the logic for the Researcher, Writer, and Voice nodes.
- `api.py`: FastAPI application exposing REST endpoints for the frontend.
- `frontend/`: ReactJS application (Vite template).
- `run_daily.py`: Background scheduler for daily automated runs.
- `content/`: (Ignored in Git) Stores all generated news, scripts, audio, and metrics.

## 🛠 Setup & Installation

### 1. Prerequisites
- Python 3.10+
- Node.js & NPM
- FFmpeg (for audio processing)

### 2. Environment Variables
Create a `.env` file in the root directory:
```env
GOOGLE_API_KEY=your_google_api_key
TAVILY_API_KEY=your_tavily_api_key (optional fallback)
LLM_PROVIDER=google
LLM_MODEL=gemini-2.5-flash
```

### 3. Install Dependencies
```bash
# Install Python dependencies
pip install -r requirements.txt

# Install Frontend dependencies
cd frontend
npm install
```

## 🏃‍♂️ Running the App

### Start the Backend (API)
```bash
uvicorn api:app --reload
```

### Start the Frontend (UI)
```bash
cd frontend
npm run dev
```

### Start the Scheduler (Daily Automation)
```bash
python run_daily.py
```

## 🎨 Theming

You can customize the design guide or add new themes anytime by modifying `frontend/src/index.css`. The app uses **Vanilla CSS Variables** to manage colors, typography, and spacing globally.

---

Built with ❤️ by the Gym Pod Agent team.
