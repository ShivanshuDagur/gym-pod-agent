import React, { useState, useEffect } from 'react';
import Dashboard from './components/Dashboard';
import ControlCenter from './components/ControlCenter';
import ThemeSwitcher from './components/ThemeSwitcher';
import { Home, Settings, Headphones } from 'lucide-react';

function App() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [theme, setTheme] = useState('cyber');

  // Apply theme to document element
  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
  }, [theme]);

  return (
    <div className="container">
      {/* Header */}
      <header style={{ 
        display: 'flex', 
        justifyContent: 'space-between', 
        alignItems: 'center', 
        marginBottom: '2rem',
        paddingBottom: '1.5rem',
        borderBottom: '1px solid var(--border-color)'
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
          <Headphones size={32} color="var(--accent-color)" />
          <h1 style={{ margin: 0, fontSize: '2rem' }}>Gym Pod Agent</h1>
        </div>
        
        <ThemeSwitcher currentTheme={theme} onThemeChange={setTheme} />
      </header>

      {/* Main Content Area */}
      <main>
        {/* Navigation Tabs */}
        <nav style={{ display: 'flex', gap: '1rem', marginBottom: '2rem' }}>
          <button 
            className={`btn ${activeTab === 'dashboard' ? 'active' : ''}`}
            onClick={() => setActiveTab('dashboard')}
            style={{ 
              background: activeTab === 'dashboard' ? 'var(--accent-color)' : 'var(--bg-tertiary)',
              color: activeTab === 'dashboard' ? '#fff' : 'var(--text-primary)',
              boxShadow: activeTab === 'dashboard' ? 'var(--card-shadow)' : 'none'
            }}
          >
            <Home size={18} />
            Dashboard & Player
          </button>
          <button 
            className={`btn ${activeTab === 'control' ? 'active' : ''}`}
            onClick={() => setActiveTab('control')}
            style={{ 
              background: activeTab === 'control' ? 'var(--accent-color)' : 'var(--bg-tertiary)',
              color: activeTab === 'control' ? '#fff' : 'var(--text-primary)',
              boxShadow: activeTab === 'control' ? 'var(--card-shadow)' : 'none'
            }}
          >
            <Settings size={18} />
            Control Center
          </button>
        </nav>

        {/* Dynamic Views */}
        <div className="view-container" style={{ animation: 'fadeIn 0.3s ease-in-out' }}>
          {activeTab === 'dashboard' && <Dashboard />}
          {activeTab === 'control' && <ControlCenter />}
        </div>
      </main>

      <style>{`
        @keyframes fadeIn {
          from { opacity: 0; transform: translateY(10px); }
          to { opacity: 1; transform: translateY(0); }
        }
      `}</style>
    </div>
  );
}

export default App;
