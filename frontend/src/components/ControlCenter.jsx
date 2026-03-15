import React, { useState } from 'react';
import axios from 'axios';
import { RefreshCw, FileText, Mic } from 'lucide-react';

const API_BASE = 'http://localhost:8000';

const ControlCenter = () => {
  const [loadingStep, setLoadingStep] = useState(null); // 'news', 'script', 'audio'
  const [state, setState] = useState({
    news_items: [],
    content_dir: '',
    podcast_script: '',
    audio_path: '',
    metrics: {}
  });

  const handleFetchNews = async () => {
    setLoadingStep('news');
    try {
      const res = await axios.post(`${API_BASE}/generate/news`, state);
      setState(res.data);
    } catch (err) {
      console.error(err);
      alert('Failed to fetch news!');
    } finally {
      setLoadingStep(null);
    }
  };

  const handleGenerateScript = async () => {
    setLoadingStep('script');
    try {
      const res = await axios.post(`${API_BASE}/generate/script`, state);
      setState(res.data);
    } catch (err) {
      console.error(err);
      alert('Failed to generate script!');
    } finally {
      setLoadingStep(null);
    }
  };

  const handleGenerateAudio = async () => {
    setLoadingStep('audio');
    try {
      // Must generate script first if empty
      let currentState = { ...state };
      if (!currentState.podcast_script) {
        const scriptRes = await axios.post(`${API_BASE}/generate/script`, currentState);
        currentState = scriptRes.data;
        setState(currentState);
      }
      const audioRes = await axios.post(`${API_BASE}/generate/audio`, currentState);
      setState(audioRes.data);
      alert('Podcast Audio Synthesized!');
    } catch (err) {
      console.error(err);
      alert('Failed to generate audio!');
    } finally {
      setLoadingStep(null);
    }
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      <div className="card">
        <h2>Control Center</h2>
        <p style={{ color: 'var(--text-secondary)', marginBottom: '1.5rem' }}>
          Manually trigger the agent pipeline right here to generate the podcast on-demand.
        </p>

        <div className="grid grid-cols-2" style={{ gap: '2rem' }}>
          
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            <button 
              className="btn" 
              onClick={handleFetchNews} 
              disabled={loadingStep !== null}
            >
              <RefreshCw className={loadingStep === 'news' ? "animate-spin" : ""} size={18} />
              1. Fetch Latest News
            </button>

            {state.news_items?.length > 0 && (
              <div style={{ background: 'var(--bg-tertiary)', padding: '1rem', borderRadius: 'var(--radius)', border: '1px solid var(--border-color)' }}>
                <h4 style={{ marginBottom: '0.5rem' }}>Current News Buffer:</h4>
                <ul style={{ paddingLeft: '1.5rem', fontSize: '0.875rem', display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                  {state.news_items.map((item, i) => (
                    <li key={i}><strong>{item.title}</strong></li>
                  ))}
                </ul>
              </div>
            )}
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            <button 
              className="btn" 
              onClick={handleGenerateScript} 
              disabled={loadingStep !== null || state.news_items.length === 0}
            >
              <FileText className={loadingStep === 'script' ? "animate-pulse" : ""} size={18} />
              2a. Generate Script (Read Only)
            </button>

            <button 
              className="btn" 
              style={{ background: 'var(--success-color)' }}
              onClick={handleGenerateAudio} 
              disabled={loadingStep !== null || state.news_items.length === 0}
            >
              <Mic className={loadingStep === 'audio' ? "animate-pulse" : ""} size={18} />
              2b. Synthesize Full Audio
            </button>

            {state.audio_path && (
              <div style={{ marginTop: '1rem', padding: '1rem', background: 'var(--bg-tertiary)', borderRadius: 'var(--radius)', border: '1px solid var(--border-color)' }}>
                <p style={{ color: 'var(--success-color)', fontWeight: 'bold', marginBottom: '0.5rem' }}>✅ Audio Ready</p>
                <audio controls src={`${API_BASE}/audio/${state.content_dir.split('/').pop()}`} style={{ width: '100%' }} />
              </div>
            )}
          </div>

        </div>

        {state.podcast_script && (
          <div style={{ marginTop: '2rem' }}>
            <h3>Generated Script</h3>
            <textarea 
              readOnly 
              value={state.podcast_script} 
              style={{ height: '300px', resize: 'vertical' }} 
            />
          </div>
        )}

      </div>
      
      {/* Small custom CSS for animations */}
      <style>{`
        .animate-spin { animation: spin 1s linear infinite; }
        .animate-pulse { animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite; }
        @keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
        @keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: .5; } }
      `}</style>
    </div>
  );
};

export default ControlCenter;
