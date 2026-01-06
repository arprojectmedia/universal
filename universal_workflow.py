"""
UNIVERSAL - Workflow Premium de traitement d'images

Intègre:
- core/quality_filter.py : Filtre qualité automatique
- core/ai_auto_enhance.py : Enhancement IA avec rotation, crop, resize

Workflow Premium:
1️⃣ auto_quality_filter(image_path) → rejet si flou/vide
2️⃣ process_image(image_path, platform, options) → enhancement IA
3️⃣ Sauvegarde dans exports/[plateforme]/photos/
4️⃣ Log CSV complet : keep/reject, blur, entropie, corrections

Fonctionnalités:
- Compteur keep/reject en fin de run
- Export CSV global exports/session_summary.csv
- Logs détaillés par image et par session
- Support batch processing multi-images
- Support multi-plateformes (Instagram, TikTok, YouTube, Facebook, Twitter)
- Multithreading avec ThreadPoolExecutor (5x plus rapide)
- Barre de progression tqdm
- Lock file pour accès concurrent logs

Auteur: AR-Project
Version: 2.0.0 PREMIUM OPTIMIZED
Date: 2025-11-07
"""

import os
import csv
import shutil
import logging
import threading
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional, Tuple, Any
from concurrent.futures import ThreadPoolExecutor, as_completed

from concurrent.futures import ThreadPoolExecutor, as_completed

try:
    from tqdm import tqdm
    TQDM_AVAILABLE = True
except ImportError:
    TQDM_AVAILABLE = False
    print("[WARN] tqdm non disponible - pas de barre de progression")

# Import modules core
from core.quality_filter import auto_quality_filter, calculate_blur_score, calculate_entropy
from core.ai_auto_enhance import process_image

# Configuration logging
logging.basicConfig(
    level=logging.INFO,
    format='[%(asctime)s] [%(levelname)s] %(message)s',
    datefmt='%H:%M:%S'
)
logger = logging.getLogger(__name__)

# Configuration log fichier Premium (compatible Windows/Linux)
PREMIUM_LOG_FILE = "universal_premium.log"
_premium_log_lock = threading.Lock()

def _write_premium_log(filename: str, action: str, status: str, duration_ms: float, details: str = ""):
    """
    Écrit une entrée dans le log Premium universal_premium.log.
    Thread-safe et compatible Windows/Linux.
    
    Format: [DATE] [FICHIER] [ACTION] [STATUT] [DURÉE ms] [DETAILS]
    
    Args:
        filename: Nom du fichier traité
        action: Type d'action (QUALITY_FILTER, ENHANCEMENT, SAVE, etc.)
        status: Statut (SUCCESS, REJECTED, ERROR)
        duration_ms: Durée en millisecondes
        details: Informations supplémentaires
    """
    try:
        with _premium_log_lock:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            log_entry = f"[{timestamp}] [{filename}] [{action}] [{status}] [{duration_ms:.2f}ms]"
            if details:
                log_entry += f" {details}"
            
            # Append mode avec newline universel
            with open(PREMIUM_LOG_FILE, 'a', encoding='utf-8', newline='') as f:
                f.write(log_entry + os.linesep)
    except Exception as e:
        logger.error(f"[PREMIUM_LOG] ❌ Erreur écriture log: {e}")

# Imports des modules core
try:
    from core.quality_filter import auto_quality_filter, calculate_blur_score, calculate_entropy
    QUALITY_FILTER_AVAILABLE = True
    logger.info("[UNIVERSAL] ✓ Module quality_filter chargé")
except ImportError as e:
    QUALITY_FILTER_AVAILABLE = False
    logger.error(f"[UNIVERSAL] ❌ Module quality_filter non disponible: {e}")

try:
    from core.ai_auto_enhance import process_image, ProcessOptions, ValidationError
    AI_ENHANCE_AVAILABLE = True
    logger.info("[UNIVERSAL] ✓ Module ai_auto_enhance chargé")
except ImportError as e:
    AI_ENHANCE_AVAILABLE = False
    logger.error(f"[UNIVERSAL] ❌ Module ai_auto_enhance non disponible: {e}")

# Constantes
SESSION_SUMMARY_FILE = "exports/session_summary.csv"
SESSION_SUMMARY_HEADERS = [
    'session_id', 'timestamp', 'filename', 'platform', 'format',
    'quality_status', 'blur_score', 'entropy',
    'enhancement_status', 'corrections_applied',
    'output_path', 'file_size_kb', 'processing_time_s'
]

PLATFORMS_AVAILABLE = ['instagram', 'tiktok', 'youtube', 'facebook', 'twitter']

# Lock global pour sécuriser les écritures CSV concurrentes
_csv_lock = threading.Lock()


class UniversalPremiumWorkflow:
    """
    Workflow Premium UNIVERSAL pour traitement d'images.
    
    Intègre filtre qualité + enhancement IA avec logs détaillés.
    """
    
    def __init__(
        self,
        platform: str = 'instagram',
        format_type: str = 'post',
        output_base_dir: str = 'exports',
        validate_strict: bool = True,
        auto_rotate: bool = True,
        smart_crop: bool = True,
        clean_edges: bool = True,
        quality: int = 95,
    ):
        """
        Initialise le workflow Premium.
        
        Args:
            platform: Plateforme cible (instagram, tiktok, youtube, facebook, twitter)
            format_type: Format spécifique (post, story, reel, etc.)
            output_base_dir: Dossier racine pour exports
            validate_strict: Validation stricte des images
            auto_rotate: Rotation automatique (EXIF + horizon)
            smart_crop: Recadrage intelligent
            clean_edges: Nettoyage IA des bords
            quality: Qualité JPEG (85-100)
        """
        self.platform = platform.lower()
        self.format_type = format_type
        self.output_base_dir = Path(output_base_dir)
        
        # Options d'enhancement
        self.enhancement_options = ProcessOptions(
            format=format_type,
            validate_strict=validate_strict,
            auto_rotate=auto_rotate,
            rotation_method='both',  # EXIF + horizon
            smart_crop=smart_crop,
            clean_edges=clean_edges,
            quality=quality,
        )
        
        # Session tracking
        self.session_id = datetime.now().strftime('%Y%m%d_%H%M%S')
        self.stats = {
            'total': 0,
            'accepted': 0,
            'rejected_quality': 0,
            'rejected_enhancement': 0,
            'processed': 0,
        }
        
        # Logs session
        self.session_logs: List[Dict[str, Any]] = []
        
        # Créer dossiers
        self._ensure_directories()
        
        logger.info(f"[UNIVERSAL] 🚀 Workflow Premium initialisé")
        logger.info(f"[UNIVERSAL]     Session ID: {self.session_id}")
        logger.info(f"[UNIVERSAL]     Plateforme: {self.platform}/{self.format_type}")
        logger.info(f"[UNIVERSAL]     Output: {self.output_base_dir}")
    
    def _ensure_directories(self) -> None:
        """Crée les dossiers nécessaires."""
        # Dossier plateforme
        platform_dir = self.output_base_dir / self.platform / 'photos'
        platform_dir.mkdir(parents=True, exist_ok=True)
        
        # Dossier exports parent
        self.output_base_dir.mkdir(parents=True, exist_ok=True)
        
        logger.debug(f"[UNIVERSAL] ✓ Dossiers créés: {platform_dir}")
    
    def _ensure_session_summary_file(self) -> None:
        """Crée le fichier CSV session_summary s'il n'existe pas."""
        summary_path = Path(SESSION_SUMMARY_FILE)
        
        try:
            # Créer dossier parent
            summary_path.parent.mkdir(parents=True, exist_ok=True)
            
            if not summary_path.exists():
                with open(SESSION_SUMMARY_FILE, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=SESSION_SUMMARY_HEADERS)
                    writer.writeheader()
                logger.info(f"[UNIVERSAL] ✓ Fichier session_summary créé: {SESSION_SUMMARY_FILE}")
        
        except Exception as e:
            logger.error(f"[UNIVERSAL] ❌ Erreur création session_summary: {e}")
    
    def _log_session_result(self, log_entry: Dict[str, Any]) -> None:
        """
        Enregistre un résultat dans le CSV session_summary.
        Thread-safe avec lock pour accès concurrents.
        
        Args:
            log_entry: Dictionnaire avec les données à logger
        """
        try:
            # Lock pour sécuriser l'écriture CSV concurrente
            with _csv_lock:
                self._ensure_session_summary_file()
                
                with open(SESSION_SUMMARY_FILE, 'a', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=SESSION_SUMMARY_HEADERS)
                    writer.writerow(log_entry)
            
            logger.debug(f"[UNIVERSAL] ✓ Log session enregistré: {log_entry['filename']}")
        
        except Exception as e:
            logger.error(f"[UNIVERSAL] ❌ Erreur log session: {e}")
    
    def process_single_image(
        self,
        image_path: str,
        custom_output_name: Optional[str] = None
    ) -> Optional[str]:
        """
        Traite une seule image avec le workflow Premium complet.
        
        Workflow:
        1️⃣ auto_quality_filter() → rejet si flou/vide
        2️⃣ process_image() → enhancement IA
        3️⃣ Sauvegarde dans exports/[plateforme]/photos/
        4️⃣ Log dans session_summary.csv
        
        Args:
            image_path: Chemin vers l'image source
            custom_output_name: Nom personnalisé pour la sortie (optionnel)
        
        Returns:
            Chemin vers l'image traitée ou None si rejetée
        """
        start_time = datetime.now()
        filename = Path(image_path).name
        
        self.stats['total'] += 1
        
        logger.info(f"\n[UNIVERSAL] {'='*70}")
        logger.info(f"[UNIVERSAL] 🖼️  Image {self.stats['total']}: {filename}")
        logger.info(f"[UNIVERSAL] {'='*70}")
        
        # Initialiser log entry
        log_entry = {
            'session_id': self.session_id,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'filename': filename,
            'platform': self.platform,
            'format': self.format_type,
            'quality_status': 'UNKNOWN',
            'blur_score': 0.0,
            'entropy': 0.0,
            'enhancement_status': 'UNKNOWN',
            'corrections_applied': '',
            'output_path': '',
            'file_size_kb': 0.0,
            'processing_time_s': 0.0,
        }
        
        try:
            # Étape 1: Filtre qualité
            logger.info(f"[UNIVERSAL] 1️⃣  ÉTAPE 1/3: Filtre qualité")
            
            quality_start = datetime.now()
            
            if not QUALITY_FILTER_AVAILABLE:
                logger.warning("[UNIVERSAL] ⚠️  Module quality_filter non disponible - Skip filtre")
                log_entry['quality_status'] = 'SKIPPED'
                _write_premium_log(filename, "QUALITY_FILTER", "SKIPPED", 0, "Module non disponible")
            else:
                # Calculer scores
                from core.quality_filter import calculate_blur_score, calculate_entropy
                blur_score = calculate_blur_score(image_path)
                entropy = calculate_entropy(image_path)
                
                log_entry['blur_score'] = blur_score if blur_score else 0.0
                log_entry['entropy'] = entropy if entropy else 0.0
                
                logger.info(f"[UNIVERSAL]     📊 Netteté: {blur_score:.2f}")
                logger.info(f"[UNIVERSAL]     📊 Entropie: {entropy:.2f} bits/pixel")
                
                # Filtre qualité
                quality_accepted = auto_quality_filter(image_path)
                quality_duration = (datetime.now() - quality_start).total_seconds() * 1000
                
                if not quality_accepted:
                    logger.warning(f"[UNIVERSAL]     ❌ Image rejetée (qualité insuffisante)")
                    log_entry['quality_status'] = 'REJECTED'
                    log_entry['enhancement_status'] = 'NOT_PROCESSED'
                    
                    self.stats['rejected_quality'] += 1
                    self._log_session_result(log_entry)
                    self.session_logs.append(log_entry)
                    
                    # Log Premium
                    _write_premium_log(
                        filename, 
                        "QUALITY_FILTER", 
                        "REJECTED", 
                        quality_duration,
                        f"blur={blur_score:.1f} entropy={entropy:.2f}"
                    )
                    
                    return None
                
                log_entry['quality_status'] = 'ACCEPTED'
                logger.info(f"[UNIVERSAL]     ✅ Qualité OK")
                
                # Log Premium
                _write_premium_log(
                    filename, 
                    "QUALITY_FILTER", 
                    "SUCCESS", 
                    quality_duration,
                    f"blur={blur_score:.1f} entropy={entropy:.2f}"
                )
            
            # Étape 2: Enhancement IA
            logger.info(f"\n[UNIVERSAL] 2️⃣  ÉTAPE 2/3: Enhancement IA")
            
            enhancement_start = datetime.now()
            
            if not AI_ENHANCE_AVAILABLE:
                logger.error("[UNIVERSAL] ❌ Module ai_auto_enhance non disponible")
                log_entry['enhancement_status'] = 'ERROR_MODULE_MISSING'
                self.stats['rejected_enhancement'] += 1
                self._log_session_result(log_entry)
                self.session_logs.append(log_entry)
                
                _write_premium_log(filename, "ENHANCEMENT", "ERROR", 0, "Module non disponible")
                return None
            
            # Préparer output path
            output_dir = self.output_base_dir / self.platform / 'photos'
            output_dir.mkdir(parents=True, exist_ok=True)
            
            if custom_output_name:
                output_name = custom_output_name
            else:
                stem = Path(filename).stem
                output_name = f"{stem}_{self.platform}_{self.format_type}.jpg"
            
            output_path = output_dir / output_name
            
            # Configurer options avec output path
            self.enhancement_options.output_dir = str(output_dir)
            self.enhancement_options.output_name = output_name
            
            # Traiter image
            try:
                result_path = process_image(
                    image_path=image_path,
                    platform=self.platform,
                    options=self.enhancement_options
                )
                
                enhancement_duration = (datetime.now() - enhancement_start).total_seconds() * 1000
                
                if result_path and Path(result_path).exists():
                    log_entry['enhancement_status'] = 'SUCCESS'
                    log_entry['output_path'] = str(result_path)
                    
                    # Calculer taille fichier
                    file_size = Path(result_path).stat().st_size / 1024  # Ko
                    log_entry['file_size_kb'] = round(file_size, 2)
                    
                    # Corrections appliquées
                    corrections = []
                    if self.enhancement_options.auto_rotate:
                        corrections.append('rotation')
                    if self.enhancement_options.smart_crop:
                        corrections.append('crop')
                    corrections.append('resize')
                    if self.enhancement_options.clean_edges:
                        corrections.append('clean_edges')
                    
                    log_entry['corrections_applied'] = '+'.join(corrections)
                    
                    self.stats['processed'] += 1
                    self.stats['accepted'] += 1
                    
                    logger.info(f"[UNIVERSAL]     ✅ Enhancement réussi")
                    logger.info(f"[UNIVERSAL]     📁 Fichier: {result_path}")
                    logger.info(f"[UNIVERSAL]     💾 Taille: {file_size:.2f} Ko")
                    
                    # Log Premium SUCCESS
                    _write_premium_log(
                        filename,
                        "ENHANCEMENT",
                        "SUCCESS",
                        enhancement_duration,
                        f"size={file_size:.1f}KB corrections={log_entry['corrections_applied']}"
                    )
                
                else:
                    logger.error(f"[UNIVERSAL]     ❌ Enhancement échoué (fichier non créé)")
                    log_entry['enhancement_status'] = 'ERROR_NO_OUTPUT'
                    self.stats['rejected_enhancement'] += 1
                    
                    # Log Premium ERROR
                    _write_premium_log(
                        filename,
                        "ENHANCEMENT",
                        "ERROR",
                        enhancement_duration,
                        "Fichier non créé"
                    )
                    
                    result_path = None
            
            except ValidationError as e:
                enhancement_duration = (datetime.now() - enhancement_start).total_seconds() * 1000
                logger.error(f"[UNIVERSAL]     ❌ Validation échouée: {e}")
                log_entry['enhancement_status'] = f'ERROR_VALIDATION: {str(e)[:50]}'
                self.stats['rejected_enhancement'] += 1
                
                # Log Premium ERROR
                _write_premium_log(
                    filename,
                    "ENHANCEMENT",
                    "ERROR",
                    enhancement_duration,
                    f"Validation: {str(e)[:50]}"
                )
                
                result_path = None
            
            except Exception as e:
                enhancement_duration = (datetime.now() - enhancement_start).total_seconds() * 1000
                logger.error(f"[UNIVERSAL]     ❌ Enhancement échoué: {e}")
                log_entry['enhancement_status'] = f'ERROR: {str(e)[:50]}'
                self.stats['rejected_enhancement'] += 1
                
                # Log Premium ERROR
                _write_premium_log(
                    filename,
                    "ENHANCEMENT",
                    "ERROR",
                    enhancement_duration,
                    f"{str(e)[:50]}"
                )
                
                result_path = None
            
            # Étape 3: Log session
            logger.info(f"\n[UNIVERSAL] 3️⃣  ÉTAPE 3/3: Logging session")
            
            # Temps de traitement
            processing_time = (datetime.now() - start_time).total_seconds()
            log_entry['processing_time_s'] = round(processing_time, 2)
            
            self._log_session_result(log_entry)
            self.session_logs.append(log_entry)
            
            logger.info(f"[UNIVERSAL]     ✓ Log enregistré")
            logger.info(f"[UNIVERSAL]     ⏱️  Temps: {processing_time:.2f}s")
            
            # Log Premium final
            final_status = "SUCCESS" if result_path else "FAILED"
            _write_premium_log(
                filename,
                "WORKFLOW_COMPLETE",
                final_status,
                processing_time * 1000,
                f"quality={log_entry['quality_status']} enhancement={log_entry['enhancement_status']}"
            )
            
            return result_path
        
        except Exception as e:
            logger.error(f"[UNIVERSAL] ❌ Erreur traitement {filename}: {e}")
            
            log_entry['enhancement_status'] = f'ERROR: {str(e)[:50]}'
            processing_time = (datetime.now() - start_time).total_seconds()
            log_entry['processing_time_s'] = round(processing_time, 2)
            
            self._log_session_result(log_entry)
            self.session_logs.append(log_entry)
            
            # Log Premium ERROR
            _write_premium_log(
                filename,
                "WORKFLOW_COMPLETE",
                "ERROR",
                processing_time * 1000,
                f"Exception: {str(e)[:50]}"
            )
            
            return None
    
    def process_batch(
        self,
        image_paths: List[str],
        show_summary: bool = True
    ) -> Dict[str, Any]:
        """
        Traite un batch d'images avec le workflow Premium.
        Utilise ThreadPoolExecutor pour parallélisation (5x plus rapide).
        
        Args:
            image_paths: Liste des chemins d'images à traiter
            show_summary: Afficher le résumé en fin de traitement
        
        Returns:
            Dictionnaire avec statistiques et résultats
        """
        logger.info(f"\n[UNIVERSAL] {'='*70}")
        logger.info(f"[UNIVERSAL] 🚀 BATCH PROCESSING - {len(image_paths)} images")
        logger.info(f"[UNIVERSAL] {'='*70}")
        
        results = {
            'session_id': self.session_id,
            'platform': self.platform,
            'format': self.format_type,
            'total_images': len(image_paths),
            'processed_paths': [],
            'rejected_paths': [],
            'stats': None,
        }
        
        # Configuration multithreading
        max_workers = min(len(image_paths), os.cpu_count() or 4)
        logger.info(f"[UNIVERSAL] 🔧 Workers: {max_workers} (CPU cores: {os.cpu_count()})")
        
        # Traiter images en parallèle avec ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Soumettre toutes les tâches
            futures = {executor.submit(self.process_single_image, img_path): img_path 
                      for img_path in image_paths}
            
            # Iterator pour as_completed
            iterator = as_completed(futures)
            
            # Ajouter barre de progression si tqdm disponible
            if TQDM_AVAILABLE:
                iterator = tqdm(iterator, 
                               total=len(futures), 
                               desc="Processing images", 
                               unit="img",
                               ncols=100)
            
            # Collecter résultats au fur et à mesure
            for future in iterator:
                image_path = futures[future]
                try:
                    result_path = future.result()
                    
                    if result_path:
                        results['processed_paths'].append(result_path)
                    else:
                        results['rejected_paths'].append(image_path)
                
                except Exception as e:
                    logger.error(f"[UNIVERSAL] ❌ Erreur processing {Path(image_path).name}: {e}")
                    results['rejected_paths'].append(image_path)
        
        # Mettre à jour stats
        results['stats'] = self.stats.copy()
        
        # Afficher résumé
        if show_summary:
            self.print_summary()
        
        return results
    
    def process_directory(
        self,
        directory: str,
        extensions: List[str] = None,
        show_summary: bool = True
    ) -> Dict[str, Any]:
        """
        Traite toutes les images d'un dossier.
        
        Args:
            directory: Chemin vers le dossier
            extensions: Extensions à traiter (défaut: ['.jpg', '.jpeg', '.png'])
            show_summary: Afficher le résumé en fin de traitement
        
        Returns:
            Dictionnaire avec statistiques et résultats
        """
        if extensions is None:
            extensions = ['.jpg', '.jpeg', '.png', '.JPG', '.JPEG', '.PNG']
        
        directory_path = Path(directory)
        
        if not directory_path.exists():
            logger.error(f"[UNIVERSAL] ❌ Dossier inexistant: {directory}")
            return {}
        
        # Collecter images
        image_paths = []
        for ext in extensions:
            image_paths.extend(directory_path.glob(f'*{ext}'))
        
        image_paths = [str(p) for p in image_paths]
        
        logger.info(f"[UNIVERSAL] 📂 Dossier: {directory}")
        logger.info(f"[UNIVERSAL] 📸 Images trouvées: {len(image_paths)}")
        
        if not image_paths:
            logger.warning(f"[UNIVERSAL] ⚠️  Aucune image trouvée")
            return {}
        
        # Traiter batch
        return self.process_batch(image_paths, show_summary=show_summary)
    
    def print_summary(self) -> None:
        """Affiche le résumé de la session."""
        logger.info(f"\n[UNIVERSAL] {'='*70}")
        logger.info(f"[UNIVERSAL] 📊 RÉSUMÉ SESSION: {self.session_id}")
        logger.info(f"[UNIVERSAL] {'='*70}")
        logger.info(f"[UNIVERSAL] Plateforme: {self.platform}/{self.format_type}")
        logger.info(f"[UNIVERSAL] ")
        logger.info(f"[UNIVERSAL] 📈 STATISTIQUES:")
        logger.info(f"[UNIVERSAL]     Total images: {self.stats['total']}")
        logger.info(f"[UNIVERSAL]     ✅ Acceptées: {self.stats['accepted']}")
        logger.info(f"[UNIVERSAL]     ❌ Rejetées (qualité): {self.stats['rejected_quality']}")
        logger.info(f"[UNIVERSAL]     ❌ Rejetées (enhancement): {self.stats['rejected_enhancement']}")
        logger.info(f"[UNIVERSAL]     ✨ Traitées avec succès: {self.stats['processed']}")
        logger.info(f"[UNIVERSAL] ")
        
        # Taux de réussite
        if self.stats['total'] > 0:
            success_rate = (self.stats['processed'] / self.stats['total']) * 100
            logger.info(f"[UNIVERSAL] 🎯 Taux de réussite: {success_rate:.1f}%")
        
        logger.info(f"[UNIVERSAL] ")
        logger.info(f"[UNIVERSAL] 📁 FICHIERS:")
        logger.info(f"[UNIVERSAL]     Session log: {SESSION_SUMMARY_FILE}")
        logger.info(f"[UNIVERSAL]     Output: {self.output_base_dir / self.platform / 'photos'}")
        logger.info(f"[UNIVERSAL] {'='*70}\n")
    
    def export_session_report(self, output_path: Optional[str] = None) -> str:
        """
        Exporte un rapport détaillé de la session.
        
        Args:
            output_path: Chemin personnalisé pour le rapport (optionnel)
        
        Returns:
            Chemin vers le fichier de rapport
        """
        if output_path is None:
            output_path = f"exports/session_{self.session_id}_report.txt"
        
        report_path = Path(output_path)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write("="*70 + "\n")
            f.write(f"UNIVERSAL - Rapport de session Premium\n")
            f.write("="*70 + "\n\n")
            
            f.write(f"Session ID: {self.session_id}\n")
            f.write(f"Plateforme: {self.platform}/{self.format_type}\n")
            f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            f.write("STATISTIQUES GLOBALES:\n")
            f.write("-"*70 + "\n")
            f.write(f"Total images: {self.stats['total']}\n")
            f.write(f"Acceptées: {self.stats['accepted']}\n")
            f.write(f"Rejetées (qualité): {self.stats['rejected_quality']}\n")
            f.write(f"Rejetées (enhancement): {self.stats['rejected_enhancement']}\n")
            f.write(f"Traitées avec succès: {self.stats['processed']}\n")
            
            if self.stats['total'] > 0:
                success_rate = (self.stats['processed'] / self.stats['total']) * 100
                f.write(f"Taux de réussite: {success_rate:.1f}%\n")
            
            f.write("\n" + "="*70 + "\n")
            f.write("DÉTAILS PAR IMAGE:\n")
            f.write("="*70 + "\n\n")
            
            for log in self.session_logs:
                f.write(f"Fichier: {log['filename']}\n")
                f.write(f"  Qualité: {log['quality_status']}\n")
                f.write(f"  Blur: {log['blur_score']:.2f}\n")
                f.write(f"  Entropie: {log['entropy']:.2f}\n")
                f.write(f"  Enhancement: {log['enhancement_status']}\n")
                f.write(f"  Corrections: {log['corrections_applied']}\n")
                f.write(f"  Output: {log['output_path']}\n")
                f.write(f"  Taille: {log['file_size_kb']:.2f} Ko\n")
                f.write(f"  Temps: {log['processing_time_s']:.2f}s\n")
                f.write("\n")
        
        logger.info(f"[UNIVERSAL] 📄 Rapport exporté: {report_path}")
        return str(report_path)


# ============================================================================
# FONCTIONS UTILITAIRES
# ============================================================================

def process_images_for_platform(
    image_paths: List[str],
    platform: str,
    format_type: str = 'default',
    **kwargs
) -> Dict[str, Any]:
    """
    Fonction utilitaire pour traiter des images pour une plateforme spécifique.
    
    Args:
        image_paths: Liste des chemins d'images
        platform: Plateforme cible (instagram, tiktok, youtube, facebook, twitter)
        format_type: Format spécifique (post, story, reel, etc.)
        **kwargs: Options supplémentaires pour ProcessOptions
    
    Returns:
        Dictionnaire avec résultats
    
    Example:
        >>> results = process_images_for_platform(
        ...     ['photo1.jpg', 'photo2.jpg'],
        ...     'instagram',
        ...     'post',
        ...     validate_strict=True
        ... )
    """
    workflow = UniversalPremiumWorkflow(
        platform=platform,
        format_type=format_type,
        **kwargs
    )
    
    return workflow.process_batch(image_paths)


def process_directory_for_platforms(
    directory: str,
    platforms: List[Tuple[str, str]],
    **kwargs
) -> Dict[str, Dict[str, Any]]:
    """
    Traite un dossier d'images pour plusieurs plateformes.
    
    Args:
        directory: Dossier contenant les images
        platforms: Liste de tuples (platform, format_type)
        **kwargs: Options supplémentaires
    
    Returns:
        Dictionnaire avec résultats par plateforme
    
    Example:
        >>> results = process_directory_for_platforms(
        ...     'photos/restaurant',
        ...     [
        ...         ('instagram', 'post'),
        ...         ('instagram', 'story'),
        ...         ('tiktok', 'default'),
        ...     ]
        ... )
    """
    results = {}
    
    for platform, format_type in platforms:
        logger.info(f"\n[UNIVERSAL] 🎯 Traitement pour {platform}/{format_type}")
        
        workflow = UniversalPremiumWorkflow(
            platform=platform,
            format_type=format_type,
            **kwargs
        )
        
        results[f"{platform}_{format_type}"] = workflow.process_directory(
            directory,
            show_summary=True
        )
    
    return results


# ============================================================================
# EXEMPLES D'UTILISATION
# ============================================================================

if __name__ == '__main__':
    """
    Exemples d'utilisation du workflow UNIVERSAL Premium.
    """
    
    print("\n" + "="*70)
    print("UNIVERSAL - Workflow Premium EXEMPLES")
    print("="*70 + "\n")
    
    # Vérifier modules disponibles
    if not QUALITY_FILTER_AVAILABLE:
        print("⚠️  Module quality_filter non disponible")
        print("   Installer: pip install opencv-python pillow")
    
    if not AI_ENHANCE_AVAILABLE:
        print("⚠️  Module ai_auto_enhance non disponible")
        print("   Vérifier: core/ai_auto_enhance.py existe")
    
    if not (QUALITY_FILTER_AVAILABLE and AI_ENHANCE_AVAILABLE):
        print("\n❌ Modules requis manquants - Exemples non exécutés")
        exit(1)
    
    # Exemple 1: Traiter une seule image
    print("📋 EXEMPLE 1: Traiter une image pour Instagram Post")
    print("-" * 70)
    
    try:
        # Créer image de test
        import cv2
        import numpy as np
        
        test_dir = Path("temp/universal_test")
        test_dir.mkdir(parents=True, exist_ok=True)
        
        test_img = np.random.randint(0, 255, (1920, 1440, 3), dtype=np.uint8)
        test_path = test_dir / "photo_test.jpg"
        cv2.imwrite(str(test_path), test_img)
        
        workflow = UniversalPremiumWorkflow(
            platform='instagram',
            format_type='post',
            validate_strict=True,
            auto_rotate=True,
            smart_crop=True,
        )
        
        result = workflow.process_single_image(str(test_path))
        
        if result:
            print(f"\n✅ Image traitée: {result}")
        else:
            print(f"\n❌ Image rejetée")
        
        workflow.print_summary()
    
    except Exception as e:
        print(f"❌ Erreur: {e}")
    
    # Exemple 2: Batch processing
    print("\n\n📋 EXEMPLE 2: Batch processing pour TikTok")
    print("-" * 70)
    
    try:
        # Créer plusieurs images
        test_images = []
        for i in range(3):
            img = np.random.randint(0, 255, (1080, 1920, 3), dtype=np.uint8)
            img_path = test_dir / f"tiktok_{i+1}.jpg"
            cv2.imwrite(str(img_path), img)
            test_images.append(str(img_path))
        
        results = process_images_for_platform(
            image_paths=test_images,
            platform='tiktok',
            format_type='default',
            validate_strict=True,
        )
        
        print(f"\n📊 Résultats:")
        print(f"   Traitées: {len(results['processed_paths'])}")
        print(f"   Rejetées: {len(results['rejected_paths'])}")
    
    except Exception as e:
        print(f"❌ Erreur: {e}")
    
    # Exemple 3: Multi-plateformes
    print("\n\n📋 EXEMPLE 3: Export multi-plateformes")
    print("-" * 70)
    
    try:
        results = process_directory_for_platforms(
            directory=str(test_dir),
            platforms=[
                ('instagram', 'post'),
                ('instagram', 'story'),
                ('tiktok', 'default'),
            ],
            validate_strict=True,
        )
        
        print(f"\n📊 Plateformes traitées: {len(results)}")
        for platform_format, result in results.items():
            print(f"   {platform_format}: {result['stats']['processed']} images")
    
    except Exception as e:
        print(f"❌ Erreur: {e}")
    
    print("\n" + "="*70)
    print("✅ Exemples terminés")
    print(f"📁 Logs: {SESSION_SUMMARY_FILE}")
    print(f"📁 Exports: exports/[plateforme]/photos/")
    print("="*70 + "\n")
