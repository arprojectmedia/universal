// ═══════════════════════════════════════════════════════════════════════════
// UNIVERSAL PRO - I18N (INTERNATIONALIZATION)
// ═══════════════════════════════════════════════════════════════════════════

// Configuration
const SUPPORTED_LANGUAGES = ['fr', 'en', 'ru', 'zh'];
const DEFAULT_LANGUAGE = 'fr';
const STORAGE_KEY = 'universal_pro_language';

// Dossier des JSON de langue : même répertoire que i18n.js
const LANG_PATH = '/i18n';

// État global
let currentLanguage = DEFAULT_LANGUAGE;
let translations = {};

// ═══════════════════════════════════════════════════════════════════════════
// INITIALISATION
// ═══════════════════════════════════════════════════════════════════════════

async function initI18n() {
    // Charger la langue depuis localStorage ou utiliser la langue par défaut
    const savedLanguage = localStorage.getItem(STORAGE_KEY);
    const browserLanguage = navigator.language.split('-')[0];

    // Déterminer la langue à utiliser
    if (savedLanguage && SUPPORTED_LANGUAGES.includes(savedLanguage)) {
        currentLanguage = savedLanguage;
    } else if (SUPPORTED_LANGUAGES.includes(browserLanguage)) {
        currentLanguage = browserLanguage;
    } else {
        currentLanguage = DEFAULT_LANGUAGE;
    }

    // Charger les traductions
    await loadTranslations(currentLanguage);

    // Mettre à jour le sélecteur
    const languageSelect = document.getElementById('languageSelect');
    if (languageSelect) {
        languageSelect.value = currentLanguage;

        // Écouter les changements
        languageSelect.addEventListener('change', async (e) => {
            const lang = e.target.value;
            localStorage.setItem(STORAGE_KEY, lang);
            await changeLanguage(lang);
        });
    }

    // Appliquer les traductions
    applyTranslations();
}

// ═══════════════════════════════════════════════════════════════════════════
// CHARGEMENT DES TRADUCTIONS
// ═══════════════════════════════════════════════════════════════════════════

async function loadTranslations(lang) {
    try {
        const url = `${LANG_PATH}/${lang}.json?cb=${Date.now()}`; // anti-cache
        const response = await fetch(url, { cache: 'no-store' });
        if (!response.ok) {
            throw new Error(`HTTP ${response.status} @ ${url}`);
        }
        translations = await response.json();
        console.log(`✅ Traductions chargées [${lang}] depuis`, url);
    } catch (error) {
        console.error(`❌ Erreur chargement traductions [${lang}] :`, error);
        if (lang !== DEFAULT_LANGUAGE) {
            console.log('↩️ Fallback vers DEFAULT_LANGUAGE');
            await loadTranslations(DEFAULT_LANGUAGE);
        }
    }
}

// ═══════════════════════════════════════════════════════════════════════════
// APPLICATION DES TRADUCTIONS
// ═══════════════════════════════════════════════════════════════════════════

function applyTranslations() {
    // Trouver tous les éléments avec data-i18n
    const elements = document.querySelectorAll('[data-i18n]');
    
    console.log(`🔄 Application des traductions pour ${elements.length} éléments...`);

    elements.forEach(element => {
        const key = element.getAttribute('data-i18n');
        const mappedKey = mapLegacyKey(key);
        let translation = getTranslation(mappedKey);
        
        // Si pas trouvé avec la clé mappée, essayer la clé originale
        if (!translation) {
            translation = getTranslation(key);
        }

        if (translation) {
            // Déterminer si c'est un input, textarea ou autre
            if (element.tagName === 'INPUT' || element.tagName === 'TEXTAREA') {
                if (element.placeholder !== undefined) {
                    element.placeholder = translation;
                } else {
                    element.value = translation;
                }
            } else {
                element.textContent = translation;
            }
        } else {
            console.warn(`⚠️ Pas de traduction pour: ${key} (mappé: ${mappedKey})`);
        }
    });

    console.log(`🌍 Traductions appliquées: ${currentLanguage}`);
}

// ═══════════════════════════════════════════════════════════════════════════
// RÉCUPÉRATION D'UNE TRADUCTION
// ═══════════════════════════════════════════════════════════════════════════

function getTranslation(key) {
    const keys = key.split('.');
    let value = translations;

    for (const k of keys) {
        if (value && typeof value === 'object' && k in value) {
            value = value[k];
        } else {
            console.warn(`⚠️ Traduction manquante: ${key}`);
            return null;
        }
    }

    return value;
}

// Mapper les anciennes clés vers les nouvelles si nécessaire
function mapLegacyKey(key) {
    const mapping = {
        'app.title': 'header.title',
        'app.tagline': 'header.tagline',
        'menu.dashboard': 'sidebar.home',
        'menu.new_project': 'sidebar.newProject',
        'menu.my_projects': 'sidebar.myProjects',
        'menu.history': 'sidebar.history',
        'menu.training': 'sidebar.training',
        'menu.support': 'sidebar.help',
        'menu.integrations': 'sidebar.integrations',
        'menu.activation': 'sidebar.activation',
        'header.version': 'header.version',
        'header.license': 'header.license',
        'header.validUntil': 'header.validUntil',
        'client.license.status': 'license.title',
        'client.license.devices': 'license.devicesUsed',
        'client.license.renewal': 'license.renewal',
        'client.license.client_name': 'license.client',
        'client.license.status_active': 'license.statusActive',
        'client.license.status_expired': 'license.statusExpired',
        'client.license.status_suspended': 'license.statusSuspended',
        'license.manageDevices': 'license.manageDevices',
        'client.modes.title': 'modes.title',
        'client.modes.superior': 'modes.superior',
        'client.modes.superior_desc': 'modes.superiorDesc',
        'client.modes.prestige': 'modes.prestige',
        'client.modes.prestige_desc': 'modes.prestigeDesc',
        'client.modes.lite': 'modes.lite',
        'client.modes.lite_desc': 'modes.liteDesc',
        'client.modes.tip': 'modes.tip',
        'client.modes.tip_text': 'modes.tipText',
        'client.modes.current_mode': 'modes.currentMode',
        'client.activity.title': 'activity.title',
        'client.activity.recent_activity': 'activity.recentActivity',
        'client.activity.projects_processed': 'activity.projectsProcessed',
        'client.activity.total_exports': 'activity.totalExports',
        'client.activity.avg_time': 'activity.avgTime',
        'client.activity.last_export': 'activity.lastExport',
        'client.activity.updates': 'activity.updates',
        'client.activity.installed_version': 'activity.installedVersion',
        'client.activity.status': 'activity.status',
        'client.activity.check_updates': 'activity.checkUpdates',
        'client.activity.checking': 'activity.checking',
        'client.modules.title': 'client.modules.title',
        'client.modules.name': 'client.modules.name',
        'client.modules.status': 'client.modules.status',
        'client.modules.loading': 'client.modules.loading',
        'footer.needHelp': 'footer.needHelp',
        'footer.quickStart': 'footer.quickStart',
        'footer.faq': 'footer.faq',
        'footer.contactSupport': 'footer.contactSupport'
    };
    return mapping[key] || key;
}

// Fonction helper pour récupérer une traduction (utilisable dans le code)
function t(key) {
    const mappedKey = mapLegacyKey(key);
    return getTranslation(mappedKey) || getTranslation(key) || key;
}

// ═══════════════════════════════════════════════════════════════════════════
// CHANGEMENT DE LANGUE
// ═══════════════════════════════════════════════════════════════════════════

async function changeLanguage(newLang) {
    if (!SUPPORTED_LANGUAGES.includes(newLang)) {
        console.error(`❌ Langue non supportée: ${newLang}`);
        return;
    }

    if (newLang === currentLanguage) {
        return;
    }

    console.log(`🔄 Changement de langue: ${currentLanguage} → ${newLang}`);

    // Charger les nouvelles traductions
    await loadTranslations(newLang);

    // Mettre à jour la langue courante
    currentLanguage = newLang;

    // Sauvegarder dans localStorage
    localStorage.setItem(STORAGE_KEY, newLang);

    // Appliquer les traductions
    applyTranslations();

    // Mettre à jour les textes dynamiques qui ne sont pas dans le DOM
    updateDynamicTexts();
}

// ═══════════════════════════════════════════════════════════════════════════
// MISE À JOUR DES TEXTES DYNAMIQUES
// ═══════════════════════════════════════════════════════════════════════════

function updateDynamicTexts() {
    // Mettre à jour le texte du mode actuel si présent
    const currentModeElement = document.getElementById('currentMode');
    if (currentModeElement && currentMode) {
        const modeText = t('modes.currentMode');
        currentModeElement.innerHTML = `<span data-i18n="modes.currentMode">${modeText}</span> : ${currentMode}`;
    }

    // Mettre à jour le statut de la licence
    updateLicenseStatusText();
}

function updateLicenseStatusText() {
    const licenseStatus = document.getElementById('licenseStatus');
    if (licenseStatus && licenseStatus.textContent) {
        const status = licenseStatus.textContent.trim();
        
        // Mapper les statuts
        const statusMap = {
            'ACTIVE': t('license.statusActive'),
            'EXPIRED': t('license.statusExpired'),
            'SUSPENDED': t('license.statusSuspended'),
            'CHARGEMENT...': '...'
        };

        if (statusMap[status]) {
            licenseStatus.textContent = statusMap[status];
        }
    }
}

// ═══════════════════════════════════════════════════════════════════════════
// EXPORT
// ═══════════════════════════════════════════════════════════════════════════

// Exposer les fonctions globalement pour utilisation dans dashboard.js
window.initI18n = initI18n;
window.t = t;
window.changeLanguage = changeLanguage;
window.applyTranslations = applyTranslations;


// Initialisation stricte après chargement du DOM
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => initI18n());
} else {
    initI18n();
}

console.log('✅ i18n.js chargé');
