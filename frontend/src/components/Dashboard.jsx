import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Play, Pause, Activity, Cpu, Database, DollarSign } from 'lucide-react';

const API_BASE = 'http://localhost:8000';

const Dashboard = () => {
  const [dates, setDates] = useState([]);
  const [selectedDate, setSelectedDate] = useState('');
  const [podcastData, setPodcastData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchDates();
  }, []);

  useEffect(() => {
    if (selectedDate) {
      fetchPodcastData(selectedDate);
    }
  }, [selectedDate]);

  const fetchDates = async () => {
    try {
      const res = await axios.get(`${API_BASE}/dates`);
      setDates(res.data.dates);
      if (res.data.dates.length > 0) {
        setSelectedDate(res.data.dates[0]);
      } else {
        setLoading(false);
      }
    } catch (err) {
      console.error("Failed to fetch dates", err);
      setLoading(false);
    }
  };

  const fetchPodcastData = async (date) => {
    setLoading(true);
    try {
      const res = await axios.get(`${API_BASE}/podcast/${date}`);
      setPodcastData(res.data);
    } catch (err) {
      console.error("Failed to fetch podcast data", err);
      setPodcastData(null);
    } finally {
      setLoading(false);
    }
  };

  if (loading && !podcastData) {
    return <div className="card">Loading telemetry...</div>;
  }

  if (dates.length === 0) {
    return (
      <div className="card" style={{ textAlign: 'center', padding: '3rem' }}>
        <h2 style={{ color: 'var(--text-secondary)' }}>No Podcasts Generated Yet</h2>
        <p>Head over to the Control Center to start your first daily run.</p>
      </div>
    );
  }

  return (
    <div className="grid grid-cols-2">
      {/* LEFT COLUMN: Metrics */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
        <div className="card">
          <h3>🗓 Overview</h3>
          <select 
            value={selectedDate} 
            onChange={(e) => setSelectedDate(e.target.value)}
          >
            {dates.map(date => (
              <option key={date} value={date}>{date}</option>
            ))}
          </select>
        </div>

        {podcastData?.metrics && (
          <div className="card">
            <h3>💻 System Health</h3>
            <div style={{ display: 'flex', gap: '2rem', marginTop: '1rem' }}>
              <div>
                <span style={{ color: 'var(--text-secondary)', display: 'block', fontSize: '0.875rem' }}><Cpu size={16} style={{ verticalAlign: 'middle', marginRight: '4px' }}/> CPU</span>
                <span style={{ fontSize: '1.5rem', fontWeight: 'bold', color: 'var(--accent-color)' }}>
                  {podcastData.metrics?.system_health_start?.cpu_percent || 0}%
                </span>
              </div>
              <div>
                <span style={{ color: 'var(--text-secondary)', display: 'block', fontSize: '0.875rem' }}><Database size={16} style={{ verticalAlign: 'middle', marginRight: '4px' }}/> RAM</span>
                <span style={{ fontSize: '1.5rem', fontWeight: 'bold', color: 'var(--accent-color)' }}>
                  {podcastData.metrics?.system_health_start?.ram_gb || 0} GB
                </span>
              </div>
            </div>

            <hr style={{ margin: '1.5rem 0', borderColor: 'var(--border-color)', borderStyle: 'solid', borderWidth: '1px 0 0 0' }} />
            
            <h3>🧠 LLM Stats</h3>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', marginTop: '1rem' }}>
              <div>
                <span style={{ color: 'var(--text-secondary)', display: 'block', fontSize: '0.875rem' }}>Model</span>
                <span style={{ fontWeight: 'bold' }}>{podcastData.metrics?.llm_usage?.model || 'N/A'}</span>
              </div>
              <div>
                <span style={{ color: 'var(--text-secondary)', display: 'block', fontSize: '0.875rem' }}><Activity size={16} style={{ verticalAlign: 'middle', marginRight: '4px' }}/> Tokens Built</span>
                <span style={{ fontWeight: 'bold' }}>{podcastData.metrics?.llm_usage?.total_tokens || 0}</span>
              </div>
              <div>
                <span style={{ color: 'var(--text-secondary)', display: 'block', fontSize: '0.875rem' }}><DollarSign size={16} style={{ verticalAlign: 'middle', marginRight: '4px' }}/> Total Cost</span>
                <span style={{ fontSize: '1.5rem', fontWeight: 'bold', color: 'var(--success-color)' }}>
                  ${parseFloat(podcastData.metrics?.llm_usage?.cost_usd || 0).toFixed(6)}
                </span>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* RIGHT COLUMN: Player & Content */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
        <div className="card" style={{ background: 'var(--bg-tertiary)' }}>
          <h2 style={{ marginBottom: '1rem' }}>Podcast for {selectedDate}</h2>
          
          {podcastData?.has_audio ? (
            <div style={{ padding: '1rem', background: 'var(--bg-color)', borderRadius: 'var(--radius)', border: '1px solid var(--border-color)' }}>
              <audio 
                controls 
                src={`${API_BASE}/audio/${selectedDate}`} 
                style={{ width: '100%', height: '40px' }}
              />
            </div>
          ) : (
            <div style={{ padding: '1rem', color: 'var(--warning-color)', background: 'var(--bg-color)', borderRadius: 'var(--radius)' }}>
              No audio recorded for this session.
            </div>
          )}
        </div>

        {podcastData?.news && podcastData.news.length > 0 && (
          <div className="card">
            <h3>📰 News Sources</h3>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
              {podcastData.news.map((item, idx) => (
                <div key={idx} style={{ paddingBottom: '1rem', borderBottom: idx < podcastData.news.length - 1 ? '1px solid var(--border-color)' : 'none' }}>
                  <a href={item.source} target="_blank" rel="noopener noreferrer" style={{ color: 'var(--accent-color)', textDecoration: 'none', fontWeight: 'bold' }}>
                    {item.title}
                  </a>
                  <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem', marginTop: '0.5rem', display: '-webkit-box', WebkitLineClamp: 2, WebkitBoxOrient: 'vertical', overflow: 'hidden' }}>
                    {item.content}
                  </p>
                </div>
              ))}
            </div>
          </div>
        )}

        {podcastData?.script && (
          <div className="card">
            <h3>📝 Podcast Script</h3>
            <div style={{ 
              background: 'var(--bg-color)', 
              padding: '1rem', 
              borderRadius: 'var(--radius)', 
              maxHeight: '300px', 
              overflowY: 'auto',
              border: '1px solid var(--border-color)',
              fontSize: '0.875rem',
              lineHeight: '1.6',
              whiteSpace: 'pre-wrap'
            }}>
              {podcastData.script}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

export default Dashboard;
