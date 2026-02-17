#!/usr/bin/env python3
"""
Application de téléchargement vidéo utilisant yt-dlp
"""

import sys
import os

# Ajouter le chemin du projet au PYTHONPATH
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.gui.main_window import MainWindow
from src.utils.logger import setup_logger

def main():
    """Point d'entrée principal"""
    
    # Configuration du logger
    logger = setup_logger('main', 'app.log')
    logger.info("Démarrage de l'application")
    
    try:
        # Création et lancement de l'interface
        app = MainWindow()
        app.mainloop()
    except Exception as e:
        logger.error(f"Erreur fatale: {e}", exc_info=True)
        raise

if __name__ == "__main__":
    main()