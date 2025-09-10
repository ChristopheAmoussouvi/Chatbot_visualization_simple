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
        """Génère un histogramme"""
        column = config.get('column')
        bins = config.get('bins', 30)
        title = config.get('title', f'Distribution de {column}')
        
        if column not in data.columns:
            raise ValueError(f"Colonne '{column}' non trouvée dans les données")
                                                                                      
        fig = px.histogram(
            data,
            x=column,
            nbins=bins,
            title=title,
            labels={column: column, 'count': 'Fréquence'}
        )
        
        fig.update_layout(
            showlegend=False,
            xaxis_title=column,
            yaxis_title='Fréquence'
        )
        
        return fig
    
    def generate_line_chart(self, data: pd.DataFrame, config: Dict[str, Any]) -> go.Figure:
        """Génère un graphique en ligne"""
        x_column = config.get('x_column')
        y_column = config.get('y_column')
        title = config.get('title', f'Evolution de {y_column}')
        
        if x_column not in data.columns or y_column not in data.columns:
            raise ValueError("Colonnes spécifiées non trouvées")
        
        fig = px.line(
            data,
            x=x_column,
            y=y_column,
            title=title
        )
        
        fig.update_layout(
            xaxis_title=x_column,
            yaxis_title=y_column
        )
        
        return fig
    
    def generate_bar_chart(self, data: pd.DataFrame, config: Dict[str, Any]) -> go.Figure:
        """Génère un graphique en barres"""
        x_column = config.get('x_column')
        y_column = config.get('y_column')
        title = config.get('title', f'{y_column} par {x_column}')
        
        if x_column not in data.columns or y_column not in data.columns:
            raise ValueError("Colonnes spécifiées non trouvées")
        
        # Agrégation des données si nécessaire
        if data[x_column].dtype == 'object':
            grouped_data = data.groupby(x_column)[y_column].sum().reset_index()
        else:
            grouped_data = data
        
        fig = px.bar(
            grouped_data,
            x=x_column,
            y=y_column,
            title=title,
            color_discrete_sequence=self.color_palette
        )
        
        fig.update_layout(
            xaxis_title=x_column,
            yaxis_title=y_column
        )
        
        return fig
    
    def generate_scatter_plot(self, data: pd.DataFrame, config: Dict[str, Any]) -> go.Figure:
        """Génère un nuage de points"""
        x_column = config.get('x_column')
        y_column = config.get('y_column')
        title = config.get('title', f'{y_column} vs {x_column}')
        color_column = config.get('color_column')
        
        if x_column not in data.columns or y_column not in data.columns:
            raise ValueError("Colonnes spécifiées non trouvées")
        
        fig = px.scatter(
            data,
            x=x_column,
            y=y_column,
            color=color_column if color_column and color_column in data.columns else None,
            title=title,
            color_discrete_sequence=self.color_palette
        )
        
        fig.update_layout(
            xaxis_title=x_column,
            yaxis_title=y_column
        )
        
        return fig
    
    def generate_pie_chart(self, data: pd.DataFrame, config: Dict[str, Any]) -> go.Figure:
        """Génère un graphique en secteurs"""
        column = config.get('column')
        title = config.get('title', f'Répartition de {column}')
        
        if column not in data.columns:
            raise ValueError(f"Colonne '{column}' non trouvée")
        
        # Calcul des proportions
        value_counts = data[column].value_counts()
        
        fig = px.pie(
            values=value_counts.values,
            names=value_counts.index,
            title=title,
            color_discrete_sequence=self.color_palette
        )
        
        return fig
    
    def generate_box_plot(self, data: pd.DataFrame, config: Dict[str, Any]) -> go.Figure:
        """Génère une boîte à moustaches"""
        column = config.get('column')
        title = config.get('title', f'Distribution de {column}')
        group_column = config.get('group_column')
        
        if column not in data.columns:
            raise ValueError(f"Colonne '{column}' non trouvée")
        
        if group_column and group_column in data.columns:
            fig = px.box(
                data,
                x=group_column,
                y=column,
                title=title,
                color_discrete_sequence=self.color_palette
            )
        else:
            fig = px.box(
                data,
                y=column,
                title=title
            )
        
        fig.update_layout(
            yaxis_title=column
        )
        
        return fig
    
    def generate_chart(self, chart_type: str, data: pd.DataFrame, config: Dict[str, Any]) -> go.Figure:
        """Méthode principale pour générer un graphique"""
        chart_methods = {
            'histogram': self.generate_histogram,
            'line_chart': self.generate_line_chart,
            'bar_chart': self.generate_bar_chart,
            'scatter_plot': self.generate_scatter_plot,
            'pie_chart': self.generate_pie_chart,
            'box_plot': self.generate_box_plot
        }
        
        if chart_type not in chart_methods:
            raise ValueError(f"Type de graphique '{chart_type}' non supporté")
        
        return chart_methods[chart_type](data, config)
    
    def get_chart_suggestions(self, data: pd.DataFrame) -> List[Dict[str, Any]]:
        """Suggère des types de graphiques basés sur les données"""
        suggestions = []
        
        numeric_columns = data.select_dtypes(include=[np.number]).columns.tolist()
        categorical_columns = data.select_dtypes(include=['object']).columns.tolist()
        datetime_columns = data.select_dtypes(include=['datetime64']).columns.tolist()
        
        # Histogrammes pour les colonnes numériques
        for col in numeric_columns:
            suggestions.append({
                'chart_type': 'histogram',
                'config': {'column': col, 'title': f'Distribution de {col}'},
                'description': f'Histogramme de {col}'
            })
        
        # Graphiques en ligne pour les séries temporelles
        if datetime_columns and numeric_columns:
            for date_col in datetime_columns:
                for num_col in numeric_columns:
                    suggestions.append({
                        'chart_type': 'line_chart',
                        'config': {'x_column': date_col, 'y_column': num_col},
                        'description': f'Evolution de {num_col} dans le temps'
                    })
        
        # Graphiques en barres pour catégories vs numériques
        if categorical_columns and numeric_columns:
            for cat_col in categorical_columns:
                for num_col in numeric_columns:
                    suggestions.append({
                        'chart_type': 'bar_chart',
                        'config': {'x_column': cat_col, 'y_column': num_col},
                        'description': f'{num_col} par {cat_col}'
                    })
        
        # Nuages de points pour relations entre variables numériques
        if len(numeric_columns) >= 2:
            for i, col1 in enumerate(numeric_columns):
                for col2 in numeric_columns[i+1:]:
                    suggestions.append({
                        'chart_type': 'scatter_plot',
                        'config': {'x_column': col1, 'y_column': col2},
                        'description': f'Relation entre {col1} et {col2}'
                    })
        
        # Graphiques en secteurs pour les variables catégorielles
        for col in categorical_columns:
            if data[col].nunique() <= 10:  # Limite pour éviter trop de segments
                suggestions.append({
                    'chart_type': 'pie_chart',
                    'config': {'column': col},
                    'description': f'Répartition de {col}'
                })
        
        return suggestions[:10]  # Limiter à 10 suggestions
