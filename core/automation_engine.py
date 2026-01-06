"""
AUTOMATION ENGINE - Universal Pro Admin
========================================

Moteur d'automations internes pour Universal Pro Admin.
Exécute des vérifications automatiques et génère des alertes.

Fonctionnalités :
- Détection licences expirantes (< 7 jours)
- Détection licences inactives (> 30 jours)
- Détection clés API manquantes (6 providers)
- Détection modules critiques désactivés (mode Prestige)
- Génération notifications internes
- Exécution silencieuse (en mémoire)
- Zéro modification des fichiers JSON existants

Architecture :
- Lecture seule (licenses.json, integrations.json)
- Stockage résultats en mémoire (cache)
- Intégration avec système notifications existant
- Aucune altération backend critique

Auteur : Universal Pro Team
Version : 1.0
Phase : P10B - PRIORITÉ 6
"""

import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field


# ═══════════════════════════════════════════════════════════════════════════
# CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════

WORKSPACE_ROOT = Path(__file__).parent.parent
LICENSE_FILE = WORKSPACE_ROOT / "data" / "licenses.json"
INTEGRATIONS_FILE = WORKSPACE_ROOT / "data" / "integrations.json"

# Seuils de détection
EXPIRATION_WARNING_DAYS = 7
INACTIVE_THRESHOLD_DAYS = 30

# Providers API attendus
REQUIRED_PROVIDERS = ['openai', 'anthropic', 'google', 'azure', 'elevenlabs', 'stability']

# Modules critiques en mode Prestige
CRITICAL_MODULES_PRESTIGE = ['anthropic', 'google_ai', 'azure_openai']


# ═══════════════════════════════════════════════════════════════════════════
# DATACLASSES
# ═══════════════════════════════════════════════════════════════════════════

@dataclass
class AutomationResult:
    """Résultat d'une automation"""
    automation_id: str
    automation_name: str
    status: str  # "active", "inactive", "error"
    last_run: Optional[datetime] = None
    next_run: Optional[datetime] = None
    results: Dict[str, Any] = field(default_factory=dict)
    notifications_generated: int = 0
    error_message: Optional[str] = None


@dataclass
class Notification:
    """Notification interne"""
    priority: str  # "critical", "warning", "info", "success"
    title: str
    message: str
    timestamp: datetime
    link: Optional[str] = None
    automation_id: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convertit en dictionnaire pour API"""
        return {
            "priority": self.priority,
            "title": self.title,
            "message": self.message,
            "timestamp": self.timestamp.isoformat(),
            "link": self.link,
            "automation_id": self.automation_id
        }


# ═══════════════════════════════════════════════════════════════════════════
# AUTOMATION ENGINE
# ═══════════════════════════════════════════════════════════════════════════

class AutomationEngine:
    """
    Moteur d'automations Universal Pro
    
    Responsabilités :
    - Exécuter les vérifications automatiques
    - Générer les notifications
    - Stocker les résultats en mémoire
    - Fournir l'état du système
    """
    
    def __init__(self):
        self.automations: Dict[str, AutomationResult] = {}
        self.notifications: List[Notification] = []
        self.last_full_run: Optional[datetime] = None
        self.is_running = False
        
        # Initialiser les automations
        self._initialize_automations()
    
    def _initialize_automations(self):
        """Initialise la liste des automations disponibles"""
        automations_config = [
            {
                "id": "license_expiration",
                "name": "Détection licences expirantes",
                "status": "active"
            },
            {
                "id": "license_inactive",
                "name": "Détection licences inactives",
                "status": "active"
            },
            {
                "id": "api_keys_missing",
                "name": "Détection clés API manquantes",
                "status": "active"
            },
            {
                "id": "critical_modules",
                "name": "Détection modules critiques désactivés",
                "status": "active"
            }
        ]
        
        for config in automations_config:
            self.automations[config["id"]] = AutomationResult(
                automation_id=config["id"],
                automation_name=config["name"],
                status=config["status"],
                last_run=None,
                next_run=datetime.now() + timedelta(minutes=2)
            )
    
    # ═══════════════════════════════════════════════════════════════════════
    # EXÉCUTION PRINCIPALE
    # ═══════════════════════════════════════════════════════════════════════
    
    def run_all_automations(self) -> Dict[str, Any]:
        """
        Exécute toutes les automations actives
        
        Returns:
            {
                "success": bool,
                "automations_run": int,
                "notifications_generated": int,
                "timestamp": str
            }
        """
        if self.is_running:
            return {
                "success": False,
                "message": "Automations déjà en cours d'exécution",
                "automations_run": 0,
                "notifications_generated": 0
            }
        
        self.is_running = True
        self.notifications.clear()  # Réinitialiser les notifications
        
        try:
            current_time = datetime.now()
            automations_run = 0
            
            # Exécuter chaque automation active
            for auto_id, automation in self.automations.items():
                if automation.status == "active":
                    try:
                        self._run_single_automation(auto_id, current_time)
                        automations_run += 1
                    except Exception as e:
                        automation.status = "error"
                        automation.error_message = str(e)
                        print(f"[AUTOMATION] Erreur {auto_id}: {e}")
            
            self.last_full_run = current_time
            
            return {
                "success": True,
                "automations_run": automations_run,
                "notifications_generated": len(self.notifications),
                "timestamp": current_time.isoformat()
            }
        
        finally:
            self.is_running = False
    
    def _run_single_automation(self, auto_id: str, current_time: datetime):
        """Exécute une automation spécifique"""
        automation = self.automations[auto_id]
        
        # Exécuter selon le type
        if auto_id == "license_expiration":
            self._check_license_expiration(automation, current_time)
        elif auto_id == "license_inactive":
            self._check_license_inactive(automation, current_time)
        elif auto_id == "api_keys_missing":
            self._check_api_keys_missing(automation, current_time)
        elif auto_id == "critical_modules":
            self._check_critical_modules(automation, current_time)
        
        # Mettre à jour les timestamps
        automation.last_run = current_time
        automation.next_run = current_time + timedelta(minutes=2)
    
    # ═══════════════════════════════════════════════════════════════════════
    # VÉRIFICATIONS INDIVIDUELLES
    # ═══════════════════════════════════════════════════════════════════════
    
    def _check_license_expiration(self, automation: AutomationResult, current_time: datetime):
        """Vérifie les licences expirantes (< 7 jours)"""
        try:
            if not LICENSE_FILE.exists():
                automation.results = {"error": "licenses.json introuvable"}
                return
            
            with open(LICENSE_FILE, 'r', encoding='utf-8') as f:
                licenses_data = json.load(f)
            
            current_license = licenses_data.get("current_license", {})
            if not current_license:
                automation.results = {"licenses_checked": 0, "expiring": 0}
                return
            
            expires_str = current_license.get("valid_until", "")
            if not expires_str:
                automation.results = {"licenses_checked": 1, "expiring": 0, "no_expiry": True}
                return
            
            # Calculer jours restants
            try:
                expires_date = datetime.fromisoformat(expires_str.replace('Z', '+00:00'))
                days_remaining = (expires_date - current_time).days
                
                automation.results = {
                    "licenses_checked": 1,
                    "days_remaining": days_remaining,
                    "expiring": days_remaining <= EXPIRATION_WARNING_DAYS
                }
                
                # Générer notification si < 7 jours
                if days_remaining < 0:
                    self._add_notification(
                        priority="critical",
                        title="Licence expirée",
                        message=f"Licence {current_license.get('license_key', 'N/A')} expirée depuis {abs(days_remaining)} jour(s)",
                        link="/admin/licenses",
                        automation_id=automation.automation_id
                    )
                    automation.notifications_generated += 1
                elif 0 <= days_remaining <= EXPIRATION_WARNING_DAYS:
                    self._add_notification(
                        priority="warning",
                        title="Licence expire bientôt",
                        message=f"Licence {current_license.get('license_key', 'N/A')} expire dans {days_remaining} jour(s)",
                        link="/admin/licenses",
                        automation_id=automation.automation_id
                    )
                    automation.notifications_generated += 1
            
            except ValueError as e:
                automation.results = {"error": f"Date invalide: {e}"}
        
        except Exception as e:
            automation.results = {"error": str(e)}
            raise
    
    def _check_license_inactive(self, automation: AutomationResult, current_time: datetime):
        """Vérifie les licences inactives (> 30 jours)"""
        try:
            if not LICENSE_FILE.exists():
                automation.results = {"error": "licenses.json introuvable"}
                return
            
            with open(LICENSE_FILE, 'r', encoding='utf-8') as f:
                licenses_data = json.load(f)
            
            current_license = licenses_data.get("current_license", {})
            if not current_license:
                automation.results = {"licenses_checked": 0, "inactive": 0}
                return
            
            # Vérifier last_used
            last_used_str = current_license.get("last_used", "")
            if not last_used_str:
                automation.results = {"licenses_checked": 1, "inactive": 0, "never_used": True}
                return
            
            try:
                last_used_date = datetime.fromisoformat(last_used_str.replace('Z', '+00:00'))
                days_inactive = (current_time - last_used_date).days
                
                automation.results = {
                    "licenses_checked": 1,
                    "days_inactive": days_inactive,
                    "inactive": days_inactive > INACTIVE_THRESHOLD_DAYS
                }
                
                # Générer notification si > 30 jours
                if days_inactive > INACTIVE_THRESHOLD_DAYS:
                    self._add_notification(
                        priority="warning",
                        title="Licence inactive",
                        message=f"Licence {current_license.get('license_key', 'N/A')} inactive depuis {days_inactive} jours",
                        link="/admin/licenses",
                        automation_id=automation.automation_id
                    )
                    automation.notifications_generated += 1
            
            except ValueError as e:
                automation.results = {"error": f"Date invalide: {e}"}
        
        except Exception as e:
            automation.results = {"error": str(e)}
            raise
    
    def _check_api_keys_missing(self, automation: AutomationResult, current_time: datetime):
        """Vérifie les clés API manquantes (6 providers)"""
        try:
            if not INTEGRATIONS_FILE.exists():
                automation.results = {"error": "integrations.json introuvable"}
                return
            
            with open(INTEGRATIONS_FILE, 'r', encoding='utf-8') as f:
                integrations = json.load(f)
            
            api_keys = integrations.get("api_keys", {})
            missing_providers = []
            configured_providers = []
            
            for provider in REQUIRED_PROVIDERS:
                key_data = api_keys.get(provider, {})
                if not key_data or not key_data.get("key_encrypted"):
                    missing_providers.append(provider)
                else:
                    configured_providers.append(provider)
            
            automation.results = {
                "total_providers": len(REQUIRED_PROVIDERS),
                "configured": len(configured_providers),
                "missing": len(missing_providers),
                "missing_list": missing_providers
            }
            
            # Générer notification si providers manquants
            if missing_providers:
                self._add_notification(
                    priority="info",
                    title="Clés API manquantes",
                    message=f"{len(missing_providers)} provider(s) non configuré(s) : {', '.join(missing_providers)}",
                    link="/admin/api-keys",
                    automation_id=automation.automation_id
                )
                automation.notifications_generated += 1
        
        except Exception as e:
            automation.results = {"error": str(e)}
            raise
    
    def _check_critical_modules(self, automation: AutomationResult, current_time: datetime):
        """Vérifie les modules critiques désactivés (mode Prestige)"""
        try:
            if not INTEGRATIONS_FILE.exists():
                automation.results = {"error": "integrations.json introuvable"}
                return
            
            with open(INTEGRATIONS_FILE, 'r', encoding='utf-8') as f:
                integrations = json.load(f)
            
            modules = integrations.get("modules", {})
            disabled_critical = []
            
            for module_name in CRITICAL_MODULES_PRESTIGE:
                if not modules.get(module_name, False):
                    disabled_critical.append(module_name)
            
            automation.results = {
                "critical_modules_checked": len(CRITICAL_MODULES_PRESTIGE),
                "disabled": len(disabled_critical),
                "disabled_list": disabled_critical
            }
            
            # Générer notification si modules critiques désactivés
            if disabled_critical:
                self._add_notification(
                    priority="warning",
                    title="Modules critiques désactivés",
                    message=f"{len(disabled_critical)} module(s) critique(s) désactivé(s) en mode Prestige : {', '.join(disabled_critical)}",
                    link="/admin/api-keys",
                    automation_id=automation.automation_id
                )
                automation.notifications_generated += 1
        
        except Exception as e:
            automation.results = {"error": str(e)}
            raise
    
    def _add_notification(self, priority: str, title: str, message: str, 
                         link: Optional[str] = None, automation_id: Optional[str] = None):
        """Ajoute une notification à la liste"""
        notification = Notification(
            priority=priority,
            title=title,
            message=message,
            timestamp=datetime.now(),
            link=link,
            automation_id=automation_id
        )
        self.notifications.append(notification)
    
    # ═══════════════════════════════════════════════════════════════════════
    # API PUBLIQUE
    # ═══════════════════════════════════════════════════════════════════════
    
    def get_status(self) -> Dict[str, Any]:
        """
        Retourne l'état complet du moteur d'automations
        
        Returns:
            {
                "success": bool,
                "is_running": bool,
                "last_full_run": str (ISO),
                "automations": [
                    {
                        "id": str,
                        "name": str,
                        "status": str,
                        "last_run": str (ISO),
                        "next_run": str (ISO),
                        "results": dict,
                        "notifications_generated": int
                    }
                ],
                "total_notifications": int
            }
        """
        return {
            "success": True,
            "is_running": self.is_running,
            "last_full_run": self.last_full_run.isoformat() if self.last_full_run else None,
            "automations": [
                {
                    "id": auto.automation_id,
                    "name": auto.automation_name,
                    "status": auto.status,
                    "last_run": auto.last_run.isoformat() if auto.last_run else None,
                    "next_run": auto.next_run.isoformat() if auto.next_run else None,
                    "results": auto.results,
                    "notifications_generated": auto.notifications_generated,
                    "error_message": auto.error_message
                }
                for auto in self.automations.values()
            ],
            "total_notifications": len(self.notifications)
        }
    
    def get_notifications(self) -> List[Dict[str, Any]]:
        """Retourne toutes les notifications générées"""
        return [notif.to_dict() for notif in self.notifications]


# ═══════════════════════════════════════════════════════════════════════════
# INSTANCE GLOBALE (Singleton)
# ═══════════════════════════════════════════════════════════════════════════

_engine_instance: Optional[AutomationEngine] = None


def get_automation_engine() -> AutomationEngine:
    """Retourne l'instance globale du moteur d'automations"""
    global _engine_instance
    if _engine_instance is None:
        _engine_instance = AutomationEngine()
    return _engine_instance


# ═══════════════════════════════════════════════════════════════════════════
# TESTS UNITAIRES (si exécuté directement)
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("=" * 70)
    print("AUTOMATION ENGINE - Test Unitaire")
    print("=" * 70)
    
    engine = get_automation_engine()
    
    # Test 1: Initialisation
    print("\n[TEST 1] Initialisation du moteur")
    status = engine.get_status()
    print(f"  Automations initialisées: {len(status['automations'])}")
    for auto in status['automations']:
        print(f"    - {auto['name']} : {auto['status']}")
    
    # Test 2: Exécution complète
    print("\n[TEST 2] Exécution de toutes les automations")
    result = engine.run_all_automations()
    print(f"  Success: {result['success']}")
    print(f"  Automations exécutées: {result['automations_run']}")
    print(f"  Notifications générées: {result['notifications_generated']}")
    
    # Test 3: Récupération statut après exécution
    print("\n[TEST 3] Statut après exécution")
    status = engine.get_status()
    print(f"  Last run: {status['last_full_run']}")
    print(f"  Total notifications: {status['total_notifications']}")
    
    # Test 4: Affichage notifications
    print("\n[TEST 4] Notifications générées")
    notifications = engine.get_notifications()
    for notif in notifications:
        print(f"  [{notif['priority'].upper()}] {notif['title']}")
        print(f"    {notif['message']}")
    
    print("\n" + "=" * 70)
    print("Tests terminés avec succès ✅")
    print("=" * 70)
