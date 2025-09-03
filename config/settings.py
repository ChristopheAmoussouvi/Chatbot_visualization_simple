import os
from pathlib import Path

# Chemins du projet
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
EXPORTS_DIR = PROJECT_ROOT / "exports"
LOGS_DIR = PROJECT_ROOT / "logs"

# Configuration ChromaDB
CHROMADB_PATH = DATA_DIR / "chromadb"
COLLECTION_NAME = "visualization_schemas"

# Configuration Streamlit
PAGE_TITLE = "Chatbot de Visualisation de Données - Simple"
PAGE_ICON = "📊"

# Types de visualisations supportées
SUPPORTED_CHARTS = {
    "histogram": {
        "name": "Histogramme",
        "description": "Distribution des valeurs",
        "keywords": ["histogramme", "distribution", "fréquence", "répartition", "bins"]
    },
    "line_chart": {
        "name": "Graphique en ligne",
        "description": "Évolution dans le temps",
        "keywords": ["ligne", "évolution", "tendance", "temps", "temporel", "chronologique"]
    },
    "bar_chart": {
        "name": "Graphique en barres",
        "description": "Comparaison de catégories",
        "keywords": ["barres", "bâtons", "catégories", "comparaison", "groupes"]
    },
    "scatter_plot": {
        "name": "Nuage de points",
        "description": "Relation entre variables",
        "keywords": ["nuage", "points", "corrélation", "relation", "scatter"]
    },
    "box_plot": {
        "name": "Boîte à moustaches",
        "description": "Distribution et quartiles",
        "keywords": ["boîte", "quartiles", "médiane", "outliers", "boxplot"]
    },
    "pie_chart": {
        "name": "Graphique en secteurs",
        "description": "Proportions d'un total",
        "keywords": ["secteurs", "camembert", "pourcentage", "proportion", "parts"]
    }
}

# Mots-clés temporels
TIME_KEYWORDS = [
    "temps", "temporel", "chronologique", "date", "heure", 
    "jour", "semaine", "mois", "année", "période", "évolution"
]

# Seuil de confiance pour la classification
CONFIDENCE_THRESHOLD = 0.6

# Paramètres du modèle
MODEL_PARAMS = {
    'n_estimators': 100,
    'random_state': 42,
    'max_depth': 10
}
