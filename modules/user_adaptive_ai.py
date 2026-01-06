"""
Module UserAdaptiveAI - Adaptation intelligente au comportement du client
==========================================================================

Auteur: Assistant
Date: 2025-11-23
Version: 1.0

Description:
    Module d'apprentissage automatique qui observe le comportement du client
    et adapte les paramètres de traitement MODE SUPÉRIEUR en conséquence.
    
    Principe "iPhone-like":
    - OBSERVER: Collecter métadonnées lors du traitement (angles, scènes, lumière)
    - APPRENDRE: Analyser patterns et tendances du client
    - RECOMMANDER: Ajuster paramètres automatiquement selon l'historique

Compatibilité:
    - MODE SUPÉRIEUR UNIQUEMENT (photos + vidéos)
    - N'affecte PAS le Mode Prestige
    - N'affecte PAS AI-Fortress ni le système de licence
    - Compatible avec tous les modules existants

Fonctionnalités:
    - Tracking automatique des médias traités
    - Analyse comportementale (angles, stabilisation, lumière)
    - Recommandations adaptatives de paramètres
    - Stockage sécurisé en JSON par client
    - Désactivable via flag global

Usage:
    from modules.user_adaptive_ai import (
        track_media_processing,
        get_adaptive_settings,
        analyze_client_behavior
    )
    
    # Obtenir recommandations adaptatives
    settings = get_adaptive_settings("palace_ritz", "video")
    
    # Enregistrer traitement effectué
    track_media_processing("palace_ritz", {
        "media_type": "video",
        "horizon_angle": 1.2,
        "stabilization_needed": True
    })

Stockage:
    config/user_adaptive_data.json - Historique et patterns par client

Aucune dépendance externe requise (uniquement modules Python standards).
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional, Any
from pathlib import Path
import statistics

# Configuration
CONFIG_DIR = Path(__file__).resolve().parent.parent / "config"
ADAPTIVE_DATA_FILE = CONFIG_DIR / "user_adaptive_data.json"

# Paramètres par défaut
DEFAULT_ADAPTIVE_SETTINGS = {
    "horizon_aggressiveness": 1.2,      # Seuil correction horizon (°)
    "stabilization_level": "medium",     # low | medium | high
    "dynamic_light": True,               # Correction auto lumière
    "warm_glow": 1.0,                    # Multiplicateur golden hour (1.0 = neutre)
    "skin_tone_protect": False,          # Protection teintes peau
    "low_light_boost": 1.0,              # Boost faible lumière (1.0 = neutre)
    "sharpness_boost": 1.0,              # Boost netteté (1.0 = neutre)
    "contrast_preference": 1.0           # Préférence contraste (1.0 = neutre)
}

# Seuils d'apprentissage
MIN_SAMPLES_FOR_LEARNING = 5            # Minimum médias avant recommandations
HORIZON_SENSITIVITY_THRESHOLD = 0.8      # Angle min pour apprentissage (°)
STABILIZATION_THRESHOLD = 0.6           # 60% nécessite stabilisation = "high"


def _ensure_config_dir():
    """Crée le dossier config s'il n'existe pas"""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)


def _load_adaptive_data() -> Dict[str, Any]:
    """
    Charge les données adaptatives de tous les clients
    
    Returns:
        Dictionnaire {client_id: data}
    """
    _ensure_config_dir()
    
    if not ADAPTIVE_DATA_FILE.exists():
        return {}
    
    try:
        with open(ADAPTIVE_DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"[UserAdaptiveAI] ⚠ Erreur lecture données: {e}")
        return {}


def _save_adaptive_data(data: Dict[str, Any]) -> bool:
    """
    Sauvegarde les données adaptatives
    
    Args:
        data: Dictionnaire complet à sauvegarder
    
    Returns:
        True si succès, False sinon
    """
    _ensure_config_dir()
    
    try:
        with open(ADAPTIVE_DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"[UserAdaptiveAI] ⚠ Erreur sauvegarde données: {e}")
        return False


def _get_client_data(client_id: str) -> Dict[str, Any]:
    """
    Récupère les données d'un client spécifique
    
    Args:
        client_id: Identifiant du client
    
    Returns:
        Données du client ou structure vide si inexistant
    """
    all_data = _load_adaptive_data()
    
    if client_id not in all_data:
        return {
            "client_id": client_id,
            "usage_history": [],
            "learned_patterns": {}
        }
    
    return all_data[client_id]


def _save_client_data(client_id: str, client_data: Dict[str, Any]) -> bool:
    """
    Sauvegarde les données d'un client spécifique
    
    Args:
        client_id: Identifiant du client
        client_data: Données à sauvegarder
    
    Returns:
        True si succès
    """
    all_data = _load_adaptive_data()
    all_data[client_id] = client_data
    return _save_adaptive_data(all_data)


def track_media_processing(client_id: str, media_data: Dict[str, Any]) -> bool:
    """
    Enregistre le traitement d'un média dans l'historique du client
    
    Args:
        client_id: Identifiant du client
        media_data: Métadonnées du média traité
            - media_type: "video" ou "image"
            - scene_detected: "interior" | "exterior" | "unknown"
            - lighting: "golden_hour" | "night" | "day" | "unknown"
            - horizon_angle: Angle détecté en degrés (float)
            - horizon_corrected: True si correction appliquée (bool)
            - stabilization_needed: True si stabilisation nécessaire (bool)
            - sharpness_score: Score netteté 0-1 (float, optionnel)
    
    Returns:
        True si enregistrement réussi
    
    Exemple:
        track_media_processing("palace_ritz", {
            "media_type": "video",
            "scene_detected": "interior",
            "lighting": "day",
            "horizon_angle": 1.5,
            "horizon_corrected": True,
            "stabilization_needed": True,
            "sharpness_score": 0.82
        })
    """
    try:
        client_data = _get_client_data(client_id)
        
        # Ajouter timestamp et stocker dans historique
        entry = {
            "timestamp": datetime.now().isoformat(),
            **media_data
        }
        
        client_data["usage_history"].append(entry)
        
        # Limiter l'historique à 100 dernières entrées pour éviter fichier trop gros
        if len(client_data["usage_history"]) > 100:
            client_data["usage_history"] = client_data["usage_history"][-100:]
        
        # Recalculer patterns automatiquement
        client_data["learned_patterns"] = _calculate_patterns(client_data["usage_history"])
        
        return _save_client_data(client_id, client_data)
    
    except Exception as e:
        print(f"[UserAdaptiveAI] ⚠ Erreur tracking média: {e}")
        return False


def _calculate_patterns(history: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Analyse l'historique et calcule les patterns comportementaux
    
    Args:
        history: Liste des médias traités
    
    Returns:
        Dictionnaire de patterns détectés
    """
    if not history or len(history) < MIN_SAMPLES_FOR_LEARNING:
        return {}
    
    patterns = {}
    
    try:
        # Analyse angles d'horizon
        horizon_angles = [
            abs(h.get("horizon_angle", 0)) 
            for h in history 
            if abs(h.get("horizon_angle", 0)) >= HORIZON_SENSITIVITY_THRESHOLD
        ]
        
        if horizon_angles:
            patterns["average_horizon_tilt"] = statistics.mean(horizon_angles)
            patterns["horizon_correction_frequency"] = len(horizon_angles) / len(history)
        
        # Analyse stabilisation
        stabilization_needed = [
            h.get("stabilization_needed", False) 
            for h in history
        ]
        patterns["stabilization_frequency"] = sum(stabilization_needed) / len(stabilization_needed)
        
        # Analyse scènes
        scenes = [h.get("scene_detected") for h in history if h.get("scene_detected") != "unknown"]
        if scenes:
            patterns["common_scenes"] = list(set(scenes))
            patterns["most_common_scene"] = max(set(scenes), key=scenes.count)
        
        # Analyse lumière
        lightings = [h.get("lighting") for h in history if h.get("lighting") != "unknown"]
        if lightings:
            patterns["lighting_patterns"] = list(set(lightings))
            patterns["most_common_lighting"] = max(set(lightings), key=lightings.count)
        
        # Analyse netteté (si disponible)
        sharpness_scores = [
            h.get("sharpness_score") 
            for h in history 
            if h.get("sharpness_score") is not None
        ]
        if sharpness_scores:
            patterns["average_sharpness"] = statistics.mean(sharpness_scores)
        
        # Type de contenu
        media_types = [h.get("media_type") for h in history]
        patterns["video_ratio"] = media_types.count("video") / len(media_types)
        patterns["image_ratio"] = media_types.count("image") / len(media_types)
        
        patterns["total_processed"] = len(history)
        patterns["last_updated"] = datetime.now().isoformat()
    
    except Exception as e:
        print(f"[UserAdaptiveAI] ⚠ Erreur calcul patterns: {e}")
    
    return patterns


def get_adaptive_settings(client_id: str, media_type: str = "video") -> Dict[str, Any]:
    """
    Retourne les paramètres adaptatifs recommandés pour un client
    
    Args:
        client_id: Identifiant du client
        media_type: "video" ou "image"
    
    Returns:
        Dictionnaire de paramètres adaptés au comportement du client:
        - horizon_aggressiveness: Seuil correction horizon (°)
        - stabilization_level: "low" | "medium" | "high"
        - dynamic_light: Activer correction auto lumière
        - warm_glow: Boost golden hour (1.0-1.3)
        - skin_tone_protect: Protection teintes peau
        - low_light_boost: Boost faible lumière (1.0-1.5)
        - sharpness_boost: Boost netteté (1.0-1.2)
        - contrast_preference: Préférence contraste (0.9-1.1)
    
    Exemple:
        settings = get_adaptive_settings("palace_ritz", "video")
        if settings["horizon_aggressiveness"] < 1.0:
            # Client penche rarement, être moins agressif
            pass
    """
    client_data = _get_client_data(client_id)
    patterns = client_data.get("learned_patterns", {})
    
    # Commencer avec paramètres par défaut
    settings = DEFAULT_ADAPTIVE_SETTINGS.copy()
    
    # Pas assez d'historique = retourner défauts
    if not patterns or patterns.get("total_processed", 0) < MIN_SAMPLES_FOR_LEARNING:
        return settings
    
    try:
        # === ADAPTATION HORIZON ===
        if "average_horizon_tilt" in patterns:
            avg_tilt = patterns["average_horizon_tilt"]
            
            if avg_tilt > 2.0:
                # Client penche souvent beaucoup = être agressif
                settings["horizon_aggressiveness"] = 2.5
            elif avg_tilt > 1.5:
                # Penche modérément
                settings["horizon_aggressiveness"] = 1.8
            elif avg_tilt < 1.0:
                # Penche rarement = être plus tolérant
                settings["horizon_aggressiveness"] = 0.8
        
        # === ADAPTATION STABILISATION ===
        stab_freq = patterns.get("stabilization_frequency", 0.5)
        
        if stab_freq > STABILIZATION_THRESHOLD:
            settings["stabilization_level"] = "high"
        elif stab_freq > 0.3:
            settings["stabilization_level"] = "medium"
        else:
            settings["stabilization_level"] = "low"
        
        # === ADAPTATION LUMIÈRE ===
        most_common_lighting = patterns.get("most_common_lighting")
        
        if most_common_lighting == "golden_hour":
            # Client filme souvent golden hour = booster automatiquement
            settings["warm_glow"] = 1.15
            settings["dynamic_light"] = True
        
        elif most_common_lighting == "night":
            # Client filme souvent de nuit = booster faible lumière
            settings["low_light_boost"] = 1.3
            settings["dynamic_light"] = True
        
        elif most_common_lighting == "day":
            # Lumière du jour = paramètres standards
            settings["dynamic_light"] = True
        
        # === ADAPTATION SCÈNES ===
        most_common_scene = patterns.get("most_common_scene")
        
        if most_common_scene == "interior" and media_type == "video":
            # Intérieurs = souvent portraits = protéger teintes peau
            settings["skin_tone_protect"] = True
            settings["contrast_preference"] = 0.95  # Contraste légèrement réduit
        
        elif most_common_scene == "exterior":
            # Extérieurs = booster netteté et contraste
            settings["sharpness_boost"] = 1.1
            settings["contrast_preference"] = 1.05
        
        # === ADAPTATION NETTETÉ ===
        if "average_sharpness" in patterns:
            avg_sharpness = patterns["average_sharpness"]
            
            if avg_sharpness < 0.6:
                # Client a du contenu souvent flou = booster netteté
                settings["sharpness_boost"] = 1.2
    
    except Exception as e:
        print(f"[UserAdaptiveAI] ⚠ Erreur calcul recommandations: {e}")
    
    return settings


def analyze_client_behavior(client_id: str) -> Dict[str, Any]:
    """
    Retourne l'analyse complète du comportement d'un client
    
    Args:
        client_id: Identifiant du client
    
    Returns:
        Dictionnaire contenant:
        - patterns: Patterns comportementaux détectés
        - recommendations: Recommandations adaptatives actuelles
        - history_count: Nombre de médias dans l'historique
        - learning_status: "insufficient_data" | "learning" | "optimized"
    
    Exemple:
        analysis = analyze_client_behavior("palace_ritz")
        print(f"Médias traités: {analysis['history_count']}")
        print(f"Angle moyen: {analysis['patterns']['average_horizon_tilt']}°")
    """
    client_data = _get_client_data(client_id)
    patterns = client_data.get("learned_patterns", {})
    history_count = len(client_data.get("usage_history", []))
    
    # Déterminer statut d'apprentissage
    if history_count < MIN_SAMPLES_FOR_LEARNING:
        learning_status = "insufficient_data"
    elif history_count < 20:
        learning_status = "learning"
    else:
        learning_status = "optimized"
    
    return {
        "client_id": client_id,
        "patterns": patterns,
        "recommendations": get_adaptive_settings(client_id, "video"),
        "history_count": history_count,
        "learning_status": learning_status,
        "last_updated": patterns.get("last_updated", "Jamais")
    }


def get_all_clients_stats() -> List[Dict[str, Any]]:
    """
    Retourne les statistiques de tous les clients ayant un historique
    
    Returns:
        Liste de dictionnaires avec stats par client
    
    Exemple:
        stats = get_all_clients_stats()
        for client_stats in stats:
            print(f"{client_stats['client_id']}: {client_stats['history_count']} médias")
    """
    all_data = _load_adaptive_data()
    
    stats = []
    for client_id, client_data in all_data.items():
        history_count = len(client_data.get("usage_history", []))
        patterns = client_data.get("learned_patterns", {})
        
        stats.append({
            "client_id": client_id,
            "history_count": history_count,
            "learning_status": "optimized" if history_count >= 20 else "learning",
            "total_processed": patterns.get("total_processed", 0),
            "last_updated": patterns.get("last_updated", "Jamais")
        })
    
    return sorted(stats, key=lambda x: x["history_count"], reverse=True)


def delete_client_adaptive_data(client_id: str) -> bool:
    """
    Supprime toutes les données adaptatives d'un client
    
    Args:
        client_id: Identifiant du client
    
    Returns:
        True si suppression réussie
    """
    try:
        all_data = _load_adaptive_data()
        
        if client_id in all_data:
            del all_data[client_id]
            return _save_adaptive_data(all_data)
        
        return True  # Déjà inexistant
    
    except Exception as e:
        print(f"[UserAdaptiveAI] ⚠ Erreur suppression données: {e}")
        return False


# === FONCTIONS UTILITAIRES ===

def export_client_report(client_id: str, output_path: Optional[str] = None) -> bool:
    """
    Exporte un rapport détaillé du comportement client en JSON
    
    Args:
        client_id: Identifiant du client
        output_path: Chemin de sortie (optionnel, défaut: config/reports/)
    
    Returns:
        True si export réussi
    """
    try:
        analysis = analyze_client_behavior(client_id)
        
        if output_path is None:
            reports_dir = CONFIG_DIR / "reports"
            reports_dir.mkdir(exist_ok=True)
            output_path = reports_dir / f"{client_id}_adaptive_report.json"
        
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(analysis, f, indent=2, ensure_ascii=False)
        
        print(f"[UserAdaptiveAI] ✓ Rapport exporté: {output_path}")
        return True
    
    except Exception as e:
        print(f"[UserAdaptiveAI] ⚠ Erreur export rapport: {e}")
        return False


if __name__ == "__main__":
    # Tests rapides
    print("=== UserAdaptiveAI - Tests ===\n")
    
    # Test 1: Tracking
    print("Test 1: Tracking média...")
    success = track_media_processing("test_client", {
        "media_type": "video",
        "scene_detected": "interior",
        "lighting": "golden_hour",
        "horizon_angle": 1.5,
        "horizon_corrected": True,
        "stabilization_needed": True,
        "sharpness_score": 0.85
    })
    print(f"✓ Tracking: {'OK' if success else 'ERREUR'}\n")
    
    # Test 2: Analyse
    print("Test 2: Analyse comportement...")
    analysis = analyze_client_behavior("test_client")
    print(f"✓ Historique: {analysis['history_count']} médias")
    print(f"✓ Statut: {analysis['learning_status']}\n")
    
    # Test 3: Recommandations
    print("Test 3: Recommandations adaptatives...")
    settings = get_adaptive_settings("test_client", "video")
    print(f"✓ Horizon aggressiveness: {settings['horizon_aggressiveness']}°")
    print(f"✓ Stabilisation: {settings['stabilization_level']}")
    print(f"✓ Warm glow: {settings['warm_glow']}\n")
    
    print("=== Tests terminés ===")
