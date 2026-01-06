"""
DroneLike 3D - Moteur de génération de plan de vol virtuel
Mode PRESTIGE uniquement

Ce module génère des plans de vol drone virtuels structurés et exploitables
par un droniste professionnel, sans mélange avec les modes réseaux sociaux.
"""

import json
import os
from dataclasses import dataclass, asdict
from typing import List, Optional, Tuple
import datetime


@dataclass
class Waypoint:
    """
    Point de passage dans un plan de vol drone.
    Contient toutes les informations nécessaires pour programmer un drone.
    """
    latitude: float          # Latitude en degrés décimaux
    longitude: float         # Longitude en degrés décimaux
    altitude_m: float        # Altitude en mètres au-dessus du sol
    vitesse_m_s: float       # Vitesse de déplacement en m/s
    duree_s: float           # Durée à ce waypoint en secondes
    yaw_deg: float           # Rotation horizontale (cap) en degrés
    pitch_deg: float         # Angle caméra vertical en degrés (-90=sol, 0=horizon)
    roll_deg: float          # Inclinaison latérale en degrés
    type_mouvement: str      # Type: "orbit", "flyby", "approach", "survol", "static"
    
    def to_dict(self) -> dict:
        """Convertit le waypoint en dictionnaire pour export JSON."""
        return asdict(self)


@dataclass
class SegmentDeVol:
    """
    Segment de vol composé de plusieurs waypoints.
    Représente une séquence d'actions cohérente (ex: approche, orbit, survol).
    """
    id_segment: int
    nom: str                 # Ex: "Approche cinématique", "Orbit panoramique"
    description: str         # Description détaillée du plan
    waypoints: List[Waypoint]
    
    def to_dict(self) -> dict:
        """Convertit le segment en dictionnaire pour export JSON."""
        return {
            'id_segment': self.id_segment,
            'nom': self.nom,
            'description': self.description,
            'waypoints': [w.to_dict() for w in self.waypoints]
        }
    
    def duree_totale(self) -> float:
        """Calcule la durée totale du segment en secondes."""
        return sum(w.duree_s for w in self.waypoints)
    
    def nombre_waypoints(self) -> int:
        """Retourne le nombre de waypoints dans ce segment."""
        return len(self.waypoints)


@dataclass
class MissionDroneVirtuelle:
    """
    Mission complète de drone virtuel.
    Contient tous les segments de vol pour une mission donnée.
    """
    lieu: str                       # Description textuelle du lieu
    latitude_centre: float          # Latitude du point central
    longitude_centre: float         # Longitude du point central
    segments: List[SegmentDeVol]
    client_name: Optional[str] = None
    scenario_description: Optional[str] = None
    style_tournage: Optional[str] = None
    date_creation: Optional[str] = None
    
    def __post_init__(self):
        """Initialise la date de création si non fournie."""
        if self.date_creation is None:
            self.date_creation = datetime.datetime.now().isoformat()
    
    def to_dict(self) -> dict:
        """Convertit la mission en dictionnaire pour export JSON."""
        return {
            'metadata': {
                'lieu': self.lieu,
                'client': self.client_name or 'Non spécifié',
                'scenario': self.scenario_description or 'Non spécifié',
                'style_tournage': self.style_tournage or 'Non spécifié',
                'date_creation': self.date_creation,
                'nombre_segments': len(self.segments),
                'duree_totale_seconds': self.duree_totale(),
                'nombre_total_waypoints': self.nombre_total_waypoints()
            },
            'position_centrale': {
                'latitude': self.latitude_centre,
                'longitude': self.longitude_centre
            },
            'segments': [s.to_dict() for s in self.segments]
        }
    
    def duree_totale(self) -> float:
        """Calcule la durée totale de la mission en secondes."""
        return sum(s.duree_totale() for s in self.segments)
    
    def nombre_total_waypoints(self) -> int:
        """Compte le nombre total de waypoints dans tous les segments."""
        return sum(s.nombre_waypoints() for s in self.segments)


# ============================================================================
# RÉSOLUTION DE LIEU (GÉOCODAGE)
# ============================================================================

def resoudre_coordonnees_lieu(lieu_input: str) -> Tuple[float, float, str]:
    """
    Résout les coordonnées GPS à partir d'une description de lieu.
    
    Args:
        lieu_input: Description du lieu (adresse, nom de ville, etc.)
    
    Returns:
        Tuple (latitude, longitude, nom_complet)
    """
    # Essayer d'abord avec OpenStreetMap Nominatim (API gratuite)
    try:
        import requests
        
        print(f"[DRONE] Résolution GPS du lieu: {lieu_input}")
        
        geocode_url = "https://nominatim.openstreetmap.org/search"
        headers = {'User-Agent': 'DroneLike3D/1.0'}
        params = {
            'q': lieu_input,
            'format': 'json',
            'limit': 1
        }
        
        response = requests.get(geocode_url, params=params, headers=headers, timeout=10)
        
        if response.status_code == 200:
            results = response.json()
            if results:
                lat = float(results[0]['lat'])
                lon = float(results[0]['lon'])
                nom_complet = results[0].get('display_name', lieu_input)
                
                print(f"[DRONE] ✓ Géocodage réussi: {nom_complet}")
                print(f"[DRONE] ✓ Coordonnées: {lat:.6f}, {lon:.6f}")
                
                return lat, lon, nom_complet
    
    except Exception as e:
        print(f"[DRONE] ⚠ Erreur géocodage API: {e}")
    
    # Fallback: coordonnées par défaut (Paris)
    print(f"[DRONE] ⚠ Utilisation coordonnées par défaut")
    return 48.8566, 2.3522, lieu_input


# ============================================================================
# GÉNÉRATEURS DE TRAJECTOIRES
# ============================================================================

def generer_waypoints_orbit(lat_centre: float, lon_centre: float, 
                           altitude: float, rayon_m: float, 
                           nb_points: int, vitesse: float) -> List[Waypoint]:
    """
    Génère des waypoints pour une trajectoire circulaire (orbit).
    
    Args:
        lat_centre, lon_centre: Coordonnées du centre
        altitude: Altitude de vol en mètres
        rayon_m: Rayon de l'orbite en mètres
        nb_points: Nombre de waypoints sur le cercle
        vitesse: Vitesse de déplacement en m/s
    
    Returns:
        Liste de Waypoint
    """
    import math
    
    waypoints = []
    
    # Conversion rayon mètres -> degrés (approximation)
    # 1 degré latitude ≈ 111 km
    rayon_lat = rayon_m / 111000.0
    rayon_lon = rayon_m / (111000.0 * math.cos(math.radians(lat_centre)))
    
    for i in range(nb_points):
        angle = (2 * math.pi * i) / nb_points
        
        # Position sur le cercle
        lat = lat_centre + rayon_lat * math.cos(angle)
        lon = lon_centre + rayon_lon * math.sin(angle)
        
        # Yaw orienté vers le centre
        yaw = math.degrees(angle) + 180
        
        # Durée à ce waypoint
        circonference = 2 * math.pi * rayon_m
        distance_entre_points = circonference / nb_points
        duree = distance_entre_points / vitesse
        
        waypoints.append(Waypoint(
            latitude=lat,
            longitude=lon,
            altitude_m=altitude,
            vitesse_m_s=vitesse,
            duree_s=duree,
            yaw_deg=yaw % 360,
            pitch_deg=-30,  # Caméra légèrement vers le bas
            roll_deg=0,
            type_mouvement="orbit"
        ))
    
    return waypoints


def generer_waypoints_approach(lat_centre: float, lon_centre: float,
                               altitude_depart: float, altitude_arrivee: float,
                               distance_depart_m: float, nb_points: int,
                               vitesse: float) -> List[Waypoint]:
    """
    Génère des waypoints pour une approche progressive vers le point central.
    
    Args:
        lat_centre, lon_centre: Coordonnées du point cible
        altitude_depart, altitude_arrivee: Altitudes de départ et d'arrivée
        distance_depart_m: Distance de départ en mètres
        nb_points: Nombre de waypoints
        vitesse: Vitesse d'approche en m/s
    
    Returns:
        Liste de Waypoint
    """
    import math
    
    waypoints = []
    
    # Conversion distance en degrés (approche par le nord)
    distance_deg = distance_depart_m / 111000.0
    
    for i in range(nb_points):
        progress = i / (nb_points - 1) if nb_points > 1 else 1.0
        
        # Position progressive
        lat = lat_centre + distance_deg * (1 - progress)
        lon = lon_centre
        
        # Altitude progressive
        altitude = altitude_depart + (altitude_arrivee - altitude_depart) * progress
        
        # Yaw orienté vers le centre
        yaw = 180  # Vers le sud
        
        # Durée
        distance_segment = distance_depart_m / nb_points
        duree = distance_segment / vitesse
        
        waypoints.append(Waypoint(
            latitude=lat,
            longitude=lon,
            altitude_m=altitude,
            vitesse_m_s=vitesse,
            duree_s=duree,
            yaw_deg=yaw,
            pitch_deg=-20 - (progress * 20),  # Caméra descend progressivement
            roll_deg=0,
            type_mouvement="approach"
        ))
    
    return waypoints


def generer_waypoints_flyby(lat_centre: float, lon_centre: float,
                           altitude: float, distance_laterale_m: float,
                           nb_points: int, vitesse: float) -> List[Waypoint]:
    """
    Génère des waypoints pour un passage latéral rapide (flyby).
    
    Args:
        lat_centre, lon_centre: Coordonnées du point central
        altitude: Altitude de vol
        distance_laterale_m: Distance latérale du passage
        nb_points: Nombre de waypoints
        vitesse: Vitesse de passage
    
    Returns:
        Liste de Waypoint
    """
    import math
    
    waypoints = []
    
    # Conversion en degrés (passage d'ouest en est)
    distance_deg = distance_laterale_m / (111000.0 * math.cos(math.radians(lat_centre)))
    
    for i in range(nb_points):
        progress = i / (nb_points - 1) if nb_points > 1 else 1.0
        
        # Position de gauche à droite
        lat = lat_centre
        lon = lon_centre - distance_deg + (2 * distance_deg * progress)
        
        # Yaw orienté vers l'est
        yaw = 90
        
        # Durée
        distance_totale = 2 * distance_laterale_m
        distance_segment = distance_totale / nb_points
        duree = distance_segment / vitesse
        
        waypoints.append(Waypoint(
            latitude=lat,
            longitude=lon,
            altitude_m=altitude,
            vitesse_m_s=vitesse,
            duree_s=duree,
            yaw_deg=yaw,
            pitch_deg=-15,  # Caméra légèrement vers le bas
            roll_deg=0,
            type_mouvement="flyby"
        ))
    
    return waypoints


def generer_waypoints_survol(lat_centre: float, lon_centre: float,
                            altitude: float, nb_points: int,
                            vitesse: float) -> List[Waypoint]:
    """
    Génère des waypoints pour un survol statique ou lent.
    
    Args:
        lat_centre, lon_centre: Coordonnées du point
        altitude: Altitude de vol
        nb_points: Nombre de waypoints (positions légèrement variées)
        vitesse: Vitesse de déplacement (très lente)
    
    Returns:
        Liste de Waypoint
    """
    waypoints = []
    
    # Petit carré autour du centre
    offsets = [
        (0, 0),
        (0.0001, 0),
        (0.0001, 0.0001),
        (0, 0.0001),
        (0, 0)
    ]
    
    for i in range(min(nb_points, len(offsets))):
        offset_lat, offset_lon = offsets[i]
        
        waypoints.append(Waypoint(
            latitude=lat_centre + offset_lat,
            longitude=lon_centre + offset_lon,
            altitude_m=altitude,
            vitesse_m_s=vitesse,
            duree_s=2.0,  # 2 secondes par point
            yaw_deg=i * 90,  # Rotation progressive
            pitch_deg=-45,  # Caméra vers le bas
            roll_deg=0,
            type_mouvement="survol"
        ))
    
    return waypoints


def generer_waypoints_static(lat_centre: float, lon_centre: float,
                            altitude: float, duree_totale: float) -> List[Waypoint]:
    """
    Génère un waypoint pour une position statique (hover).
    
    Args:
        lat_centre, lon_centre: Coordonnées du point
        altitude: Altitude de vol
        duree_totale: Durée totale en secondes
    
    Returns:
        Liste avec un seul Waypoint
    """
    return [Waypoint(
        latitude=lat_centre,
        longitude=lon_centre,
        altitude_m=altitude,
        vitesse_m_s=0.0,
        duree_s=duree_totale,
        yaw_deg=0,
        pitch_deg=-45,
        roll_deg=0,
        type_mouvement="static"
    )]


# ============================================================================
# FONCTION PRINCIPALE DE GÉNÉRATION DE MISSION
# ============================================================================

def generer_mission_drone_virtuelle(lieu_input: str,
                                   scenario_description: str,
                                   style_tournage: str,
                                   client_name: Optional[str] = None) -> MissionDroneVirtuelle:
    """
    Génère une mission drone virtuelle complète avec segments et waypoints.
    
    Args:
        lieu_input: Description du lieu (adresse, ville, etc.)
        scenario_description: Description de la scène à filmer
        style_tournage: Style de tournage souhaité
        client_name: Nom du client (optionnel)
    
    Returns:
        MissionDroneVirtuelle complète
    """
    print("\n" + "="*80)
    print("[DRONELIKE 3D] GÉNÉRATION DE MISSION VIRTUELLE")
    print("="*80)
    
    # 1. Résoudre les coordonnées du lieu
    lat_centre, lon_centre, nom_lieu = resoudre_coordonnees_lieu(lieu_input)
    
    print(f"[DRONE] Lieu: {nom_lieu}")
    print(f"[DRONE] Coordonnées centrales: {lat_centre:.6f}, {lon_centre:.6f}")
    print(f"[DRONE] Scénario: {scenario_description}")
    print(f"[DRONE] Style: {style_tournage}")
    
    # 2. Générer les segments selon le style de tournage
    segments = []
    
    style_lower = style_tournage.lower()
    
    if "orbit" in style_lower or "panoramique" in style_lower:
        # Segment 1: Orbit panoramique
        print(f"\n[DRONE] Génération segment 1: Orbit panoramique")
        waypoints_orbit = generer_waypoints_orbit(
            lat_centre, lon_centre,
            altitude=80.0,
            rayon_m=50.0,
            nb_points=12,
            vitesse=5.0
        )
        segments.append(SegmentDeVol(
            id_segment=1,
            nom="Orbit Panoramique",
            description="Vue circulaire à 360° autour du point d'intérêt",
            waypoints=waypoints_orbit
        ))
        
        # Segment 2: Orbit serré
        print(f"[DRONE] Génération segment 2: Orbit rapproché")
        waypoints_orbit2 = generer_waypoints_orbit(
            lat_centre, lon_centre,
            altitude=50.0,
            rayon_m=25.0,
            nb_points=10,
            vitesse=4.0
        )
        segments.append(SegmentDeVol(
            id_segment=2,
            nom="Orbit Rapproché",
            description="Vue circulaire rapprochée avec détails",
            waypoints=waypoints_orbit2
        ))
    
    if "approche" in style_lower or "cinematique" in style_lower or "cinematique" in style_lower:
        # Segment: Approche cinématique
        print(f"\n[DRONE] Génération segment: Approche cinématique")
        waypoints_approach = generer_waypoints_approach(
            lat_centre, lon_centre,
            altitude_depart=120.0,
            altitude_arrivee=60.0,
            distance_depart_m=200.0,
            nb_points=15,
            vitesse=8.0
        )
        segments.append(SegmentDeVol(
            id_segment=len(segments) + 1,
            nom="Approche Cinématique",
            description="Approche progressive avec descente en altitude",
            waypoints=waypoints_approach
        ))
    
    if "rapide" in style_lower or "flyby" in style_lower or "passage" in style_lower:
        # Segment: Flyby rapide
        print(f"\n[DRONE] Génération segment: Flyby rapide")
        waypoints_flyby = generer_waypoints_flyby(
            lat_centre, lon_centre,
            altitude=60.0,
            distance_laterale_m=100.0,
            nb_points=10,
            vitesse=15.0
        )
        segments.append(SegmentDeVol(
            id_segment=len(segments) + 1,
            nom="Passage Rapide Latéral",
            description="Passage dynamique à haute vitesse",
            waypoints=waypoints_flyby
        ))
    
    if "survol" in style_lower or "aerien" in style_lower:
        # Segment: Survol aérien
        print(f"\n[DRONE] Génération segment: Survol aérien")
        waypoints_survol = generer_waypoints_survol(
            lat_centre, lon_centre,
            altitude=100.0,
            nb_points=5,
            vitesse=3.0
        )
        segments.append(SegmentDeVol(
            id_segment=len(segments) + 1,
            nom="Survol Aérien",
            description="Vue aérienne en mouvement lent",
            waypoints=waypoints_survol
        ))
    
    if "static" in style_lower or "fixe" in style_lower:
        # Segment: Position statique
        print(f"\n[DRONE] Génération segment: Position statique")
        waypoints_static = generer_waypoints_static(
            lat_centre, lon_centre,
            altitude=100.0,
            duree_totale=10.0
        )
        segments.append(SegmentDeVol(
            id_segment=len(segments) + 1,
            nom="Vue Aérienne Fixe",
            description="Position stationnaire pour plan stable",
            waypoints=waypoints_static
        ))
    
    # Si aucun style spécifique, générer une mission par défaut
    if not segments:
        print(f"\n[DRONE] Style non reconnu - génération mission par défaut")
        
        # Mission par défaut: 3 segments variés
        segments.append(SegmentDeVol(
            id_segment=1,
            nom="Orbit Panoramique",
            description="Vue circulaire à 360°",
            waypoints=generer_waypoints_orbit(lat_centre, lon_centre, 80.0, 50.0, 12, 5.0)
        ))
        
        segments.append(SegmentDeVol(
            id_segment=2,
            nom="Approche Cinématique",
            description="Approche progressive",
            waypoints=generer_waypoints_approach(lat_centre, lon_centre, 120.0, 60.0, 200.0, 15, 8.0)
        ))
        
        segments.append(SegmentDeVol(
            id_segment=3,
            nom="Vue Aérienne Fixe",
            description="Position stationnaire",
            waypoints=generer_waypoints_static(lat_centre, lon_centre, 100.0, 10.0)
        ))
    
    # 3. Créer la mission complète
    mission = MissionDroneVirtuelle(
        lieu=nom_lieu,
        latitude_centre=lat_centre,
        longitude_centre=lon_centre,
        segments=segments,
        client_name=client_name,
        scenario_description=scenario_description,
        style_tournage=style_tournage
    )
    
    # 4. Afficher le résumé
    print(f"\n" + "="*80)
    print(f"[DRONE] ✓ Mission générée avec succès!")
    print(f"[DRONE] - Nombre de segments: {len(segments)}")
    print(f"[DRONE] - Nombre total de waypoints: {mission.nombre_total_waypoints()}")
    print(f"[DRONE] - Durée totale estimée: {mission.duree_totale():.1f} secondes")
    print("="*80 + "\n")
    
    return mission


# ============================================================================
# FONCTIONS D'EXPORT
# ============================================================================

def exporter_mission_json(mission: MissionDroneVirtuelle, output_path: str) -> bool:
    """
    Exporte la mission au format JSON.
    
    Args:
        mission: Mission à exporter
        output_path: Chemin du fichier JSON
    
    Returns:
        True si succès, False sinon
    """
    try:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(mission.to_dict(), f, indent=2, ensure_ascii=False)
        
        print(f"[EXPORT] ✓ Mission JSON: {output_path}")
        return True
    
    except Exception as e:
        print(f"[EXPORT] ✗ Erreur export JSON: {e}")
        return False


def exporter_mission_texte(mission: MissionDroneVirtuelle, output_path: str) -> bool:
    """
    Exporte la mission au format texte lisible.
    
    Args:
        mission: Mission à exporter
        output_path: Chemin du fichier texte
    
    Returns:
        True si succès, False sinon
    """
    try:
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            # En-tête
            f.write("="*80 + "\n")
            f.write(" "*20 + "MISSION DRONE VIRTUELLE - DRONELIKE 3D\n")
            f.write(" "*30 + "MODE PRESTIGE\n")
            f.write("="*80 + "\n\n")
            
            # Informations mission
            f.write(f"CLIENT: {mission.client_name or 'Non spécifié'}\n")
            f.write(f"LIEU: {mission.lieu}\n")
            f.write(f"GPS CENTRAL: {mission.latitude_centre:.6f}, {mission.longitude_centre:.6f}\n")
            f.write(f"SCÉNARIO: {mission.scenario_description or 'Non spécifié'}\n")
            f.write(f"STYLE: {mission.style_tournage or 'Non spécifié'}\n")
            f.write(f"DATE: {datetime.datetime.now().strftime('%d/%m/%Y %H:%M')}\n\n")
            
            # Statistiques
            f.write(f"NOMBRE DE PLANS: {len(mission.segments)}\n")
            f.write(f"WAYPOINTS TOTAUX: {mission.nombre_total_waypoints()}\n")
            f.write(f"DURÉE TOTALE: {mission.duree_totale():.0f} secondes ({mission.duree_totale()/60:.1f} minutes)\n\n")
            
            f.write("="*80 + "\n\n")
            
            # Détail de chaque segment
            for segment in mission.segments:
                f.write(f"{'='*80}\n")
                f.write(f"PLAN {segment.id_segment}: {segment.nom}\n")
                f.write(f"{'='*80}\n\n")
                
                f.write(f"Description: {segment.description}\n\n")
                
                f.write(f"STATISTIQUES:\n")
                f.write(f"  • Nombre de waypoints: {segment.nombre_waypoints()}\n")
                f.write(f"  • Durée totale: {segment.duree_totale():.1f} secondes\n")
                f.write(f"  • Type de mouvement: {segment.waypoints[0].type_mouvement if segment.waypoints else 'N/A'}\n\n")
                
                # Waypoints clés (premier, milieu, dernier)
                f.write(f"WAYPOINTS CLÉS:\n\n")
                
                if segment.waypoints:
                    # Premier waypoint
                    wp = segment.waypoints[0]
                    f.write(f"  [DÉPART]\n")
                    f.write(f"    GPS: {wp.latitude:.6f}, {wp.longitude:.6f}\n")
                    f.write(f"    Altitude: {wp.altitude_m:.1f}m\n")
                    f.write(f"    Vitesse: {wp.vitesse_m_s:.1f} m/s\n")
                    f.write(f"    Orientation: Yaw={wp.yaw_deg:.0f}°, Pitch={wp.pitch_deg:.0f}°\n\n")
                    
                    # Waypoint du milieu
                    if len(segment.waypoints) > 2:
                        wp = segment.waypoints[len(segment.waypoints)//2]
                        f.write(f"  [MILIEU]\n")
                        f.write(f"    GPS: {wp.latitude:.6f}, {wp.longitude:.6f}\n")
                        f.write(f"    Altitude: {wp.altitude_m:.1f}m\n")
                        f.write(f"    Vitesse: {wp.vitesse_m_s:.1f} m/s\n")
                        f.write(f"    Orientation: Yaw={wp.yaw_deg:.0f}°, Pitch={wp.pitch_deg:.0f}°\n\n")
                    
                    # Dernier waypoint
                    wp = segment.waypoints[-1]
                    f.write(f"  [ARRIVÉE]\n")
                    f.write(f"    GPS: {wp.latitude:.6f}, {wp.longitude:.6f}\n")
                    f.write(f"    Altitude: {wp.altitude_m:.1f}m\n")
                    f.write(f"    Vitesse: {wp.vitesse_m_s:.1f} m/s\n")
                    f.write(f"    Orientation: Yaw={wp.yaw_deg:.0f}°, Pitch={wp.pitch_deg:.0f}°\n\n")
                
                f.write(f"\n")
            
            # Pied de page
            f.write("="*80 + "\n")
            f.write("FIN DE LA MISSION\n")
            f.write("Généré par DroneLike 3D - Mode PRESTIGE\n")
            f.write("="*80 + "\n")
        
        print(f"[EXPORT] ✓ Mission TEXTE: {output_path}")
        return True
    
    except Exception as e:
        print(f"[EXPORT] ✗ Erreur export texte: {e}")
        return False
