#!/usr/bin/env python3
# -*- coding: utf-8 -*-
\"\"\"
Script d'installation automatique pour le Chatbot de Visualisation
\"\"\"

import subprocess
import sys
import importlib.util
from pathlib import Path

def check_package(package_name, import_name=None):
    \"\"\"Vérifie si un package est installé\"\"\"
    if import_name is None:
        import_name = package_name
    
    spec = importlib.util.find_spec(import_name)
    return spec is not None

def install_package(package_name):
    \"\"\"Installe un package avec pip\"\"\"
    try:
        subprocess.check_call([sys.executable, \"-m\", \"pip\", \"install\", package_name])
        return True
    except subprocess.CalledProcessError:
        return False

def install_requirements():
    \"\"\"Installe toutes les dépendances requises\"\"\"
    print(\"🔧 Installation automatique des dépendances\\n\")
    
    # Packages essentiels avec leurs noms d'import
    required_packages = [
        (\"streamlit\", \"streamlit\"),
        (\"pandas\", \"pandas\"),
        (\"numpy\", \"numpy\"),
        (\"plotly\", \"plotly\"),
        (\"matplotlib\", \"matplotlib\"),
        (\"seaborn\", \"seaborn\"),
        (\"scikit-learn\", \"sklearn\"),
        (\"chromadb\", \"chromadb\"),
        (\"sentence-transformers\", \"sentence_transformers\"),
        (\"openpyxl\", \"openpyxl\"),
        (\"python-dotenv\", \"dotenv\"),
        (\"joblib\", \"joblib\"),
        (\"nltk\", \"nltk\"),
    ]
    
    # Packages optionnels
    optional_packages = [
        (\"spacy\", \"spacy\"),
        (\"kaleido\", \"kaleido\"),  # Pour export PNG
    ]
    
    installed_count = 0
    failed_packages = []
    
    # Installation des packages essentiels
    print(\"📦 Installation des packages essentiels...\")
    for package_name, import_name in required_packages:
        if check_package(import_name):
            print(f\"   ✅ {package_name} déjà installé\")
            installed_count += 1
        else:
            print(f\"   📥 Installation de {package_name}...\")
            if install_package(package_name):
                print(f\"   ✅ {package_name} installé avec succès\")
                installed_count += 1
            else:
                print(f\"   ❌ Échec de l'installation de {package_name}\")
                failed_packages.append(package_name)
    
    # Installation des packages optionnels
    print(\"\\n📦 Installation des packages optionnels...\")
    for package_name, import_name in optional_packages:
        if check_package(import_name):
            print(f\"   ✅ {package_name} déjà installé\")
        else:
            print(f\"   📥 Installation de {package_name} (optionnel)...\")
            if install_package(package_name):
                print(f\"   ✅ {package_name} installé avec succès\")
            else:
                print(f\"   ⚠️  {package_name} non installé (optionnel)\")
    
    # Téléchargement des données NLTK
    print(\"\\n📚 Téléchargement des données NLTK...\")
    try:
        import nltk
        nltk.download('stopwords', quiet=True)
        nltk.download('punkt', quiet=True)
        print(\"   ✅ Données NLTK téléchargées\")
    except Exception as e:
        print(f\"   ⚠️  Données NLTK non téléchargées: {e}\")
    
    # Résumé
    print(f\"\\n📊 Résumé de l'installation:\")
    print(f\"   ✅ Packages installés: {installed_count}/{len(required_packages)}\")
    if failed_packages:
        print(f\"   ❌ Packages échoués: {', '.join(failed_packages)}\")
    
    if len(failed_packages) == 0:
        print(\"\\n🎉 Installation terminée avec succès!\")
        print(\"\\n🚀 Vous pouvez maintenant lancer l'application avec:\")
        print(\"   python demo.py          # Test des composants\")
        print(\"   streamlit run app.py    # Interface web\")
        print(\"   start.bat              # Script de démarrage (Windows)\")
    else:
        print(\"\\n⚠️  Installation incomplète. Essayez d'installer manuellement:\")
        for package in failed_packages:
            print(f\"   pip install {package}\")
    
    return len(failed_packages) == 0

def setup_directories():
    \"\"\"Crée les dossiers nécessaires\"\"\"
    print(\"📁 Création des dossiers...\")
    
    directories = [
        Path(\"data\"),
        Path(\"exports\"), 
        Path(\"logs\"),
        Path(\"data/chromadb\")
    ]
    
    for directory in directories:
        directory.mkdir(exist_ok=True, parents=True)
        print(f\"   ✅ {directory}\")

def main():
    \"\"\"Fonction principale d'installation\"\"\"
    print(\"=\" * 60)
    print(\"   🤖 Chatbot de Visualisation de Données\")
    print(\"        Installation automatique\")
    print(\"=\" * 60)
    
    # Vérification de Python
    print(f\"\\n🐍 Version Python: {sys.version}\")
    if sys.version_info < (3, 7):
        print(\"❌ Python 3.7+ requis\")
        return False
    
    # Création des dossiers
    setup_directories()
    
    # Installation des packages
    success = install_requirements()
    
    print(\"\\n\" + \"=\" * 60)
    if success:
        print(\"✅ Installation réussie!\")
    else:
        print(\"⚠️  Installation incomplète\")
    print(\"=\" * 60)
    
    return success

if __name__ == \"__main__\":
    main()
