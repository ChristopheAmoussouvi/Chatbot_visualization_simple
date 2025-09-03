@echo off
echo ============================================
echo   Chatbot de Visualisation de Données
echo ============================================
echo.

echo Vérification de l'installation de Python...
python --version
if %errorlevel% neq 0 (
    echo ERREUR: Python n'est pas installé ou pas dans le PATH
    pause
    exit /b 1
)

echo.
echo Vérification de Streamlit...
python -c \"import streamlit\" 2>nul
if %errorlevel% neq 0 (
    echo Installation de Streamlit...
    pip install streamlit
)

echo.
echo Vérification des dépendances principales...
python -c \"import pandas, numpy, plotly\" 2>nul
if %errorlevel% neq 0 (
    echo Installation des dépendances de base...
    pip install pandas numpy plotly
)

echo.
echo Lancement de l'application...
echo URL: http://localhost:8501
echo.
echo Pour arrêter l'application, appuyez sur Ctrl+C
echo.

streamlit run app.py

pause
