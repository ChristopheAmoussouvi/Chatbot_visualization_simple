import plotly.express as px
import plotly.graph_objects as go
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List
import io
import base64

class ChartGenerator:
    def __init__(self):
        self.color_palette = px.colors.qualitative.Set3
        
    def generate_histogram(self, data: pd.DataFrame, config: Dict[str, Any]) -> go.Figure:
        \"\"\"Génère un histogramme\"\"\"
        column = config.get('column')
        bins = config.get('bins', 30)
        title = config.get('title', f'Distribution de {column}')
        
        if column not in data.columns:
            raise ValueError(f\"Colonne '{column}' non trouvée dans les données\")
        
        fig = px.histogram(
            data, 
            x=column, 
            nbins=bins,
            title=title,
            labels={column: column, 'count': 'Fréquence'}
        )
        
        fig.update_layout(
            xaxis_title=column,
            yaxis_title='Fréquence',
            showlegend=False
        )
        
        return fig
    
    def generate_line_chart(self, data: pd.DataFrame, config: Dict[str, Any]) -> go.Figure:
        \"\"\"Génère un graphique en ligne\"\"\"
        x_col = config.get('x_column')
        y_col = config.get('y_column')
        title = config.get('title', f'Évolution de {y_col}')
        
        if x_col not in data.columns or y_col not in data.columns:
            raise ValueError(f\"Colonnes '{x_col}' ou '{y_col}' non trouvées\")
        
        # Trier par x si c'est une date
        data_sorted = data.copy()
        if pd.api.types.is_datetime64_any_dtype(data[x_col]):
            data_sorted = data_sorted.sort_values(x_col)
        
        fig = px.line(
            data_sorted,
            x=x_col,
            y=y_col,
            title=title,
            markers=True
        )
        
        fig.update_layout(
            xaxis_title=x_col,
            yaxis_title=y_col
        )
        
        return fig
    
    def generate_bar_chart(self, data: pd.DataFrame, config: Dict[str, Any]) -> go.Figure:
        \"\"\"Génère un graphique en barres\"\"\"
        x_col = config.get('x_column')
        y_col = config.get('y_column')
        title = config.get('title', f'{y_col} par {x_col}')
        
        if x_col not in data.columns or y_col not in data.columns:
            raise ValueError(f\"Colonnes '{x_col}' ou '{y_col}' non trouvées\")
        
        # Agrégation si nécessaire
        data_agg = data.copy()
        if len(data) > 50:  # Si trop de données, on agrège
            data_agg = data.groupby(x_col)[y_col].sum().reset_index()
        
        fig = px.bar(
            data_agg,
            x=x_col,
            y=y_col,
            title=title,
            color_discrete_sequence=self.color_palette
        )
        
        fig.update_layout(
            xaxis_title=x_col,
            yaxis_title=y_col
        )
        
        return fig
    
    def generate_scatter_plot(self, data: pd.DataFrame, config: Dict[str, Any]) -> go.Figure:
        \"\"\"Génère un nuage de points\"\"\"
        x_col = config.get('x_column')
        y_col = config.get('y_column')
        color_col = config.get('color_column')
        title = config.get('title', f'{y_col} vs {x_col}')
        
        if x_col not in data.columns or y_col not in data.columns:
            raise ValueError(f\"Colonnes '{x_col}' ou '{y_col}' non trouvées\")
        
        fig = px.scatter(
            data,
            x=x_col,
            y=y_col,
            color=color_col if color_col and color_col in data.columns else None,
            title=title,
            trendline=\"ols\" if config.get('add_trendline', True) else None
        )
        
        fig.update_layout(
            xaxis_title=x_col,
            yaxis_title=y_col
        )
        
        return fig
    
    def generate_pie_chart(self, data: pd.DataFrame, config: Dict[str, Any]) -> go.Figure:
        \"\"\"Génère un graphique en secteurs\"\"\"
        values_col = config.get('values_column')
        names_col = config.get('names_column')
        title = config.get('title', f'Répartition par {names_col}')
        
        if names_col not in data.columns:
            raise ValueError(f\"Colonne '{names_col}' non trouvée\")
        
        # Agrégation par catégorie
        if values_col and values_col in data.columns:
            data_agg = data.groupby(names_col)[values_col].sum().reset_index()
        else:
            # Compter les occurrences si pas de colonne de valeurs
            data_agg = data[names_col].value_counts().reset_index()
            data_agg.columns = [names_col, 'count']
            values_col = 'count'
        
        fig = px.pie(
            data_agg,
            values=values_col,
            names=names_col,
            title=title,
            color_discrete_sequence=self.color_palette
        )
        
        return fig
    
    def generate_box_plot(self, data: pd.DataFrame, config: Dict[str, Any]) -> go.Figure:
        \"\"\"Génère une boîte à moustaches\"\"\"
        y_col = config.get('y_column')
        x_col = config.get('x_column')  # optionnel pour grouper
        title = config.get('title', f'Distribution de {y_col}')
        
        if y_col not in data.columns:
            raise ValueError(f\"Colonne '{y_col}' non trouvée\")
        
        if x_col and x_col in data.columns:
            fig = px.box(data, x=x_col, y=y_col, title=title)
        else:
            fig = px.box(data, y=y_col, title=title)
        
        fig.update_layout(
            yaxis_title=y_col
        )
        
        return fig
    
    def generate_chart(self, chart_type: str, data: pd.DataFrame, config: Dict[str, Any]) -> go.Figure:
        \"\"\"Génère un graphique selon le type spécifié\"\"\"
        generators = {
            'histogram': self.generate_histogram,
            'line_chart': self.generate_line_chart,
            'bar_chart': self.generate_bar_chart,
            'scatter_plot': self.generate_scatter_plot,
            'pie_chart': self.generate_pie_chart,
            'box_plot': self.generate_box_plot
        }
        
        generator = generators.get(chart_type)
        if not generator:
            raise ValueError(f\"Type de graphique non supporté: {chart_type}\")
        
        return generator(data, config)
    
    def suggest_chart_config(self, chart_type: str, data: pd.DataFrame, 
                           mentioned_columns: List[str]) -> Dict[str, Any]:
        \"\"\"Suggère une configuration pour le graphique\"\"\"
        numeric_cols = data.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = data.select_dtypes(include=['object', 'category']).columns.tolist()
        date_cols = data.select_dtypes(include=['datetime64']).columns.tolist()
        
        config = {}
        
        if chart_type == 'histogram':
            target_col = None
            for col in mentioned_columns:
                if col in numeric_cols:
                    target_col = col
                    break
            if not target_col and numeric_cols:
                target_col = numeric_cols[0]
            
            config = {
                'column': target_col,
                'bins': 30,
                'title': f'Distribution de {target_col}'
            }
        
        elif chart_type == 'line_chart':
            x_col = date_cols[0] if date_cols else (categorical_cols[0] if categorical_cols else numeric_cols[0] if numeric_cols else None)
            y_col = None
            for col in mentioned_columns:
                if col in numeric_cols:
                    y_col = col
                    break
            if not y_col and numeric_cols:
                y_col = numeric_cols[0]
            
            config = {
                'x_column': x_col,
                'y_column': y_col,
                'title': f'Évolution de {y_col}'
            }
        
        elif chart_type == 'bar_chart':
            x_col = categorical_cols[0] if categorical_cols else None
            y_col = None
            for col in mentioned_columns:
                if col in numeric_cols:
                    y_col = col
                    break
            if not y_col and numeric_cols:
                y_col = numeric_cols[0]
            
            config = {
                'x_column': x_col,
                'y_column': y_col,
                'title': f'{y_col} par {x_col}'
            }
        
        elif chart_type == 'scatter_plot':
            x_col = numeric_cols[0] if len(numeric_cols) > 0 else None
            y_col = numeric_cols[1] if len(numeric_cols) > 1 else None
            color_col = categorical_cols[0] if categorical_cols else None
            
            config = {
                'x_column': x_col,
                'y_column': y_col,
                'color_column': color_col,
                'title': f'{y_col} vs {x_col}',
                'add_trendline': True
            }
        
        elif chart_type == 'pie_chart':
            names_col = categorical_cols[0] if categorical_cols else None
            values_col = numeric_cols[0] if numeric_cols else None
            
            config = {
                'names_column': names_col,
                'values_column': values_col,
                'title': f'Répartition par {names_col}'
            }
        
        elif chart_type == 'box_plot':
            y_col = None
            for col in mentioned_columns:
                if col in numeric_cols:
                    y_col = col
                    break
            if not y_col and numeric_cols:
                y_col = numeric_cols[0]
            
            x_col = categorical_cols[0] if categorical_cols else None
            
            config = {
                'y_column': y_col,
                'x_column': x_col,
                'title': f'Distribution de {y_col}'
            }
        
        return config
