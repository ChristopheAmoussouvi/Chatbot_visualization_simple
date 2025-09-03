import chromadb
from chromadb.utils import embedding_functions
import json
import pandas as pd
from typing import List, Dict, Any
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent.parent))
from config.settings import CHROMADB_PATH, COLLECTION_NAME

class SimpleChromaDBManager:
    def __init__(self):
        CHROMADB_PATH.parent.mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(path=str(CHROMADB_PATH))
        self.embedding_function = embedding_functions.DefaultEmbeddingFunction()
        self.collection = self._get_or_create_collection()
    
    def _get_or_create_collection(self):
        \"\"\"Récupère ou crée la collection ChromaDB\"\"\"
        try:
            return self.client.get_collection(
                name=COLLECTION_NAME,
                embedding_function=self.embedding_function
            )
        except:
            return self.client.create_collection(
                name=COLLECTION_NAME,
                embedding_function=self.embedding_function
            )
    
    def add_visualization_template(self, template_id: str, description: str, 
                                 chart_type: str, keywords: List[str], 
                                 column_requirements: Dict[str, str],
                                 example_queries: List[str]):
        \"\"\"Ajoute un template de visualisation\"\"\"
        document = f\"{description} {' '.join(keywords)} {' '.join(example_queries)}\"
        metadata = {
            \"chart_type\": chart_type,
            \"keywords\": json.dumps(keywords),
            \"column_requirements\": json.dumps(column_requirements),
            \"example_queries\": json.dumps(example_queries)
        }
        
        self.collection.add(
            documents=[document],
            metadatas=[metadata],
            ids=[template_id]
        )
    
    def search_templates(self, query: str, n_results: int = 3) -> List[Dict]:
        \"\"\"Recherche les templates les plus similaires\"\"\"
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results
        )
        
        templates = []
        if results['ids'] and len(results['ids'][0]) > 0:
            for i in range(len(results['ids'][0])):
                template = {
                    'id': results['ids'][0][i],
                    'similarity': 1 - results['distances'][0][i],  # Convertir distance en similarité
                    'chart_type': results['metadatas'][0][i]['chart_type'],
                    'keywords': json.loads(results['metadatas'][0][i]['keywords']),
                    'column_requirements': json.loads(results['metadatas'][0][i]['column_requirements']),
                    'example_queries': json.loads(results['metadatas'][0][i]['example_queries'])
                }
                templates.append(template)
        
        return templates
    
    def populate_default_templates(self):
        \"\"\"Peuple la base avec des templates par défaut\"\"\"
        templates = [
            {
                \"id\": \"hist_distribution\",
                \"description\": \"Histogramme pour analyser la distribution d'une variable numérique\",
                \"chart_type\": \"histogram\",
                \"keywords\": [\"histogramme\", \"distribution\", \"fréquence\", \"répartition\"],
                \"column_requirements\": {\"numeric\": \"required\"},
                \"example_queries\": [
                    \"montre moi un histogramme des ventes\",
                    \"distribution des âges\",
                    \"répartition des prix\"
                ]
            },
            {
                \"id\": \"line_temporal\",
                \"description\": \"Graphique en ligne pour montrer l'évolution temporelle\",
                \"chart_type\": \"line_chart\",
                \"keywords\": [\"ligne\", \"évolution\", \"tendance\", \"temps\", \"temporel\"],
                \"column_requirements\": {\"date\": \"required\", \"numeric\": \"required\"},
                \"example_queries\": [
                    \"évolution des ventes dans le temps\",
                    \"tendance mensuelle\",
                    \"graphique temporel des revenus\"
                ]
            },
            {
                \"id\": \"bar_categorical\",
                \"description\": \"Graphique en barres pour comparer des catégories\",
                \"chart_type\": \"bar_chart\",
                \"keywords\": [\"barres\", \"comparaison\", \"catégories\", \"groupes\"],
                \"column_requirements\": {\"categorical\": \"required\", \"numeric\": \"required\"},
                \"example_queries\": [
                    \"comparaison par région\",
                    \"ventes par catégorie\",
                    \"graphique en barres des départements\"
                ]
            },
            {
                \"id\": \"scatter_correlation\",
                \"description\": \"Nuage de points pour analyser la corrélation entre deux variables\",
                \"chart_type\": \"scatter_plot\", 
                \"keywords\": [\"nuage\", \"points\", \"corrélation\", \"relation\"],
                \"column_requirements\": {\"numeric\": \"two_required\"},
                \"example_queries\": [
                    \"relation entre prix et ventes\",
                    \"corrélation âge et salaire\",
                    \"nuage de points revenus vs dépenses\"
                ]
            },
            {
                \"id\": \"pie_proportions\",
                \"description\": \"Graphique en secteurs pour montrer les proportions\",
                \"chart_type\": \"pie_chart\",
                \"keywords\": [\"secteurs\", \"camembert\", \"proportion\", \"parts\"],
                \"column_requirements\": {\"categorical\": \"required\"},
                \"example_queries\": [
                    \"répartition par type\",
                    \"proportions des catégories\",
                    \"camembert des ventes\"
                ]
            },
            {
                \"id\": \"box_distribution\",
                \"description\": \"Boîte à moustaches pour analyser la distribution et les quartiles\",
                \"chart_type\": \"box_plot\",
                \"keywords\": [\"boîte\", \"quartiles\", \"médiane\", \"outliers\", \"boxplot\"],
                \"column_requirements\": {\"numeric\": \"required\"},
                \"example_queries\": [
                    \"boîte à moustaches des salaires\",
                    \"distribution avec quartiles\",
                    \"analyse des outliers\"
                ]
            }
        ]
        
        for template in templates:
            self.add_visualization_template(**template)
