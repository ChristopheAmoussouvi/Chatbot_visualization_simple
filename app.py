import streamlit as st
import pandas as pd
import numpy as np
from pathlib import Path
import sys
import os

# Ajouter le dossier src au path
current_dir = Path(__file__).parent
sys.path.append(str(current_dir / "src"))
sys.path.append(str(current_dir))

try:
    from src.chat.chatbot import VisualizationChatbot
    from config.settings import PAGE_TITLE, PAGE_ICON
except ImportError as e:
    st.error(f"Erreur d'importation: {e}")
    st.info("Veuillez vérifier que tous les modules sont installés correctement")
    st.stop()

# Configuration de la page
st.set_page_config(
    page_title=PAGE_TITLE,
    page_icon=PAGE_ICON,
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialisation du chatbot
@st.cache_resource
def initialize_chatbot():
    try:
        return VisualizationChatbot()
    except Exception as e:
        st.error(f"Erreur lors de l'initialisation du chatbot: {e}")
        return None

def create_sample_data():
    """Crée des données d'exemple pour la démonstration"""
    np.random.seed(42)
    dates = pd.date_range('2023-01-01', '2023-12-31', freq='D')
    n_records = len(dates)
    
    sample_data = pd.DataFrame({
        'date': dates,
        'ventes': np.random.normal(1000, 200, n_records) + np.sin(np.arange(n_records) * 2 * np.pi / 365) * 100,
        'region': np.random.choice(['Nord', 'Sud', 'Est', 'Ouest'], n_records),
        'categorie': np.random.choice(['A', 'B', 'C'], n_records),
        'prix': np.random.uniform(10, 100, n_records),
        'quantite': np.random.poisson(5, n_records),
        'revenus': np.random.normal(5000, 1000, n_records),
        'couts': np.random.normal(3000, 500, n_records)
    })
    
    # Ajouter quelques corrélations
    sample_data['benefices'] = sample_data['revenus'] - sample_data['couts']
    sample_data['ventes'] = np.abs(sample_data['ventes'])
    sample_data['prix'] = np.abs(sample_data['prix'])
    
    return sample_data

def main():
    st.title("🤖 Chatbot de Visualisation de Données")
    st.markdown("*Créez des visualisations en langage naturel avec intelligence artificielle*")
    
    # Initialiser le chatbot
    chatbot = initialize_chatbot()
    if chatbot is None:
        st.error("Impossible d'initialiser le chatbot")
        return
    
    # Initialisation des variables de session
    if 'chat_history' not in st.session_state:
        st.session_state['chat_history'] = []
    if 'current_suggestions' not in st.session_state:
        st.session_state['current_suggestions'] = []
    if 'show_suggestions' not in st.session_state:
        st.session_state['show_suggestions'] = False
    
    # Sidebar pour le chargement de données
    with st.sidebar:
        st.header("📁 Chargement des données")
        
        uploaded_file = st.file_uploader(
            "Choisir un fichier",
            type=['csv', 'xlsx', 'xls'],
            help="Formats supportés: CSV, Excel"
        )
        
        if uploaded_file is not None:
            try:
                # Charger les données
                if uploaded_file.name.endswith('.csv'):
                    data = pd.read_csv(uploaded_file)
                else:
                    data = pd.read_excel(uploaded_file)
                
                # Charger dans le chatbot
                summary = chatbot.load_data(data)
                st.success("✅ Fichier chargé !")
                
                # Afficher un aperçu
                with st.expander("👁️ Aperçu des données"):
                    st.dataframe(data.head())
                
                # Stocker les données dans la session
                st.session_state['data'] = data
                st.session_state['data_loaded'] = True
                
            except Exception as e:
                st.error(f"❌ Erreur lors du chargement: {str(e)}")
                st.session_state['data_loaded'] = False
        
        # Bouton pour les données d'exemple
        if st.button("🎲 Utiliser des données d'exemple"):
            try:
                sample_data = create_sample_data()
                summary = chatbot.load_data(sample_data)
                st.session_state['data'] = sample_data
                st.session_state['data_loaded'] = True
                st.success("🎲 Données d'exemple chargées !")
                st.rerun()
            except Exception as e:
                st.error(f"Erreur lors de la création des données d'exemple: {e}")
        
        # Options d'export
        st.header("📤 Export")
        export_format = st.selectbox(
            "Format d'export",
            ['png', 'jpg', 'svg', 'pdf', 'html'],
            help="Format pour exporter les graphiques"
        )
        
        # Historique
        if st.button("🗑️ Effacer l'historique"):
            chatbot.clear_conversation()
            if 'chat_history' in st.session_state:
                del st.session_state['chat_history']
            if 'current_suggestions' in st.session_state:
                del st.session_state['current_suggestions']
            st.session_state['show_suggestions'] = False
            st.success("Historique effacé !")
    
    # Interface principale
    if 'data_loaded' not in st.session_state or not st.session_state['data_loaded']:
        st.info("👆 Veuillez charger un fichier de données dans la barre latérale pour commencer.")
        
        # Exemples de requêtes
        st.header("💡 Exemples de requêtes")
        examples = [
            "Montre-moi un histogramme des ventes",
            "Évolution temporelle des revenus", 
            "Comparaison des ventes par région",
            "Relation entre prix et quantité",
            "Répartition par catégorie",
            "Distribution des bénéfices"
        ]
        
        for example in examples:
            st.code(example)
        
        return
    
    # Interface de chat avec formulaire
    st.header("💬 Chat")
    
    # Formulaire pour l'input utilisateur
    with st.form("chat_form", clear_on_submit=True):
        user_input = st.text_input(
            "Demandez une visualisation :",
            placeholder="Ex: Montre-moi un histogramme des ventes"
        )
        
        send_button = st.form_submit_button("📤 Envoyer", type="primary")
        
        # Traitement de la requête
        if send_button and user_input:
            # Ajouter à l'historique
            st.session_state['chat_history'].append({
                'type': 'user',
                'content': user_input,
                'timestamp': pd.Timestamp.now()
            })
            
            # Traiter la requête
            with st.spinner("🤔 Analyse de votre demande..."):
                try:
                    result = chatbot.process_query(user_input)
                    
                    if 'error' in result:
                        st.error(result['error'])
                        st.session_state['show_suggestions'] = False
                    else:
                        # Stocker les suggestions dans la session
                        st.session_state['current_suggestions'] = result['suggestions']
                        st.session_state['show_suggestions'] = True
                        st.session_state['user_query'] = user_input
                        
                except Exception as e:
                    st.error(f"Erreur lors du traitement: {e}")
                    st.session_state['show_suggestions'] = False
    
    # Afficher les suggestions (en dehors du formulaire)
    if st.session_state['show_suggestions'] and st.session_state['current_suggestions']:
        st.subheader("💡 Suggestions de visualisations")
        
        suggestions = st.session_state['current_suggestions']
        
        for i, suggestion in enumerate(suggestions):
            with st.expander(
                f"🏆 #{suggestion['rank']} - {suggestion['chart_info'].get('name', suggestion['chart_type'])} "
                f"(Confiance: {suggestion['confidence']:.1%})",
                expanded=(i == 0)  # Premier élément ouvert par défaut
            ):
                st.write(f"**Description:** {suggestion['description']}")
                st.write(f"**Type:** {suggestion['chart_info'].get('description', 'N/A')}")
                
                # Configuration
                with st.expander("⚙️ Configuration"):
                    st.json(suggestion['config'])
                
                # Bouton pour générer (maintenant en dehors du formulaire)
                if suggestion['can_generate']:
                    if st.button(f"📊 Générer ce graphique", key=f"gen_{i}"):
                        with st.spinner("🎨 Génération du graphique..."):
                            try:
                                chart_result = chatbot.generate_chart(
                                    suggestion['chart_type'], 
                                    suggestion['config']
                                )
                                
                                if 'error' in chart_result:
                                    st.error(chart_result['error'])
                                else:
                                    # Stocker le graphique dans la session
                                    st.session_state[f'chart_{i}'] = chart_result['figure']
                                    st.session_state[f'show_chart_{i}'] = True
                                    
                            except Exception as e:
                                st.error(f"Erreur lors de la génération: {e}")
                
                # Afficher le graphique s'il existe
                if st.session_state.get(f'show_chart_{i}', False):
                    fig = st.session_state.get(f'chart_{i}')
                    if fig:
                        st.plotly_chart(fig, use_container_width=True)
                        
                        # Boutons d'export
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            if st.button("💾 Exporter image", key=f"img_{i}"):
                                try:
                                    filepath = chatbot.export_chart(fig, export_format)
                                    st.success(f"✅ Exporté: {filepath}")
                                except Exception as e:
                                    st.error(f"Erreur d'export: {e}")
                        
                        with col2:
                            if st.button("📊 Exporter HTML", key=f"html_{i}"):
                                try:
                                    filepath = chatbot.export_chart(fig, 'html')
                                    st.success(f"✅ Exporté: {filepath}")
                                except Exception as e:
                                    st.error(f"Erreur d'export: {e}")
                        
                        with col3:
                            if st.button("📋 Exporter Excel", key=f"excel_{i}"):
                                st.warning("Fonction Excel en cours de développement")
                
                if not suggestion['can_generate']:
                    st.warning("⚠️ Configuration incomplète - impossible de générer")
    
    # Afficher l'historique
    if st.session_state['chat_history']:
        st.header("📝 Historique de conversation")
        
        for i, message in enumerate(reversed(st.session_state['chat_history'][-10:])):  # 10 derniers messages
            if message['type'] == 'user':
                with st.chat_message("user"):
                    st.write(message['content'])
                    st.caption(f"🕐 {message['timestamp'].strftime('%H:%M:%S')}")

if __name__ == "__main__":
    main()
