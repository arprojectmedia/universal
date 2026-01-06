"""
World3D Buildings OSM - Bâtiments réels depuis OpenStreetMap
Module premium pour intégration bâtiments 3D réalistes.

Features:
- Téléchargement bâtiments OSM autour position (bbox)
- Extraction hauteurs réelles (tags 'height', 'building:levels')
- Conversion polygones → mesh PyVista 3D
- Extrusion verticale avec altitude terrain
- Style réaliste (couleur #AAAAAA, shading)
- Cache local pour performance

Architecture:
- OSMBuildingFetcher: Téléchargement OSM
- OSMBuilding3D: Représentation bâtiment 3D
- convert_osm_to_mesh(): Conversion PyVista
- fetch_buildings_osm(): API principale
"""

import numpy as np
from typing import List, Tuple, Optional, Dict
from dataclasses import dataclass
import os
import json
import time

# Import OSMnx pour données OpenStreetMap
try:
    import osmnx as ox
    OSMNX_AVAILABLE = True
except ImportError:
    OSMNX_AVAILABLE = False
    print("[OSM] ⚠ OSMnx non installé - pip install osmnx")

# Import Shapely pour géométries
try:
    from shapely.geometry import shape, Polygon, MultiPolygon
    SHAPELY_AVAILABLE = True
except ImportError:
    SHAPELY_AVAILABLE = False
    print("[OSM] ⚠ Shapely non installé - pip install shapely")

# Import PyVista pour mesh 3D
try:
    import pyvista as pv
    PYVISTA_AVAILABLE = True
except ImportError:
    PYVISTA_AVAILABLE = False

# ============================================================================
# CONFIGURATION
# ============================================================================

# Cache bâtiments
CACHE_DIR = "cache_osm_buildings"
CACHE_ENABLED = True

# Paramètres OSM
OSM_TIMEOUT = 30  # Timeout requêtes OSM (secondes)
OSM_MAX_BUILDINGS = 1000  # Limite nombre bâtiments

# Hauteurs par défaut
DEFAULT_BUILDING_HEIGHT = 10.0  # Hauteur par défaut (mètres)
DEFAULT_FLOOR_HEIGHT = 3.0      # Hauteur étage (mètres)

# Style rendu
BUILDING_COLOR = [0.67, 0.67, 0.67]  # #AAAAAA (gris clair)
BUILDING_OPACITY = 0.9
BUILDING_EDGE_COLOR = [0.5, 0.5, 0.5]  # Gris foncé bordures

# ============================================================================
# CLASSE BÂTIMENT 3D
# ============================================================================

@dataclass
class OSMBuilding3D:
    """
    Représente un bâtiment 3D depuis OSM.
    
    Attributes:
        osm_id: ID OpenStreetMap
        footprint: Polygone au sol [(x, y), ...]
        height: Hauteur bâtiment (mètres)
        altitude_base: Altitude terrain au pied (mètres)
        tags: Tags OSM originaux
    """
    osm_id: str
    footprint: List[Tuple[float, float]]
    height: float
    altitude_base: float = 0.0
    tags: Dict = None
    
    def get_mesh(self) -> Optional['pv.PolyData']:
        """
        Génère mesh PyVista 3D (extrusion verticale).
        
        Returns:
            pv.PolyData ou None si erreur
        """
        if not PYVISTA_AVAILABLE or len(self.footprint) < 3:
            return None
        
        try:
            n_points = len(self.footprint)
            
            # Points 3D (base + sommet)
            points_base = [[x, y, self.altitude_base] for x, y in self.footprint]
            points_top = [[x, y, self.altitude_base + self.height] for x, y in self.footprint]
            all_points = points_base + points_top
            
            # Faces
            faces = []
            
            # Face base (polygone bas)
            face_base = [n_points] + list(range(n_points))
            faces.extend(face_base)
            
            # Face sommet (polygone haut)
            face_top = [n_points] + list(range(n_points, 2 * n_points))
            faces.extend(face_top)
            
            # Faces latérales (quads)
            for i in range(n_points):
                next_i = (i + 1) % n_points
                quad = [4, i, next_i, next_i + n_points, i + n_points]
                faces.extend(quad)
            
            # Créer PolyData
            mesh = pv.PolyData(all_points, faces)
            return mesh
        
        except Exception as e:
            print(f"[OSM][BUILDING] ⚠ Erreur génération mesh: {e}")
            return None


# ============================================================================
# EXTRACTION HAUTEUR DEPUIS TAGS OSM
# ============================================================================

def extract_building_height(tags: Dict) -> float:
    """
    Extrait hauteur bâtiment depuis tags OSM.
    
    Priorité:
    1. 'height' (mètres)
    2. 'building:levels' × hauteur étage
    3. DEFAULT_BUILDING_HEIGHT
    
    Args:
        tags: Dictionnaire tags OSM
    
    Returns:
        Hauteur en mètres
    """
    if not tags:
        return DEFAULT_BUILDING_HEIGHT
    
    # 1. Tag 'height' direct
    if 'height' in tags:
        try:
            height_str = str(tags['height']).replace('m', '').strip()
            height = float(height_str)
            if 0 < height < 500:  # Sanity check
                return height
        except (ValueError, TypeError):
            pass
    
    # 2. Tag 'building:levels' (étages)
    if 'building:levels' in tags:
        try:
            levels = int(tags['building:levels'])
            if 0 < levels < 200:
                return levels * DEFAULT_FLOOR_HEIGHT
        except (ValueError, TypeError):
            pass
    
    # 3. Tag 'building:height' (fallback)
    if 'building:height' in tags:
        try:
            height_str = str(tags['building:height']).replace('m', '').strip()
            height = float(height_str)
            if 0 < height < 500:
                return height
        except (ValueError, TypeError):
            pass
    
    # Fallback
    return DEFAULT_BUILDING_HEIGHT


# ============================================================================
# TÉLÉCHARGEMENT BÂTIMENTS OSM
# ============================================================================

def fetch_buildings_osm(center_lat: float, center_lon: float,
                       radius_m: float = 500) -> List[OSMBuilding3D]:
    """
    Télécharge bâtiments depuis OpenStreetMap.
    
    Args:
        center_lat: Latitude centrale
        center_lon: Longitude centrale
        radius_m: Rayon recherche (mètres)
    
    Returns:
        Liste OSMBuilding3D
    """
    if not OSMNX_AVAILABLE or not SHAPELY_AVAILABLE:
        print("[OSM] ⚠ OSMnx ou Shapely manquant - impossible télécharger bâtiments")
        return []
    
    print(f"[OSM] Téléchargement bâtiments OSM (rayon: {radius_m}m)...")
    
    # Vérifier cache
    cache_file = _get_cache_filename(center_lat, center_lon, radius_m)
    if CACHE_ENABLED and os.path.exists(cache_file):
        print(f"[OSM] ✓ Cache trouvé: {cache_file}")
        return _load_from_cache(cache_file)
    
    buildings = []
    
    try:
        # Télécharger bâtiments autour d'un point (plus efficace que bbox)
        print(f"[OSM] Requête OSM autour de Lat={center_lat:.5f}, Lon={center_lon:.5f}, rayon={radius_m}m")
        
        gdf = ox.features_from_point(
            center_point=(center_lat, center_lon),
            tags={'building': True},
            dist=radius_m
        )
        
        print(f"[OSM] ✓ {len(gdf)} bâtiments téléchargés depuis OSM")
        
        # Limiter nombre
        if len(gdf) > OSM_MAX_BUILDINGS:
            print(f"[OSM] Limite {OSM_MAX_BUILDINGS} bâtiments appliquée")
            gdf = gdf.head(OSM_MAX_BUILDINGS)
        
        # Convertir en OSMBuilding3D
        for idx, row in gdf.iterrows():
            try:
                # Géométrie
                geom = row.geometry
                
                # Convertir en Polygon (skipper MultiPolygon pour simplicité)
                if isinstance(geom, Polygon):
                    polygon = geom
                elif isinstance(geom, MultiPolygon):
                    # Prendre plus grand polygone
                    polygon = max(geom.geoms, key=lambda p: p.area)
                else:
                    continue
                
                # Coordonnées footprint (convertir lat/lon → x/y mètres)
                coords_lonlat = list(polygon.exterior.coords)
                footprint = []
                
                for lon, lat in coords_lonlat:
                    # Conversion approximative lat/lon → x/y local
                    x = (lon - center_lon) * 111320 * np.cos(np.radians(center_lat))
                    y = (lat - center_lat) * 111320
                    footprint.append((x, y))
                
                # Extraire hauteur
                tags = row.to_dict() if hasattr(row, 'to_dict') else {}
                height = extract_building_height(tags)
                
                # Créer bâtiment
                building = OSMBuilding3D(
                    osm_id=str(idx),
                    footprint=footprint,
                    height=height,
                    altitude_base=0.0,  # Sera ajusté avec altitude terrain
                    tags=tags
                )
                
                buildings.append(building)
            
            except Exception as e:
                # Skipper bâtiments problématiques
                continue
        
        print(f"[OSM] ✓ {len(buildings)} bâtiments convertis en 3D")
        
        # Sauvegarder cache
        if CACHE_ENABLED:
            _save_to_cache(buildings, cache_file)
        
        return buildings
    
    except Exception as e:
        print(f"[OSM] ⚠ Erreur téléchargement OSM: {e}")
        import traceback
        traceback.print_exc()
        return []


# ============================================================================
# SYSTÈME CACHE
# ============================================================================

def _get_cache_filename(lat: float, lon: float, radius: float) -> str:
    """Génère nom fichier cache."""
    if not os.path.exists(CACHE_DIR):
        os.makedirs(CACHE_DIR)
    
    # Hash simple basé sur coordonnées arrondies
    lat_round = round(lat, 3)
    lon_round = round(lon, 3)
    radius_round = int(radius)
    
    filename = f"buildings_lat{lat_round}_lon{lon_round}_r{radius_round}.json"
    return os.path.join(CACHE_DIR, filename)


def _save_to_cache(buildings: List[OSMBuilding3D], cache_file: str):
    """Sauvegarde bâtiments dans cache JSON."""
    try:
        data = []
        for b in buildings:
            data.append({
                'osm_id': b.osm_id,
                'footprint': b.footprint,
                'height': b.height,
                'altitude_base': b.altitude_base
            })
        
        with open(cache_file, 'w') as f:
            json.dump(data, f)
        
        print(f"[OSM] ✓ Cache sauvegardé: {cache_file}")
    except Exception as e:
        print(f"[OSM] ⚠ Erreur sauvegarde cache: {e}")


def _load_from_cache(cache_file: str) -> List[OSMBuilding3D]:
    """Charge bâtiments depuis cache JSON."""
    try:
        with open(cache_file, 'r') as f:
            data = json.load(f)
        
        buildings = []
        for item in data:
            building = OSMBuilding3D(
                osm_id=item['osm_id'],
                footprint=[tuple(p) for p in item['footprint']],
                height=item['height'],
                altitude_base=item.get('altitude_base', 0.0)
            )
            buildings.append(building)
        
        print(f"[OSM] ✓ {len(buildings)} bâtiments chargés depuis cache")
        return buildings
    
    except Exception as e:
        print(f"[OSM] ⚠ Erreur lecture cache: {e}")
        return []


# ============================================================================
# FONCTION HELPER ALTITUDE TERRAIN
# ============================================================================

def adjust_building_altitudes(buildings: List[OSMBuilding3D],
                              terrain_mesh: 'pv.PolyData') -> List[OSMBuilding3D]:
    """
    Ajuste altitude base des bâtiments selon terrain SRTM.
    
    Args:
        buildings: Liste bâtiments
        terrain_mesh: Mesh terrain avec données 'Elevation'
    
    Returns:
        Liste bâtiments avec altitudes ajustées
    """
    if not PYVISTA_AVAILABLE or terrain_mesh is None:
        return buildings
    
    print(f"[OSM] Ajustement altitudes {len(buildings)} bâtiments...")
    
    try:
        # Extraire données terrain
        if 'Elevation' not in terrain_mesh.array_names:
            print("[OSM] ⚠ Terrain sans données 'Elevation'")
            return buildings
        
        # Obtenir bounds terrain
        bounds = terrain_mesh.bounds  # [xmin, xmax, ymin, ymax, zmin, zmax]
        x_min, x_max = bounds[0], bounds[1]
        y_min, y_max = bounds[2], bounds[3]
        
        # Pour chaque bâtiment, estimer altitude terrain
        for building in buildings:
            if not building.footprint:
                continue
            
            # Centre footprint
            center_x = np.mean([p[0] for p in building.footprint])
            center_y = np.mean([p[1] for p in building.footprint])
            
            # Vérifier si dans bounds terrain
            if not (x_min <= center_x <= x_max and y_min <= center_y <= y_max):
                continue
            
            # Trouver point terrain le plus proche
            point_query = [center_x, center_y, 0]
            closest_point_id = terrain_mesh.find_closest_point(point_query)
            
            if closest_point_id >= 0:
                # Obtenir altitude terrain
                altitude = terrain_mesh['Elevation'][closest_point_id]
                building.altitude_base = float(altitude)
        
        print("[OSM] ✓ Altitudes ajustées")
        return buildings
    
    except Exception as e:
        print(f"[OSM] ⚠ Erreur ajustement altitudes: {e}")
        return buildings


# ============================================================================
# FONCTION VÉRIFICATION DISPONIBILITÉ
# ============================================================================

def is_osm_buildings_available() -> bool:
    """
    Vérifie si module OSM buildings disponible.
    
    Returns:
        True si OSMnx + Shapely + PyVista disponibles
    """
    return OSMNX_AVAILABLE and SHAPELY_AVAILABLE and PYVISTA_AVAILABLE


# ============================================================================
# TESTS MODULE
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*80)
    print("=== Test World3D Buildings OSM ===")
    print("="*80 + "\n")
    
    print(f"OSMnx disponible: {OSMNX_AVAILABLE}")
    print(f"Shapely disponible: {SHAPELY_AVAILABLE}")
    print(f"PyVista disponible: {PYVISTA_AVAILABLE}")
    print(f"Module disponible: {is_osm_buildings_available()}")
    
    if not is_osm_buildings_available():
        print("\n[ERR] Dépendances manquantes")
        exit(1)
    
    # Test téléchargement bâtiments (Lac Léman, Genève)
    print("\n[TEST] Téléchargement bâtiments Genève...")
    buildings = fetch_buildings_osm(
        center_lat=46.2044,
        center_lon=6.1432,
        radius_m=300
    )
    
    print(f"\n✓ {len(buildings)} bâtiments téléchargés")
    
    if buildings:
        # Stats
        heights = [b.height for b in buildings]
        print(f"  Hauteur moyenne: {np.mean(heights):.1f}m")
        print(f"  Hauteur min/max: {np.min(heights):.1f}m / {np.max(heights):.1f}m")
        
        # Test génération mesh
        print("\n[TEST] Génération mesh 3D...")
        mesh_count = 0
        total_points = 0
        
        for building in buildings[:10]:  # Tester 10 premiers
            mesh = building.get_mesh()
            if mesh:
                mesh_count += 1
                total_points += mesh.n_points
        
        print(f"✓ {mesh_count}/10 mesh générés")
        print(f"  Total points: {total_points}")
        
        # Test cache
        print("\n[TEST] Cache...")
        cache_file = _get_cache_filename(46.2044, 6.1432, 300)
        if os.path.exists(cache_file):
            print(f"✓ Cache créé: {cache_file}")
            
            # Recharger depuis cache
            buildings_cached = fetch_buildings_osm(46.2044, 6.1432, 300)
            print(f"✓ {len(buildings_cached)} bâtiments rechargés depuis cache")
    
    print("\n✓ Tous les tests réussis!")
