import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import pickle
import re
from typing import Dict, List, Tuple, Optional
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent.parent))
from config.settings import SUPPORTED_CHARTS, TIME_KEYWORDS, MODEL_PARAMS
import nltk
try:
    from nltk.corpus import stopwords
    from nltk.tokenize import word_tokenize
    from nltk.stem import SnowballStemmer
except ImportError:
    print(\"NLTK non disponible, utilisation de méthodes simples\")

class SimpleQueryProcessor:
    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words=self._get_french_stopwords(),
            ngram_range=(1, 2)
        )
        self.classifier = RandomForestClassifier(**MODEL_PARAMS)
        try:
            self.stemmer = SnowballStemmer('french')
        except:
            self.stemmer = None
        self.is_trained = False
        
    def _get_french_stopwords(self) -> List[str]:
        \"\"\"Récupère les mots vides français\"\"\"
        try:
            nltk.download('stopwords', quiet=True)
            nltk.download('punkt', quiet=True)
            french_stopwords = stopwords.words('french')
            custom_stopwords = ['faire', 'créer', 'montrer', 'afficher', 'voir', 'donner']
            return french_stopwords + custom_stopwords
        except:
            # Fallback avec mots vides de base
            return ['le', 'de', 'et', 'à', 'un', 'il', 'être', 'en', 'avoir', 'que', 'pour', 
                   'faire', 'créer', 'montrer', 'afficher', 'voir', 'donner']
    
    def preprocess_text(self, text: str) -> str:
        \"\"\"Prétraite le texte\"\"\"
        text = text.lower()
        text = re.sub(r'[^\w\s]', ' ', text)
        
        if self.stemmer:
            try:
                tokens = word_tokenize(text, language='french')
                stemmed_tokens = [self.stemmer.stem(token) for token in tokens]
                return ' '.join(stemmed_tokens)
            except:
                pass
        
        # Fallback simple
        words = text.split()
        return ' '.join(words)
    
    def generate_training_data(self) -> Tuple[List[str], List[str]]:
        \"\"\"Génère des données d'entraînement synthétiques\"\"\"
        training_queries = []
        training_labels = []
        
        query_templates = {
            \"histogram\": [
                \"montre moi un histogramme de {column}\",
                \"distribution de {column}\",
                \"répartition des {column}\",
                \"histogramme des {column}\",
                \"fréquence de {column}\",
                \"analyse la distribution de {column}\"
            ],
            \"line_chart\": [
                \"évolution de {column} dans le temps\",
                \"tendance de {column}\",
                \"graphique temporel de {column}\",
                \"ligne d'évolution des {column}\",
                \"chronique de {column}\",
                \"suivi temporel de {column}\"
            ],
            \"bar_chart\": [
                \"comparaison de {column} par {category}\",
                \"barres de {column}\",
                \"graphique en barres des {column}\",
                \"comparer les {column}\",
                \"analyse par {category}\",
                \"visualisation des {column} par groupe\"
            ],
            \"scatter_plot\": [
                \"relation entre {column1} et {column2}\",
                \"corrélation {column1} {column2}\",
                \"nuage de points {column1} vs {column2}\",
                \"scatter plot de {column1} et {column2}\",
                \"analyse de corrélation entre {column1} et {column2}\"
            ],
            \"pie_chart\": [
                \"répartition en secteurs de {column}\",
                \"camembert des {column}\",
                \"proportions de {column}\",
                \"parts de {column}\",
                \"graphique circulaire des {column}\"
            ],
            \"box_plot\": [
                \"boîte à moustaches de {column}\",
                \"quartiles de {column}\",
                \"boxplot des {column}\",
                \"analyse des outliers de {column}\",
                \"statistiques descriptives de {column}\"
            ]
        }
        
        sample_columns = [\"ventes\", \"prix\", \"âge\", \"revenus\", \"coûts\", \"quantité\", \"score\"]
        sample_categories = [\"région\", \"catégorie\", \"type\", \"département\", \"mois\", \"année\"]
        
        for chart_type, templates in query_templates.items():
            for template in templates:
                for _ in range(5):  # 5 variations par template
                    if \"{column1}\" in template and \"{column2}\" in template:
                        col1 = np.random.choice(sample_columns)
                        col2 = np.random.choice(sample_columns)
                        query = template.format(column1=col1, column2=col2)
                    elif \"{category}\" in template:
                        column = np.random.choice(sample_columns)
                        category = np.random.choice(sample_categories)
                        query = template.format(column=column, category=category)
                    else:
                        column = np.random.choice(sample_columns)
                        query = template.format(column=column)
                    
                    training_queries.append(query)
                    training_labels.append(chart_type)
        
        return training_queries, training_labels
    
    def train_model(self) -> Dict[str, float]:
        \"\"\"Entraîne le modèle de classification\"\"\"
        queries, labels = self.generate_training_data()
        
        processed_queries = [self.preprocess_text(query) for query in queries]
        
        X = self.vectorizer.fit_transform(processed_queries)
        
        X_train, X_test, y_train, y_test = train_test_split(
            X, labels, test_size=0.2, random_state=42, stratify=labels
        )
        
        self.classifier.fit(X_train, y_train)
        
        y_pred = self.classifier.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        
        self.is_trained = True
        
        return {
            \"accuracy\": accuracy,
            \"n_samples\": len(queries),
            \"n_features\": X.shape[1]
        }
    
    def predict_chart_type(self, query: str) -> List[Dict[str, any]]:
        \"\"\"Prédit le type de graphique avec probabilités\"\"\"
        if not self.is_trained:
            self.train_model()
        
        processed_query = self.preprocess_text(query)
        
        query_vector = self.vectorizer.transform([processed_query])
        
        probabilities = self.classifier.predict_proba(query_vector)[0]
        classes = self.classifier.classes_
        
        results = []
        for i, prob in enumerate(probabilities):
            chart_type = classes[i]
            results.append({
                \"chart_type\": chart_type,
                \"confidence\": prob,
                \"chart_info\": SUPPORTED_CHARTS.get(chart_type, {})
            })
        
        results.sort(key=lambda x: x[\"confidence\"], reverse=True)
        
        return results[:3]
    
    def extract_column_names(self, query: str, available_columns: List[str]) -> List[str]:
        \"\"\"Extrait les noms de colonnes mentionnés dans la requête\"\"\"
        query_lower = query.lower()
        mentioned_columns = []
        
        for column in available_columns:
            if column.lower() in query_lower:
                mentioned_columns.append(column)
        
        return mentioned_columns
    
    def detect_temporal_intent(self, query: str) -> bool:
        \"\"\"Détecte si la requête a une intention temporelle\"\"\"
        query_lower = query.lower()
        return any(keyword in query_lower for keyword in TIME_KEYWORDS)
    
    def save_model(self, filepath: str):
        \"\"\"Sauvegarde le modèle entraîné\"\"\"
        model_data = {
            'vectorizer': self.vectorizer,
            'classifier': self.classifier,
            'is_trained': self.is_trained
        }
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
    
    def load_model(self, filepath: str):
        \"\"\"Charge un modèle pré-entraîné\"\"\"
        try:
            with open(filepath, 'rb') as f:
                model_data = pickle.load(f)
            
            self.vectorizer = model_data['vectorizer']
            self.classifier = model_data['classifier']
            self.is_trained = model_data['is_trained']
            return True
        except:
            return False
