import pandas as pd
import numpy as np
from typing import Any, Dict, List, Optional
from pathlib import Path

def validate_data(data: pd.DataFrame) -> Dict[str, Any]:
    \"\"\"Valide et analyse un DataFrame\"\"\"
    validation_result = {
        'is_valid': True,
        'errors': [],
        'warnings': [],
        'info': {
            'shape': data.shape,
            'columns': data.columns.tolist(),
            'dtypes': data.dtypes.to_dict(),
            'missing_values': data.isnull().sum().to_dict(),
            'numeric_columns': data.select_dtypes(include=[np.number]).columns.tolist(),
            'categorical_columns': data.select_dtypes(include=['object', 'category']).columns.tolist(),
            'datetime_columns': data.select_dtypes(include=['datetime64']).columns.tolist()
        }
    }
    
    # Vérifications de base
    if data.empty:
        validation_result['is_valid'] = False
        validation_result['errors'].append(\"Le DataFrame est vide\")
    
    if len(data.columns) == 0:
        validation_result['is_valid'] = False
        validation_result['errors'].append(\"Aucune colonne trouvée\")
    
    # Warnings pour les données manquantes
    missing_percentage = (data.isnull().sum() / len(data)) * 100
    high_missing_cols = missing_percentage[missing_percentage > 50].index.tolist()
    if high_missing_cols:
        validation_result['warnings'].append(f\"Colonnes avec >50% de valeurs manquantes: {high_missing_cols}\")
    
    return validation_result

def detect_column_types(data: pd.DataFrame) -> Dict[str, List[str]]:
    \"\"\"Détecte automatiquement les types de colonnes\"\"\"
    column_types = {
        'numeric': [],
        'categorical': [],
        'datetime': [],
        'text': [],
        'boolean': []
    }
    
    for column in data.columns:
        dtype = str(data[column].dtype)
        unique_count = data[column].nunique()
        total_count = len(data[column].dropna())
        
        if pd.api.types.is_numeric_dtype(data[column]):
            column_types['numeric'].append(column)
        elif pd.api.types.is_datetime64_any_dtype(data[column]):
            column_types['datetime'].append(column)
        elif pd.api.types.is_bool_dtype(data[column]):
            column_types['boolean'].append(column)
        elif unique_count / total_count < 0.1 and unique_count < 20:  # Peu de valeurs uniques
            column_types['categorical'].append(column)
        else:
            column_types['text'].append(column)
    
    return column_types

def suggest_chart_for_columns(column_types: Dict[str, List[str]]) -> List[Dict[str, Any]]:
    \"\"\"Suggère des types de graphiques basés sur les types de colonnes\"\"\"
    suggestions = []
    
    # Histogramme pour colonnes numériques
    if column_types['numeric']:
        suggestions.append({
            'chart_type': 'histogram',
            'description': 'Distribution des valeurs numériques',
            'suitable_columns': column_types['numeric']
        })
    
    # Graphique en ligne pour données temporelles + numériques
    if column_types['datetime'] and column_types['numeric']:
        suggestions.append({
            'chart_type': 'line_chart',
            'description': 'Évolution temporelle',
            'suitable_columns': column_types['datetime'] + column_types['numeric']
        })
    
    # Graphique en barres pour catégoriques + numériques
    if column_types['categorical'] and column_types['numeric']:
        suggestions.append({
            'chart_type': 'bar_chart',
            'description': 'Comparaison par catégories',
            'suitable_columns': column_types['categorical'] + column_types['numeric']
        })
    
    # Nuage de points pour 2+ colonnes numériques
    if len(column_types['numeric']) >= 2:
        suggestions.append({
            'chart_type': 'scatter_plot',
            'description': 'Relation entre variables numériques',
            'suitable_columns': column_types['numeric']
        })
    
    # Graphique en secteurs pour catégoriques
    if column_types['categorical']:
        suggestions.append({
            'chart_type': 'pie_chart',
            'description': 'Répartition des catégories',
            'suitable_columns': column_types['categorical']
        })
    
    return suggestions

def clean_column_names(data: pd.DataFrame) -> pd.DataFrame:
    \"\"\"Nettoie les noms de colonnes\"\"\"
    data_cleaned = data.copy()
    
    # Supprimer les espaces et caractères spéciaux
    new_columns = []
    for col in data_cleaned.columns:
        # Remplacer espaces par underscores
        new_col = str(col).strip().replace(' ', '_')
        # Supprimer caractères spéciaux
        new_col = ''.join(c for c in new_col if c.isalnum() or c == '_')
        # Éviter les noms vides
        if not new_col:
            new_col = f'column_{len(new_columns)}'
        new_columns.append(new_col)
    
    data_cleaned.columns = new_columns
    return data_cleaned

def get_sample_data() -> pd.DataFrame:
    \"\"\"Génère des données d'exemple pour les tests\"\"\"
    np.random.seed(42)
    n_samples = 1000
    
    dates = pd.date_range('2023-01-01', periods=n_samples, freq='D')
    
    sample_data = pd.DataFrame({
        'date': dates,
        'ventes': np.random.normal(1000, 200, n_samples),
        'region': np.random.choice(['Nord', 'Sud', 'Est', 'Ouest'], n_samples),
        'categorie': np.random.choice(['Premium', 'Standard', 'Economy'], n_samples),
        'prix_unitaire': np.random.uniform(10, 100, n_samples),
        'quantite': np.random.poisson(5, n_samples),
        'satisfaction_client': np.random.uniform(1, 5, n_samples),
        'nouveau_client': np.random.choice([True, False], n_samples, p=[0.3, 0.7])
    })
    
    # Ajouter quelques corrélations réalistes
    sample_data['chiffre_affaires'] = sample_data['prix_unitaire'] * sample_data['quantite']
    sample_data['ventes'] = np.abs(sample_data['ventes'])
    sample_data['prix_unitaire'] = np.abs(sample_data['prix_unitaire'])
    
    return sample_data

class DataProcessor:
    \"\"\"Classe utilitaire pour le traitement des données\"\"\"
    
    @staticmethod
    def convert_to_datetime(data: pd.DataFrame, column: str) -> pd.DataFrame:
        \"\"\"Convertit une colonne en datetime\"\"\"
        try:
            data[column] = pd.to_datetime(data[column])
            return data
        except Exception as e:
            print(f\"Erreur conversion datetime pour {column}: {e}\")
            return data
    
    @staticmethod
    def handle_missing_values(data: pd.DataFrame, strategy: str = 'drop') -> pd.DataFrame:
        \"\"\"Gère les valeurs manquantes\"\"\"
        if strategy == 'drop':
            return data.dropna()
        elif strategy == 'fill_mean':
            numeric_cols = data.select_dtypes(include=[np.number]).columns
            data[numeric_cols] = data[numeric_cols].fillna(data[numeric_cols].mean())
            return data
        elif strategy == 'fill_mode':
            categorical_cols = data.select_dtypes(include=['object']).columns
            for col in categorical_cols:
                data[col] = data[col].fillna(data[col].mode()[0] if not data[col].mode().empty else 'Unknown')
            return data
        else:
            return data
    
    @staticmethod
    def remove_outliers(data: pd.DataFrame, column: str, method: str = 'iqr') -> pd.DataFrame:
        \"\"\"Supprime les outliers\"\"\"
        if method == 'iqr' and pd.api.types.is_numeric_dtype(data[column]):
            Q1 = data[column].quantile(0.25)
            Q3 = data[column].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            return data[(data[column] >= lower_bound) & (data[column] <= upper_bound)]
        return data
