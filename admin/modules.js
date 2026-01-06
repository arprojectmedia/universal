// ═══════════════════════════════════════════════════════════════════════════
// UNIVERSAL PRO - ADMIN MODULES CLIENTS
// ═══════════════════════════════════════════════════════════════════════════

// Configuration
const API_BASE = '';

// Liste des modules disponibles
const AVAILABLE_MODULES = [
    { id: 'anthropic', name: 'Anthropic Claude', icon: '🤖' },
    { id: 'google_ai', name: 'Google AI Studio', icon: '🔮' },
    { id: 'azure_ai', name: 'Azure AI Services', icon: '☁️' },
    { id: 'elevenlabs', name: 'ElevenLabs Voice', icon: '🎙️' },
    { id: 'huggingface', name: 'HuggingFace', icon: '🤗' },
    { id: 'stability_ai', name: 'Stability AI', icon: '🎨' },
    { id: 'aws_bedrock', name: 'AWS Bedrock', icon: '📦' },
    { id: 'ibm_watson', name: 'IBM Watson X', icon: '💼' }
];

// État global
let allClients = [];
let filteredClients = [];
let currentFilter = 'all';

// ═══════════════════════════════════════════════════════════════════════════
// INITIALISATION
// ═══════════════════════════════════════════════════════════════════════════

document.addEventListener('DOMContentLoaded', () => {
    console.log('🚀 Admin Modules Clients - Initialisation');
    
    // Charger les données
    loadClientsData();

    // Event listeners
    setupEventListeners();
});

// ═══════════════════════════════════════════════════════════════════════════
// EVENT LISTENERS
// ═══════════════════════════════════════════════════════════════════════════

function setupEventListeners() {
    // Recherche
    const searchInput = document.getElementById('searchInput');
    searchInput.addEventListener('input', (e) => {
        filterClients(e.target.value, currentFilter);
    });

    // Filtres de type de licence
    const filterButtons = document.querySelectorAll('.filter-btn');
    filterButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            // Retirer la classe active de tous les boutons
            filterButtons.forEach(b => b.classList.remove('active'));
            
            // Ajouter la classe active au bouton cliqué
            btn.classList.add('active');
            
            // Appliquer le filtre
            currentFilter = btn.dataset.filter;
            filterClients(searchInput.value, currentFilter);
        });
    });
}

// ═══════════════════════════════════════════════════════════════════════════
// CHARGEMENT DES DONNÉES
// ═══════════════════════════════════════════════════════════════════════════

async function loadClientsData() {
    showLoading(true);

    try {
        // TODO: Remplacer par un vrai endpoint API
        // const response = await fetch(`${API_BASE}/api/admin/clients/modules`);
        // const data = await response.json();

        // Données mockup pour démonstration
        const mockData = [
            {
                id: 'client-001',
                name: 'Studio Cinéma Plus',
                license_type: 'pro',
                enabled_modules: ['anthropic', 'google_ai', 'elevenlabs', 'stability_ai']
            },
            {
                id: 'client-002',
                name: 'Agence Créative XYZ',
                license_type: 'premium',
                enabled_modules: ['anthropic', 'azure_ai', 'huggingface', 'aws_bedrock', 'ibm_watson']
            },
            {
                id: 'client-003',
                name: 'Production Audio Pro',
                license_type: 'pro',
                enabled_modules: ['elevenlabs', 'google_ai']
            },
            {
                id: 'client-004',
                name: 'Média Tech Solutions',
                license_type: 'standard',
                enabled_modules: ['anthropic']
            },
            {
                id: 'client-005',
                name: 'Film Factory International',
                license_type: 'premium',
                enabled_modules: ['anthropic', 'google_ai', 'azure_ai', 'elevenlabs', 'stability_ai', 'aws_bedrock']
            }
        ];

        allClients = mockData;
        filteredClients = [...allClients];

        renderTable();
        showLoading(false);

    } catch (error) {
        console.error('❌ Erreur chargement clients:', error);
        showNotification('Erreur lors du chargement des données', 'error');
        showLoading(false);
    }
}

// ═══════════════════════════════════════════════════════════════════════════
// FILTRAGE ET RECHERCHE
// ═══════════════════════════════════════════════════════════════════════════

function filterClients(searchTerm, licenseFilter) {
    filteredClients = allClients.filter(client => {
        // Filtre par recherche
        const matchesSearch = searchTerm === '' || 
            client.name.toLowerCase().includes(searchTerm.toLowerCase());

        // Filtre par type de licence
        const matchesLicense = licenseFilter === 'all' || 
            client.license_type === licenseFilter;

        return matchesSearch && matchesLicense;
    });

    renderTable();
}

// ═══════════════════════════════════════════════════════════════════════════
// RENDU DE LA TABLE
// ═══════════════════════════════════════════════════════════════════════════

function renderTable() {
    const tbody = document.getElementById('clientsTableBody');
    const tableContainer = document.getElementById('tableContainer');
    const emptyState = document.getElementById('emptyState');

    if (filteredClients.length === 0) {
        tableContainer.style.display = 'none';
        emptyState.style.display = 'block';
        return;
    }

    tableContainer.style.display = 'block';
    emptyState.style.display = 'none';

    tbody.innerHTML = filteredClients.map(client => `
        <tr data-client-id="${client.id}">
            <td>
                <div class="client-name">
                    <div class="client-icon">👤</div>
                    ${client.name}
                </div>
            </td>
            <td>
                <span class="license-badge license-${client.license_type}">
                    ${getLicenseLabel(client.license_type)}
                </span>
            </td>
            <td>
                <div class="modules-grid">
                    ${renderModules(client)}
                </div>
            </td>
            <td>
                <div class="actions">
                    <button class="btn btn-secondary" onclick="viewClientDetails('${client.id}')">
                        👁️ Détails
                    </button>
                </div>
            </td>
        </tr>
    `).join('');

    // Ajouter les event listeners pour les toggles
    setupToggleListeners();
}

function renderModules(client) {
    return AVAILABLE_MODULES.map(module => {
        const isEnabled = client.enabled_modules.includes(module.id);
        return `
            <div class="module-item">
                <span class="module-name">
                    <span class="module-icon">${module.icon}</span>
                    ${module.name}
                </span>
                <label class="toggle-switch">
                    <input type="checkbox" 
                           ${isEnabled ? 'checked' : ''} 
                           data-client-id="${client.id}" 
                           data-module-id="${module.id}">
                    <span class="slider"></span>
                </label>
            </div>
        `;
    }).join('');
}

function getLicenseLabel(type) {
    const labels = {
        'pro': 'Professionnel',
        'premium': 'Premium',
        'standard': 'Standard'
    };
    return labels[type] || type;
}

// ═══════════════════════════════════════════════════════════════════════════
// GESTION DES TOGGLES
// ═══════════════════════════════════════════════════════════════════════════

function setupToggleListeners() {
    const toggles = document.querySelectorAll('.toggle-switch input[type="checkbox"]');
    
    toggles.forEach(toggle => {
        toggle.addEventListener('change', async (e) => {
            const clientId = e.target.dataset.clientId;
            const moduleId = e.target.dataset.moduleId;
            const isEnabled = e.target.checked;

            await updateModuleStatus(clientId, moduleId, isEnabled);
        });
    });
}

async function updateModuleStatus(clientId, moduleId, isEnabled) {
    try {
        // Trouver le client
        const client = allClients.find(c => c.id === clientId);
        if (!client) return;

        // Mise à jour optimiste (UI immédiate)
        if (isEnabled) {
            if (!client.enabled_modules.includes(moduleId)) {
                client.enabled_modules.push(moduleId);
            }
        } else {
            client.enabled_modules = client.enabled_modules.filter(m => m !== moduleId);
        }

        // TODO: Appel API backend
        // const response = await fetch(`${API_BASE}/api/client/modules/update`, {
        //     method: 'POST',
        //     headers: {
        //         'Content-Type': 'application/json'
        //     },
        //     body: JSON.stringify({
        //         client_id: clientId,
        //         module_id: moduleId,
        //         enabled: isEnabled
        //     })
        // });

        // Simuler un délai API
        await new Promise(resolve => setTimeout(resolve, 300));

        // const data = await response.json();
        // if (!data.ok) {
        //     throw new Error(data.message || 'Erreur mise à jour');
        // }

        const moduleName = AVAILABLE_MODULES.find(m => m.id === moduleId)?.name || moduleId;
        const action = isEnabled ? 'activé' : 'désactivé';
        
        showNotification(
            `Module "${moduleName}" ${action} pour ${client.name}`,
            'success'
        );

    } catch (error) {
        console.error('❌ Erreur mise à jour module:', error);
        
        // Rollback en cas d'erreur
        const toggle = document.querySelector(
            `input[data-client-id="${clientId}"][data-module-id="${moduleId}"]`
        );
        if (toggle) {
            toggle.checked = !isEnabled;
        }

        showNotification('Erreur lors de la mise à jour du module', 'error');
    }
}

// ═══════════════════════════════════════════════════════════════════════════
// ACTIONS
// ═══════════════════════════════════════════════════════════════════════════

function viewClientDetails(clientId) {
    const client = allClients.find(c => c.id === clientId);
    if (!client) return;

    const modulesCount = client.enabled_modules.length;
    const modulesNames = client.enabled_modules
        .map(id => AVAILABLE_MODULES.find(m => m.id === id)?.name || id)
        .join(', ');

    alert(`Détails du client\n\n` +
          `Nom: ${client.name}\n` +
          `Type: ${getLicenseLabel(client.license_type)}\n` +
          `Modules actifs: ${modulesCount}/8\n\n` +
          `${modulesNames || 'Aucun module activé'}`);
}

// ═══════════════════════════════════════════════════════════════════════════
// UTILITAIRES UI
// ═══════════════════════════════════════════════════════════════════════════

function showLoading(show) {
    const loadingSpinner = document.getElementById('loadingSpinner');
    const tableContainer = document.getElementById('tableContainer');
    
    if (show) {
        loadingSpinner.classList.add('active');
        tableContainer.style.display = 'none';
    } else {
        loadingSpinner.classList.remove('active');
    }
}

function showNotification(message, type = 'success') {
    const notification = document.getElementById('notification');
    
    notification.textContent = message;
    notification.className = `notification ${type} show`;

    setTimeout(() => {
        notification.classList.remove('show');
    }, 4000);
}

// ═══════════════════════════════════════════════════════════════════════════
// EXPORT
// ═══════════════════════════════════════════════════════════════════════════

console.log('✅ modules.js chargé');
