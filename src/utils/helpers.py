import pandas as pd
import numpy as np
from typing import Dict, List, Any, Tuple
from datetime import datetime, timedelta

def validate_dataframe(df: pd.DataFrame) -> Dict[str, Any]:
    """Valide et analyse un DataFrame"""
    validation_result = {
        'is_valid': True,
        'shape': df.shape,
        'columns': df.columns.tolist(),
        'dtypes': df.dtypes.to_dict(),
        'missing_values': df.isnull().sum().to_dict(),
        'numeric_columns': [],
        'categorical_columns': [],
        'datetime_columns': [],
        'errors': []
    }
    
    try:
        # Analyse des types de colonnes
        for column in df.columns:
            if pd.api.types.is_numeric_dtype(df[column]):
                validation_result['numeric_columns'].append(column)
            elif pd.api.types.is_datetime64_any_dtype(df[column]):
                validation_result['datetime_columns'].append(column)
            else:
                validation_result['categorical_columns'].append(column)
        
        # Vérifications de base
        if df.empty:
            validation_result['errors'].append("DataFrame vide")
            validation_result['is_valid'] = False
        
        if df.shape[0] < 2:
            validation_result['errors'].append("Moins de 2 lignes de données")
            validation_result['is_valid'] = False
            
    except Exception as e:
        validation_result['errors'].append(f"Erreur lors de la validation: {str(e)}")
        validation_result['is_valid'] = False
    
    return validation_result

def get_sample_data(rows: int = 100) -> pd.DataFrame:
    """Génère des données d'exemple pour tester le chatbot"""
    np.random.seed(42)
    
    # Générer des dates
    start_date = datetime(2023, 1, 1)
    dates = [start_date + timedelta(days=i) for i in range(rows)]
    
    # Données de vente simulées
    regions = ['Nord', 'Sud', 'Est', 'Ouest', 'Centre']
    categories = ['Électronique', 'Vêtements', 'Alimentation', 'Maison', 'Sport']
    
    data = {
        'date': dates,
        'region': np.random.choice(regions, rows),
        'categorie': np.random.choice(categories, rows),
        'ventes': np.random.normal(1000, 300, rows).round(2),
        'prix': np.random.uniform(10, 500, rows).round(2),
        'quantite': np.random.poisson(5, rows),
        'satisfaction_client': np.random.uniform(1, 5, rows).round(1),
        'age_client': np.random.randint(18, 70, rows),
        'revenus_mensuels': np.random.normal(3000, 1000, rows).round(2)
    }
    
    df = pd.DataFrame(data)
    
    # Ajouter quelques valeurs manquantes pour réalisme
    df.loc[np.random.choice(df.index, 5), 'satisfaction_client'] = np.nan
    df.loc[np.random.choice(df.index, 3), 'revenus_mensuels'] = np.nan
    
    return df
