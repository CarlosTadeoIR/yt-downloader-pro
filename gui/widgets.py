# gui/widgets.py

import customtkinter as ctk
from gui.styles import AppStyles, create_title, create_entry, create_button, create_progress_bar, create_status_label, create_section_frame

class WidgetFactory:
    """Fábrica para crear todos los widgets de la aplicación"""
    
    def __init__(self, parent, callbacks):
        self.parent = parent
        self.callbacks = callbacks
        self.widgets = {}
        
    def create_all(self):
        """Crea todos los widgets y los devuelve en un diccionario"""
        
        # ========== ENCABEZADO ==========
        self.widgets['title'] = create_title(self.parent, "YT Downloader Pro")
        self.widgets['title'].pack(pady=(0, 5))
        
        # ========== URL ==========
        self._create_url_section()
        
        # ========== CALIDAD ==========
        self._create_quality_section()
        
        # ========== BOTONES ==========
        self._create_button_section()
        
        # ========== CANCELAR ==========
        self.widgets['cancel_button'] = create_button(
            self.parent, "⛔ Cancelar descarga", self.callbacks['on_cancel'], 'error'
        )
        self.widgets['cancel_button'].pack(fill="x", padx=3, pady=3)
        
        # ========== ESTADO ==========
        self._create_status_section()
        
        # ========== PROGRESO ==========
        self._create_progress_section()
        
        # Ocultar elementos inicialmente
        self.widgets['quality_frame'].pack_forget()
        self.widgets['cancel_button'].pack_forget()
        self.widgets['progress_bar'].pack_forget()
        self.widgets['global_progress_bar'].pack_forget()
        self.widgets['playlist_container'].pack_forget()
        
        return self.widgets
    
    def _create_url_section(self):
        """Sección de URL"""
        url_frame = create_section_frame(self.parent)
        url_frame.pack(fill="x", pady=5)
        self.widgets['url_frame'] = url_frame
        
        self.widgets['url_entry'] = create_entry(url_frame, "Pega el link...")
        self.widgets['url_entry'].pack(padx=8, pady=8)
        self.widgets['url_entry'].bind("<KeyRelease>", self.callbacks['on_url_change'])
        
        self.widgets['clear_button'] = ctk.CTkButton(
            url_frame,
            text="🗑️ Limpiar",
            command=self.callbacks['on_clear'],
            width=80,
            height=30,
            fg_color=AppStyles.COLORS['bg_darker'],
            hover_color="#444",
            corner_radius=4,
            font=AppStyles.FONTS['small']
        )
        self.widgets['clear_button'].pack(anchor="e", padx=8, pady=(0, 8))
    
    def _create_quality_section(self):
        """Sección de selector de calidad"""
        self.widgets['quality_frame'] = create_section_frame(self.parent)
        
        quality_inner = ctk.CTkFrame(self.widgets['quality_frame'], fg_color="transparent")
        quality_inner.pack(pady=8)
        
        ctk.CTkLabel(
            quality_inner,
            text="⚙️ Calidad:",
            font=AppStyles.FONTS['normal']
        ).pack(side="left", padx=5)
        
        self.widgets['quality_var'] = ctk.StringVar(value="best")
        self.widgets['quality_menu'] = ctk.CTkOptionMenu(
            quality_inner,
            values=["best"],
            variable=self.widgets['quality_var'],
            width=140,
            height=30,
            corner_radius=4,
            font=AppStyles.FONTS['normal']
        )
        self.widgets['quality_menu'].pack(side="left", padx=5)
    
    def _create_button_section(self):
        """Sección de botones principales"""
        btn_row = ctk.CTkFrame(self.parent, fg_color="transparent")
        btn_row.pack(fill="x", pady=5)
        btn_row.columnconfigure(0, weight=1)
        btn_row.columnconfigure(1, weight=1)
        
        self.widgets['audio_button'] = create_button(
            btn_row, "🎵 Audio", self.callbacks['on_audio'], 'success'
        )
        self.widgets['audio_button'].grid(row=0, column=0, padx=3, pady=3)
        
        self.widgets['video_button'] = create_button(
            btn_row, "🎬 Video", self.callbacks['on_video'], 'info'
        )
        self.widgets['video_button'].grid(row=0, column=1, padx=3, pady=3)
        
        self.widgets['playlist_button'] = create_button(
            self.parent, "📋 Playlist", self.callbacks['on_playlist'], 'playlist'
        )
        self.widgets['playlist_button'].pack(fill="x", padx=3, pady=3)
    
    def _create_status_section(self):
        """Sección de estado"""
        status_frame = create_section_frame(self.parent)
        status_frame.pack(fill="x", pady=5)
        self.widgets['status_frame'] = status_frame
        
        self.widgets['status_label'] = create_status_label(status_frame, "Verificando requisitos...")
        self.widgets['status_label'].pack(anchor="w", padx=8, pady=4)
        
        self.widgets['download_status'] = create_status_label(status_frame, "")
        self.widgets['download_status'].pack(anchor="w", padx=8, pady=(0, 4))
    
    def _create_progress_section(self):
        """Sección de progreso"""
        progress_frame = create_section_frame(self.parent)
        progress_frame.pack(fill="x", pady=5)
        self.widgets['progress_frame'] = progress_frame
        
        # Archivo actual
        file_line = ctk.CTkFrame(progress_frame, fg_color="transparent")
        file_line.pack(fill="x", padx=8, pady=4)
        
        ctk.CTkLabel(file_line, text="📄", font=AppStyles.FONTS['normal']).pack(side="left", padx=(0, 5))
        self.widgets['current_file_label'] = create_status_label(file_line, "", wraplength=350)
        self.widgets['current_file_label'].pack(side="left")
        
        # Barra de progreso individual
        self.widgets['progress_bar'] = create_progress_bar(progress_frame, 'primary')
        self.widgets['progress_bar'].pack(padx=8, pady=4)
        self.widgets['progress_bar'].set(0)
        
        self.widgets['progress_info'] = create_status_label(progress_frame, "")
        self.widgets['progress_info'].pack(pady=2)
        
        # PROGRESO PLAYLIST
        self.widgets['playlist_container'] = ctk.CTkFrame(progress_frame, fg_color="transparent")
        self.widgets['playlist_container'].pack(fill="x", padx=8, pady=4)
        
        playlist_header = ctk.CTkFrame(self.widgets['playlist_container'], fg_color="transparent")
        playlist_header.pack(fill="x")
        
        ctk.CTkLabel(playlist_header, text="📋", font=AppStyles.FONTS['normal']).pack(side="left", padx=(0, 5))
        self.widgets['global_progress_label'] = create_status_label(playlist_header, "")
        self.widgets['global_progress_label'].pack(side="left")
        
        self.widgets['global_progress_bar'] = create_progress_bar(progress_frame, 'warning')
        self.widgets['global_progress_bar'].pack(padx=8, pady=4)
        self.widgets['global_progress_bar'].set(0)