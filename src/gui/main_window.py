import customtkinter as ctk
from tkinter import messagebox, filedialog
from pathlib import Path
import threading
from src.downloader.video_downloader import VideoDownloader
from src.downloader.formats import FormatManager
from src.utils.config import ConfigManager

class MainWindow(ctk.CTk):
    """Fenêtre principale de l'application"""
    
    def __init__(self):
        super().__init__()
        
        # Configuration de la fenêtre
        self.title("Téléchargeur YouTube")
        self.geometry("800x600")
        self.minsize(600, 400)
        
        # Initialisation des gestionnaires
        self.config_manager = ConfigManager()
        # 🔥 IMPORTANT : définir les variables AVANT les widgets
        self.current_video_info = None
        self.recent_urls = self.config_manager.get('recent_urls', [])
        self.downloader = VideoDownloader(
            download_path=self.config_manager.get('download_path'),
            config=self.config_manager.config
        )
        self.format_manager = FormatManager()
        
        # Configuration du thème
        self._setup_theme()
        
        # Création de l'interface
        self._create_widgets()
        
        # # Variables
        # self.recent_urls = self.config_manager.get('recent_urls', [])
        
    def _setup_theme(self):
        """Configure le thème de l'application"""
        theme = self.config_manager.get('theme', 'System')
        ctk.set_appearance_mode(theme)
        ctk.set_default_color_theme("blue")
    
    def _create_widgets(self):
        """Crée tous les widgets de l'interface"""
        
        # Frame principal
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # Barre d'outils supérieure
        self._create_toolbar()
        
        # Zone de saisie URL
        self._create_url_input()
        
        # Zone d'informations vidéo
        self._create_info_area()
        
        # Zone de progression
        self._create_progress_area()
        
        # Barre de statut
        self._create_status_bar()
        
        # Menu
        self._create_menu()
    
    def _create_toolbar(self):
        """Crée la barre d'outils"""
        toolbar = ctk.CTkFrame(self, height=40, corner_radius=0)
        toolbar.grid(row=0, column=0, sticky="ew", padx=0, pady=0)
        toolbar.grid_columnconfigure(0, weight=1)
        
        # Boutons
        ctk.CTkButton(
            toolbar, 
            text="⚙ Paramètres",
            width=100,
            command=self.open_settings
        ).grid(row=0, column=0, padx=5, pady=5, sticky="w")
        
        ctk.CTkButton(
            toolbar,
            text="📁 Ouvrir dossier",
            width=100,
            command=self.open_download_folder
        ).grid(row=0, column=1, padx=5, pady=5, sticky="e")
    
    def _create_url_input(self):
        """Crée la zone de saisie URL"""
        url_frame = ctk.CTkFrame(self)
        url_frame.grid(row=1, column=0, padx=10, pady=(10, 5), sticky="ew")
        url_frame.grid_columnconfigure(1, weight=1)
        
        # Label URL
        ctk.CTkLabel(url_frame, text="URL:", font=("Arial", 12)).grid(
            row=0, column=0, padx=(10, 5), pady=10
        )
        
        # Entry URL
        self.url_entry = ctk.CTkEntry(
            url_frame,
            placeholder_text="Collez l'URL de la vidéo ici..."
        )
        self.url_entry.grid(row=0, column=1, padx=5, pady=10, sticky="ew")
        self.url_entry.bind('<Return>', lambda e: self.load_video_info())
        
        # Bouton Charger
        self.load_btn = ctk.CTkButton(
            url_frame,
            text="Charger",
            width=80,
            command=self.load_video_info
        )
        self.load_btn.grid(row=0, column=2, padx=(5, 10), pady=10)
        
        # Combo récents
        if self.recent_urls:
            recent_label = ctk.CTkLabel(url_frame, text="Récents:", font=("Arial", 10))
            recent_label.grid(row=1, column=0, padx=(10, 5), pady=(0, 10))
            
            self.recent_combo = ctk.CTkComboBox(
                url_frame,
                values=self.recent_urls[-5:],
                width=300,
                command=self.select_recent_url
            )
            self.recent_combo.grid(row=1, column=1, padx=5, pady=(0, 10), sticky="ew")
    
    def _create_info_area(self):
        """Crée la zone d'affichage des informations vidéo"""
        info_frame = ctk.CTkFrame(self)
        info_frame.grid(row=2, column=0, padx=10, pady=5, sticky="nsew")
        info_frame.grid_rowconfigure(1, weight=1)
        info_frame.grid_columnconfigure(0, weight=1)
        
        # Titre
        self.title_label = ctk.CTkLabel(
            info_frame,
            text="Aucune vidéo chargée",
            font=("Arial", 14, "bold"),
            wraplength=700
        )
        self.title_label.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="w")
        
        # Frame d'infos (2 colonnes)
        details_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
        details_frame.grid(row=1, column=0, padx=10, pady=5, sticky="nsew")
        details_frame.grid_columnconfigure(0, weight=1)
        details_frame.grid_columnconfigure(1, weight=1)
        
        # Colonne gauche
        left_frame = ctk.CTkFrame(details_frame, fg_color="transparent")
        left_frame.grid(row=0, column=0, sticky="nsew", padx=5)
        
        self.duration_label = ctk.CTkLabel(left_frame, text="Durée: -", anchor="w")
        self.duration_label.pack(fill="x", pady=2)
        
        self.uploader_label = ctk.CTkLabel(left_frame, text="Chaîne: -", anchor="w")
        self.uploader_label.pack(fill="x", pady=2)
        
        # Colonne droite
        right_frame = ctk.CTkFrame(details_frame, fg_color="transparent")
        right_frame.grid(row=0, column=1, sticky="nsew", padx=5)
        
        self.views_label = ctk.CTkLabel(right_frame, text="Vues: -", anchor="w")
        self.views_label.pack(fill="x", pady=2)
        
        self.format_label = ctk.CTkLabel(right_frame, text="Formats disponibles: -", anchor="w")
        self.format_label.pack(fill="x", pady=2)
        
        # Sélecteur de qualité
        quality_frame = ctk.CTkFrame(info_frame)
        quality_frame.grid(row=2, column=0, padx=10, pady=10, sticky="ew")
        quality_frame.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(quality_frame, text="Qualité:").grid(
            row=0, column=0, padx=10, pady=10
        )
        
        self.quality_var = ctk.StringVar(value="best")
        self.quality_combo = ctk.CTkComboBox(
            quality_frame,
            values=list(FormatManager.QUALITY_OPTIONS.values()),
            variable=self.quality_var,
            width=200
        )
        self.quality_combo.grid(row=0, column=1, padx=5, pady=10, sticky="w")
        
        # Bouton télécharger
        self.download_btn = ctk.CTkButton(
            quality_frame,
            text="⬇ Télécharger",
            width=120,
            height=32,
            command=self.start_download,
            state="disabled"
        )
        self.download_btn.grid(row=0, column=2, padx=10, pady=10)
    
    def _create_progress_area(self):
        """Crée la zone de progression"""
        progress_frame = ctk.CTkFrame(self)
        progress_frame.grid(row=3, column=0, padx=10, pady=5, sticky="ew")
        progress_frame.grid_columnconfigure(1, weight=1)
        
        # Barre de progression
        self.progress_bar = ctk.CTkProgressBar(progress_frame, width=400)
        self.progress_bar.grid(row=0, column=0, padx=10, pady=10, columnspan=2, sticky="ew")
        self.progress_bar.set(0)
        
        # Label de statut
        self.progress_label = ctk.CTkLabel(progress_frame, text="Prêt")
        self.progress_label.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="w")
        
        # Label vitesse/ETA
        self.speed_label = ctk.CTkLabel(progress_frame, text="")
        self.speed_label.grid(row=1, column=1, padx=10, pady=(0, 10), sticky="e")
    
    def _create_status_bar(self):
        """Crée la barre de statut"""
        status_bar = ctk.CTkFrame(self, height=25, corner_radius=0)
        status_bar.grid(row=4, column=0, sticky="ew", padx=0, pady=0)
        status_bar.grid_columnconfigure(0, weight=1)
        
        self.status_label = ctk.CTkLabel(
            status_bar,
            text="✓ Prêt",
            font=("Arial", 10)
        )
        self.status_label.grid(row=0, column=0, padx=10, pady=2, sticky="w")
    
    def _create_menu(self):
        """Crée le menu de l'application"""
        # Création d'un menu simple avec des boutons en haut
        # Pour une app plus sophistiquée, on pourrait utiliser une barre de menu native
        pass
    
    def load_video_info(self):
        """Charge les informations de la vidéo"""
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("Attention", "Veuillez entrer une URL")
            return
        
        self.load_btn.configure(state="disabled", text="Chargement...")
        self.status_label.configure(text="🔄 Chargement des informations...")
        
        def load_thread():
            info = self.downloader.get_video_info(url)
            self.after(0, lambda: self.display_video_info(info, url))
        
        threading.Thread(target=load_thread, daemon=True).start()
    
    def display_video_info(self, info, url):
        """Affiche les informations de la vidéo"""
        self.load_btn.configure(state="normal", text="Charger")
        
        if not info:
            self.status_label.configure(text="❌ Erreur lors du chargement")
            messagebox.showerror("Erreur", "Impossible de charger les informations de la vidéo")
            return
        
        self.current_video_info = info
        
        # Mise à jour de l'interface
        self.title_label.configure(text=info['title'])
        
        duration = info['duration']
        if duration:
            hours = duration // 3600
            minutes = (duration % 3600) // 60
            seconds = duration % 60
            if hours > 0:
                duration_str = f"{hours}h {minutes}m {seconds}s"
            else:
                duration_str = f"{minutes}m {seconds}s"
            self.duration_label.configure(text=f"Durée: {duration_str}")
        
        self.uploader_label.configure(text=f"Chaîne: {info['uploader']}")
        
        views = info['views']
        if views:
            self.views_label.configure(text=f"Vues: {views:,}")
        
        formats_count = len(info['formats'])
        self.format_label.configure(text=f"Formats disponibles: {formats_count}")
        
        # Activer le bouton de téléchargement
        self.download_btn.configure(state="normal")
        self.status_label.configure(text="✓ Informations chargées")
        
        # Ajouter l'URL aux récents
        self.add_to_recent(url)
    
    def add_to_recent(self, url):
        """Ajoute une URL à la liste des récents"""
        if url not in self.recent_urls:
            self.recent_urls.append(url)
            if len(self.recent_urls) > 10:
                self.recent_urls.pop(0)
            self.config_manager.set('recent_urls', self.recent_urls)
    
    def select_recent_url(self, choice):
        """Sélectionne une URL récente"""
        self.url_entry.delete(0, 'end')
        self.url_entry.insert(0, choice)
        self.load_video_info()
    
    def start_download(self):
        """Démarre le téléchargement"""
        if not self.current_video_info:
            return
        
        # Récupérer le format sélectionné
        quality_text = self.quality_var.get()
        format_spec = 'best'
        for key, value in FormatManager.QUALITY_OPTIONS.items():
            if value == quality_text:
                format_spec = key
                break
        
        self.download_btn.configure(state="disabled", text="Téléchargement...")
        self.progress_bar.set(0)
        
        self.downloader.download(
            url=self.current_video_info['url'],
            format_spec=format_spec,
            progress_callback=self.update_progress,
            complete_callback=self.download_complete
        )
    
    def update_progress(self, progress_data):
        """Met à jour la progression"""
        def update():
            if 'percent' in progress_data:
                percent = progress_data['percent'] / 100
                self.progress_bar.set(percent)
                
                speed = progress_data.get('speed', 0)
                if speed:
                    speed_mb = speed / (1024 * 1024)
                    speed_text = f"Vitesse: {speed_mb:.1f} MB/s"
                else:
                    speed_text = ""
                
                eta = progress_data.get('eta', 0)
                if eta:
                    eta_text = f"Temps restant: {eta}s"
                else:
                    eta_text = ""
                
                self.speed_label.configure(text=f"{speed_text}  {eta_text}")
                self.progress_label.configure(text=f"Téléchargement: {progress_data['percent']:.1f}%")
            
            elif progress_data.get('status') == 'finished':
                self.progress_label.configure(text="Finalisation...")
        
        self.after(0, update)
    
    def download_complete(self, success, message):
        """Callback de fin de téléchargement"""
        def update():
            self.download_btn.configure(state="normal", text="⬇ Télécharger")
            if success:
                self.progress_label.configure(text="Téléchargement terminé!")
                self.status_label.configure(text="✓ Téléchargement terminé")
                self.progress_bar.set(1)
            else:
                self.progress_label.configure(text="Erreur de téléchargement")
                self.status_label.configure(text="❌ Erreur")
                messagebox.showerror("Erreur", message)
        
        self.after(0, update)
    
    def open_settings(self):
        """Ouvre la fenêtre des paramètres"""
        settings_window = SettingsWindow(self, self.config_manager)
        settings_window.grab_set()
    
    def open_download_folder(self):
        """Ouvre le dossier de téléchargement"""
        path = Path(self.config_manager.get('download_path'))
        if path.exists():
            import os
            os.startfile(path) if os.name == 'nt' else os.system(f'open "{path}"')
        else:
            messagebox.showwarning("Attention", "Le dossier de téléchargement n'existe pas")

class SettingsWindow(ctk.CTkToplevel):
    """Fenêtre des paramètres"""
    
    def __init__(self, parent, config_manager):
        super().__init__(parent)
        
        self.config_manager = config_manager
        self.title("Paramètres")
        self.geometry("500x400")
        self.resizable(False, False)
        
        self._create_widgets()
        self._load_config()
    
    def _create_widgets(self):
        """Crée les widgets de la fenêtre"""
        
        # Dossier de téléchargement
        folder_frame = ctk.CTkFrame(self)
        folder_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(folder_frame, text="Dossier de téléchargement:").pack(anchor="w", padx=10, pady=5)
        
        path_frame = ctk.CTkFrame(folder_frame)
        path_frame.pack(fill="x", padx=10, pady=5)
        path_frame.pack_propagate(False)
        
        self.folder_path = ctk.CTkEntry(path_frame)
        self.folder_path.pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        ctk.CTkButton(
            path_frame,
            text="Parcourir",
            width=80,
            command=self.browse_folder
        ).pack(side="right")
        
        # Thème
        theme_frame = ctk.CTkFrame(self)
        theme_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(theme_frame, text="Thème:").pack(anchor="w", padx=10, pady=5)
        
        self.theme_var = ctk.StringVar(value="System")
        theme_combo = ctk.CTkComboBox(
            theme_frame,
            values=["System", "Dark", "Light"],
            variable=self.theme_var
        )
        theme_combo.pack(padx=10, pady=5)
        
        # Options avancées
        advanced_frame = ctk.CTkFrame(self)
        advanced_frame.pack(fill="x", padx=20, pady=10)
        
        self.auto_convert = ctk.BooleanVar()
        ctk.CTkCheckBox(
            advanced_frame,
            text="Convertir automatiquement en MP3",
            variable=self.auto_convert
        ).pack(anchor="w", padx=10, pady=5)
        
        self.save_metadata = ctk.BooleanVar()
        ctk.CTkCheckBox(
            advanced_frame,
            text="Sauvegarder les métadonnées",
            variable=self.save_metadata
        ).pack(anchor="w", padx=10, pady=5)
        
        # Proxy
        proxy_frame = ctk.CTkFrame(self)
        proxy_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(proxy_frame, text="Proxy (optionnel):").pack(anchor="w", padx=10, pady=5)
        
        self.proxy_entry = ctk.CTkEntry(proxy_frame, placeholder_text="http://proxy:port")
        self.proxy_entry.pack(fill="x", padx=10, pady=5)
        
        # Boutons
        button_frame = ctk.CTkFrame(self)
        button_frame.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkButton(
            button_frame,
            text="Annuler",
            command=self.destroy
        ).pack(side="right", padx=5)
        
        ctk.CTkButton(
            button_frame,
            text="Sauvegarder",
            command=self.save_config
        ).pack(side="right", padx=5)
    
    def _load_config(self):
        """Charge la configuration dans les champs"""
        self.folder_path.insert(0, self.config_manager.get('download_path'))
        self.theme_var.set(self.config_manager.get('theme', 'System'))
        self.auto_convert.set(self.config_manager.get('auto_convert_mp3', False))
        self.save_metadata.set(self.config_manager.get('save_metadata', True))
        
        proxy = self.config_manager.get('proxy')
        if proxy:
            self.proxy_entry.insert(0, proxy)
    
    def browse_folder(self):
        """Ouvre un dialogue pour choisir un dossier"""
        folder = filedialog.askdirectory()
        if folder:
            self.folder_path.delete(0, 'end')
            self.folder_path.insert(0, folder)
    
    def save_config(self):
        """Sauvegarde la configuration"""
        self.config_manager.set('download_path', self.folder_path.get())
        self.config_manager.set('theme', self.theme_var.get())
        self.config_manager.set('auto_convert_mp3', self.auto_convert.get())
        self.config_manager.set('save_metadata', self.save_metadata.get())
        self.config_manager.set('proxy', self.proxy_entry.get() or None)
        
        self.destroy()