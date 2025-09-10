import plotly.graph_objects as go
import plotly.io as pio
import pandas as pd
import openpyxl
from openpyxl.drawing.image import Image as OpenpyxlImage
from openpyxl.utils.dataframe import dataframe_to_rows
import io
import base64
from typing import Dict, Any, Optional
from pathlib import Path

class ExportHandler:
    def __init__(self):
        self.export_formats = ['png', 'jpg', 'pdf', 'html', 'svg']
        
    def export_image(self, fig: go.Figure, filepath: str, format: str = 'png', 
                    width: int = 800, height: int = 600) -> bool:
        """Exporte le graphique en image"""
        try:
            if format.lower() not in ['png', 'jpg', 'jpeg', 'pdf', 'svg']:
                raise ValueError(f"Format '{format}' non supporté")
                
            pio.write_image(fig, filepath, format=format, width=width, height=height)
            return True
        except Exception as e:
            print(f"Erreur lors de l'export image: {e}")
            return False
    
    def export_html(self, fig: go.Figure, filepath: str, include_plotlyjs: str = 'cdn') -> bool:
        """Exporte le graphique en HTML interactif"""
        try:
            fig.write_html(filepath, include_plotlyjs=include_plotlyjs)
            return True
        except Exception as e:
            print(f"Erreur lors de l'export HTML: {e}")
            return False
    
    def export_excel(self, data: pd.DataFrame, fig: go.Figure, filepath: str, 
                    sheet_name: str = 'Données', include_chart: bool = True) -> bool:
        """Exporte les données et le graphique vers Excel"""
        try:
            with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
                # Écrire les données
                data.to_excel(writer, sheet_name=sheet_name, index=False)
                
                if include_chart:
                    # Convertir le graphique en image
                    img_bytes = pio.to_image(fig, format='png', width=800, height=600)
                    img_stream = io.BytesIO(img_bytes)
                    
                    # Ajouter l'image à Excel
                    workbook = writer.book
                    worksheet = writer.sheets[sheet_name]
                    
                    # Créer une nouvelle feuille pour le graphique
                    chart_sheet = workbook.create_sheet('Graphique')
                    img = OpenpyxlImage(img_stream)
                    chart_sheet.add_image(img, 'A1')
            
            return True
        except Exception as e:
            print(f"Erreur lors de l'export Excel: {e}")
            return False
    
    def get_base64_image(self, fig: go.Figure, format: str = 'png', 
                        width: int = 800, height: int = 600) -> str:
        """Convertit le graphique en image base64 pour affichage web"""
        try:
            img_bytes = pio.to_image(fig, format=format, width=width, height=height)
            img_base64 = base64.b64encode(img_bytes).decode('utf-8')
            return f"data:image/{format};base64,{img_base64}"
        except Exception as e:
            print(f"Erreur lors de la conversion base64: {e}")
            return ""
    
    def export_multiple_formats(self, fig: go.Figure, data: pd.DataFrame, 
                               base_filename: str, formats: list = None, 
                               output_dir: str = 'exports') -> Dict[str, bool]:
        """Exporte le graphique dans plusieurs formats"""
        if formats is None:
            formats = ['png', 'html', 'excel']
        
        # Créer le dossier de sortie
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)
        
        results = {}
        
        for format_type in formats:
            try:
                if format_type in ['png', 'jpg', 'jpeg', 'pdf', 'svg']:
                    filepath = output_path / f"{base_filename}.{format_type}"
                    results[format_type] = self.export_image(fig, str(filepath), format_type)
                    
                elif format_type == 'html':
                    filepath = output_path / f"{base_filename}.html"
                    results[format_type] = self.export_html(fig, str(filepath))
                    
                elif format_type == 'excel':
                    filepath = output_path / f"{base_filename}.xlsx"
                    results[format_type] = self.export_excel(data, fig, str(filepath))
                    
                else:
                    results[format_type] = False
                    
            except Exception as e:
                print(f"Erreur pour le format {format_type}: {e}")
                results[format_type] = False
        
        return results
    
    def get_export_summary(self, results: Dict[str, bool], base_filename: str) -> str:
        """Génère un résumé des exports"""
        successful = [fmt for fmt, success in results.items() if success]
        failed = [fmt for fmt, success in results.items() if not success]
        
        summary = f"Export de '{base_filename}':\n"
        
        if successful:
            summary += f"✅ Réussis: {', '.join(successful)}\n"
        
        if failed:
            summary += f"❌ Échoués: {', '.join(failed)}\n"
        
        return summary
