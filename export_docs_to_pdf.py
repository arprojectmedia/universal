# -*- coding: utf-8 -*-
"""
UNIVERSAL - Export documentation vers PDF
==========================================

Script optionnel pour convertir les fichiers Markdown de documentation
en fichiers PDF. Utilise plusieurs méthodes selon les outils disponibles.

Méthodes supportées:
1. markdown-pdf (via npm) - Recommandé
2. pandoc + LaTeX - Professionnel
3. wkhtmltopdf - Alternative légère
4. Instructions manuelles si aucun outil disponible

Auteur: Assistant
Date: 2025-11-17
Version: 1.0
"""

import os
import subprocess
import shutil
from pathlib import Path
from typing import List, Optional, Tuple


# ============================================================================
# CONFIGURATION
# ============================================================================

DOCS_DIR = Path(__file__).parent / "docs"

# Fichiers à convertir
MARKDOWN_FILES = [
    "UNIVERSAL_TECH_OVERVIEW.md",
    "UNIVERSAL_INPI_ESOLEAU.md",
    "UNIVERSAL_PITCH_INVESTISSEURS.md"
]

# Noms de sortie PDF
PDF_OUTPUT = {
    "UNIVERSAL_TECH_OVERVIEW.md": "UNIVERSAL_Documentation_Technique.pdf",
    "UNIVERSAL_INPI_ESOLEAU.md": "UNIVERSAL_Depot_INPI_eSoleau.pdf",
    "UNIVERSAL_PITCH_INVESTISSEURS.md": "UNIVERSAL_Pitch_Investisseurs.pdf"
}


# ============================================================================
# DÉTECTION OUTILS
# ============================================================================

def check_tool_available(command: str) -> bool:
    """
    Vérifie si un outil en ligne de commande est disponible.
    
    Args:
        command: Nom de la commande à vérifier
    
    Returns:
        True si disponible, False sinon
    """
    try:
        result = subprocess.run(
            [command, "--version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        return result.returncode == 0
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return False


def detect_available_tools() -> dict:
    """
    Détecte les outils de conversion disponibles.
    
    Returns:
        Dictionnaire {outil: disponible (bool)}
    """
    print("\n" + "="*70)
    print("DÉTECTION DES OUTILS DE CONVERSION PDF")
    print("="*70 + "\n")
    
    tools = {
        "markdown-pdf": check_tool_available("markdown-pdf"),
        "pandoc": check_tool_available("pandoc"),
        "wkhtmltopdf": check_tool_available("wkhtmltopdf"),
        "pdflatex": check_tool_available("pdflatex")
    }
    
    for tool, available in tools.items():
        status = "✓ Disponible" if available else "✗ Non disponible"
        print(f"  {tool}: {status}")
    
    print()
    return tools


# ============================================================================
# MÉTHODES DE CONVERSION
# ============================================================================

def convert_with_markdown_pdf(md_file: Path, pdf_file: Path) -> bool:
    """
    Conversion avec markdown-pdf (Node.js).
    
    Installation: npm install -g markdown-pdf
    
    Args:
        md_file: Fichier Markdown source
        pdf_file: Fichier PDF destination
    
    Returns:
        True si succès, False sinon
    """
    try:
        print(f"[markdown-pdf] Conversion de {md_file.name}...")
        
        result = subprocess.run(
            ["markdown-pdf", str(md_file), "-o", str(pdf_file)],
            capture_output=True,
            text=True,
            timeout=60
        )
        
        if result.returncode == 0 and pdf_file.exists():
            print(f"  ✓ Créé: {pdf_file.name}")
            return True
        else:
            print(f"  ✗ Erreur: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"  ✗ Erreur: {e}")
        return False


def convert_with_pandoc(md_file: Path, pdf_file: Path) -> bool:
    """
    Conversion avec pandoc + LaTeX.
    
    Installation: 
    - Windows: choco install pandoc miktex
    - macOS: brew install pandoc basictex
    - Linux: sudo apt-get install pandoc texlive
    
    Args:
        md_file: Fichier Markdown source
        pdf_file: Fichier PDF destination
    
    Returns:
        True si succès, False sinon
    """
    try:
        print(f"[pandoc] Conversion de {md_file.name}...")
        
        result = subprocess.run(
            [
                "pandoc",
                str(md_file),
                "-o", str(pdf_file),
                "--pdf-engine=pdflatex",
                "-V", "geometry:margin=2cm",
                "-V", "fontsize=11pt"
            ],
            capture_output=True,
            text=True,
            timeout=120
        )
        
        if result.returncode == 0 and pdf_file.exists():
            print(f"  ✓ Créé: {pdf_file.name}")
            return True
        else:
            print(f"  ✗ Erreur: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"  ✗ Erreur: {e}")
        return False


def convert_with_wkhtmltopdf(md_file: Path, pdf_file: Path) -> bool:
    """
    Conversion avec wkhtmltopdf (HTML -> PDF).
    
    Installation:
    - Windows: choco install wkhtmltopdf
    - macOS: brew install wkhtmltopdf
    - Linux: sudo apt-get install wkhtmltopdf
    
    Note: Nécessite conversion MD -> HTML intermédiaire
    
    Args:
        md_file: Fichier Markdown source
        pdf_file: Fichier PDF destination
    
    Returns:
        True si succès, False sinon
    """
    try:
        print(f"[wkhtmltopdf] Conversion de {md_file.name}...")
        
        # Étape 1: MD -> HTML avec pandoc
        html_file = pdf_file.with_suffix('.html')
        
        result_html = subprocess.run(
            ["pandoc", str(md_file), "-o", str(html_file), "-s"],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        if result_html.returncode != 0:
            print(f"  ✗ Erreur conversion HTML: {result_html.stderr}")
            return False
        
        # Étape 2: HTML -> PDF avec wkhtmltopdf
        result_pdf = subprocess.run(
            [
                "wkhtmltopdf",
                "--enable-local-file-access",
                str(html_file),
                str(pdf_file)
            ],
            capture_output=True,
            text=True,
            timeout=60
        )
        
        # Nettoyage HTML temporaire
        if html_file.exists():
            html_file.unlink()
        
        if result_pdf.returncode == 0 and pdf_file.exists():
            print(f"  ✓ Créé: {pdf_file.name}")
            return True
        else:
            print(f"  ✗ Erreur: {result_pdf.stderr}")
            return False
            
    except Exception as e:
        print(f"  ✗ Erreur: {e}")
        return False


# ============================================================================
# EXPORT PRINCIPAL
# ============================================================================

def export_all_to_pdf() -> Tuple[int, int]:
    """
    Exporte tous les fichiers Markdown vers PDF.
    
    Returns:
        Tuple (succès, échecs)
    """
    print("\n" + "="*70)
    print("EXPORT DOCUMENTATION VERS PDF")
    print("="*70 + "\n")
    
    # Détection outils
    tools = detect_available_tools()
    
    # Vérifier qu'au moins un outil est disponible
    if not any(tools.values()):
        print("⚠ AUCUN OUTIL DE CONVERSION DISPONIBLE")
        print("\nInstallation recommandée:")
        print("  1. markdown-pdf (Node.js): npm install -g markdown-pdf")
        print("  2. pandoc + LaTeX: choco install pandoc miktex (Windows)")
        print("  3. wkhtmltopdf: choco install wkhtmltopdf (Windows)")
        print("\nVoir section 'Export manuel' ci-dessous.")
        return 0, len(MARKDOWN_FILES)
    
    # Sélectionner méthode de conversion
    if tools["markdown-pdf"]:
        convert_func = convert_with_markdown_pdf
        method = "markdown-pdf"
    elif tools["pandoc"] and tools["pdflatex"]:
        convert_func = convert_with_pandoc
        method = "pandoc + LaTeX"
    elif tools["pandoc"] and tools["wkhtmltopdf"]:
        convert_func = convert_with_wkhtmltopdf
        method = "wkhtmltopdf"
    else:
        print("⚠ Aucune méthode de conversion complète disponible")
        return 0, len(MARKDOWN_FILES)
    
    print(f"Méthode sélectionnée: {method}\n")
    print("="*70 + "\n")
    
    # Conversion
    success_count = 0
    fail_count = 0
    
    for md_filename in MARKDOWN_FILES:
        md_file = DOCS_DIR / md_filename
        pdf_filename = PDF_OUTPUT.get(md_filename, md_filename.replace(".md", ".pdf"))
        pdf_file = DOCS_DIR / pdf_filename
        
        if not md_file.exists():
            print(f"⚠ Fichier non trouvé: {md_filename}")
            fail_count += 1
            continue
        
        if convert_func(md_file, pdf_file):
            success_count += 1
        else:
            fail_count += 1
        
        print()
    
    return success_count, fail_count


def print_manual_export_instructions():
    """
    Affiche les instructions pour export manuel.
    """
    print("\n" + "="*70)
    print("INSTRUCTIONS EXPORT MANUEL")
    print("="*70 + "\n")
    
    print("Si aucun outil automatique n'est disponible, vous pouvez:")
    print()
    print("Option 1: Export avec éditeur Markdown")
    print("-" * 70)
    print("  1. Ouvrir le fichier .md avec VS Code, Typora, ou Obsidian")
    print("  2. Utiliser la fonction 'Export to PDF' ou 'Print to PDF'")
    print("  3. Sauvegarder dans le dossier /docs/")
    print()
    print("Option 2: Export en ligne")
    print("-" * 70)
    print("  1. Aller sur https://www.markdowntopdf.com/")
    print("  2. Upload le fichier .md")
    print("  3. Télécharger le PDF généré")
    print()
    print("Option 3: Google Docs")
    print("-" * 70)
    print("  1. Copier le contenu Markdown")
    print("  2. Coller dans Google Docs")
    print("  3. Fichier → Télécharger → PDF")
    print()
    print("Option 4: Installation outils (recommandé)")
    print("-" * 70)
    print("  Windows:")
    print("    choco install pandoc miktex")
    print("    npm install -g markdown-pdf")
    print()
    print("  macOS:")
    print("    brew install pandoc basictex")
    print("    npm install -g markdown-pdf")
    print()
    print("  Linux:")
    print("    sudo apt-get install pandoc texlive-latex-base")
    print("    npm install -g markdown-pdf")
    print()


# ============================================================================
# MAIN
# ============================================================================

def main():
    """
    Point d'entrée principal.
    """
    print("\n" + "="*70)
    print("UNIVERSAL - EXPORT DOCUMENTATION PDF")
    print("="*70)
    
    # Vérifier dossier docs
    if not DOCS_DIR.exists():
        print(f"\n✗ Dossier /docs/ non trouvé: {DOCS_DIR}")
        return
    
    # Export PDF
    success, fail = export_all_to_pdf()
    
    # Résumé
    print("="*70)
    print("RÉSUMÉ EXPORT")
    print("="*70 + "\n")
    print(f"  ✓ Succès: {success}/{len(MARKDOWN_FILES)}")
    print(f"  ✗ Échecs: {fail}/{len(MARKDOWN_FILES)}")
    
    if success > 0:
        print(f"\nFichiers PDF créés dans: {DOCS_DIR}")
        print("\nFichiers disponibles:")
        for pdf_name in PDF_OUTPUT.values():
            pdf_path = DOCS_DIR / pdf_name
            if pdf_path.exists():
                size_kb = pdf_path.stat().st_size / 1024
                print(f"  ✓ {pdf_name} ({size_kb:.1f} KB)")
    
    if fail > 0:
        print_manual_export_instructions()
    
    print("\n" + "="*70)
    print("Export terminé")
    print("="*70 + "\n")


if __name__ == "__main__":
    main()
