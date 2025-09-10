#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de demonstration du Chatbot de Visualisation de Donnees

Ce script montre comment utiliser les composants du chatbot de facon programmatique.
"""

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
    print("✅ Imports reussis")
except ImportError as e:
    print(f"❌ Erreur d'import: {e}")
    print("Verifiez que tous les fichiers sont presents")
    sys.exit(1)

def demo_chatbot():
    """Demonstration des fonctionnalites du chatbot"""
    print("\n🤖 Demonstration du Chatbot de Visualisation\n")
    
    # 1. Initialisation du chatbot
    print("1. Initialisation du chatbot...")
    try:
        chatbot = VisualizationChatbot()
        print("   ✅ Chatbot initialise")
    except Exception as e:
        print(f"   ❌ Erreur: {e}")
        return
    
    # 2. Generation de donnees d'exemple
    print("\n2. Generation de donnees d'exemple...")
    try:
        sample_data = get_sample_data()
        print(f"   ✅ Donnees generees: {sample_data.shape[0]} lignes, {sample_data.shape[1]} colonnes")
        print(f"   📊 Colonnes: {', '.join(sample_data.columns.tolist())}")
    except Exception as e:
        print(f"   ❌ Erreur: {e}")
        return
    
    # 3. Chargement des donnees dans le chatbot
    print("\n3. Chargement des donnees...")
    try:
        summary = chatbot.load_data(sample_data)
        print("   ✅ Donnees chargees dans le chatbot")
    except Exception as e:
        print(f"   ❌ Erreur: {e}")
        return
    
    # 4. Test de requetes
    print("\n4. Test de requetes en langage naturel...")
    test_queries = [
        "Montre-moi un histogramme des ventes",
        "Evolution temporelle du chiffre d'affaires",
        "Comparaison des ventes par region",
        "Relation entre prix et satisfaction client"
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n   4.{i} Requete: '{query}'")
        try:
            result = chatbot.process_query(query)
            if 'error' in result:
                print(f"        ❌ Erreur: {result['error']}")
            else:
                print(f"        ✅ {len(result['suggestions'])} suggestions generees")
                for j, suggestion in enumerate(result['suggestions'][:2]):  # Top 2
                    print(f"           - #{j+1}: {suggestion['chart_type']} (confiance: {suggestion['confidence']:.1%})")
        except Exception as e:
            print(f"        ❌ Erreur: {e}")
    
    # 5. Test de generation de graphique
    print("\n5. Test de generation de graphique...")
    try:
        # Generer un histogramme simple
        config = {
            'column': 'ventes',
            'bins': 30,
            'title': 'Distribution des ventes'
        }
        
        chart_result = chatbot.generate_chart('histogram', config)
        if 'error' in chart_result:
            print(f"   ❌ Erreur: {chart_result['error']}")
        else:
            print("   ✅ Graphique genere avec succes")
            print(f"      Type: {chart_result['chart_type']}")
            print(f"      Donnees: {chart_result['data_shape']}")
    except Exception as e:
        print(f"   ❌ Erreur: {e}")
    
    print("\n🎉 Demonstration terminee!")
    print("\n💡 Pour lancer l'interface web: streamlit run app.py")

if __name__ == "__main__":
    demo_chatbot()
