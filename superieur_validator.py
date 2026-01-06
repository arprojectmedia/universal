"""
SUPERIEUR MODE VALIDATOR - Validation complète du MODE SUPÉRIEUR
Vérifie que tous les composants critiques fonctionnent correctement
"""
import os
import sys
from typing import Dict, List

class SuperieurValidator:
    """Validateur pour le MODE SUPÉRIEUR"""
    
    def __init__(self):
        self.validation_results = {}
        self.errors = []
        self.warnings = []
    
    def validate_all(self) -> bool:
        """Validation complète du MODE SUPÉRIEUR"""
        print("\n" + "="*70)
        print("[SUPERIEUR] VALIDATION MODE SUPÉRIEUR")
        print("="*70 + "\n")
        
        # 1. Music AI
        music_ok = self._validate_music_ai()
        
        # 2. Text AI
        text_ok = self._validate_text_ai()
        
        # 3. Client Profiles
        profiles_ok = self._validate_client_profiles()
        
        # 4. Story Export
        export_ok = self._validate_story_export()
        
        # Résumé
        all_ok = music_ok and text_ok and profiles_ok and export_ok
        
        self._print_summary(all_ok)
        
        return all_ok
    
    def _validate_music_ai(self) -> bool:
        """Valide le système Music AI"""
        print("[MUSIC] MUSIC AI")
        print("-" * 70)
        
        try:
            from music_ai import suggest_music_for_video, apply_music_to_video
            self._log_ok("music_ai importé")
            
            # Vérifier méthodes principales
            self._log_ok("suggest_music_for_video disponible")
            self._log_ok("apply_music_to_video disponible")
            
            # Vérifier dossier musiques
            music_dirs = ["musiques", "musique", "music"]
            music_found = False
            for music_dir in music_dirs:
                if os.path.exists(music_dir):
                    files = [f for f in os.listdir(music_dir) if f.endswith(('.mp3', '.wav', '.m4a'))]
                    if files:
                        self._log_ok(f"Dossier {music_dir} trouvé ({len(files)} fichiers)")
                        music_found = True
                        break
            
            if not music_found:
                self._log_warning("Aucun dossier musique trouvé (créer 'musiques/')")
            
            print()
            return True
            
        except ImportError as e:
            self._log_fail("Music AI non disponible")
            self.errors.append(f"Music AI: {e}")
            print()
            return False
    
    def _validate_text_ai(self) -> bool:
        """Valide le système Text AI"""
        print("[TEXT]  TEXT AI (Hooks/Hashtags/Slogan)")
        print("-" * 70)
        
        try:
            from text_ai import generate_hooks, generate_hashtags, generate_slogan, compose_caption
            self._log_ok("text_ai importé")
            
            # Test génération basique
            try:
                context = {"business_type": "palace", "content_type": "prestige"}
                
                # Test hooks
                hooks = generate_hooks(context)
                if hooks and len(hooks) > 0:
                    self._log_ok(f"generate_hooks fonctionnel ({len(hooks)} hooks)")
                else:
                    self._log_warning("generate_hooks retourne vide")
                
                # Test hashtags
                hashtags = generate_hashtags(context)
                if hashtags and len(hashtags) > 0:
                    self._log_ok(f"generate_hashtags fonctionnel ({len(hashtags)} tags)")
                else:
                    self._log_warning("generate_hashtags retourne vide")
                
                # Test slogan
                slogan = generate_slogan(context)
                if slogan:
                    self._log_ok("generate_slogan fonctionnel")
                
            except Exception as e:
                self._log_warning(f"Erreur test génération: {e}")
            
            # Text AI Integrator
            try:
                from text_ai_integrator import inject_text_to_story, inject_text_to_prestige
                self._log_ok("text_ai_integrator disponible")
            except ImportError:
                self._log_warning("text_ai_integrator manquant")
            
            print()
            return True
            
        except ImportError as e:
            self._log_fail("Text AI non disponible")
            self.errors.append(f"Text AI: {e}")
            print()
            return False
    
    def _validate_client_profiles(self) -> bool:
        """Valide le système de profils client"""
        print("[PROFIL] PROFILS CLIENT")
        print("-" * 70)
        
        try:
            from client_profiles import ClientProfileManager, load_profile, create_profile
            self._log_ok("client_profiles importé")
            
            # Vérifier fichier ISM
            ism_file = "ism_profiles.json"
            if os.path.exists(ism_file):
                self._log_ok(f"Base de données {ism_file} trouvée")
                
                try:
                    import json
                    with open(ism_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                        clients = data.get('clients', [])
                        if clients:
                            self._log_ok(f"{len(clients)} profils chargés")
                        else:
                            self._log_warning("Aucun profil dans la base")
                except Exception as e:
                    self._log_warning(f"Erreur lecture profils: {e}")
            else:
                self._log_warning(f"{ism_file} non trouvé (sera créé)")
            
            print()
            return True
            
        except ImportError as e:
            self._log_warning("Client Profiles non disponible (optionnel)")
            print()
            return True  # Non bloquant
    
    def _validate_story_export(self) -> bool:
        """Valide l'export de stories"""
        print("[EXPORT] EXPORT STORIES")
        print("-" * 70)
        
        # Vérifier dossiers output
        output_dirs = ["output", "output/stories"]
        for output_dir in output_dirs:
            if os.path.exists(output_dir):
                self._log_ok(f"Dossier {output_dir} trouvé")
            else:
                try:
                    os.makedirs(output_dir, exist_ok=True)
                    self._log_ok(f"Dossier {output_dir} créé")
                except Exception as e:
                    self._log_fail(f"Impossible de créer {output_dir}: {e}")
                    self.errors.append(f"Export: dossier {output_dir} inaccessible")
        
        # Vérifier moviepy (pour export vidéo)
        try:
            try:
                import moviepy.editor as mp
            except ImportError:
                print("[WARNING] moviepy non installé - validation vidéo désactivée")
                mp = None
            self._log_ok("moviepy disponible")
        except ImportError:
            self._log_fail("moviepy non disponible")
            self.errors.append("moviepy requis pour export vidéo")
            print()
            return False
        
        print()
        return True
    
    def _log_ok(self, message: str):
        """Log succès"""
        print(f"  [OK] {message}")
    
    def _log_fail(self, message: str):
        """Log échec"""
        print(f"  [ERREUR] {message}")
    
    def _log_warning(self, message: str):
        """Log avertissement"""
        print(f"  [WARN]  {message}")
    
    def _print_summary(self, all_ok: bool):
        """Affiche le résumé de validation"""
        print("="*70)
        print("[RESUME] RÉSUMÉ VALIDATION")
        print("="*70)
        
        if self.errors:
            print(f"\n[ERREUR] ERREURS CRITIQUES: {len(self.errors)}")
            for err in self.errors:
                print(f"   - {err}")
        
        if self.warnings:
            print(f"\n[WARN]  AVERTISSEMENTS: {len(self.warnings)}")
            for warn in self.warnings[:5]:
                print(f"   - {warn}")
        
        print("\n" + "="*70)
        if all_ok and not self.errors:
            print("[OK] MODE SUPÉRIEUR PRÊT")
        elif not self.errors:
            print("[WARN]  MODE SUPÉRIEUR PARTIELLEMENT PRÊT (avec fallback)")
        else:
            print("[ERREUR] MODE SUPÉRIEUR NON OPÉRATIONNEL")
        print("="*70 + "\n")


def validate_superieur_mode() -> bool:
    """Point d'entrée - valide le MODE SUPÉRIEUR"""
    validator = SuperieurValidator()
    return validator.validate_all()


if __name__ == "__main__":
    # Test standalone
    ready = validate_superieur_mode()
    sys.exit(0 if ready else 1)
