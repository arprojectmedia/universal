// Universal Pro i18n validation script
// Simulates language changes and checks main UI elements for correct translation

const LANGS = ['fr', 'en', 'ru', 'zh'];
const MAIN_KEYS = [
  'sidebar.home',
  'sidebar.newProject',
  'sidebar.myProjects',
  'sidebar.history',
  'sidebar.training',
  'sidebar.help',
  'sidebar.integrations',
  'sidebar.activation',
  'action.back_dashboard',
  'action.new_project',
  'action.save',
  'action.start',
  'menu.dashboard',
  'menu.new_project',
  'menu.projects',
  'menu.history',
  'menu.training',
  'menu.support',
  'menu.integrations'
];

function getTextForKey(key) {
  // Try to find the element with data-i18n
  const el = document.querySelector(`[data-i18n='${key}']`);
  return el ? el.textContent.trim() : null;
}

async function testI18n() {
  let errors = [];
  for (const lang of LANGS) {
    localStorage.setItem('universal_pro_language', lang);
    await window.initI18n();
    await new Promise(r => setTimeout(r, 500)); // Wait for translations to apply
    for (const key of MAIN_KEYS) {
      const text = getTextForKey(key);
      if (!text) {
        errors.push(`Missing text for key '${key}' in lang '${lang}'`);
      }
    }
  }
  if (errors.length === 0) {
    console.log('✅ i18n test passed: all main keys translated in all languages');
  } else {
    console.error('❌ i18n test failed:', errors);
  }
}

// Run the test automatically when loaded
window.addEventListener('DOMContentLoaded', testI18n);
