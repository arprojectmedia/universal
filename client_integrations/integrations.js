/* ═══════════════════════════════════════════════════════════════════════════
   UNIVERSAL PRO - INTÉGRATIONS & API - LOGIQUE FRONTEND
   ═══════════════════════════════════════════════════════════════════════════
   Architecture: Vanilla JavaScript (pas de framework)
   API Base: http://127.0.0.1:8000
   ═══════════════════════════════════════════════════════════════════════════ */

const API_BASE = 'http://127.0.0.1:8000';

// ═══════════════════════════════════════════════════════════════════════════
// INITIALISATION
// ═══════════════════════════════════════════════════════════════════════════

document.addEventListener('DOMContentLoaded', async () => {
    // Initialiser le système i18n
    if (window.initI18n) {
        await window.initI18n();
    }
    
    // Charger le statut des clés API
    await loadAPIKeysStatus();
    
    // Charger les modules disponibles
    await loadModules();
    
    // Initialiser les événements
    initializeEventListeners();
});

// ═══════════════════════════════════════════════════════════════════════════
// UTILITAIRES
// ═══════════════════════════════════════════════════════════════════════════

/**
 * Effectue un appel API
 */
async function fetchAPI(endpoint, method = 'GET', body = null) {
    const options = {
        method,
        headers: {
            'Content-Type': 'application/json',
        }
    };

    if (body) {
        options.body = JSON.stringify(body);
    }

    try {
        const response = await fetch(`${API_BASE}${endpoint}`, options);
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.detail || `Erreur HTTP ${response.status}`);
        }

        return await response.json();
    } catch (error) {
        console.error(`[API Error] ${endpoint}:`, error);
        throw error;
    }
}

/**
 * Affiche un message de statut (avec support i18n)
 */
function showStatus(message, type = 'info') {
    const statusDiv = document.getElementById('saveStatus');
    
    // Utiliser la traduction si disponible et si la clé existe
    let displayMessage = message;
    if (window.t && message.startsWith('integrations.')) {
        displayMessage = window.t(message);
    }
    
    statusDiv.textContent = displayMessage;
    statusDiv.className = `status-message ${type}`;
    statusDiv.style.display = 'block';

    // Auto-hide après 5 secondes pour les succès
    if (type === 'success') {
        setTimeout(() => {
            statusDiv.style.display = 'none';
        }, 5000);
    }
}

// ═══════════════════════════════════════════════════════════════════════════
// GESTION DES CLÉS API
// ═══════════════════════════════════════════════════════════════════════════

/**
 * Charge l'état des clés API (sans les valeurs en clair)
 */
async function loadAPIKeysStatus() {
    try {
        // Appeler le nouvel endpoint status (simple et sécurisé)
        const data = await fetchAPI('/api/client/integrations/status', 'GET');

        // Afficher les statuts des clés
        const openaiStatus = document.getElementById('openai_key_status');
        const secondaryStatus = document.getElementById('secondary_key_status');

        // Nouveau format: {openai: {configured: bool}, anthropic: {configured: bool}, ...}
        if (openaiStatus) {
            if (data.openai && data.openai.configured) {
                openaiStatus.textContent = '✅ Configurée';
                openaiStatus.title = 'Clé OpenAI configurée';
                openaiStatus.style.color = '#10b981';
            } else {
                openaiStatus.textContent = '⚠️ Non configurée';
                openaiStatus.title = 'Clé OpenAI manquante';
                openaiStatus.style.color = '#f59e0b';
            }
        }

        if (secondaryStatus) {
            // Note: secondary_key n'existe pas dans le nouveau format, on vérifie anthropic comme exemple
            if (data.anthropic && data.anthropic.configured) {
                secondaryStatus.textContent = '✅ Configurée';
                secondaryStatus.title = 'Clé secondaire configurée';
                secondaryStatus.style.color = '#10b981';
            } else {
                secondaryStatus.textContent = '';
            }
        }

    } catch (error) {
        console.error('[Load API Keys Status Error]:', error);
        
        // Ne montrer l'erreur que si c'est une vraie erreur réseau/serveur
        // Pas si c'est juste qu'aucune clé n'est configurée
        const openaiStatus = document.getElementById('openai_key_status');
        if (openaiStatus) {
            openaiStatus.textContent = '⚠️ Non configurée';
            openaiStatus.style.color = '#f59e0b';
        }
        
        // Ne pas afficher de message d'erreur rouge par défaut
        // L'utilisateur verra simplement "Non configurée" pour chaque clé
    }
}

/**
 * Sauvegarde les clés API
 */
async function saveAPIKeys(event) {
    event.preventDefault();

    const openaiKey = document.getElementById('openai_key').value.trim();
    const secondaryKey = document.getElementById('secondary_key').value.trim();
    const secondaryKeyName = document.getElementById('secondary_key_name').value.trim();

    // Validation
    if (!openaiKey && !secondaryKey) {
        showStatus('Veuillez entrer au moins une clé API', 'warning');
        return;
    }

    // Validation clé OpenAI (doit commencer par sk-)
    if (openaiKey && !openaiKey.startsWith('sk-')) {
        showStatus('La clé OpenAI doit commencer par "sk-"', 'error');
        return;
    }

    // Afficher un indicateur de chargement
    const submitBtn = event.target.querySelector('button[type="submit"]');
    const btnText = submitBtn.querySelector('.btn-text');
    const originalText = btnText.textContent;
    btnText.textContent = 'Chiffrement et sauvegarde...';
    submitBtn.disabled = true;

    try {
        const payload = {
            openai_key: openaiKey || undefined,
            secondary_key: secondaryKey || undefined,
            secondary_provider: secondaryKeyName || undefined
        };

        const result = await fetchAPI('/api/client/integrations', 'POST', payload);

        if (result.success) {
            const message = window.t ? window.t(result.message_key) : result.message_key;
            showStatus('✅ ' + message, 'success');
            
            // Effacer les champs (sécurité)
            document.getElementById('openai_key').value = '';
            document.getElementById('secondary_key').value = '';
            
            // Recharger le statut
            await loadAPIKeysStatus();
        } else {
            const message = window.t ? window.t(result.message_key) : result.message_key;
            showStatus('❌ ' + message, 'error');
        }

    } catch (error) {
        console.error('[Save API Keys Error]:', error);
        showStatus('❌ ' + error.message, 'error');
    } finally {
        btnText.textContent = originalText;
        submitBtn.disabled = false;
    }
}

// ═══════════════════════════════════════════════════════════════════════════
// GESTION DES MODULES COMPLÉMENTAIRES
// ═══════════════════════════════════════════════════════════════════════════

/**
 * Charge la liste des modules complémentaires
 */
async function loadModules() {
    const container = document.getElementById('modulesContainer');

    try {
        const data = await fetchAPI('/api/client/modules', 'GET');
        const modules = data.modules;

        if (!modules || modules.length === 0) {
            container.innerHTML = '<p class="loading">Aucun module disponible</p>';
            return;
        }

        // Générer les cartes des modules
        container.innerHTML = modules.map(module => `
            <div class="module-card ${module.status}" data-module-id="${module.id}" data-requires-contact="${module.requires_contact}">
                <div class="module-header">
                    <span class="module-icon">${module.icon}</span>
                    <h3 class="module-title">${module.name}</h3>
                </div>
                <p class="module-description">${module.description}</p>
                <div class="module-status ${module.status}">
                    ${module.status === 'locked' ? '🔒 Verrouillé' : 
                      module.status === 'active' ? '✅ Actif' : 
                      '🔓 Disponible'}
                </div>
            </div>
        `).join('');

        // Ajouter les event listeners sur les modules verrouillés
        document.querySelectorAll('.module-card.locked').forEach(card => {
            card.addEventListener('click', () => {
                const moduleName = card.querySelector('.module-title').textContent;
                openModuleModal(moduleName);
            });
        });

    } catch (error) {
        console.error('[Load Modules Error]:', error);
        container.innerHTML = '<p class="loading">Erreur lors du chargement des modules</p>';
    }
}

// ═══════════════════════════════════════════════════════════════════════════
// GESTION DU MODAL
// ═══════════════════════════════════════════════════════════════════════════

/**
 * Ouvre le modal pour un module verrouillé
 */
function openModuleModal(moduleName) {
    const modal = document.getElementById('moduleModal');
    const message = document.getElementById('moduleModalMessage');

    message.innerHTML = `
        Le module <strong>"${moduleName}"</strong> est une extension premium verrouillée.<br><br>
        Pour l'activer, veuillez contacter AR-Project. Notre équipe vous accompagnera 
        dans la configuration et l'activation de ce module.
    `;

    modal.style.display = 'flex';

    // Fermer le modal en cliquant sur l'overlay
    modal.querySelector('.modal-overlay').addEventListener('click', closeModuleModal);
}

/**
 * Ferme le modal
 */
function closeModuleModal() {
    const modal = document.getElementById('moduleModal');
    modal.style.display = 'none';
}

// Exposer la fonction globalement pour le bouton HTML
window.closeModuleModal = closeModuleModal;

// ═══════════════════════════════════════════════════════════════════════════
// GESTION DE LA VISIBILITÉ DES MOTS DE PASSE
// ═══════════════════════════════════════════════════════════════════════════

/**
 * Toggle visibilité des clés API
 */
function setupPasswordToggles() {
    document.querySelectorAll('.btn-toggle-visibility').forEach(btn => {
        btn.addEventListener('click', () => {
            const targetId = btn.getAttribute('data-target');
            const input = document.getElementById(targetId);

            if (input.type === 'password') {
                input.type = 'text';
                btn.textContent = '🙈';
                btn.title = 'Masquer';
            } else {
                input.type = 'password';
                btn.textContent = '👁️';
                btn.title = 'Afficher';
            }
        });
    });
}

// ═══════════════════════════════════════════════════════════════════════════
// FERMETURE DU MODAL AVEC ÉCHAP
// ═══════════════════════════════════════════════════════════════════════════

document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
        closeModuleModal();
    }
});

// ═══════════════════════════════════════════════════════════════════════════
// INITIALISATION AU CHARGEMENT DE LA PAGE
// ═══════════════════════════════════════════════════════════════════════════

document.addEventListener('DOMContentLoaded', async () => {
    console.log('[Universal Pro - Intégrations & API] Initialisation...');

    // Charger l'état des clés API
    await loadAPIKeysStatus();

    // Charger les modules complémentaires
    await loadModules();

    // Setup password toggles
    setupPasswordToggles();

    // Setup formulaire de sauvegarde
    const form = document.getElementById('apiKeysForm');
    form.addEventListener('submit', saveAPIKeys);

    // Setup bouton de fermeture du modal
    const modalCloseBtn = document.querySelector('.modal-close');
    if (modalCloseBtn) {
        modalCloseBtn.addEventListener('click', closeModuleModal);
    }

    console.log('[Universal Pro - Intégrations & API] ✅ Prêt');
});

// ═══════════════════════════════════════════════════════════════════════════
// GESTION DES ERREURS GLOBALES
// ═══════════════════════════════════════════════════════════════════════════

window.addEventListener('error', (event) => {
    console.error('[Global Error]:', event.error);
});

window.addEventListener('unhandledrejection', (event) => {
    console.error('[Unhandled Promise Rejection]:', event.reason);
});
