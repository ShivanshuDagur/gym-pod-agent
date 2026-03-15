import React from 'react';

const ThemeSwitcher = ({ currentTheme, onThemeChange }) => {
  const themes = [
    { id: 'light', label: 'Light' },
    { id: 'dark', label: 'Dark' },
    { id: 'cyber', label: 'Cyberpunk' }
  ];

  return (
    <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
      <label style={{ fontSize: '0.875rem', color: 'var(--text-secondary)' }}>Theme:</label>
      <div style={{ display: 'flex', background: 'var(--bg-secondary)', borderRadius: 'var(--radius)', padding: '0.25rem' }}>
        {themes.map(theme => (
          <button
            key={theme.id}
            onClick={() => onThemeChange(theme.id)}
            style={{
              padding: '0.5rem 1rem',
              border: 'none',
              background: currentTheme === theme.id ? 'var(--bg-color)' : 'transparent',
              color: currentTheme === theme.id ? 'var(--text-primary)' : 'var(--text-secondary)',
              borderRadius: 'var(--radius)',
              cursor: 'pointer',
              fontWeight: currentTheme === theme.id ? '600' : '400',
              boxShadow: currentTheme === theme.id ? 'var(--card-shadow)' : 'none',
              transition: 'var(--transition)'
            }}
          >
            {theme.label}
          </button>
        ))}
      </div>
    </div>
  );
};

export default ThemeSwitcher;
