#!/usr/bin/env python3
# -*- coding: utf-8 -*-
\"\"\"
Script de démonstration du Chatbot de Visualisation de Données

Ce script montre comment utiliser les composants du chatbot de façon programmatique.
\"\"\"

import sys
from pathlib import Path
import pandas as pd
import numpy as np

# Ajouter le chemin src
current_dir = Path(__file__).parent
sys.path.append(str(current_dir))

try:
    from src.chat.chatbot import VisualizationChatbot
    from src.utils.helpers import get_sample_data
    print(\"✅ Imports réussis\")
except ImportError as e:
    print(f\"❌ Erreur d'import: {e}\")
    print(\"Vérifiez que tous les fichiers sont présents\")
    sys.exit(1)

def demo_chatbot():
    \"\"\"Démonstration des fonctionnalités du chatbot\"\"\"
    print(\"\\n🤖 Démonstration du Chatbot de Visualisation\\n\")
    
    # 1. Initialisation du chatbot
    print(\"1. Initialisation du chatbot...\")
    try:
        chatbot = VisualizationChatbot()
        print(\"   ✅ Chatbot initialisé\")
    except Exception as e:
        print(f\"   ❌ Erreur: {e}\")
        return
    
    # 2. Génération de données d'exemple
    print(\"\\n2. Génération de données d'exemple...\")
    try:
        sample_data = get_sample_data()
        print(f\"   ✅ Données générées: {sample_data.shape[0]} lignes, {sample_data.shape[1]} colonnes\")
        print(f\"   📊 Colonnes: {', '.join(sample_data.columns.tolist())}\")
    except Exception as e:
        print(f\"   ❌ Erreur: {e}\")
        return
    
    # 3. Chargement des données dans le chatbot
    print(\"\\n3. Chargement des données...\")
    try:
        summary = chatbot.load_data(sample_data)
        print(\"   ✅ Données chargées dans le chatbot\")
    except Exception as e:
        print(f\"   ❌ Erreur: {e}\")
        return
    
    # 4. Test de requêtes
    print(\"\\n4. Test de requêtes en langage naturel...\")
    test_queries = [
        \"Montre-moi un histogramme des ventes\",
        \"Évolution temporelle du chiffre d'affaires\",
        \"Comparaison des ventes par région\",
        \"Relation entre prix et satisfaction client\"
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f\"\\n   4.{i} Requête: '{query}'\")
        try:
            result = chatbot.process_query(query)
            if 'error' in result:
                print(f\"        ❌ Erreur: {result['error']}\")
            else:
                print(f\"        ✅ {len(result['suggestions'])} suggestions générées\")
                for j, suggestion in enumerate(result['suggestions'][:2]):  # Top 2
                    print(f\"           - #{j+1}: {suggestion['chart_type']} (confiance: {suggestion['confidence']:.1%})\")
        except Exception as e:
            print(f\"        ❌ Erreur: {e}\")
    
    # 5. Test de génération de graphique
    print(\"\\n5. Test de génération de graphique...\")
    try:
        # Générer un histogramme simple
        config = {
            'column': 'ventes',
            'bins': 30,
            'title': 'Distribution des ventes'
        }
        
        chart_result = chatbot.generate_chart('histogram', config)
        if 'error' in chart_result:
            print(f\"   ❌ Erreur: {chart_result['error']}\")
        else:
            print(\"   ✅ Graphique généré avec succès\")
            print(f\"      Type: {chart_result['chart_type']}\")
            print(f\"      Données: {chart_result['data_shape']}\")
    except Exception as e:
        print(f\"   ❌ Erreur: {e}\")
    
    print(\"\\n🎉 Démonstration terminée!\")
    print(\"\\n💡 Pour lancer l'interface web: streamlit run app.py\")

if __name__ == \"__main__\":
    demo_chatbot()
