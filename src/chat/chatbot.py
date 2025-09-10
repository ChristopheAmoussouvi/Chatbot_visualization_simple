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
    print(f"Import error in chatbot: {e}")

class VisualizationChatbot:
    def __init__(self):
        try:
            self.query_processor = SimpleQueryProcessor()
            self.db_manager = SimpleChromaDBManager()
            self.chart_generator = ChartGenerator()
            self.export_handler = ExportHandler()
            self.current_data = None
            self.conversation_history = []

            # Initialiser la base de donnees si vide
            self._initialize_database()
        except Exception as e:
            print(f"Error initializing chatbot: {e}")
            raise

    def _initialize_database(self):
        """Initialise la base de donnees avec des templates par defaut"""
        try:
            # Verifier si la base est vide
            test_results = self.db_manager.search_templates("test", n_results=1)
            if not test_results or len(test_results) == 0:
                self.db_manager.populate_default_templates()
        except Exception as e:
            print(f"Error initializing database: {e}")
            try:
                self.db_manager.populate_default_templates()
            except Exception as e2:
                print(f"Failed to populate default templates: {e2}")

    def load_data(self, data: pd.DataFrame) -> str:
        """Charge les donnees dans le chatbot"""
        try:
            # Valider les donnees
            from src.utils.helpers import validate_dataframe
            validation = validate_dataframe(data)
            
            if not validation['is_valid']:
                return f"Erreur de validation: {', '.join(validation['errors'])}"
            
            self.current_data = data
            
            # Retourner un resume
            summary = f"Données chargées: {data.shape[0]} lignes, {data.shape[1]} colonnes"
            return summary
            
        except Exception as e:
            return f"Erreur lors du chargement: {str(e)}"

    def process_query(self, query: str) -> Dict[str, Any]:
        """Traite une requete en langage naturel"""
        if self.current_data is None:
            return {"error": "Aucune donnée chargée"}
        
        try:
            # 1. Analyser la requete avec le modele ML
            ml_predictions = self.query_processor.predict_chart_type(query)
            
            # 2. Rechercher dans ChromaDB
            db_results = self.db_manager.search_templates(query, n_results=3)
            
            # 3. Combiner et classer les resultats
            suggestions = self._combine_suggestions(ml_predictions, db_results, query)
            
            # 4. Ajouter a l'historique
            self.conversation_history.append({
                'query': query,
                'suggestions': suggestions,
                'timestamp': pd.Timestamp.now()
            })
            
            return {"suggestions": suggestions}
            
        except Exception as e:
            return {"error": f"Erreur lors du traitement: {str(e)}"}

    def _combine_suggestions(self, ml_predictions: List[Dict], 
                           db_results: List[Dict], query: str) -> List[Dict]:
        """Combine les suggestions ML et ChromaDB"""
        combined_suggestions = []
        
        # Traiter les predictions ML
        for i, pred in enumerate(ml_predictions):
            config = self._generate_config(pred['chart_type'], query)
            
            suggestion = {
                'rank': i + 1,
                'chart_type': pred['chart_type'],
                'confidence': pred['confidence'],
                'description': pred['chart_info'].get('description', ''),
                'chart_info': pred['chart_info'],
                'config': config,
                'source': 'ml',
                'can_generate': self._can_generate_chart(pred['chart_type'], config)
            }
            combined_suggestions.append(suggestion)
        
        return combined_suggestions

    def _generate_config(self, chart_type: str, query: str) -> Dict[str, Any]:
        """Genere une configuration pour le graphique"""
        if self.current_data is None:
            return {}
        
        config = {}
        columns = self.current_data.columns.tolist()
        numeric_cols = self.current_data.select_dtypes(include=['number']).columns.tolist()
        categorical_cols = self.current_data.select_dtypes(include=['object']).columns.tolist()
        
        # Extraire les colonnes mentionnees dans la requete
        mentioned_cols = self.query_processor.extract_column_names(query, columns)
        
        if chart_type == 'histogram':
            if mentioned_cols and mentioned_cols[0] in numeric_cols:
                config['column'] = mentioned_cols[0]
            elif numeric_cols:
                config['column'] = numeric_cols[0]
            config['bins'] = 30
            
        elif chart_type == 'line_chart':
            if len(mentioned_cols) >= 2:
                config['x_column'] = mentioned_cols[0]
                config['y_column'] = mentioned_cols[1]
            elif numeric_cols and len(numeric_cols) >= 2:
                config['x_column'] = numeric_cols[0]
                config['y_column'] = numeric_cols[1]
                
        elif chart_type == 'bar_chart':
            if mentioned_cols and len(mentioned_cols) >= 2:
                config['x_column'] = mentioned_cols[0]
                config['y_column'] = mentioned_cols[1]
            elif categorical_cols and numeric_cols:
                config['x_column'] = categorical_cols[0]
                config['y_column'] = numeric_cols[0]
                
        elif chart_type == 'scatter_plot':
            if mentioned_cols and len(mentioned_cols) >= 2:
                config['x_column'] = mentioned_cols[0]
                config['y_column'] = mentioned_cols[1]
            elif len(numeric_cols) >= 2:
                config['x_column'] = numeric_cols[0]
                config['y_column'] = numeric_cols[1]
                
        elif chart_type == 'pie_chart':
            if mentioned_cols and mentioned_cols[0] in categorical_cols:
                config['column'] = mentioned_cols[0]
            elif categorical_cols:
                config['column'] = categorical_cols[0]
                
        elif chart_type == 'box_plot':
            if mentioned_cols and mentioned_cols[0] in numeric_cols:
                config['column'] = mentioned_cols[0]
            elif numeric_cols:
                config['column'] = numeric_cols[0]
        
        return config

    def _can_generate_chart(self, chart_type: str, config: Dict[str, Any]) -> bool:
        """Verifie si un graphique peut etre genere avec la config donnee"""
        if not config:
            return False
            
        required_keys = {
            'histogram': ['column'],
            'line_chart': ['x_column', 'y_column'],
            'bar_chart': ['x_column', 'y_column'],
            'scatter_plot': ['x_column', 'y_column'],
            'pie_chart': ['column'],
            'box_plot': ['column']
        }
        
        required = required_keys.get(chart_type, [])
        return all(key in config and config[key] for key in required)

    def generate_chart(self, chart_type: str, config: Dict[str, Any]) -> Dict[str, Any]:
        """Genere un graphique"""
        if self.current_data is None:
            return {"error": "Aucune donnée chargée"}
        
        try:
            figure = self.chart_generator.generate_chart(chart_type, self.current_data, config)
            
            return {
                "figure": figure,
                "chart_type": chart_type,
                "config": config,
                "data_shape": self.current_data.shape
            }
            
        except Exception as e:
            return {"error": f"Erreur lors de la génération: {str(e)}"}

    def export_chart(self, figure, format_type: str = 'png') -> str:
        """Exporte un graphique"""
        try:
            # Creer le dossier d'export
            EXPORTS_DIR.mkdir(exist_ok=True)
            
            # Generer un nom de fichier unique
            timestamp = pd.Timestamp.now().strftime("%Y%m%d_%H%M%S")
            filename = f"chart_{timestamp}.{format_type}"
            filepath = EXPORTS_DIR / filename
            
            if format_type == 'html':
                success = self.export_handler.export_html(figure, str(filepath))
            else:
                success = self.export_handler.export_image(figure, str(filepath), format_type)
            
            if success:
                return str(filepath)
            else:
                raise Exception(f"Échec de l'export en {format_type}")
                
        except Exception as e:
            raise Exception(f"Erreur lors de l'export: {str(e)}")

    def clear_conversation(self):
        """Efface l'historique de conversation"""
        self.conversation_history = []

    def get_conversation_history(self) -> List[Dict]:
        """Retourne l'historique de conversation"""
        return self.conversation_history
