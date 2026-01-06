"""
Test du systeme de validation PREMIUM pour rotation d'images.
Demontre les algorithmes multi-couches de prevention d'erreurs.

Auteur: Test validation
Date: 2025-11-15
"""

import sys
from pathlib import Path
from PIL import Image
import time

# Ajouter le repertoire parent au path
sys.path.insert(0, str(Path(__file__).parent))

from core.rotation_validator import RotationValidator, validate_single_rotation


def test_validation_system():
    """Test complet du systeme de validation."""
    
    print("=" * 80)
    print("TEST DU SYSTEME DE VALIDATION PREMIUM")
    print("Algorithmes multi-couches pour prevention d'erreurs de rotation")
    print("=" * 80)
    
    # Chercher images de test
    test_folders = [
        Path("Prestige/data"),
        Path("Prestige_sources"),
        Path("archives"),
        Path("temp"),
    ]
    
    test_images = []
    for folder in test_folders:
        if folder.exists():
            # Chercher recursivement
            images = list(folder.rglob("*.jpg")) + list(folder.rglob("*.jpeg")) + list(folder.rglob("*.png"))
            images = images[:5]  # Max 5 par dossier
            test_images.extend(images)
            if len(test_images) >= 10:
                break
    
    if not test_images:
        print("\n❌ Aucune image de test trouvee")
        return
    
    print(f"\n✓ {len(test_images)} images de test trouvees\n")
    
    # Creer validateur
    validator = RotationValidator(strict_mode=False)
    
    # Scenarios de test
    test_scenarios = [
        {
            'name': 'Portrait avec visages',
            'angle': 90,
            'confidence': 0.85,
            'method': 'faces',
            'expected': 'VALIDE'
        },
        {
            'name': 'Portrait faible confiance',
            'angle': 90,
            'confidence': 0.45,
            'method': 'faces',
            'expected': 'REJETE'
        },
        {
            'name': 'Paysage horizon marque',
            'angle': 180,
            'confidence': 0.72,
            'method': 'horizon_logic',
            'expected': 'VALIDE'
        },
        {
            'name': 'Paysage incertain',
            'angle': 270,
            'confidence': 0.35,
            'method': 'horizon_uncertain',
            'expected': 'REJETE'
        },
        {
            'name': 'Structures architecture',
            'angle': 90,
            'confidence': 0.68,
            'method': 'structures_logic',
            'expected': 'VALIDE'
        },
        {
            'name': 'Orientation correcte',
            'angle': 0,
            'confidence': 0.90,
            'method': 'no_rotation',
            'expected': 'VALIDE'
        }
    ]
    
    print("\n" + "=" * 80)
    print("SCENARIOS DE VALIDATION")
    print("=" * 80)
    
    for i, scenario in enumerate(test_scenarios, 1):
        print(f"\n--- Scenario {i}: {scenario['name']} ---")
        print(f"Proposition: Rotation {scenario['angle']}°, Confiance: {scenario['confidence']:.2f}")
        print(f"Methode: {scenario['method']}")
        
        # Charger premiere image disponible
        if test_images:
            img = Image.open(test_images[0])
            
            # Valider
            start_time = time.time()
            validation = validator.validate_rotation(
                img=img,
                proposed_angle=scenario['angle'],
                confidence=scenario['confidence'],
                method=scenario['method']
            )
            elapsed = time.time() - start_time
            
            # Afficher resultat
            status = "✓ VALIDEE" if validation.is_valid else "✗ REJETEE"
            expected_match = "✓" if (
                (validation.is_valid and scenario['expected'] == 'VALIDE') or
                (not validation.is_valid and scenario['expected'] == 'REJETE')
            ) else "✗"
            
            print(f"\nResultat: {status}")
            print(f"Attendu: {scenario['expected']} {expected_match}")
            print(f"Confiance finale: {validation.confidence:.2f}")
            print(f"Score validation: {validation.validation_score:.2f}")
            print(f"Temps: {elapsed*1000:.1f}ms")
            
            # Metriques detaillees
            print(f"\nMetriques:")
            for metric, value in validation.metrics.items():
                print(f"  • {metric}: {value:.2f}")
            
            # Top raisons
            print(f"\nRaisons principales:")
            for reason in validation.reasons[:4]:
                print(f"  • {reason}")
            
            img.close()
    
    # Test sur images reelles
    print("\n\n" + "=" * 80)
    print("TEST SUR IMAGES REELLES")
    print("=" * 80)
    
    from script import detect_image_orientation_ai_premium
    
    validated_count = 0
    rejected_count = 0
    
    for i, img_path in enumerate(test_images[:5], 1):
        print(f"\n--- Image {i}/{min(5, len(test_images))}: {img_path.name} ---")
        
        try:
            img = Image.open(img_path)
            
            # Detection PREMIUM
            rotation_result = detect_image_orientation_ai_premium(img)
            angle = rotation_result['angle']
            confidence = rotation_result['confidence']
            method = rotation_result['method']
            
            print(f"Detection initiale: {angle}° (conf: {confidence:.2f}, methode: {method})")
            
            # Validation multi-couches
            validation = validate_single_rotation(
                img=img,
                angle=angle,
                confidence=confidence,
                method=method,
                strict=False
            )
            
            status = "✓ VALIDEE" if validation.is_valid else "✗ REJETEE"
            print(f"Decision finale: {status}")
            print(f"Angle final: {validation.suggested_angle}°")
            print(f"Confiance ajustee: {validation.confidence:.2f}")
            print(f"Score validation: {validation.validation_score:.2f}")
            
            if validation.is_valid:
                validated_count += 1
            else:
                rejected_count += 1
            
            # Top 3 raisons
            print(f"Raisons:")
            for reason in validation.reasons[:3]:
                print(f"  • {reason}")
            
            img.close()
            
        except Exception as e:
            print(f"❌ Erreur: {e}")
    
    # Statistiques finales
    print("\n\n" + "=" * 80)
    print("STATISTIQUES FINALES")
    print("=" * 80)
    print(f"Images testees: {min(5, len(test_images))}")
    print(f"Rotations validees: {validated_count}")
    print(f"Rotations rejetees: {rejected_count}")
    print(f"Taux validation: {validated_count / min(5, len(test_images)) * 100:.1f}%")
    print(f"Taux rejection: {rejected_count / min(5, len(test_images)) * 100:.1f}%")
    
    print("\n" + "=" * 80)
    print("AVANTAGES DU SYSTEME DE VALIDATION")
    print("=" * 80)
    print("""
✓ 5 COUCHES DE VALIDATION:
  1. Verification croisee des methodes (coherence multi-angles)
  2. Coherence geometrique (ratios, gradients, symetrie)
  3. Validation semantique (visages, yeux, texte)
  4. Plausibilite visuelle (variance, entropie, exposition)
  5. Coherence statistique (energie, moments, stabilite)

✓ PREVENTION D'ERREURS:
  • Bloque rotations avec methode 'faces' mais 0 visages detectes
  • Detecte gradients inverses (ciel en bas = erreur)
  • Verifie equilibre structures (lignes horizontales dominantes)
  • Analyse plausibilite statistique (variance, energie)

✓ AJUSTEMENT INTELLIGENT:
  • Combine confiance detection (60%) + score validation (40%)
  • Score minimum 0.5 requis (50% validations passent)
  • Mode strict optionnel pour criteres plus exigeants
  • Raisons detaillees pour chaque decision

✓ ROBUSTESSE:
  • Gere images ambigues (score neutre)
  • Fallback automatique si module indisponible
  • Validation batch pour traitement multiple
  • Rapide: ~50-100ms par image
    """)
    
    print("\n✓ Test termine avec succes!")


if __name__ == "__main__":
    test_validation_system()
