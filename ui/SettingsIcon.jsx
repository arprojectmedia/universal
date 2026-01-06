// Icône Paramètres à ajouter sur l’écran principal (UI only, no logic)
// À intégrer dans le composant principal d’accueil
import React from 'react';

export default function SettingsIcon({ onClick }) {
  return (
    <button
      title="Paramètres"
      style={{
        position: 'absolute',
        top: 24,
        right: 24,
        background: 'none',
        border: 'none',
        cursor: 'pointer',
        fontSize: 28,
      }}
      onClick={onClick}
      aria-label="Paramètres"
    >
      <span role="img" aria-label="Paramètres">⚙️</span>
    </button>
  );
}
