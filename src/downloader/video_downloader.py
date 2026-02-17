import yt_dlp
import threading
from pathlib import Path
from typing import Optional, Callable, Dict, Any
from datetime import datetime
from src.utils.logger import setup_logger

class DownloadProgressHook:
    """Hook pour suivre la progression du téléchargement"""
    
    def __init__(self, progress_callback: Optional[Callable] = None):
        self.progress_callback = progress_callback
        self.last_percent = 0
    
    def __call__(self, d):
        if d['status'] == 'downloading':
            if 'total_bytes' in d:
                percent = d['downloaded_bytes'] / d['total_bytes'] * 100
            elif 'total_bytes_estimate' in d:
                percent = d['downloaded_bytes'] / d['total_bytes_estimate'] * 100
            else:
                percent = 0
            
            # Appeler le callback seulement si le pourcentage a changé
            if int(percent) != self.last_percent and self.progress_callback:
                self.last_percent = int(percent)
                self.progress_callback({
                    'percent': percent,
                    'speed': d.get('speed', 0),
                    'eta': d.get('eta', 0),
                    'filename': d.get('filename', '')
                })
        
        elif d['status'] == 'finished' and self.progress_callback:
            self.progress_callback({'status': 'finished', 'filename': d.get('filename', '')})

class VideoDownloader:
    """Gestionnaire de téléchargement vidéo"""
    
    def __init__(self, download_path: str = "downloads", config: Optional[Dict] = None):
        self.download_path = Path(download_path)
        self.download_path.mkdir(exist_ok=True)
        self.config = config or {}
        self.logger = setup_logger('downloader', 'downloader.log')
        self.is_downloading = False
        self.current_download = None
    
    def _get_ydl_opts(self, format_spec: str, progress_hook: Optional[Callable] = None) -> Dict:
        """Prépare les options pour yt-dlp"""
        opts = {
            'format': format_spec,
            'outtmpl': str(self.download_path / '%(title)s.%(ext)s'),
            'ignoreerrors': True,
            'no_warnings': True,
            'quiet': True,
            'no_color': True,
        }
        
        # Ajouter les options de configuration
        if self.config.get('proxy'):
            opts['proxy'] = self.config['proxy']
        
        if self.config.get('cookies_file'):
            opts['cookiefile'] = self.config['cookies_file']
        
        if self.config.get('ffmpeg_location'):
            opts['ffmpeg_location'] = self.config['ffmpeg_location']
        
        # Configuration spécifique pour l'audio
        if format_spec == 'mp3':
            opts.update({
                'format': 'bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
                'postprocessor_args': ['-ar', '44100'],
                'prefer_ffmpeg': True,
            })
        
        # Ajouter le hook de progression
        if progress_hook:
            opts['progress_hooks'] = [progress_hook]
        
        return opts
    
    def get_video_info(self, url: str) -> Optional[Dict]:
        """Récupère les informations d'une vidéo"""
        try:
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
                'extract_flat': True,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                if info:
                    return {
                        'title': info.get('title', 'Sans titre'),
                        'duration': info.get('duration', 0),
                        'uploader': info.get('uploader', 'Inconnu'),
                        'views': info.get('view_count', 0),
                        'description': info.get('description', ''),
                        'thumbnail': info.get('thumbnail', ''),
                        'formats': info.get('formats', []),
                        'url': url
                    }
        except Exception as e:
            self.logger.error(f"Erreur lors de la récupération des infos: {e}")
            return None
    
    def download(self, url: str, format_spec: str = 'best', 
                 progress_callback: Optional[Callable] = None,
                 complete_callback: Optional[Callable] = None) -> bool:
        """Télécharge une vidéo"""
        
        def download_thread():
            self.is_downloading = True
            try:
                progress_hook = DownloadProgressHook(progress_callback)
                ydl_opts = self._get_ydl_opts(format_spec, progress_hook)
                
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    self.logger.info(f"Début du téléchargement: {url}")
                    ydl.download([url])
                    
                if complete_callback:
                    complete_callback(True, "Téléchargement terminé!")
                    
            except Exception as e:
                self.logger.error(f"Erreur de téléchargement: {e}")
                if complete_callback:
                    complete_callback(False, f"Erreur: {str(e)}")
            finally:
                self.is_downloading = False
        
        # Lancer le téléchargement dans un thread séparé
        thread = threading.Thread(target=download_thread)
        thread.daemon = True
        thread.start()
        self.current_download = thread
        
        return True
    
    def cancel_download(self):
        """Annule le téléchargement en cours"""
        # Note: yt-dlp ne supporte pas l'annulation proprement
        # On peut juste marquer l'état et espérer que ça s'arrête
        self.is_downloading = False
        self.logger.info("Tentative d'annulation du téléchargement")