"""
╔═══════════════════════════════════════════════════════════════════════════╗
║                                                                           ║
║              MANUAL SCHEDULER - Planification manuelle avancée            ║
║         Prépare des publications pour export manuel sans API              ║
║                                                                           ║
║  • Mode MANUEL uniquement (aucun appel réseau)                           ║
║  • Aucun token, aucun accès SocialVault                                  ║
║  • Génère dossiers ready_to_publish avec instructions                    ║
║  • Support multi-plateformes                                             ║
║  • Instructions multilingues (i18n)                                      ║
║  • OPTIONNEL - Ne remplace pas le mode manuel simple                     ║
║                                                                           ║
╚═══════════════════════════════════════════════════════════════════════════╝
"""

import os
import json
import shutil
from pathlib import Path
from typing import List, Optional, Dict, Any
from datetime import datetime

# ═══════════════════════════════════════════════════════════════════════════
# IMPORTS I18N
# ═══════════════════════════════════════════════════════════════════════════

try:
    from i18n_manager import t
    I18N_AVAILABLE = True
except ImportError:
    I18N_AVAILABLE = False
    def t(key, **kwargs):
        return f"[{key}]"

# ═══════════════════════════════════════════════════════════════════════════
# CLASSE PRINCIPALE - MANUAL SCHEDULER
# ═══════════════════════════════════════════════════════════════════════════

class ManualScheduler:
    """
    Planificateur manuel pour publications sans appel API
    
    Fonctionnalités:
    - Prépare des dossiers ready_to_publish
    - Génère instructions multilingues
    - Copie médias + captions
    - Aucun accès réseau, aucun token
    - Mode MANUEL uniquement
    """
    
    def __init__(self, workspace_root: Optional[Path] = None):
        """
        Initialise le Manual Scheduler
        
        Args:
            workspace_root: Racine du workspace (détection auto si None)
        """
        self.workspace_root = Path(workspace_root) if workspace_root else Path.cwd()
        
        # Dossier d'export pour publications manuelles planifiées
        self.manual_exports_root = self.workspace_root / "Clients"
        
        if I18N_AVAILABLE:
            print(f"[{t('social.manual_scheduler_tag')}] {t('social.manual_scheduler_initialized')}")
        else:
            print("[MANUAL SCHEDULER] ✓ Planificateur manuel initialisé")
    
    def schedule_manual_publication(
        self,
        client_id: str,
        platforms: List[str],
        media_path: str,
        caption: str,
        scheduled_at: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Planifie une publication manuelle (aucun appel API)
        
        Args:
            client_id: ID du client
            platforms: Liste des plateformes (instagram/facebook/tiktok/youtube)
            media_path: Chemin du fichier média source
            caption: Texte de la publication
            scheduled_at: Date/heure prévue (ISO 8601 ou texte libre)
            metadata: Métadonnées additionnelles (hashtags, mentions, etc.)
        
        Returns:
            Dict avec status, export_path, instructions_file
        """
        # Validation du fichier média
        media_file = Path(media_path)
        if not media_file.exists():
            return {
                "status": "error",
                "message": f"Fichier média introuvable: {media_path}",
                "export_path": None
            }
        
        # Timestamp pour dossier unique
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Créer structure d'export pour chaque plateforme
        export_paths = {}
        
        for platform in platforms:
            # Dossier: Clients/<client_id>/<platform>/ready_to_publish/<timestamp>/
            platform_export_dir = (
                self.manual_exports_root / 
                client_id / 
                platform / 
                "ready_to_publish" / 
                timestamp
            )
            platform_export_dir.mkdir(parents=True, exist_ok=True)
            
            # Copier le média
            media_dest = platform_export_dir / media_file.name
            shutil.copy2(media_file, media_dest)
            
            # Créer fichier caption.txt
            caption_file = platform_export_dir / "caption.txt"
            caption_file.write_text(caption, encoding="utf-8")
            
            # Créer fichier metadata.json si métadonnées
            if metadata:
                metadata_file = platform_export_dir / "metadata.json"
                metadata_file.write_text(
                    json.dumps(metadata, indent=2, ensure_ascii=False),
                    encoding="utf-8"
                )
            
            # Générer instructions multilingues
            instructions_file = platform_export_dir / "instructions.txt"
            instructions_content = self._generate_instructions(
                client_id=client_id,
                platform=platform,
                scheduled_at=scheduled_at,
                media_filename=media_file.name,
                caption=caption
            )
            instructions_file.write_text(instructions_content, encoding="utf-8")
            
            export_paths[platform] = str(platform_export_dir)
            
            if I18N_AVAILABLE:
                print(f"[{t('social.manual_scheduler_tag')}] {t('social.manual_export_created', platform=platform, path=platform_export_dir)}")
            else:
                print(f"[MANUAL SCHEDULER] ✓ Export créé: {platform} → {platform_export_dir}")
        
        # Message de confirmation global
        if I18N_AVAILABLE:
            message = t('social.manual_schedule_success', 
                       count=len(platforms), 
                       datetime=scheduled_at)
        else:
            message = f"Publication manuelle planifiée pour {len(platforms)} plateforme(s) à {scheduled_at}"
        
        return {
            "status": "scheduled_manual",
            "message": message,
            "scheduled_at": scheduled_at,
            "export_paths": export_paths,
            "platforms": platforms
        }
    
    def _generate_instructions(
        self,
        client_id: str,
        platform: str,
        scheduled_at: str,
        media_filename: str,
        caption: str
    ) -> str:
        """
        Génère un fichier instructions.txt multilingue
        
        Args:
            client_id: ID client
            platform: Plateforme cible
            scheduled_at: Date/heure prévue
            media_filename: Nom du fichier média
            caption: Texte de la publication
        
        Returns:
            Contenu du fichier instructions (texte multilingue)
        """
        # Détecter la langue courante
        current_lang = os.getenv("UNIVERSAL_LANGUAGE", "fr")
        
        # Générer instructions dans toutes les langues disponibles
        separator = "=" * 70
        
        if I18N_AVAILABLE:
            instructions = f"""{separator}
INSTRUCTIONS DE PUBLICATION MANUELLE / MANUAL PUBLICATION INSTRUCTIONS
{separator}

[FRANÇAIS]
{t('social.manual_instructions_title')}

Client: {client_id}
Plateforme: {platform.upper()}
Date/Heure prévue: {scheduled_at}

{t('social.manual_instructions_step1')}
1. {t('social.manual_instructions_open_app', platform=platform)}

{t('social.manual_instructions_step2')}
2. {t('social.manual_instructions_upload_media')}
   Fichier: {media_filename}

{t('social.manual_instructions_step3')}
3. {t('social.manual_instructions_paste_caption')}

--- DÉBUT DU TEXTE ---
{caption}
--- FIN DU TEXTE ---

{t('social.manual_instructions_step4')}
4. {t('social.manual_instructions_verify_datetime', datetime=scheduled_at)}

{t('social.manual_instructions_step5')}
5. {t('social.manual_instructions_publish')}

{t('social.manual_instructions_important')}
⚠️ {t('social.manual_instructions_warning')}

{separator}

[ENGLISH]
MANUAL PUBLICATION FOR CLIENT: {client_id}

Platform: {platform.upper()}
Scheduled Date/Time: {scheduled_at}

INSTRUCTIONS:
1. Open the {platform} application or website
2. Upload the media file: {media_filename}
3. Paste the following caption:

--- CAPTION START ---
{caption}
--- CAPTION END ---

4. Verify the publication date/time: {scheduled_at}
5. Publish manually at the scheduled time

⚠️ IMPORTANT: This publication must be done MANUALLY by the user.
No automatic API call will be made by Universal.

{separator}

[中文]
手动发布说明

客户端: {client_id}
平台: {platform.upper()}
计划时间: {scheduled_at}

说明:
1. 打开 {platform} 应用或网站
2. 上传媒体文件: {media_filename}
3. 粘贴以下文字:

--- 文字开始 ---
{caption}
--- 文字结束 ---

4. 验证发布日期/时间: {scheduled_at}
5. 在计划时间手动发布

⚠️ 重要: 此发布必须由用户手动完成。
Universal 不会进行自动 API 调用。

{separator}

[РУССКИЙ]
ИНСТРУКЦИИ ПО РУЧНОЙ ПУБЛИКАЦИИ

Клиент: {client_id}
Платформа: {platform.upper()}
Запланированное время: {scheduled_at}

ИНСТРУКЦИИ:
1. Откройте приложение или сайт {platform}
2. Загрузите медиафайл: {media_filename}
3. Вставьте следующий текст:

--- НАЧАЛО ТЕКСТА ---
{caption}
--- КОНЕЦ ТЕКСТА ---

4. Проверьте дату/время публикации: {scheduled_at}
5. Опубликуйте вручную в запланированное время

⚠️ ВАЖНО: Эта публикация должна быть выполнена ВРУЧНУЮ пользователем.
Universal не будет делать автоматических вызовов API.

{separator}

Generated by Universal - Phase P5 Manual Scheduler
Date: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
"""
        else:
            # Fallback sans i18n
            instructions = f"""{separator}
INSTRUCTIONS DE PUBLICATION MANUELLE
{separator}

Client: {client_id}
Plateforme: {platform.upper()}
Date/Heure prévue: {scheduled_at}

ÉTAPES:
1. Ouvrir l'application ou le site {platform}
2. Téléverser le fichier média: {media_filename}
3. Coller le texte suivant:

--- DÉBUT DU TEXTE ---
{caption}
--- FIN DU TEXTE ---

4. Vérifier la date/heure: {scheduled_at}
5. Publier manuellement à l'heure prévue

⚠️ IMPORTANT: Cette publication doit être effectuée MANUELLEMENT.
Aucun appel API automatique ne sera fait par Universal.

{separator}
Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
"""
        
        return instructions
    
    def list_scheduled_manual_publications(self, client_id: str) -> List[Dict[str, Any]]:
        """
        Liste toutes les publications manuelles planifiées pour un client
        
        Args:
            client_id: ID du client
        
        Returns:
            Liste des publications planifiées avec détails
        """
        client_dir = self.manual_exports_root / client_id
        
        if not client_dir.exists():
            return []
        
        scheduled_pubs = []
        
        # Parcourir toutes les plateformes
        for platform_dir in client_dir.iterdir():
            if not platform_dir.is_dir():
                continue
            
            ready_dir = platform_dir / "ready_to_publish"
            if not ready_dir.exists():
                continue
            
            # Parcourir tous les timestamps
            for timestamp_dir in ready_dir.iterdir():
                if not timestamp_dir.is_dir():
                    continue
                
                # Lire les informations
                instructions_file = timestamp_dir / "instructions.txt"
                caption_file = timestamp_dir / "caption.txt"
                metadata_file = timestamp_dir / "metadata.json"
                
                if instructions_file.exists():
                    pub_info = {
                        "platform": platform_dir.name,
                        "timestamp": timestamp_dir.name,
                        "export_path": str(timestamp_dir),
                        "has_caption": caption_file.exists(),
                        "has_metadata": metadata_file.exists()
                    }
                    
                    # Extraire date planifiée des instructions (première ligne avec "Date/Heure")
                    try:
                        instructions = instructions_file.read_text(encoding="utf-8")
                        for line in instructions.split("\n"):
                            if "Date/Heure prévue:" in line or "Scheduled Date/Time:" in line:
                                pub_info["scheduled_at"] = line.split(":", 1)[1].strip()
                                break
                    except:
                        pub_info["scheduled_at"] = "Unknown"
                    
                    scheduled_pubs.append(pub_info)
        
        return sorted(scheduled_pubs, key=lambda x: x["timestamp"], reverse=True)
    
    def get_manual_publication_summary(self, client_id: str) -> Dict[str, Any]:
        """
        Résumé des publications manuelles planifiées
        
        Args:
            client_id: ID du client
        
        Returns:
            Dict avec statistiques et liste
        """
        pubs = self.list_scheduled_manual_publications(client_id)
        
        platforms = {}
        for pub in pubs:
            platform = pub["platform"]
            platforms[platform] = platforms.get(platform, 0) + 1
        
        if I18N_AVAILABLE:
            summary_msg = t('social.manual_schedule_summary', 
                          total=len(pubs), 
                          platforms=", ".join(platforms.keys()))
        else:
            summary_msg = f"{len(pubs)} publication(s) planifiée(s) sur {', '.join(platforms.keys())}"
        
        return {
            "total": len(pubs),
            "by_platform": platforms,
            "summary": summary_msg,
            "publications": pubs[:10]  # Max 10 pour éviter surcharge
        }


# ═══════════════════════════════════════════════════════════════════════════
# SINGLETON
# ═══════════════════════════════════════════════════════════════════════════

_manual_scheduler_instance: Optional[ManualScheduler] = None

def get_manual_scheduler(workspace_root: Optional[Path] = None) -> ManualScheduler:
    """Récupère l'instance singleton du Manual Scheduler"""
    global _manual_scheduler_instance
    if _manual_scheduler_instance is None:
        _manual_scheduler_instance = ManualScheduler(workspace_root)
    return _manual_scheduler_instance


# ═══════════════════════════════════════════════════════════════════════════
# TESTS
# ═══════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("="*70)
    print("TESTS MANUAL SCHEDULER")
    print("="*70)
    
    scheduler = get_manual_scheduler()
    
    print("\n[TEST 1] Planification publication manuelle")
    
    # Créer un fichier test
    test_media = Path("test_image_manual.jpg")
    test_media.write_text("FAKE IMAGE DATA", encoding="utf-8")
    
    result = scheduler.schedule_manual_publication(
        client_id="test_client",
        platforms=["instagram", "facebook"],
        media_path=str(test_media),
        caption="Test publication manuelle planifiée #test #universal",
        scheduled_at="2025-11-20 14:00:00",
        metadata={
            "hashtags": ["test", "universal", "manuel"],
            "mentions": ["@universal"]
        }
    )
    
    print(f"✓ Status: {result['status']}")
    print(f"✓ Message: {result['message']}")
    print(f"✓ Exports créés: {len(result['export_paths'])} plateforme(s)")
    
    for platform, path in result['export_paths'].items():
        print(f"  - {platform}: {path}")
    
    print("\n[TEST 2] Liste des publications planifiées")
    summary = scheduler.get_manual_publication_summary("test_client")
    print(f"✓ Total: {summary['total']}")
    print(f"✓ Par plateforme: {summary['by_platform']}")
    
    # Cleanup
    test_media.unlink()
    
    print("\n" + "="*70)
    print("✓ TESTS RÉUSSIS")
    print("="*70)
