# Mode Prestige — Contrat d’entrée

## MissionPrestigeInput (contrat unique)

- Ce schéma définit l’entrée attendue pour tout lancement de pipeline Mode Prestige (UI → backend → controller → pipeline).
- Il garantit l’absence de tout champ image/photo : tout est orienté mission drone/vidéo.
- La langue (i18n) est une précondition système, jamais proposée à l’activation Prestige.

### Fichier schéma
- `docs/contracts/mission_prestige.schema.json`

### Exemples de payloads
- `docs/contracts/mission_prestige.examples.json`

### Points clés
- location : au moins une des variantes (adresse, place_name, monument_name, lat/lng, place_id)
- mission_type/flight.style : enum strict
- output : duration_sec, fps, resolution, aspect_ratio, format (obligatoires)
- Aucun champ image/photo, aucun héritage du Mode Supérieur
- Tout est orienté mission drone/vidéo

---

**Ce contrat est la référence officielle pour toute intégration ou validation du Mode Prestige Universal.**
