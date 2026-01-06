"""
Exemple d'intégration complète des fonctionnalités Smart Preview & Feedback IA
dans un workflow de production.

Ce script démontre:
1. Traitement batch avec previews
2. Monitoring du feedback IA adaptatif
3. Export rapport avec statistiques

Auteur: AR-Project
Version: 1.0.0
Date: 2025-11-07
"""

from pathlib import Path
from universal_workflow import UniversalPremiumWorkflow
from core.ai_auto_enhance import ProcessOptions
from core import quality_filter

def production_workflow_with_previews(
    input_dir: str,
    platform: str = 'instagram',
    format_type: str = 'post',
    enable_previews: bool = True,
    preview_compare_mode: bool = True
):
    """
    Workflow de production complet avec smart previews et feedback IA.
    
    Args:
        input_dir: Dossier contenant images sources
        platform: Plateforme cible (instagram, tiktok, etc.)
        format_type: Type de format (post, story, reel)
        enable_previews: Activer génération previews
        preview_compare_mode: Mode comparaison original/final
    
    Returns:
        Dict avec résultats et statistiques feedback IA
    """
    print("\n" + "="*80)
    print("WORKFLOW PRODUCTION - Smart Preview & Feedback IA")
    print("="*80)
    
    # Configuration options avec previews
    opts = ProcessOptions(
        format=format_type,
        generate_preview=enable_previews,
        preview_compare_mode=preview_compare_mode,
        quality=95,
        validate_strict=True
    )
    
    # État initial feedback IA
    initial_threshold = quality_filter._blur_threshold_adjusted
    initial_rejects = quality_filter._consecutive_blur_rejects
    
    print(f"\n📊 ÉTAT INITIAL FEEDBACK IA:")
    print(f"   Seuil blur: {initial_threshold}")
    print(f"   Rejets consécutifs: {initial_rejects}")
    
    # Créer workflow
    workflow = UniversalPremiumWorkflow(
        platform=platform,
        format_type=format_type,
        output_base_dir='exports',
        validate_strict=opts.validate_strict,
        auto_rotate=opts.auto_rotate,
        smart_crop=opts.smart_crop,
        clean_edges=opts.clean_edges,
        quality=opts.quality
    )
    
    # Activer previews dans enhancement_options
    workflow.enhancement_options.generate_preview = opts.generate_preview
    workflow.enhancement_options.preview_compare_mode = opts.preview_compare_mode
    
    # Traiter dossier
    print(f"\n🚀 TRAITEMENT BATCH:")
    print(f"   Source: {input_dir}")
    print(f"   Plateforme: {platform}/{format_type}")
    print(f"   Previews: {'✓ Activés' if enable_previews else '✗ Désactivés'}")
    print(f"   Mode comparaison: {'✓ Activé' if preview_compare_mode else '✗ Désactivé'}")
    
    results = workflow.process_directory(input_dir, show_summary=True)
    
    # État final feedback IA
    final_threshold = quality_filter._blur_threshold_adjusted
    final_rejects = quality_filter._consecutive_blur_rejects
    
    print(f"\n📊 ÉTAT FINAL FEEDBACK IA:")
    print(f"   Seuil blur: {final_threshold}")
    print(f"   Rejets consécutifs: {final_rejects}")
    
    # Calcul adaptation
    if final_threshold < initial_threshold:
        reduction = (initial_threshold - final_threshold) / initial_threshold * 100
        print(f"   🤖 ADAPTATION: Seuil réduit de {reduction:.1f}%")
        print(f"   💡 Raison: Rejets flou consécutifs détectés")
    else:
        print(f"   ✓ Aucune adaptation nécessaire")
    
    # Statistiques previews
    if enable_previews:
        preview_dir = Path("exports/previews")
        if preview_dir.exists():
            suffix = "_compare" if preview_compare_mode else "_preview"
            previews = list(preview_dir.glob(f"*{suffix}.jpg"))
            print(f"\n🖼️  PREVIEWS GÉNÉRÉS:")
            print(f"   Nombre: {len(previews)}")
            print(f"   Dossier: {preview_dir}")
            print(f"   Type: {'Comparaison' if preview_compare_mode else 'Simple'}")
    
    # Export rapport enrichi
    print(f"\n📄 EXPORT RAPPORT:")
    report_path = workflow.export_session_report()
    print(f"   Fichier: {report_path}")
    
    # Résultat final
    summary = {
        'session_id': workflow.session_id,
        'platform': platform,
        'format': format_type,
        'stats': {
            'total_images': workflow.stats['total'],
            'processed_images': workflow.stats['processed'],
            'rejected_quality': workflow.stats['rejected_quality'],
            'rejected_enhancement': workflow.stats['rejected_enhancement']
        },
        'feedback_ia': {
            'initial_threshold': initial_threshold,
            'final_threshold': final_threshold,
            'adapted': final_threshold < initial_threshold,
            'reduction_pct': ((initial_threshold - final_threshold) / initial_threshold * 100) 
                            if final_threshold < initial_threshold else 0
        },
        'previews': {
            'enabled': enable_previews,
            'mode': 'compare' if preview_compare_mode else 'simple',
            'count': len(previews) if enable_previews and preview_dir.exists() else 0
        }
    }
    
    return summary


# ============================================================================
# EXEMPLE D'UTILISATION
# ============================================================================

if __name__ == "__main__":
    
    # Exemple 1: Workflow standard avec previews comparaison
    print("\n" + "="*80)
    print("EXEMPLE 1: Workflow Standard avec Previews Comparaison")
    print("="*80)
    
    summary1 = production_workflow_with_previews(
        input_dir='temp/test_universal',
        platform='instagram',
        format_type='post',
        enable_previews=True,
        preview_compare_mode=True
    )
    
    print(f"\n✅ RÉSUMÉ SESSION {summary1['session_id']}:")
    print(f"   Total images: {summary1['stats']['total_images']}")
    print(f"   Traitées: {summary1['stats']['processed_images']}")
    print(f"   Rejetées qualité: {summary1['stats']['rejected_quality']}")
    print(f"   Taux réussite: {summary1['stats']['total_images'] - summary1['stats']['rejected_quality']}/{summary1['stats']['total_images']}")
    
    if summary1['feedback_ia']['adapted']:
        print(f"\n🤖 FEEDBACK IA ACTIVÉ:")
        print(f"   Seuil: {summary1['feedback_ia']['initial_threshold']} → {summary1['feedback_ia']['final_threshold']}")
        print(f"   Réduction: -{summary1['feedback_ia']['reduction_pct']:.1f}%")
    
    if summary1['previews']['enabled']:
        print(f"\n🖼️  PREVIEWS:")
        print(f"   Mode: {summary1['previews']['mode']}")
        print(f"   Générés: {summary1['previews']['count']}")
    
    print("\n" + "="*80)
    print("✅ Workflow terminé avec succès")
    print("="*80)
    
    # Exemple 2: Monitoring continu feedback IA
    print("\n\n" + "="*80)
    print("EXEMPLE 2: Monitoring Continu Feedback IA")
    print("="*80)
    
    from core import quality_filter
    
    print(f"\n📊 Monitoring en temps réel:")
    print(f"   Seuil actuel: {quality_filter._blur_threshold_adjusted}")
    print(f"   Rejets consécutifs: {quality_filter._consecutive_blur_rejects}")
    print(f"   Seuil initial (référence): {quality_filter.BLUR_THRESHOLD_LIMIT}")
    
    adaptation_ratio = quality_filter._blur_threshold_adjusted / quality_filter.BLUR_THRESHOLD_LIMIT
    print(f"\n   Ratio adaptation: {adaptation_ratio:.2f}x")
    
    if adaptation_ratio < 1.0:
        print(f"   ⚠️  Seuil adapté: système détecte images floues fréquentes")
    else:
        print(f"   ✓ Seuil standard: qualité images satisfaisante")
    
    print("\n" + "="*80)
    print("✅ Monitoring terminé")
    print("="*80 + "\n")
