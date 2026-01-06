/* ======================================
   UNIVERSAL PRO - CLIENT DASHBOARD JS
   ====================================== */

// Configuration API
const API_BASE = '';

// Alias stricts pour langues (alignés sur script.py)
const langAliases = {
    "suisse": "fr-ch",
    "suisse romand": "fr-ch",
    "suisse allemand": "de-ch",
    "belge": "fr-be",
    "qu bec": "fr-ca",
    "canada": "fr-ca",
    "allemand": "de",
    "italien": "it",
    "espagnol": "es",
    "anglais": "en",
    "us": "en-US",
    "russe": "ru",
    "chinois": "zh"
};

// PHASE UI MODE SUPÉRIEUR STRICT
document.addEventListener('DOMContentLoaded', () => {
        // Ajoute le handler pour le mode Prestige
        const btnPrestige = document.querySelector('.mode-selector[data-mode="Prestige"]');
        if (btnPrestige) {
            btnPrestige.onclick = function() {
                document.querySelectorAll('.mode-selector').forEach(selector => {
                    selector.classList.remove('selected');
                });
                btnPrestige.classList.add('selected');
                currentMode = 'Prestige';
                document.getElementById('currentMode').innerHTML = `<span data-i18n="client.modes.current_mode">Mode actuel</span> : Prestige`;
            };
        }
    // Branche le bouton Mode Supérieur à la modale, ouverture inconditionnelle
    function openCreateProjectModal(mode) {
        const superiorModal = document.getElementById('superiorFlowModal');
        if (superiorModal) {
            superiorModal.style.display = 'flex';
            document.getElementById('superiorFlowResult').style.display = 'none';
            document.getElementById('superiorFlowMessage').innerHTML = '';
            document.getElementById('superiorFlowPaths').innerHTML = '';
        }
    }
    const btnOpenSuperiorModal = document.getElementById('btnOpenSuperiorModal');
    if (btnOpenSuperiorModal) {
        btnOpenSuperiorModal.onclick = function() {
            // Désactive tout overlay bloquant
            document.querySelectorAll('.modal-overlay, .loading-shimmer, .dashboard-blocker').forEach(el => {
                el.style.display = 'none';
                el.style.pointerEvents = 'none';
            });
            // Sélectionne le mode Supérieur
            document.querySelectorAll('.mode-selector').forEach(selector => {
                selector.classList.remove('selected');
            });
            btnOpenSuperiorModal.classList.add('selected');
            currentMode = 'Supérieur';
            document.getElementById('currentMode').innerHTML = `<span data-i18n="client.modes.current_mode">Mode actuel</span> : Superior`;
            // Ouvre la modale proprement
            openCreateProjectModal('superieur');
        };
    }
    if (btnCloseSuperiorModal && superiorModal) {
        btnCloseSuperiorModal.addEventListener('click', () => {
            superiorModal.style.display = 'none';
        });
    }
    const superiorForm = document.getElementById('superiorFlowForm');
    if (superiorForm) {
        superiorForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            const langSelect = document.getElementById('superiorLang');
            let language = langSelect.value.trim().toLowerCase();
            // Appliquer alias si nécessaire
            if (langAliases[language]) language = langAliases[language];
            const clientNameInput = document.getElementById('superiorClientName');
            const clientName = clientNameInput.value.trim();
            if (!clientName) {
                alert('Veuillez saisir le nom du client.');
                return;
            }
            document.getElementById('btnStartSuperior').disabled = true;
            try {
                // Générer project_path et output à partir de clientName
                const safeName = clientName.replace(/[^a-zA-Z0-9_-]/g, '');
                const project_path = `projects/${safeName}`;
                const output = `output/${safeName}`;
                const mode = "superieur";
                const res = await fetch(`${API_BASE}/api/ui/start-superieur-flow`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ language, client_name: clientName, project_path, mode, output })
                });
                const data = await res.json();
                if (res.ok && data.project_id) {
                    document.getElementById('superiorFlowResult').style.display = 'block';
                    document.getElementById('superiorFlowMessage').innerHTML = `<span style='color:#4caf50;'>Arborescence créée pour <b>${data.client_name_normalized}</b> (langue: <b>${data.language}</b>, mode: <b>${data.mode}</b>)</span>`;
                    let pathsHtml = `<ul style='margin-top:0.5rem;'>`;
                    pathsHtml += `<li><b>Dossier client :</b> <code>${data.client_path}</code></li>`;
                    pathsHtml += `<li><b>Dossier TEMP :</b> <code>${data.temp_dir}</code></li>`;
                    pathsHtml += `<li><b>Dossier exports :</b> <code>${data.exports_dir}</code></li>`;
                    pathsHtml += `<li><b>Dossier images :</b> <code>${data.images_dir}</code></li>`;
                    pathsHtml += `<li><b>Dossier vidéos :</b> <code>${data.videos_dir}</code></li>`;
                    pathsHtml += `<li><b>Dossier rejets :</b> <code>${data.rejets_dir}</code></li>`;
                    pathsHtml += `<li><b>Dossier accepter :</b> <code>${data.accepter_dir}</code></li>`;
                    pathsHtml += `</ul>`;
                    document.getElementById('superiorFlowPaths').innerHTML = pathsHtml;
                } else {
                    document.getElementById('superiorFlowResult').style.display = 'block';
                    document.getElementById('superiorFlowMessage').innerHTML = `<span style='color:#e53935;'>Erreur lors de la création du projet : ${data.detail || 'Erreur inconnue'}</span>`;
                    document.getElementById('superiorFlowPaths').innerHTML = '';
                }
            } catch (err) {
                document.getElementById('superiorFlowResult').style.display = 'block';
                document.getElementById('superiorFlowMessage').innerHTML = `<span style='color:#e53935;'>Erreur réseau ou serveur : ${err.message}</span>`;
                document.getElementById('superiorFlowPaths').innerHTML = '';
            }
            document.getElementById('btnStartSuperior').disabled = false;
        });
    }
});

// État global
let currentDashboardData = null;
let currentMode = 'Prestige';

/* ==========================================
   INITIALISATION
   ========================================== */

document.addEventListener('DOMContentLoaded', async () => {
    // Initialiser le système i18n
    await window.initI18n();
    
    // Charger les données du dashboard
    await loadDashboardData();
});

/* ==========================================
   CHARGEMENT INITIAL DU DASHBOARD
   ========================================== */

async function loadDashboardData() {
    try {
        const response = await fetch(`${API_BASE}/api/client/dashboard`);
        
        if (!response.ok) {
            throw new Error(`Erreur HTTP ${response.status}`);
        }

        const data = await response.json();
        currentDashboardData = data;

        // Mise à jour de toutes les sections
        updateLicenseSection(data.license);
        updateModesSection(data.license.mode);
        updateActivitySection(data.stats);
        updateVersionSection(data.version);
        
        // PRIORITÉ 7 RESTAURÉE: Charger les modules Premium
        await loadPremiumModules();

    } catch (error) {
        console.error('Erreur chargement dashboard:', error);
        showError('Impossible de charger les données du dashboard');
    }
}

/* ==========================================
   MISE À JOUR SECTION LICENCE
   ========================================== */

function updateLicenseSection(license) {
    // Statut
    const statusBadge = document.getElementById('licenseStatus');
    const statusText = document.getElementById('licenseStatusText');
    const expiryText = document.getElementById('licenseExpiryText');

    // Traduire le statut si possible
    const statusMap = {
        'active': 'client.license.status_active',
        'expired': 'client.license.status_expired',
        'suspended': 'client.license.status_suspended'
    };
    
    const statusKey = statusMap[license.status.toLowerCase()] || 'client.license.status_active';
    const translatedStatus = window.t ? window.t(statusKey) : license.status.toUpperCase();
    
    statusBadge.textContent = translatedStatus;
    statusBadge.className = 'status-badge ' + (license.status === 'active' ? 'active' : 'expired');

    const licenseLabel = window.t ? window.t('header.license') : 'Licence';
    const validUntilLabel = window.t ? window.t('header.validUntil') : 'Valable jusqu\'au';
    
    statusText.innerHTML = `<span data-i18n="header.license">${licenseLabel}</span> : ${translatedStatus}`;
    expiryText.innerHTML = `<span data-i18n="header.validUntil">${validUntilLabel}</span> ${formatDate(license.renewal_date)}`;

    // Informations détaillées
    document.getElementById('devicesInfo').textContent = 
        `${license.devices_used} / ${license.devices_max}`;
    document.getElementById('renewalDate').textContent = formatDate(license.renewal_date);
    document.getElementById('clientName').textContent = license.client_name || 'Non défini';

    // Réappliquer les traductions systématiquement
    if (window.applyTranslations) {
        window.applyTranslations();
    }
}

/* ==========================================
   MISE À JOUR SECTION MODES
   ========================================== */

function updateModesSection(mode) {
    currentMode = mode;

    // Normaliser le mode pour l'affichage (Supérieur → Superior pour match HTML)
    const normalizedMode = mode === "Supérieur" ? "Superior" : mode;

    // Retirer la sélection de tous les modes
    document.querySelectorAll('.mode-selector').forEach(selector => {
        selector.classList.remove('selected');
    });

    // Ajouter la classe selected au mode actuel
    document.querySelectorAll('.mode-selector').forEach(selector => {
        if (selector.getAttribute('data-mode') === normalizedMode) {
            selector.classList.add('selected');
        }
    });

    // Mettre à jour le texte du mode actuel (avec traduction)
    const currentModeText = window.t ? window.t('client.modes.current_mode') : 'Mode actuel';
    const displayMode = normalizedMode; // Afficher le nom anglais pour cohérence
    document.getElementById('currentMode').innerHTML = 
        `<span data-i18n="client.modes.current_mode">${currentModeText}</span> : ${displayMode}`;

    // Réappliquer les traductions systématiquement
    if (window.applyTranslations) {
        window.applyTranslations();
    }
}

/* ==========================================
   SÉLECTION D'UN MODE (AVEC SAUVEGARDE API)
   ========================================== */

let isChangingMode = false; // FIX: Flag pour empêcher clics multiples

async function selectMode(modeName, element) {
    // FIX: Empêcher clics multiples pendant changement
    if (isChangingMode) {
        console.log('Mode change already in progress, ignoring click');
        return;
    }
    
    isChangingMode = true;
    
    // Mise à jour visuelle immédiate
    document.querySelectorAll('.mode-selector').forEach(selector => {
        selector.classList.remove('selected');
    });
    element.classList.add('selected');
    
    const currentModeText = window.t ? window.t('client.modes.current_mode') : 'Mode actuel';
    document.getElementById('currentMode').textContent = `${currentModeText} : ${modeName}`;

    // Appel API pour sauvegarder le changement (SANS POPUP)
    try {
        const response = await fetch(`${API_BASE}/api/client/mode`, {
            method: 'PATCH',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ mode: modeName })
        });

        if (!response.ok) {
            throw new Error(`Erreur HTTP ${response.status}`);
        }

        const data = await response.json();

        if (data.ok || data.success) {
            // Succès : mise à jour discrète (log console uniquement)
            console.log(`Mode changé vers ${modeName}`);
            currentMode = data.mode || modeName;
            
            // Rafraîchir l'affichage avec la bonne sélection (SANS RELOAD)
            updateModesSection(currentMode);
            
            // FIX: Pas de reload, les animations CSS s'appliquent automatiquement
            // FIX: Réinitialiser le flag après succès
            setTimeout(() => { isChangingMode = false; }, 200);
        } else {
            // Erreur API : message console uniquement
            const errorMsg = data.message_key ? 
                (window.t ? window.t(data.message_key) : data.message_key) :
                (data.message || 'Erreur inconnue');
            console.error('Erreur changement mode:', errorMsg);
            // Restaurer la sélection précédente
            updateModesSection(currentMode);
            // FIX: Réinitialiser le flag après erreur
            isChangingMode = false;
        }

    } catch (error) {
        console.error('Erreur changement de mode:', error);
        // Restaurer la sélection précédente en cas d'erreur
        updateModesSection(currentMode);
        // FIX: Réinitialiser le flag après erreur
        isChangingMode = false;
    }
}

/* ==========================================
   CHARGEMENT MODULES PREMIUM (PRIORITÉ 7)
   ========================================== */

async function loadPremiumModules() {
    try {
        const response = await fetch(`${API_BASE}/api/admin/modes/modules-status`);
        
        if (!response.ok) {
            throw new Error(`Erreur HTTP ${response.status}`);
        }

        const data = await response.json();
        
        if (data && data.success) {
            updateModulesTable(data);
        }
    } catch (error) {
        console.error('Erreur chargement modules Premium:', error);
        const tbody = document.getElementById('modulesTableBody');
        if (tbody) {
            tbody.innerHTML = '<tr><td colspan="2" style="text-align: center; color: var(--danger);">Erreur chargement modules</td></tr>';
        }
    }
}

function updateModulesTable(data) {
    const tbody = document.getElementById('modulesTableBody');
    const activeCount = data.active_count || 0;
    const totalCount = data.total_modules || 0;
    
    // Compteur
    const modulesCount = document.getElementById('modulesCount');
    if (modulesCount) {
        modulesCount.textContent = `${activeCount} / ${totalCount} actifs`;
    }
    
    // Tableau
    if (!tbody) return;
    tbody.innerHTML = '';
    
    if (!data.modules || data.modules.length === 0) {
        tbody.innerHTML = '<tr><td colspan="2" style="text-align: center; color: var(--text-muted);"><span data-i18n="status.empty">Aucun module disponible</span></td></tr>';
        if (window.applyTranslations) window.applyTranslations();
        return;
    }
    
    // Afficher tous les modules (pas de limitation à 8)
    const isPrestige = data.prestige_mode_active;
    
    data.modules.forEach(module => {
        const row = document.createElement('tr');
        
        const nameCell = document.createElement('td');
        nameCell.innerHTML = `
            <div style="display: flex; align-items: center; gap: 0.5rem;">
                ${isPrestige && module.active ? '<span style="font-size: 1.2rem;">💎</span>' : ''}
                <span>${module.name}</span>
            </div>
        `;
        
        const statusCell = document.createElement('td');
        const badgeClass = module.active ? 'module-badge-active' : 'module-badge-inactive';
        const badgeText = module.active ? '✅ Actif' : '⚪ Inactif';
        statusCell.innerHTML = `<span class="${badgeClass}">${badgeText}</span>`;
        
        row.appendChild(nameCell);
        row.appendChild(statusCell);
        tbody.appendChild(row);
    });
    // Réappliquer les traductions systématiquement
    if (window.applyTranslations) window.applyTranslations();
}

/* ==========================================
   MISE À JOUR SECTION ACTIVITÉ
   ========================================== */

function updateActivitySection(stats) {
    document.getElementById('projectsCount').textContent = 
        `${stats.projects_week || 0} projets`;
    document.getElementById('exportsCount').textContent = 
        `${stats.total_exports || 0} fichiers`;
    document.getElementById('avgTime').textContent = 
        stats.avg_processing_time || 'N/A';
    document.getElementById('lastExport').textContent = 
        stats.last_export || 'Aucun export';
}

/* ==========================================
   MISE À JOUR SECTION VERSION
   ========================================== */

function updateVersionSection(version) {
    document.getElementById('currentVersion').textContent = version.current;
    document.getElementById('versionBadge').textContent = `Version ${version.current}`;

    const updateStatus = document.getElementById('updateStatus');
    
    if (version.update_available) {
        updateStatus.innerHTML = `
            <span class="update-status-icon">🔄</span>
            <span><strong>Statut :</strong> Mise à jour disponible (${version.latest_version})</span>
        `;
        updateStatus.style.background = 'rgba(245, 158, 11, 0.1)';
        updateStatus.style.borderLeft = '3px solid var(--warning)';
    } else {
        updateStatus.innerHTML = `
            <span class="update-status-icon">✓</span>
            <span><strong>Statut :</strong> Système à jour</span>
        `;
        updateStatus.style.background = 'rgba(16, 185, 129, 0.1)';
        updateStatus.style.borderLeft = '3px solid var(--success)';
    }
}

/* ==========================================
   VÉRIFICATION DES MISES À JOUR
   ========================================== */

async function checkUpdates() {
    const messageDiv = document.getElementById('updateMessage');
    messageDiv.style.display = 'block';
    messageDiv.innerHTML = '<p style="color: var(--info);">⏳ Vérification en cours...</p>';

    try {
        const response = await fetch(`${API_BASE}/api/stats/update`);
        
        if (!response.ok) {
            throw new Error(`Erreur HTTP ${response.status}`);
        }

        const data = await response.json();

        if (data.update_available) {
            messageDiv.innerHTML = `
                <p style="color: var(--warning); font-weight: 600;">
                    ⚠️ Nouvelle version disponible : ${data.latest_version}
                </p>
                <p style="color: var(--text-secondary); font-size: 0.875rem;">
                    Contactez AR-Project pour mettre à jour votre système.
                </p>
            `;
        } else {
            messageDiv.innerHTML = `
                <p style="color: var(--success); font-weight: 600;">
                    ✓ Votre système est à jour (${data.current_version})
                </p>
            `;
        }

        // Cacher le message après 5 secondes
        setTimeout(() => {
            messageDiv.style.display = 'none';
        }, 5000);

    } catch (error) {
        console.error('Erreur vérification mises à jour:', error);
        messageDiv.innerHTML = `
            <p style="color: var(--danger); font-weight: 600;">
                ❌ Impossible de vérifier les mises à jour
            </p>
        `;

        setTimeout(() => {
            messageDiv.style.display = 'none';
        }, 3000);
    }
}

/* ==========================================
   REAL FUNCTIONALITY - NO MORE "COMING SOON"
   ========================================== */

// Nouveau projet
function showNewProject() {
    window.location.href = '/client/new-project';
}

// Mes projets
function showMyProjects() {
    window.location.href = '/client/projects';
}

// Historique
function showHistory() {
    window.location.href = '/client/history';
}

// Formation & Tutoriels
function showTraining() {
    window.location.href = '/client/training';
}

// Aide & Support
function showSupport() {
    window.location.href = '/client/support';
}

// Gérer mes appareils
function showManageDevices() {
    window.location.href = '/client/devices';
}

/* ==========================================
   NOTIFICATIONS (SUCCESS / ERROR)
   ========================================== */

function showSuccess(message) {
    showNotification(message, 'success');
}

function showError(message) {
    showNotification(message, 'error');
}

function showNotification(message, type) {
    // Créer un conteneur de notification s'il n'existe pas
    let container = document.getElementById('notification-container');
    if (!container) {
        container = document.createElement('div');
        container.id = 'notification-container';
        container.style.cssText = `
            position: fixed;
            top: 100px;
            right: 20px;
            z-index: 9999;
            display: flex;
            flex-direction: column;
            gap: 10px;
        `;
        document.body.appendChild(container);
    }

    // Créer la notification
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.style.cssText = `
        padding: 1rem 1.5rem;
        border-radius: 8px;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
        min-width: 300px;
        max-width: 400px;
        animation: slideInRight 0.3s ease;
        color: white;
        font-weight: 600;
        ${type === 'success' ? 'background: var(--success);' : 'background: var(--danger);'}
    `;
    notification.textContent = message;

    container.appendChild(notification);

    // Retirer la notification après 4 secondes
    setTimeout(() => {
        notification.style.animation = 'slideOutRight 0.3s ease';
        setTimeout(() => {
            container.removeChild(notification);
        }, 300);
    }, 4000);
}

/* ==========================================
   UTILITAIRES
   ========================================== */

function formatDate(dateString) {
    if (!dateString) return 'N/A';
    
    try {
        const date = new Date(dateString);
        const day = String(date.getDate()).padStart(2, '0');
        const month = String(date.getMonth() + 1).padStart(2, '0');
        const year = date.getFullYear();
        return `${day}/${month}/${year}`;
    } catch (error) {
        return dateString;
    }
}

/* ==========================================
   ANIMATIONS CSS (ajout dynamique)
   ========================================== */

const style = document.createElement('style');
style.textContent = `
    @keyframes slideInRight {
        from {
            opacity: 0;
            transform: translateX(100%);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }

    @keyframes slideOutRight {
        from {
            opacity: 1;
            transform: translateX(0);
        }
        to {
            opacity: 0;
            transform: translateX(100%);
        }
    }
`;
document.head.appendChild(style);

/* ==========================================
   INITIALISATION AU CHARGEMENT DE LA PAGE
   ========================================== */

document.addEventListener('DOMContentLoaded', () => {
    console.log('🚀 Universal Pro - Client Dashboard chargé');
    
    // Charger les données du dashboard
    loadDashboardData();

    // Vérifier la licence toutes les 5 minutes
    setInterval(loadDashboardData, 5 * 60 * 1000);
});
