import streamlit as st
import pandas as pd
import json
import os
import csv
import logging
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import tempfile

# Import du gestionnaire KB - méthode Windows compatible
import sys
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Import avec gestion d'erreur
try:
    from src.admin.knowledge_base_manager import KnowledgeBaseManager
except ImportError as e:
    st.error(f"Erreur d'importation du gestionnaire KB: {e}")
    st.error("Vérifiez que les dépendances sont installées: pip install ulid-py yake chromadb")
    st.stop()

def init_kb_manager():
    """Initialise le gestionnaire de base de connaissance"""
    if 'kb_manager' not in st.session_state:
        try:
            st.session_state.kb_manager = KnowledgeBaseManager()
        except Exception as e:
            st.error(f"Erreur lors de l'initialisation du gestionnaire KB: {e}")
            return None
    return st.session_state.kb_manager

def render_statistics(kb_manager):
    """Affiche les statistiques de la base de connaissance"""
    st.header('📊 Statistiques de la Base de Connaissance')
    
    with st.spinner('Chargement des statistiques...'):
        stats = kb_manager.get_statistics()
    
    if not stats or stats.get('total_entries', 0) == 0:
        st.warning('Aucune donnée disponible dans la base de connaissance')
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button('🎲 Ajouter des données d\'exemple'):
                try:
                    count = kb_manager.add_sample_data()
                    st.success(f'{count} données d\'exemple ajoutées !')
                    st.rerun()
                except Exception as e:
                    st.error(f'Erreur lors de l\'ajout des données d\'exemple: {e}')
        
        with col2:
            st.info('💡 Ajoutez des données d\'exemple pour commencer ou importez vos propres données dans l\'onglet Import/Export.')
        return
    
    # Métriques principales
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric('Total Entrées', stats.get('total_entries', 0))
    
    with col2:
        st.metric('Longueur moy. Question', f"{stats.get('avg_question_length', 0):.0f}")
    
    with col3:
        st.metric('Longueur moy. Réponse', f"{stats.get('avg_answer_length', 0):.0f}")
    
    with col4:
        keywords = stats.get('most_common_keywords', [])
        st.metric('Mots-clés uniques', len(keywords))
    
    # Graphiques
    if keywords:
        col1, col2 = st.columns(2)
        
        with col1:
            # Top mots-clés
            if len(keywords) > 0:
                keywords_data = pd.DataFrame(keywords[:10], columns=['Mot-clé', 'Fréquence'])
                fig = px.bar(
                    keywords_data,
                    x='Fréquence',
                    y='Mot-clé',
                    orientation='h',
                    title='Top 10 Mots-clés'
                )
                fig.update_layout(yaxis={'categoryorder': 'total ascending'})
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Distribution temporelle des créations
            creation_dates = stats.get('creation_dates', [])
            if creation_dates:
                try:
                    dates_df = pd.DataFrame({'date': pd.to_datetime(creation_dates)})
                    dates_df['date_only'] = dates_df['date'].dt.date
                    daily_counts = dates_df.groupby('date_only').size().reset_index(name='count')
                    
                    fig = px.line(
                        daily_counts,
                        x='date_only',
                        y='count',
                        title='Ajouts par jour'
                    )
                    st.plotly_chart(fig, use_container_width=True)
                except Exception:
                    st.write("Impossible d'afficher le graphique temporel")

def render_question_list(kb_manager):
    """Affiche la liste des questions"""
    st.header('📋 Liste des Questions')
    
    # Contrôles de filtrage
    col1, col2, col3 = st.columns(3)
    
    with col1:
        search_query = st.text_input('🔍 Rechercher', placeholder='Tapez votre recherche...')
    
    with col2:
        limit = st.selectbox('Nombre d\'éléments', [10, 25, 50, 100], index=1)
    
    with col3:
        if st.button('🔄 Actualiser'):
            st.rerun()
    
    # Récupération des questions
    with st.spinner('Chargement des questions...'):
        if search_query:
            questions = kb_manager.search_similar(search_query, limit)
        else:
            all_questions = kb_manager.get_all_entries()
            questions = all_questions[:limit] if all_questions else []
    
    if not questions:
        st.info('Aucune question trouvée')
        return
    
    # Affichage des questions
    for i, q in enumerate(questions):
        with st.expander(f'❓ {q["question"][:100]}...', expanded=False):
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.write(f'**ID:** {q["id"]}')
                st.write(f'**Question:** {q["question"]}')
                st.write(f'**Réponse:** {q["answer"]}')
                
                # Métadonnées
                metadata = q.get("metadata", {})
                if metadata:
                    st.write("**Métadonnées:**")
                    for key, value in metadata.items():
                        if key not in ['keywords']:
                            st.write(f"  - {key}: {value}")
                
                # Mots-clés
                keywords = metadata.get("keywords", [])
                if keywords:
                    st.write(f'**Mots-clés:** {", ".join(keywords[:5])}')
                
                # Score de similarité (pour les recherches)
                if 'similarity_score' in q and q['similarity_score'] is not None:
                    st.write(f'**Similarité:** {q["similarity_score"]:.2%}')
            
            with col2:
                if st.button('✏️ Modifier', key=f'edit_{q["id"]}'):
                    st.session_state.edit_question_id = q['id']
                    st.session_state.edit_question_data = q
                    st.session_state.show_edit_form = True
                    st.rerun()
                
                if st.button('🗑️ Supprimer', key=f'delete_{q["id"]}'):
                    if kb_manager.delete_entry(q['id']):
                        st.success('Question supprimée !')
                        st.rerun()
                    else:
                        st.error('Erreur lors de la suppression')

def render_add_question_form(kb_manager):
    """Affiche le formulaire d'ajout de question"""
    st.header('➕ Ajouter une Nouvelle Question')
    
    with st.form('add_question_form'):
        question = st.text_area('Question', placeholder='Entrez la question...')
        answer = st.text_area('Réponse', placeholder='Entrez la réponse...')
        
        # Métadonnées optionnelles
        st.subheader('Métadonnées (optionnel)')
        col1, col2 = st.columns(2)
        
        with col1:
            category = st.text_input('Catégorie', placeholder='ex: graphique_barres')
            difficulty = st.selectbox('Difficulté', ['', 'facile', 'moyen', 'difficile'])
        
        with col2:
            chart_type = st.selectbox(
                'Type de Graphique',
                ['', 'histogram', 'line', 'bar', 'scatter', 'pie', 'box']
            )
            custom_field = st.text_input('Champ personnalisé', placeholder='clé:valeur')
        
        submitted = st.form_submit_button('📝 Ajouter Question')
        
        if submitted:
            if not question or not answer:
                st.error('Question et réponse sont obligatoires')
            else:
                try:
                    # Préparer les métadonnées
                    metadata = {}
                    if category:
                        metadata['category'] = category
                    if difficulty:
                        metadata['difficulty'] = difficulty
                    if chart_type:
                        metadata['chart_type'] = chart_type
                    if custom_field and ':' in custom_field:
                        key, value = custom_field.split(':', 1)
                        metadata[key.strip()] = value.strip()
                    
                    # Ajouter la question
                    entry_id = kb_manager.add_qa_pair(question, answer, metadata)
                    st.success(f'Question ajoutée avec succès ! ID: {entry_id}')
                    st.rerun()
                    
                except Exception as e:
                    st.error(f'Erreur lors de l\'ajout: {e}')

def render_edit_question_form(kb_manager, question_id, question_data):
    """Affiche le formulaire de modification de question"""
    st.header('✏️ Modifier la Question')
    
    with st.form('edit_question_form'):
        question = st.text_area(
            'Question', 
            value=question_data['question']
        )
        answer = st.text_area(
            'Réponse', 
            value=question_data['answer']
        )
        
        # Métadonnées
        metadata = question_data.get('metadata', {})
        st.subheader('Métadonnées')
        
        col1, col2 = st.columns(2)
        
        with col1:
            category = st.text_input('Catégorie', value=metadata.get('category', ''))
            difficulty_options = ['', 'facile', 'moyen', 'difficile']
            current_difficulty = metadata.get('difficulty', '')
            difficulty_index = difficulty_options.index(current_difficulty) if current_difficulty in difficulty_options else 0
            difficulty = st.selectbox('Difficulté', difficulty_options, index=difficulty_index)
        
        with col2:
            chart_options = ['', 'histogram', 'line', 'bar', 'scatter', 'pie', 'box']
            current_chart = metadata.get('chart_type', '')
            chart_index = chart_options.index(current_chart) if current_chart in chart_options else 0
            chart_type = st.selectbox('Type de Graphique', chart_options, index=chart_index)
        
        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button('💾 Sauvegarder')
        with col2:
            cancelled = st.form_submit_button('❌ Annuler')
        
        if cancelled:
            st.session_state.show_edit_form = False
            st.rerun()
        
        if submitted:
            try:
                # Préparer les nouvelles métadonnées
                new_metadata = {}
                if category:
                    new_metadata['category'] = category
                if difficulty:
                    new_metadata['difficulty'] = difficulty
                if chart_type:
                    new_metadata['chart_type'] = chart_type
                
                # Mettre à jour la question
                if kb_manager.update_entry(question_id, question, answer, new_metadata):
                    st.success('Question mise à jour avec succès !')
                    st.session_state.show_edit_form = False
                    st.rerun()
                else:
                    st.error('Erreur lors de la mise à jour')
                    
            except Exception as e:
                st.error(f'Erreur lors de la mise à jour: {e}')

def render_import_export(kb_manager):
    """Affiche les options d'import/export"""
    st.header('📁 Import / Export')
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader('📥 Import depuis fichier')
        
        uploaded_file = st.file_uploader(
            'Choisir un fichier CSV/Excel',
            type=['csv', 'xlsx', 'xls'],
            help='Le fichier doit contenir les colonnes: question, answer'
        )
        
        if uploaded_file:
            if st.button('📤 Importer'):
                try:
                    # Sauvegarder temporairement le fichier sur Windows
                    temp_dir = tempfile.gettempdir()
                    temp_path = os.path.join(temp_dir, uploaded_file.name)
                    
                    with open(temp_path, 'wb') as f:
                        f.write(uploaded_file.getvalue())
                    
                    # Importer selon le type de fichier
                    if uploaded_file.name.endswith('.csv'):
                        imported_count, errors = kb_manager.import_from_csv(temp_path)
                    else:
                        imported_count, errors = kb_manager.import_from_excel(temp_path)
                    
                    # Nettoyer le fichier temporaire
                    try:
                        os.unlink(temp_path)
                    except:
                        pass
                    
                    st.success(f'Import terminé ! {imported_count} entrées importées')
                    
                    if errors:
                        st.warning(f'{len(errors)} erreurs rencontrées:')
                        for error in errors[:5]:  # Afficher les 5 premières erreurs
                            st.write(f'- {error}')
                    
                    st.rerun()
                    
                except Exception as e:
                    st.error(f'Erreur lors de l\'import: {e}')
    
    with col2:
        st.subheader('📤 Export vers CSV')
        
        if st.button('💾 Exporter toutes les questions'):
            try:
                # Créer un fichier temporaire Windows
                temp_dir = tempfile.gettempdir()
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f'questions_export_{timestamp}.csv'
                temp_path = os.path.join(temp_dir, filename)
                
                if kb_manager.export_to_csv(temp_path):
                    # Lire le fichier pour le téléchargement
                    with open(temp_path, 'r', encoding='utf-8') as f:
                        csv_data = f.read()
                    
                    st.download_button(
                        label='⬇️ Télécharger CSV',
                        data=csv_data,
                        file_name=filename,
                        mime='text/csv'
                    )
                    
                    st.success('Export réussi !')
                    
                    # Nettoyer
                    try:
                        os.unlink(temp_path)
                    except:
                        pass
                else:
                    st.error('Erreur lors de l\'export')
                    
            except Exception as e:
                st.error(f'Erreur lors de l\'export: {e}')
        
        # Options de gestion
        st.subheader('🗑️ Gestion des données')
        
        if st.button('🎲 Ajouter données d\'exemple'):
            try:
                count = kb_manager.add_sample_data()
                st.success(f'{count} données d\'exemple ajoutées !')
                st.rerun()
            except Exception as e:
                st.error(f'Erreur: {e}')
        
        if st.button('⚠️ Vider toute la base', type='secondary'):
            if st.session_state.get('confirm_clear', False):
                if kb_manager.clear_all_data():
                    st.success('Base de données vidée !')
                    st.session_state.confirm_clear = False
                    st.rerun()
                else:
                    st.error('Erreur lors de la suppression')
            else:
                st.session_state.confirm_clear = True
                st.warning('⚠️ Cliquez à nouveau pour confirmer la suppression complète')

def main():
    st.set_page_config(
        page_title='Administration - Base de Connaissance',
        page_icon='⚙️',
        layout='wide'
    )
    
    st.title('⚙️ Administration - Base de Connaissance')
    st.markdown('*Gestion de la base de connaissance ChromaDB pour les visualisations*')
    
    # Initialiser le gestionnaire KB
    kb_manager = init_kb_manager()
    if kb_manager is None:
        st.error("Impossible d'initialiser le gestionnaire de base de connaissance")
        st.info("Vérifiez l'installation des dépendances: `pip install ulid-py yake chromadb`")
        return
    
    # Initialiser les variables de session
    if 'show_edit_form' not in st.session_state:
        st.session_state.show_edit_form = False
    if 'edit_question_id' not in st.session_state:
        st.session_state.edit_question_id = None
    if 'confirm_clear' not in st.session_state:
        st.session_state.confirm_clear = False
    
    # Menu de navigation
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        '📊 Statistiques',
        '📋 Questions',
        '➕ Ajouter',
        '✏️ Modifier',
        '📁 Import/Export'
    ])
    
    with tab1:
        render_statistics(kb_manager)
    
    with tab2:
        render_question_list(kb_manager)
    
    with tab3:
        render_add_question_form(kb_manager)
    
    with tab4:
        if st.session_state.show_edit_form and st.session_state.edit_question_id:
            question_data = st.session_state.get('edit_question_data', {})
            render_edit_question_form(kb_manager, st.session_state.edit_question_id, question_data)
        else:
            st.info('Sélectionnez une question à modifier dans l\'onglet "Questions"')
    
    with tab5:
        render_import_export(kb_manager)

if __name__ == '__main__':
    main()