// UI Settings > API Connections (strict UI only, no real API calls)
// Pure UI, stubs only, no business logic, no backend impact
// Placeholders for secure storage, no clear API keys

import React, { useState } from 'react';

const PLATFORMS = [
  { id: 'meta', name: 'Meta/Instagram' },
  { id: 'tiktok', name: 'TikTok' },
  { id: 'youtube', name: 'YouTube' },
  { id: 'google', name: 'Google' },
  { id: 'other', name: 'Autre' },
];

// Stub/mock data (no sensitive info)
const initialConnections = PLATFORMS.map(p => ({
  ...p,
  status: 'Non configuré', // 'OK', 'Erreur'
  lastUpdate: null,
  idValue: '',
}));

export default function SettingsApiConnections() {
  const [connections, setConnections] = useState(initialConnections);
  const [modal, setModal] = useState({ open: false, platform: null });
  const [apiKeyInput, setApiKeyInput] = useState('');
  const [showApiKey, setShowApiKey] = useState(false);
  const [nameInput, setNameInput] = useState('');

  // Placeholder for secure storage (no cleartext)
  // TODO: Implémenter stockage chiffré local (phase ultérieure)

  const handleConfigure = (platform) => {
    setModal({ open: true, platform });
    setApiKeyInput('');
    setNameInput('');
    setShowApiKey(false);
  };

  const handleSave = () => {
    // No real API key storage, just update status for UI demo
    setConnections(connections.map(c =>
      c.id === modal.platform.id
        ? { ...c, status: 'OK', lastUpdate: new Date().toLocaleString() }
        : c
    ));
    setModal({ open: false, platform: null });
    setApiKeyInput('');
    setNameInput('');
    setShowApiKey(false);
  };

  const handleTest = (platform) => {
    // Stub: always returns OK for demo
    setConnections(connections.map(c =>
      c.id === platform.id
        ? { ...c, status: 'OK', lastUpdate: new Date().toLocaleString() }
        : c
    ));
  };

  const handleDisconnect = (platform) => {
    setConnections(connections.map(c =>
      c.id === platform.id
        ? { ...c, status: 'Non configuré', lastUpdate: new Date().toLocaleString() }
        : c
    ));
  };

  const handleCopyId = (platform) => {
    // Stub: copy fake ID
    navigator.clipboard.writeText('user-id-placeholder');
  };

  return (
    <div style={{ padding: 32, maxWidth: 600, margin: '0 auto' }}>
      <h2>Paramètres / Connexions API utilisateur</h2>
      <div style={{ display: 'flex', flexDirection: 'column', gap: 24 }}>
        {connections.map(platform => (
          <div key={platform.id} style={{ border: '1px solid #ccc', borderRadius: 8, padding: 16, background: '#fafbfc' }}>
            <div style={{ fontWeight: 'bold', fontSize: 18 }}>{platform.name}</div>
            <div style={{ margin: '8px 0' }}>
              Statut : <b>{platform.status}</b>
              {platform.lastUpdate && (
                <span style={{ marginLeft: 16, color: '#888' }}>Dernière mise à jour : {platform.lastUpdate}</span>
              )}
            </div>
            <div style={{ display: 'flex', gap: 12, marginTop: 8 }}>
              <button onClick={() => handleConfigure(platform)}>Configurer</button>
              <button onClick={() => handleTest(platform)}>Tester</button>
              <button onClick={() => handleDisconnect(platform)}>Déconnecter</button>
              <button onClick={() => handleCopyId(platform)}>Copier ID</button>
            </div>
          </div>
        ))}
      </div>
      {modal.open && (
        <div style={{ position: 'fixed', top: 0, left: 0, width: '100vw', height: '100vh', background: 'rgba(0,0,0,0.3)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <div style={{ background: '#fff', borderRadius: 8, padding: 32, minWidth: 320 }}>
            <h3>Configurer {modal.platform.name}</h3>
            <div style={{ marginBottom: 12 }}>
              <label>Nom (optionnel) :<br />
                <input value={nameInput} onChange={e => setNameInput(e.target.value)} />
              </label>
            </div>
            <div style={{ marginBottom: 12 }}>
              <label>Clé API / Token :<br />
                <input
                  type={showApiKey ? 'text' : 'password'}
                  value={apiKeyInput}
                  onChange={e => setApiKeyInput(e.target.value)}
                  autoComplete="off"
                  style={{ width: '100%' }}
                />
              </label>
              <button
                style={{ marginTop: 4 }}
                onClick={() => {
                  setShowApiKey(true);
                  setTimeout(() => setShowApiKey(false), 5000);
                }}
              >Afficher 5s</button>
            </div>
            <div style={{ display: 'flex', gap: 12, marginTop: 16 }}>
              <button onClick={handleSave}>Enregistrer</button>
              <button onClick={() => setModal({ open: false, platform: null })}>Annuler</button>
            </div>
            <div style={{ color: '#c00', marginTop: 16, fontSize: 13 }}>
              Jamais afficher ni logger la clé. Stockage chiffré local requis (TODO phase ultérieure).
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
