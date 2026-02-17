from dataclasses import dataclass
from typing import List, Dict

@dataclass
class VideoFormat:
    """Représente un format vidéo disponible"""
    format_id: str
    extension: str
    resolution: str
    filesize: int
    note: str
    
    @property
    def filesize_mb(self) -> float:
        """Taille du fichier en MB"""
        return self.filesize / (1024 * 1024) if self.filesize else 0
    
    def __str__(self) -> str:
        size = f"{self.filesize_mb:.1f} MB" if self.filesize else "Taille inconnue"
        return f"{self.resolution} - {self.extension} ({size})"

class FormatManager:
    """Gestionnaire des formats de téléchargement"""
    
    QUALITY_OPTIONS = {
        "best": "Meilleure qualité",
        "bestvideo+bestaudio": "Meilleure qualité (séparé)",
        "worst": "Basse qualité",
        "bestaudio": "Audio seulement",
        "mp3": "MP3 (audio)",
        "custom": "Format personnalisé"
    }
    
    @staticmethod
    def get_available_formats(info_dict: Dict) -> List[VideoFormat]:
        """Extrait les formats disponibles des informations vidéo"""
        formats = []
        
        if 'formats' in info_dict:
            for fmt in info_dict['formats']:
                format_id = fmt.get('format_id', 'unknown')
                extension = fmt.get('ext', 'unknown')
                resolution = fmt.get('resolution', 'N/A')
                filesize = fmt.get('filesize', 0) or fmt.get('filesize_approx', 0)
                note = fmt.get('format_note', '')
                
                # Filtrer les formats utiles
                if resolution != 'N/A' or note:
                    video_format = VideoFormat(
                        format_id=format_id,
                        extension=extension,
                        resolution=resolution,
                        filesize=filesize,
                        note=note
                    )
                    formats.append(video_format)
        
        return formats