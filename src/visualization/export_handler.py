import pandas as pd
import plotly.graph_objects as go
import io
import base64
from pathlib import Path
from typing import Optional
import datetime

class ExportHandler:
    def __init__(self, exports_dir: Path):
        self.exports_dir = exports_dir
        self.exports_dir.mkdir(exist_ok=True)
    
    def export_chart_as_image(self, fig: go.Figure, format: str = 'png', 
                            filename: Optional[str] = None) -> str:
        \"\"\"Exporte le graphique en image\"\"\"
        if not filename:
            timestamp = datetime.datetime.now().strftime(\"%Y%m%d_%H%M%S\")
            filename = f\"chart_{timestamp}.{format}\"
        
        filepath = self.exports_dir / filename
        
        try:
            # Export avec Plotly
            fig.write_image(str(filepath), format=format, width=800, height=600)
        except Exception as e:
            # Fallback en HTML si kaleido n'est pas disponible
            if format == 'png':
                html_path = self.export_chart_as_html(fig, filename.replace('.png', '.html'))
                return f\"Exporté en HTML (kaleido requis pour PNG): {html_path}\"
            raise e
        
        return str(filepath)
    
    def export_chart_as_html(self, fig: go.Figure, filename: Optional[str] = None) -> str:
        \"\"\"Exporte le graphique en HTML interactif\"\"\"
        if not filename:
            timestamp = datetime.datetime.now().strftime(\"%Y%m%d_%H%M%S\")
            filename = f\"chart_{timestamp}.html\"
        
        filepath = self.exports_dir / filename
        
        fig.write_html(str(filepath))
        
        return str(filepath)
    
    def export_data_to_excel(self, data: pd.DataFrame, chart_config: dict,
                           filename: Optional[str] = None) -> str:
        \"\"\"Exporte les données utilisées pour le graphique en Excel\"\"\"
        if not filename:
            timestamp = datetime.datetime.now().strftime(\"%Y%m%d_%H%M%S\")
            filename = f\"data_{timestamp}.xlsx\"
        
        filepath = self.exports_dir / filename
        
        with pd.ExcelWriter(str(filepath), engine='openpyxl') as writer:
            # Données principales
            data.to_excel(writer, sheet_name='Données', index=False)
            
            # Configuration du graphique
            config_df = pd.DataFrame([chart_config])
            config_df.to_excel(writer, sheet_name='Configuration', index=False)
            
            # Statistiques descriptives si données numériques
            numeric_data = data.select_dtypes(include=['number'])
            if not numeric_data.empty:
                stats = numeric_data.describe()
                stats.to_excel(writer, sheet_name='Statistiques')
        
        return str(filepath)
    
    def get_chart_as_base64(self, fig: go.Figure, format: str = 'png') -> str:
        \"\"\"Convertit le graphique en base64 pour affichage web\"\"\"
        try:
            img_bytes = fig.to_image(format=format, width=800, height=600)
            img_base64 = base64.b64encode(img_bytes).decode('utf-8')
            return f\"data:image/{format};base64,{img_base64}\"
        except:
            # Fallback: retourner le HTML du graphique
            return fig.to_html()
