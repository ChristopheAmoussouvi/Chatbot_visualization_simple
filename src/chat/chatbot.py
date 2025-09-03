import pandas as pd
from typing import List, Dict, Any, Optional
import sys
from pathlib import Path

# Ajout du chemin pour les imports
current_dir = Path(__file__).parent.parent.parent
sys.path.append(str(current_dir))

try:
    from src.nlp.query_processor import SimpleQueryProcessor
    from src.database.chromadb_manager import SimpleChromaDBManager
    from src.visualization.chart_generator import ChartGenerator
    from src.visualization.export_handler import ExportHandler
    from config.settings import EXPORTS_DIR, CONFIDENCE_THRESHOLD
except ImportError as e:
    print(f\"Import error in chatbot: {e}\")

class VisualizationChatbot:
    def __init__(self):
        try:
            self.query_processor = SimpleQueryProcessor()
            self.db_manager = SimpleChromaDBManager()
            self.chart_generator = ChartGenerator()
            self.export_handler = ExportHandler(EXPORTS_DIR)
            self.current_data = None
            self.conversation_history = []
            
            # Initialiser la base de données si vide
            self._initialize_database()
        except Exception as e:
            print(f\"Error initializing chatbot: {e}\")
            raise
    
    def _initialize_database(self):
        \"\"\"Initialise la base de données avec des templates par défaut\"\"\"
        try:
            # Vérifier si la base est vide
            test_results = self.db_manager.search_templates(\"test\", n_results=1)
            if not test_results or len(test_results) == 0:
                self.db_manager.populate_default_templates()
        except Exception as e:
            print(f\"Error initializing database: {e}\")
            try:
                self.db_manager.populate_default_templates()
            except Exception as e2:
                print(f\"Failed to populate default templates: {e2}\")
    
    def load_data(self, data: pd.DataFrame) -> str:
        \"\"\"Charge les données dans le chatbot\"\"\"
        self.current_data = data
        
        # Analyse rapide des données
        n_rows, n_cols = data.shape
        numeric_cols = len(data.select_dtypes(include=['number']).columns)
        categorical_cols = len(data.select_dtypes(include=['object', 'category']).columns)
        date_cols = len(data.select_dtypes(include=['datetime64']).columns)
        
        summary = f\"\"\"
        ✅ Données chargées avec succès !
        
        📊 **Résumé des données :**
        - **Lignes :** {n_rows:,}
        - **Colonnes :** {n_cols}
        - **Colonnes numériques :** {numeric_cols}
        - **Colonnes catégorielles :** {categorical_cols}
        - **Colonnes de dates :** {date_cols}
        
        🔍 **Colonnes disponibles :** {', '.join(data.columns.tolist())}
        
        💬 Vous pouvez maintenant me demander de créer des visualisations !
        
        **Exemples de questions :**
        - \"Montre-moi un histogramme des ventes\"
        - \"Évolution temporelle des revenus\"
        - \"Comparaison par région\"
        \"\"\"
        
        return summary
    
    def process_query(self, user_query: str) -> Dict[str, Any]:
        \"\"\"Traite une requête utilisateur et retourne des suggestions\"\"\"
        if self.current_data is None:
            return {
                \"error\": \"Aucune donnée n'est chargée. Veuillez d'abord charger un fichier de données.\"
            }
        
        # Enregistrer la conversation
        self.conversation_history.append({
            \"user\": user_query,
            \"timestamp\": pd.Timestamp.now()
        })
        
        try:
            # Analyser la requête avec le modèle ML
            ml_predictions = self.query_processor.predict_chart_type(user_query)
            
            # Rechercher dans ChromaDB
            db_results = self.db_manager.search_templates(user_query, n_results=3)
            
            # Extraire les colonnes mentionnées
            mentioned_columns = self.query_processor.extract_column_names(
                user_query, self.current_data.columns.tolist()
            )
            
            # Détecter l'intention temporelle
            is_temporal = self.query_processor.detect_temporal_intent(user_query)
            
            # Combiner les résultats ML et DB
            suggestions = self._combine_suggestions(ml_predictions, db_results, mentioned_columns, is_temporal)
            
            return {
                \"user_query\": user_query,
                \"suggestions\": suggestions,
                \"mentioned_columns\": mentioned_columns,
                \"is_temporal\": is_temporal,
                \"available_columns\": self.current_data.columns.tolist()
            }
        except Exception as e:
            return {\"error\": f\"Erreur lors du traitement de la requête: {str(e)}\"}
    
    def _combine_suggestions(self, ml_predictions: List[Dict], db_results: List[Dict],
                           mentioned_columns: List[str], is_temporal: bool) -> List[Dict]:
        \"\"\"Combine les suggestions du ML et de la base de données\"\"\"
        suggestions = []
        
        # Utiliser les prédictions ML comme base
        for i, prediction in enumerate(ml_predictions[:3]):
            chart_type = prediction[\"chart_type\"]
            confidence = prediction[\"confidence\"]
            
            try:
                # Générer la configuration suggérée
                config = self.chart_generator.suggest_chart_config(
                    chart_type, self.current_data, mentioned_columns
                )
                
                # Ajuster la confiance selon les colonnes mentionnées
                if mentioned_columns:
                    # Bonus si les colonnes mentionnées sont compatibles
                    if self._is_config_compatible(config, mentioned_columns):
                        confidence *= 1.2
                    else:
                        confidence *= 0.8
                
                # Bonus pour intention temporelle
                if is_temporal and chart_type in ['line_chart', 'histogram']:
                    confidence *= 1.1
                
                suggestion = {
                    \"rank\": i + 1,
                    \"chart_type\": chart_type,
                    \"confidence\": min(confidence, 1.0),  # Cap à 1.0
                    \"chart_info\": prediction[\"chart_info\"],
                    \"config\": config,
                    \"description\": self._generate_description(chart_type, config),
                    \"can_generate\": self._can_generate_chart(chart_type, config)
                }
                
                suggestions.append(suggestion)
            except Exception as e:
                print(f\"Error processing suggestion {i}: {e}\")
                continue
        
        # Trier par confiance
        suggestions.sort(key=lambda x: x[\"confidence\"], reverse=True)
        
        return suggestions
    
    def _is_config_compatible(self, config: Dict, mentioned_columns: List[str]) -> bool:
        \"\"\"Vérifie si la configuration est compatible avec les colonnes mentionnées\"\"\"
        config_columns = [v for v in config.values() if isinstance(v, str) and v in self.current_data.columns]
        return any(col in mentioned_columns for col in config_columns)
    
    def _generate_description(self, chart_type: str, config: Dict) -> str:
        \"\"\"Génère une description de la visualisation suggérée\"\"\"
        descriptions = {
            \"histogram\": f\"Histogramme de la distribution de '{config.get('column', 'N/A')}'\",
            \"line_chart\": f\"Évolution de '{config.get('y_column', 'N/A')}' selon '{config.get('x_column', 'N/A')}'\",
            \"bar_chart\": f\"Comparaison de '{config.get('y_column', 'N/A')}' par '{config.get('x_column', 'N/A')}'\",
            \"scatter_plot\": f\"Relation entre '{config.get('x_column', 'N/A')}' et '{config.get('y_column', 'N/A')}'\",
            \"pie_chart\": f\"Répartition de '{config.get('values_column', 'N/A')}' par '{config.get('names_column', 'N/A')}'\",
            \"box_plot\": f\"Distribution de '{config.get('y_column', 'N/A')}'\",
        }
        
        return descriptions.get(chart_type, f\"Visualisation {chart_type}\")
    
    def _can_generate_chart(self, chart_type: str, config: Dict) -> bool:
        \"\"\"Vérifie si le graphique peut être généré avec la configuration\"\"\"
        required_columns = [v for v in config.values() if isinstance(v, str)]
        return all(col in self.current_data.columns for col in required_columns if col)
    
    def generate_chart(self, chart_type: str, config: Dict) -> Dict[str, Any]:
        \"\"\"Génère le graphique demandé\"\"\"
        try:
            if not self._can_generate_chart(chart_type, config):
                return {\"error\": \"Configuration incompatible avec les données disponibles\"}
            
            # Générer le graphique
            fig = self.chart_generator.generate_chart(chart_type, self.current_data, config)
            
            # Enregistrer la génération
            self.conversation_history.append({
                \"system\": f\"Graphique généré: {chart_type}\",
                \"config\": config,
                \"timestamp\": pd.Timestamp.now()
            })
            
            return {
                \"success\": True,
                \"figure\": fig,
                \"chart_type\": chart_type,
                \"config\": config,
                \"data_shape\": self.current_data.shape
            }
            
        except Exception as e:
            return {\"error\": f\"Erreur lors de la génération: {str(e)}\"}
    
    def export_chart(self, fig, format: str = 'png') -> str:
        \"\"\"Exporte le graphique\"\"\"
        try:
            if format in ['png', 'jpg', 'svg', 'pdf']:
                return self.export_handler.export_chart_as_image(fig, format)
            elif format == 'html':
                return self.export_handler.export_chart_as_html(fig)
            else:
                raise ValueError(f\"Format non supporté: {format}\")
        except Exception as e:
            return f\"Erreur d'export: {str(e)}\"
    
    def export_data_to_excel(self, config: Dict) -> str:
        \"\"\"Exporte les données en Excel\"\"\"
        try:
            return self.export_handler.export_data_to_excel(self.current_data, config)
        except Exception as e:
            return f\"Erreur d'export Excel: {str(e)}\"
    
    def get_conversation_history(self) -> List[Dict]:
        \"\"\"Retourne l'historique de conversation\"\"\"
        return self.conversation_history
    
    def clear_conversation(self):
        \"\"\"Efface l'historique de conversation\"\"\"
        self.conversation_history = []
