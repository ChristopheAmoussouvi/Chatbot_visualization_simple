"""
Gestionnaire de base de connaissance pour le chatbot de visualisation
"""

import os
import csv
import json
import logging
import pandas as pd
from datetime import datetime
from typing import List, Dict, Optional, Tuple, Any
import ulid
import yake
import chromadb
from chromadb.config import Settings

class KnowledgeBaseManager:
    """Gestionnaire de la base de connaissance ChromaDB"""
    
    def __init__(self, persist_directory: str = "data/chromadb"):
        """
        Initialise le gestionnaire de base de connaissance
        
        Args:
            persist_directory: Répertoire de persistance ChromaDB
        """
        self.persist_directory = persist_directory
        self.collection_name = "visualization_knowledge"
        
        # Configuration du logging
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
        # Initialiser ChromaDB
        self._init_chromadb()
        
        # Initialiser YAKE pour l'extraction de mots-clés
        self.kw_extractor = yake.KeywordExtractor(
            lan="fr",
            n=3,
            dedupLim=0.9,
            top=10
        )
    
    def _init_chromadb(self):
        """Initialise la connexion ChromaDB"""
        try:
            # Créer le répertoire s'il n'existe pas
            os.makedirs(self.persist_directory, exist_ok=True)
            
            # Initialiser le client ChromaDB
            self.client = chromadb.PersistentClient(
                path=self.persist_directory,
                settings=Settings(
                    anonymized_telemetry=False,
                    allow_reset=True
                )
            )
            
            # Obtenir ou créer la collection
            try:
                self.collection = self.client.get_collection(self.collection_name)
                self.logger.info(f"Collection '{self.collection_name}' chargée")
            except Exception as collection_error:
                # La collection n'existe pas ou autre erreur, la créer
                self.logger.warning(f"Collection '{self.collection_name}' non trouvée ou erreur: {collection_error}")
                try:
                    self.collection = self.client.create_collection(
                        name=self.collection_name,
                        metadata={"description": "Base de connaissance pour visualisations"}
                    )
                    self.logger.info(f"Collection '{self.collection_name}' créée")
                except Exception as create_error:
                    self.logger.error(f"Erreur lors de la création de la collection: {create_error}")
                    raise
                
        except Exception as e:
            self.logger.error(f"Erreur lors de l'initialisation de ChromaDB: {e}")
            raise
    
    def _extract_keywords(self, text: str) -> List[str]:
        """
        Extrait les mots-clés d'un texte avec YAKE
        
        Args:
            text: Texte d'entrée
            
        Returns:
            Liste des mots-clés extraits
        """
        try:
            keywords = self.kw_extractor.extract_keywords(text)
            return [kw[1] for kw in keywords[:5]]  # Top 5 mots-clés
        except Exception as e:
            self.logger.warning(f"Erreur extraction mots-clés: {e}")
            return []
    
    def add_qa_pair(self, question: str, answer: str, metadata: Optional[Dict] = None) -> str:
        """
        Ajoute une paire question-réponse à la base de connaissance
        
        Args:
            question: Question de l'utilisateur
            answer: Réponse correspondante
            metadata: Métadonnées optionnelles
            
        Returns:
            ID ULID de l'entrée créée
        """
        try:
            # Générer un ID ULID unique
            entry_id = str(ulid.new())
            
            # Préparer les métadonnées
            if metadata is None:
                metadata = {}
            
            # Ajouter les métadonnées automatiques
            metadata.update({
                "created_at": datetime.now().isoformat(),
                "keywords": self._extract_keywords(question),
                "question_length": len(question),
                "answer_length": len(answer)
            })
            
            # Préparer le document
            document = f"Question: {question}\nRéponse: {answer}"
            
            # Ajouter à ChromaDB
            self.collection.add(
                documents=[document],
                metadatas=[metadata],
                ids=[entry_id]
            )
            
            self.logger.info(f"Paire Q-R ajoutée avec ID: {entry_id}")
            return entry_id
            
        except Exception as e:
            self.logger.error(f"Erreur lors de l'ajout de la paire Q-R: {e}")
            raise
    
    def search_similar(self, query: str, n_results: int = 5) -> List[Dict]:
        """
        Recherche des questions similaires dans la base de connaissance
        
        Args:
            query: Requête de recherche
            n_results: Nombre de résultats à retourner
            
        Returns:
            Liste des résultats similaires
        """
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results,
                include=["documents", "metadatas", "distances"]
            )
            
            # Formater les résultats
            formatted_results = []
            if results['ids'] and results['ids'][0] and results['documents'] and results['metadatas']:
                for i, doc_id in enumerate(results['ids'][0]):
                    document = results['documents'][0][i]
                    metadata = results['metadatas'][0][i]
                    distance = results['distances'][0][i] if results['distances'] and results['distances'][0] else None
                    
                    # Parser la question et la réponse
                    parts = document.split('\nRéponse: ')
                    question = parts[0].replace('Question: ', '')
                    answer = parts[1] if len(parts) > 1 else ""
                    
                    formatted_results.append({
                        'id': doc_id,
                        'question': question,
                        'answer': answer,
                        'metadata': metadata,
                        'similarity_score': 1 - distance if distance else None
                    })
            
            return formatted_results
            
        except Exception as e:
            self.logger.error(f"Erreur lors de la recherche: {e}")
            return []
    
    def get_all_entries(self) -> List[Dict]:
        """
        Récupère toutes les entrées de la base de connaissance
        
        Returns:
            Liste de toutes les entrées
        """
        try:
            # Obtenir toutes les entrées
            results = self.collection.get(
                include=["documents", "metadatas"]
            )
            
            # Formater les résultats
            formatted_results = []
            if results['ids'] and results['documents'] and results['metadatas']:
                for i, doc_id in enumerate(results['ids']):
                    document = results['documents'][i]
                    metadata = results['metadatas'][i]
                    
                    # Parser la question et la réponse
                    parts = document.split('\nRéponse: ')
                    question = parts[0].replace('Question: ', '')
                    answer = parts[1] if len(parts) > 1 else ""
                    
                    formatted_results.append({
                        'id': doc_id,
                        'question': question,
                        'answer': answer,
                        'metadata': metadata
                    })
            
            return formatted_results
            
        except Exception as e:
            self.logger.error(f"Erreur lors de la récupération des entrées: {e}")
            return []
    
    def update_entry(self, entry_id: str, question: Optional[str] = None, answer: Optional[str] = None, 
                    metadata: Optional[Dict] = None) -> bool:
        """
        Met à jour une entrée existante
        
        Args:
            entry_id: ID de l'entrée à mettre à jour
            question: Nouvelle question (optionnel)
            answer: Nouvelle réponse (optionnel)
            metadata: Nouvelles métadonnées (optionnel)
            
        Returns:
            True si la mise à jour a réussi, False sinon
        """
        try:
            # Récupérer l'entrée existante
            existing = self.collection.get(ids=[entry_id], include=["documents", "metadatas"])
            
            if not existing or not existing['ids'] or not existing['documents'] or not existing['metadatas']:
                self.logger.warning(f"Entrée {entry_id} non trouvée")
                return False
            
            # Parser l'entrée existante
            document = existing['documents'][0]
            existing_metadata = existing['metadatas'][0]
            
            parts = document.split('\nRéponse: ')
            current_question = parts[0].replace('Question: ', '')
            current_answer = parts[1] if len(parts) > 1 else ""
            
            # Utiliser les nouvelles valeurs ou garder les anciennes
            new_question = question if question is not None else current_question
            new_answer = answer if answer is not None else current_answer
            
            # Mettre à jour les métadonnées
            # Ensure existing_metadata is a proper dict
            if not isinstance(existing_metadata, dict):
                existing_metadata = dict(existing_metadata) if existing_metadata else {}
            else:
                existing_metadata = dict(existing_metadata)  # Convert to dict to ensure proper type
            
            if metadata is not None:
                existing_metadata.update(metadata)
            
            # Ajouter les métadonnées automatiques
            automatic_metadata = {
                "updated_at": datetime.now().isoformat(),
                "keywords": self._extract_keywords(new_question),
                "question_length": len(new_question),
                "answer_length": len(new_answer)
            }
            existing_metadata.update(automatic_metadata)
            
            # Supprimer l'ancienne entrée
            self.collection.delete(ids=[entry_id])
            
            # Ajouter la nouvelle version
            new_document = f"Question: {new_question}\nRéponse: {new_answer}"
            self.collection.add(
                documents=[new_document],
                metadatas=[existing_metadata],
                ids=[entry_id]
            )
            
            self.logger.info(f"Entrée {entry_id} mise à jour")
            return True
            
        except Exception as e:
            self.logger.error(f"Erreur lors de la mise à jour de l'entrée {entry_id}: {e}")
            return False
    
    def delete_entry(self, entry_id: str) -> bool:
        """
        Supprime une entrée de la base de connaissance
        
        Args:
            entry_id: ID de l'entrée à supprimer
            
        Returns:
            True si la suppression a réussi, False sinon
        """
        try:
            self.collection.delete(ids=[entry_id])
            self.logger.info(f"Entrée {entry_id} supprimée")
            return True
            
        except Exception as e:
            self.logger.error(f"Erreur lors de la suppression de l'entrée {entry_id}: {e}")
            return False
    
    def get_statistics(self) -> Dict:
        """
        Obtient les statistiques de la base de connaissance
        
        Returns:
            Dictionnaire contenant les statistiques
        """
        try:
            # Obtenir toutes les entrées pour calculer les statistiques
            all_entries = self.get_all_entries()
            
            if not all_entries:
                return {
                    "total_entries": 0,
                    "avg_question_length": 0,
                    "avg_answer_length": 0,
                    "most_common_keywords": [],
                    "creation_dates": []
                }
            
            # Calculer les statistiques
            total_entries = len(all_entries)
            avg_question_length = sum(len(entry['question']) for entry in all_entries) / total_entries
            avg_answer_length = sum(len(entry['answer']) for entry in all_entries) / total_entries
            
            # Collecter tous les mots-clés
            all_keywords = []
            creation_dates = []
            
            for entry in all_entries:
                metadata = entry.get('metadata', {})
                keywords = metadata.get('keywords', [])
                all_keywords.extend(keywords)
                
                created_at = metadata.get('created_at')
                if created_at:
                    creation_dates.append(created_at)
            
            # Compter les mots-clés les plus fréquents
            keyword_counts = {}
            for keyword in all_keywords:
                keyword_counts[keyword] = keyword_counts.get(keyword, 0) + 1
            
            most_common_keywords = sorted(keyword_counts.items(), key=lambda x: x[1], reverse=True)[:10]
            
            return {
                "total_entries": total_entries,
                "avg_question_length": round(avg_question_length, 2),
                "avg_answer_length": round(avg_answer_length, 2),
                "most_common_keywords": most_common_keywords,
                "creation_dates": creation_dates
            }
            
        except Exception as e:
            self.logger.error(f"Erreur lors du calcul des statistiques: {e}")
            return {}
    
    def import_from_csv(self, csv_file_path: str) -> Tuple[int, List[str]]:
        """
        Importe des données depuis un fichier CSV
        
        Args:
            csv_file_path: Chemin vers le fichier CSV
            
        Returns:
            Tuple (nombre d'entrées importées, liste des erreurs)
        """
        imported_count = 0
        errors = []
        
        try:
            with open(csv_file_path, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                
                for row_num, row in enumerate(reader, 1):
                    try:
                        question = row.get('question', '').strip()
                        answer = row.get('answer', '').strip()
                        
                        if not question or not answer:
                            errors.append(f"Ligne {row_num}: Question ou réponse manquante")
                            continue
                        
                        # Préparer les métadonnées depuis les colonnes supplémentaires
                        metadata = {}
                        for key, value in row.items():
                            if key not in ['question', 'answer'] and value:
                                metadata[key] = value
                        
                        # Ajouter l'entrée
                        self.add_qa_pair(question, answer, metadata)
                        imported_count += 1
                        
                    except Exception as e:
                        errors.append(f"Ligne {row_num}: {str(e)}")
            
            self.logger.info(f"Importation terminée: {imported_count} entrées importées")
            
        except Exception as e:
            errors.append(f"Erreur de lecture du fichier: {str(e)}")
        
        return imported_count, errors
    
    def _process_excel_row(self, row, index, df_columns) -> Tuple[bool, Optional[str], Dict]:
        """
        Traite une ligne du fichier Excel

        Args:
            row: Ligne pandas
            index: Index de la ligne (peut être int, str, etc.)
            df_columns: Colonnes du DataFrame

        Returns:
            Tuple (succès, erreur, métadonnées)
        """
        try:
            question = str(row.get('question', '')).strip()
            answer = str(row.get('answer', '')).strip()

            if not question or not answer or question == 'nan' or answer == 'nan':
                return False, f"Ligne {index + 1}: Question ou réponse manquante", {}

            # Préparer les métadonnées depuis les colonnes supplémentaires
            metadata = {}
            for column in df_columns:
                if column not in ['question', 'answer']:
                    value = row.get(column)
                    if pd.notna(value):
                        metadata[column] = str(value)

            return True, None, {"question": question, "answer": answer, "metadata": metadata}

        except Exception as e:
            return False, f"Ligne {index}: {str(e)}", {}

    def import_from_excel(self, excel_file_path: str, sheet_name: Optional[str] = None) -> Tuple[int, List[str]]:
        """
        Importe des données depuis un fichier Excel
        
        Args:
            excel_file_path: Chemin vers le fichier Excel
            sheet_name: Nom de la feuille (optionnel)
            
        Returns:
            Tuple (nombre d'entrées importées, liste des erreurs)
        """
        imported_count = 0
        errors = []
        
        try:
            # Lire le fichier Excel
            df = pd.read_excel(excel_file_path, sheet_name=sheet_name)
            
            # Si sheet_name est None, pd.read_excel retourne un dict de DataFrames
            # On prend la première feuille disponible
            if isinstance(df, dict):
                df = next(iter(df.values()))
            
            for index, row in df.iterrows():
                success, error, data = self._process_excel_row(row, index, df.columns)
                
                if not success:
                    errors.append(error)
                    continue
                
                try:
                    # Ajouter l'entrée
                    self.add_qa_pair(data["question"], data["answer"], data["metadata"])
                    imported_count += 1
                except Exception as e:
                    errors.append(f"Ligne {index + 1}: {str(e)}")
            
            self.logger.info(f"Importation Excel terminée: {imported_count} entrées importées")
            
        except Exception as e:
            errors.append(f"Erreur de lecture du fichier Excel: {str(e)}")
        
        return imported_count, errors
    
    def export_to_csv(self, csv_file_path: str) -> bool:
        """
        Exporte toutes les données vers un fichier CSV
        
        Args:
            csv_file_path: Chemin vers le fichier CSV de sortie
            
        Returns:
            True si l'export a réussi, False sinon
        """
        try:
            all_entries = self.get_all_entries()
            
            if not all_entries:
                self.logger.warning("Aucune entrée à exporter")
                return False
            
            # Préparer les données pour l'export
            export_data = []
            for entry in all_entries:
                row = {
                    'id': entry['id'],
                    'question': entry['question'],
                    'answer': entry['answer']
                }
                
                # Ajouter les métadonnées
                metadata = entry.get('metadata', {})
                for key, value in metadata.items():
                    if key not in ['keywords']:  # Exclure les listes
                        row[f'metadata_{key}'] = value
                    else:
                        row[f'metadata_{key}'] = ', '.join(value) if isinstance(value, list) else str(value)
                
                export_data.append(row)
            
            # Écrire le fichier CSV
            with open(csv_file_path, 'w', newline='', encoding='utf-8') as file:
                if export_data:
                    fieldnames = export_data[0].keys()
                    writer = csv.DictWriter(file, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(export_data)
            
            self.logger.info(f"Export CSV réussi: {len(all_entries)} entrées exportées vers {csv_file_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Erreur lors de l'export CSV: {e}")
            return False
    
    def clear_all_data(self) -> bool:
        """
        Supprime toutes les données de la base de connaissance

        Returns:
            True si la suppression a réussi, False sinon
        """
        try:
            # Supprimer la collection existante
            self.client.delete_collection(self.collection_name)

            # Recréer une collection vide
            self.collection = self.client.create_collection(
                name=self.collection_name,
                metadata={"description": "Base de connaissance pour visualisations"}
            )

            self.logger.info("Toutes les données ont été supprimées")
            return True

        except Exception as e:
            self.logger.error(f"Erreur lors de la suppression des données: {e}")
            return False

    def clear_chromadb_data(self) -> bool:
        """
        Supprime complètement les données ChromaDB sur le disque et recréer

        Returns:
            True si le nettoyage a réussi, False sinon
        """
        try:
            import shutil
            # Supprimer tout le répertoire ChromaDB
            if os.path.exists(self.persist_directory):
                shutil.rmtree(self.persist_directory)
                self.logger.info(f"Répertoire ChromaDB supprimé: {self.persist_directory}")

            # Recréer le répertoire
            os.makedirs(self.persist_directory, exist_ok=True)

            # Réinitialiser ChromaDB
            self._init_chromadb()

            self.logger.info("Données ChromaDB nettoyées et réinitialisée")
            return True

        except Exception as e:
            self.logger.error(f"Erreur lors du nettoyage complet des données ChromaDB: {e}")
            return False

    def add_sample_data(self) -> int:
        """
        Ajoute des données d'exemple à la base de connaissance
        
        Returns:
            Nombre d'entrées ajoutées
        """
        sample_data = [
            {
                "question": "Comment créer un graphique en barres des ventes par région ?",
                "answer": "Pour créer un graphique en barres des ventes par région, sélectionnez la colonne 'région' pour l'axe X et 'ventes' pour l'axe Y, puis choisissez le type de graphique 'Barres'.",
                "metadata": {"category": "graphique_barres", "difficulty": "facile"}
            },
            {
                "question": "Comment afficher l'évolution des ventes dans le temps ?",
                "answer": "Pour afficher l'évolution des ventes dans le temps, utilisez un graphique linéaire avec la date en axe X et les ventes en axe Y.",
                "metadata": {"category": "graphique_ligne", "difficulty": "facile"}
            },
            {
                "question": "Comment créer un diagramme en secteurs des parts de marché ?",
                "answer": "Pour créer un diagramme en secteurs, sélectionnez la colonne des catégories et leurs valeurs correspondantes, puis choisissez le type 'Camembert'.",
                "metadata": {"category": "graphique_secteurs", "difficulty": "moyen"}
            },
            {
                "question": "Comment analyser la corrélation entre deux variables ?",
                "answer": "Pour analyser la corrélation, utilisez un nuage de points (scatter plot) avec les deux variables sur les axes X et Y.",
                "metadata": {"category": "analyse_correlation", "difficulty": "moyen"}
            },
            {
                "question": "Comment filtrer les données avant la visualisation ?",
                "answer": "Vous pouvez filtrer les données en utilisant les options de filtre disponibles dans la sidebar avant de générer le graphique.",
                "metadata": {"category": "filtrage_donnees", "difficulty": "facile"}
            }
        ]
        
        added_count = 0
        for data in sample_data:
            try:
                self.add_qa_pair(
                    question=data["question"],
                    answer=data["answer"],
                    metadata=data["metadata"]
                )
                added_count += 1
            except Exception as e:
                self.logger.error(f"Erreur lors de l'ajout de données d'exemple: {e}")
        
        self.logger.info(f"{added_count} données d'exemple ajoutées")
        return added_count
