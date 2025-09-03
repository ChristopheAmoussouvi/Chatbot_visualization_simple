import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

import unittest
import pandas as pd
import numpy as np

from src.nlp.query_processor import SimpleQueryProcessor
from src.visualization.chart_generator import ChartGenerator
from src.utils.helpers import validate_data, detect_column_types, get_sample_data

class TestChatbotComponents(unittest.TestCase):
    
    def setUp(self):
        \"\"\"Prépare les tests\"\"\"
        self.sample_data = get_sample_data()
        self.query_processor = SimpleQueryProcessor()
        self.chart_generator = ChartGenerator()
    
    def test_sample_data_generation(self):
        \"\"\"Test la génération de données d'exemple\"\"\"
        data = get_sample_data()
        self.assertIsInstance(data, pd.DataFrame)
        self.assertGreater(len(data), 0)
        self.assertGreater(len(data.columns), 0)
    
    def test_data_validation(self):
        \"\"\"Test la validation des données\"\"\"
        result = validate_data(self.sample_data)
        self.assertIsInstance(result, dict)
        self.assertIn('is_valid', result)
        self.assertTrue(result['is_valid'])
    
    def test_column_type_detection(self):
        \"\"\"Test la détection des types de colonnes\"\"\"
        column_types = detect_column_types(self.sample_data)
        self.assertIsInstance(column_types, dict)
        self.assertIn('numeric', column_types)
        self.assertIn('categorical', column_types)
        self.assertIn('datetime', column_types)
    
    def test_query_processing(self):
        \"\"\"Test le traitement des requêtes\"\"\"
        # Entraîner le modèle d'abord
        training_result = self.query_processor.train_model()
        self.assertIsInstance(training_result, dict)
        self.assertIn('accuracy', training_result)
        
        # Tester la prédiction
        predictions = self.query_processor.predict_chart_type(\"histogramme des ventes\")
        self.assertIsInstance(predictions, list)
        self.assertGreater(len(predictions), 0)
    
    def test_chart_config_suggestion(self):
        \"\"\"Test la suggestion de configuration de graphiques\"\"\"
        config = self.chart_generator.suggest_chart_config(
            'histogram', 
            self.sample_data, 
            ['ventes']
        )
        self.assertIsInstance(config, dict)
        self.assertIn('column', config)
    
    def test_chart_generation(self):
        \"\"\"Test la génération de graphiques\"\"\"
        config = {
            'column': 'ventes',
            'bins': 30,
            'title': 'Test Histogram'
        }
        
        try:
            fig = self.chart_generator.generate_chart('histogram', self.sample_data, config)
            self.assertIsNotNone(fig)
        except Exception as e:
            self.fail(f\"Chart generation failed: {e}\")

if __name__ == '__main__':
    unittest.main()
