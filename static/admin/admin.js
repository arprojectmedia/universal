/* ======================================================================
   UNIVERSAL PRO - ADMIN PANEL JS
   Dashboard interactif avec données temps réel
   ====================================================================== */

// État global
let dashboardData = null;

/* ==========================================
   INITIALISATION
   ========================================== */

document.addEventListener('DOMContentLoaded', async () => {
    console.log('[ADMIN] Initialisation du dashboard...');
    
    // Charger les données initiales
    await loadDashboardData();
    
    // Mettre en surbrillance le lien actif dans la navigation
    highlightActiveNav();
    
    // Auto-refresh toutes les 30 secondes
    setInterval(loadDashboardData, 30000);
});

/* ==========================================
   CHARGEMENT DES DONNÉES
   ========================================== */

async function loadDashboardData() {
    try {
        const response = await fetch('/api/admin/overview');
        
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }
        
        const data = await response.json();
        dashboardData = data;
        
        // Mettre à jour l'interface
        updateStatsCards(data);
        updateEngineStatus(data);
        updateActivityTable();
        
        console.log('[ADMIN] Données chargées:', data);
        
    } catch (error) {
        console.error('[ADMIN] Erreur chargement données:', error);
        showError('Impossible de charger les données du dashboard');
    }
}

/* ==========================================
   MISE À JOUR DES CARTES STATISTIQUES
   ========================================== */

function updateStatsCards(data) {
    // Licences totales
    const licensesTotal = document.getElementById('licensesTotal');
    if (licensesTotal) {
        licensesTotal.textContent = data.licenses_total || 0;
    }
    
    // Licences actives
    const licensesActive = document.getElementById('licensesActive');
    if (licensesActive) {
        licensesActive.textContent = data.licenses_active || 0;
    }
    
    // Projets traités
    const projectsTotal = document.getElementById('projectsTotal');
    if (projectsTotal) {
        projectsTotal.textContent = data.projects_total || 0;
    }
    
    // Fichiers exportés
    const filesProcessed = document.getElementById('filesProcessed');
    if (filesProcessed) {
        filesProcessed.textContent = data.files_processed_total || 0;
    }
}

/* ==========================================
   MISE À JOUR STATUT UNIVERSAL ENGINE
   ========================================== */

function updateEngineStatus(data) {
    const statusCircle = document.getElementById('engineStatusCircle');
    const statusText = document.getElementById('engineStatusText');
    const currentVersion = document.getElementById('currentVersion');
    const lastExport = document.getElementById('lastExport');
    
    // Statut moteur
    if (statusCircle && statusText) {
        statusCircle.className = 'status-circle';
        
        switch (data.engine_status) {
            case 'OK':
                statusCircle.classList.add('ok');
                statusText.textContent = 'Moteur opérationnel';
                break;
            case 'WARNING':
                statusCircle.classList.add('warning');
                statusText.textContent = 'Modules partiellement chargés';
                break;
            case 'ERROR':
                statusCircle.classList.add('error');
                statusText.textContent = 'Erreur système';
                break;
            default:
                statusText.textContent = 'Statut inconnu';
        }
    }
    
    // Version actuelle
    if (currentVersion) {
        currentVersion.textContent = data.current_version || 'Inconnue';
    }
    
    // Dernier export
    if (lastExport) {
        lastExport.textContent = data.last_export || 'Aucun export';
    }
}

/* ==========================================
   MISE À JOUR TABLE ACTIVITÉ
   ========================================== */

async function updateActivityTable() {
    const tbody = document.getElementById('activityTableBody');
    if (!tbody) return;
    
    try {
        // Charger les projets depuis l'API
        const response = await fetch('/api/client/projects');
        if (!response.ok) {
            throw new Error('Erreur chargement projets');
        }
        
        const projects = await response.json();
        
        if (!projects || projects.length === 0) {
            tbody.innerHTML = `
                <tr>
                    <td colspan="4" style="text-align: center; color: #9ca3af; padding: 2rem;">
                        Aucune activité récente
                    </td>
                </tr>
            `;
            return;
        }
        
        // Trier par date décroissante et prendre les 5 derniers
        const sortedProjects = projects
            .sort((a, b) => new Date(b.last_run_at || b.created_at) - new Date(a.last_run_at || a.created_at))
            .slice(0, 5);
        
        // Générer les lignes
        tbody.innerHTML = sortedProjects.map(project => {
            const date = new Date(project.last_run_at || project.created_at);
            const formattedDate = date.toLocaleDateString('fr-FR') + ' ' + date.toLocaleTimeString('fr-FR', {hour: '2-digit', minute: '2-digit'});
            
            const statusBadge = project.status === 'done' 
                ? '<span style="color: #22c55e;">✓ Terminé</span>'
                : '<span style="color: #f59e0b;">⏳ En cours</span>';
            
            return `
                <tr>
                    <td>${formattedDate}</td>
                    <td>Export projet</td>
                    <td>${project.name || project.id}</td>
                    <td>${statusBadge}</td>
                </tr>
            `;
        }).join('');
        
    } catch (error) {
        console.error('[ADMIN] Erreur chargement activités:', error);
        tbody.innerHTML = `
            <tr>
                <td colspan="4" style="text-align: center; color: #ef4444; padding: 2rem;">
                    Erreur de chargement des activités
                </td>
            </tr>
        `;
    }
}

/* ==========================================
   RAFRAÎCHIR LE DASHBOARD
   ========================================== */

async function refreshDashboard() {
    const btn = document.querySelector('.btn-refresh');
    if (btn) {
        btn.textContent = '⏳ Chargement...';
        btn.disabled = true;
    }
    
    await loadDashboardData();
    
    if (btn) {
        btn.textContent = '🔄 Rafraîchir';
        btn.disabled = false;
    }
    
    showSuccess('Dashboard rafraîchi');
}

/* ==========================================
   NAVIGATION ACTIVE
   ========================================== */

function highlightActiveNav() {
    const currentPath = window.location.pathname;
    const navItems = document.querySelectorAll('.nav-item');
    
    navItems.forEach(item => {
        const href = item.getAttribute('href');
        if (href === currentPath) {
            item.classList.add('active');
        } else {
            item.classList.remove('active');
        }
    });
}

/* ==========================================
   NOTIFICATIONS
   ========================================== */

function showSuccess(message) {
    console.log('[ADMIN SUCCESS]', message);
    // TODO: Ajouter un système de toasts si nécessaire
}

function showError(message) {
    console.error('[ADMIN ERROR]', message);
    // TODO: Ajouter un système de toasts si nécessaire
}

/* ==========================================
   UTILITAIRES
   ========================================== */

function formatNumber(num) {
    return new Intl.NumberFormat('fr-FR').format(num);
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('fr-FR', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    });
}

function formatDateTime(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('fr-FR') + ' ' + 
           date.toLocaleTimeString('fr-FR', {hour: '2-digit', minute: '2-digit'});
}
