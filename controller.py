class UniversalController:
    def run_superior(self, project_path: str, options):
        """
        Lance le Mode Supérieur depuis le début,
        exactement comme le script terminal officiel.
        """
        # LOG TEMPORAIRE DEBUG
        import json
        print("\n[DEBUG SUPERIOR] Payload reçu :\n" + json.dumps(options, indent=2, ensure_ascii=False))
        # Champs attendus (exemple minimal, à adapter selon la Bible réelle)
        expected_fields = ["project_path", "mode", "language", "output"]
        missing = [k for k in expected_fields if k not in options]
        if missing:
            print(f"[DEBUG SUPERIOR] Champs manquants vs Bible: {missing}")
        else:
            print("[DEBUG SUPERIOR] Tous les champs attendus sont présents.")
        from modules.superior.superior import process_image_superior
        # Appel pipeline existante, aucune logique métier ici
        return process_image_superior(project_path, options.get('output_path'), options)

    def run_prestige(self, project_path: str, options):
        """
        Lance le Mode Prestige depuis le début, avec validation stricte du contrat d'entrée.
        """
        from modules.prestige import mission_validator
        from modules.prestige.pipeline_prestige import run_prestige_pipeline
        try:
            normalized = mission_validator.validate_and_normalize(options)
        except mission_validator.MissionPrestigeValidationError as e:
            raise Exception(f"Validation MissionPrestigeInput échouée : {e}")
        # Appel pipeline Prestige (pipeline_prestige)
        from modules.prestige import pipeline_prestige
        return run_prestige_pipeline(normalized)
