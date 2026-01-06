// ═══════════════════════════════════════════════════════════════════════════
//   UNIVERSAL PRO - CLIENT ACTIVATION
//   Gestion de l'activation de licence côté client
// ═══════════════════════════════════════════════════════════════════════════

// Configuration de l'API
const API_BASE = window.location.origin;

// ═══════════════════════════════════════════════════════════════════════════
// Gestion du formulaire d'activation
// ═══════════════════════════════════════════════════════════════════════════

document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('activationForm');
    const licenseKeyInput = document.getElementById('licenseKey');
    const statusContainer = document.getElementById('statusContainer');
    const statusMessage = document.getElementById('statusMessage');
    const licenseDetails = document.getElementById('licenseDetails');
    const btnText = document.querySelector('.btn-text');
    const btnLoader = document.querySelector('.btn-loader');

    form.addEventListener('submit', async function(e) {
        e.preventDefault();

        const licenseKey = licenseKeyInput.value.trim();

        if (!licenseKey) {
            showStatus('error', 'Veuillez entrer une clé de licence valide.');
            return;
        }

        // Désactiver le formulaire pendant le traitement
        const submitBtn = form.querySelector('button[type="submit"]');
        submitBtn.disabled = true;
        btnText.style.display = 'none';
        btnLoader.style.display = 'inline';

        try {
            // Envoyer la requête d'activation
            const response = await fetch(`${API_BASE}/api/client/activate`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ license_key: licenseKey })
            });

            const data = await response.json();

            // Gérer la réponse
            if (data.ok) {
                showStatus('success', data.message);
                showLicenseDetails(data);
            } else {
                showStatus('error', data.message);
            }

        } catch (error) {
            console.error('Erreur lors de l\'activation:', error);
            showStatus('error', 'Une erreur est survenue lors de la connexion au serveur. Veuillez réessayer.');
        } finally {
            // Réactiver le formulaire
            submitBtn.disabled = false;
            btnText.style.display = 'inline';
            btnLoader.style.display = 'none';
        }
    });
});

// ═══════════════════════════════════════════════════════════════════════════
// Affichage du statut
// ═══════════════════════════════════════════════════════════════════════════

function showStatus(type, message) {
    const statusContainer = document.getElementById('statusContainer');
    const statusMessage = document.getElementById('statusMessage');
    const licenseDetails = document.getElementById('licenseDetails');

    // Afficher le conteneur de statut
    statusContainer.style.display = 'block';

    // Réinitialiser les classes
    statusMessage.className = 'status-message';

    // Ajouter la classe appropriée
    if (type === 'success') {
        statusMessage.classList.add('status-success');
    } else if (type === 'error') {
        statusMessage.classList.add('status-error');
    } else if (type === 'warning') {
        statusMessage.classList.add('status-warning');
    }

    // Afficher le message
    statusMessage.textContent = message;

    // Masquer les détails de licence si erreur
    if (type !== 'success') {
        licenseDetails.style.display = 'none';
    }

    // Faire défiler jusqu'au message
    statusContainer.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// ═══════════════════════════════════════════════════════════════════════════
// Affichage des détails de la licence
// ═══════════════════════════════════════════════════════════════════════════

function showLicenseDetails(data) {
    const licenseDetails = document.getElementById('licenseDetails');
    const clientName = document.getElementById('clientName');
    const licenseMode = document.getElementById('licenseMode');
    const licenseStatus = document.getElementById('licenseStatus');

    // Remplir les détails
    if (data.client_name) {
        clientName.textContent = data.client_name;
    } else {
        clientName.textContent = 'Non spécifié';
    }

    if (data.mode) {
        licenseMode.textContent = data.mode;
    } else {
        licenseMode.textContent = 'Standard';
    }

    if (data.status) {
        // Traduire le statut en français
        const statusMap = {
            'active': 'Active',
            'suspended': 'Suspendue',
            'expired': 'Expirée',
            'canceled': 'Annulée',
            'pending': 'En attente'
        };
        licenseStatus.textContent = statusMap[data.status] || data.status;

        // Appliquer la couleur appropriée
        if (data.status === 'active') {
            licenseStatus.style.color = 'var(--success-green)';
        } else {
            licenseStatus.style.color = 'var(--warning-red)';
        }
    }

    // Afficher les détails
    licenseDetails.style.display = 'block';
}

// ═══════════════════════════════════════════════════════════════════════════
// Formatage automatique de la clé de licence (optionnel)
// ═══════════════════════════════════════════════════════════════════════════

document.addEventListener('DOMContentLoaded', function() {
    const licenseKeyInput = document.getElementById('licenseKey');

    licenseKeyInput.addEventListener('input', function(e) {
        // Convertir en majuscules pour uniformité
        this.value = this.value.toUpperCase();
    });
});
