// Simple router stub for UI navigation (no backend, no logic)
// Usage: <AppRouter /> in main UI entry point
import React, { useState } from 'react';
import SettingsApiConnections from './settings_api_connections.jsx';
import SettingsIcon from './SettingsIcon.jsx';

function MainScreen({ onSettings }) {
  return (
    <div style={{ position: 'relative', minHeight: 400 }}>
      <SettingsIcon onClick={onSettings} />
      {/* ...existing main screen UI... */}
      <div style={{ textAlign: 'center', marginTop: 120 }}>
        <h1>UNIVERSAL</h1>
        {/* ...boutons modes... */}
      </div>
    </div>
  );
}

export default function AppRouter() {
  const [route, setRoute] = useState('main');
  return route === 'settings' ? (
    <SettingsApiConnections />
  ) : (
    <MainScreen onSettings={() => setRoute('settings')} />
  );
}
