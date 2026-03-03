# gui/app.py

import customtkinter as ctk
from core.downloader import Downloader
from core.checks import check_yt_dlp, check_ffmpeg
import threading

from gui.widgets import WidgetFactory
from gui.handlers.ui_handler import UIHandler
from gui.handlers.url_handler import URLHandler
from gui.handlers.download_handler import DownloadHandler
from gui.callbacks.progress import ProgressCallbacks

class App:
    def __init__(self):
        # Configuración inicial
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        self.root = ctk.CTk()
        self.root.title("YT Downloader Pro")
        self.root.geometry("700x600")
        
        # Core components
        self.downloader = Downloader(progress_callback=self.on_progress)
        
        # Estado
        self.current_format = "best"
        
        # Crear widgets (pasamos callbacks como dict)
        self._create_widgets()
        
        # Inicializar handlers (después de tener widgets)
        self._init_handlers()
        
        # Verificaciones iniciales
        self.run_startup_checks()
    
    def _create_widgets(self):
        """Crea todos los widgets usando la fábrica"""
        callbacks = {
            'on_url_change': self.on_url_change,
            'on_clear': self.on_clear,
            'on_audio': self.on_audio,
            'on_video': self.on_video,
            'on_playlist': self.on_playlist,
            'on_cancel': self.on_cancel
        }
        
        factory = WidgetFactory(self.root, callbacks)
        self.w = factory.create_all()
    
    def _init_handlers(self):
        """Inicializa los manejadores"""
        # UI Handler
        self.ui = UIHandler(self.root, self.w)
        
        # Download Handler
        self.download_handler = DownloadHandler(
            self.downloader, 
            self.ui,
            {}  # callbacks si son necesarios
        )
        
        # Progress Callbacks
        self.progress_callbacks = ProgressCallbacks(self.download_handler)
        
        # URL Handler
        self.url_handler = URLHandler(
            self.downloader,
            self.ui,
            {}  # callbacks
        )
    
    # ========== CALLBACKS DE UI ==========
    
    def on_url_change(self, event=None):
        """Callback cuando cambia la URL"""
        self.url_handler.check_url_type(
            event, 
            lambda: self.w['url_entry'].get()
        )
    
    def on_clear(self):
        """Callback para limpiar URL"""
        self.w['url_entry'].delete(0, "end")
        self.ui.set_status_message("")
        self.ui.update_progress_info("")
        self.ui.update_current_file("")
        self.ui.reset_ui_state()
    
    def on_audio(self):
        """Callback para descargar audio"""
        url = self.w['url_entry'].get()
        if not url:
            self.ui.set_status_message("❌ Ingresa una URL", "red")
            return
        
        self.download_handler.download_audio(url, self.current_format)
    
    def on_video(self):
        """Callback para descargar video"""
        url = self.w['url_entry'].get()
        if not url:
            self.ui.set_status_message("❌ Ingresa una URL", "red")
            return
        
        self.current_format = self.w['quality_var'].get()
        self.download_handler.download_video(
            url, 
            self.current_format,
            self.url_handler.is_youtube_url,
            self.url_handler.is_twitch_url
        )
    
    def on_playlist(self):
        """Callback para playlist - muestra diálogo de selección"""
        from gui.styles import AppStyles
        
        url = self.w['url_entry'].get()
        if not url:
            self.ui.set_status_message("❌ Ingresa una URL", "red")
            return
        
        # Crear diálogo
        dialog = ctk.CTkToplevel(self.root)
        dialog.title("Selecciona tipo")
        dialog.geometry("300x200")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Centrar
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (300 // 2)
        y = (dialog.winfo_screenheight() // 2) - (200 // 2)
        dialog.geometry(f"+{x}+{y}")
        
        dialog.configure(fg_color=AppStyles.COLORS['bg_dark'])
        
        ctk.CTkLabel(
            dialog,
            text="📋 ¿Cómo descargar la playlist?",
            font=AppStyles.FONTS['normal'],
            text_color=AppStyles.COLORS['primary']
        ).pack(pady=15)
        
        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(expand=True)
        
        ctk.CTkButton(
            btn_frame,
            text="🎬 Video (720p)",
            command=lambda: [dialog.destroy(), self.download_handler.download_playlist_video(url)],
            fg_color=AppStyles.COLORS['info'],
            hover_color="#0d47a1",
            width=220,
            height=38,
            corner_radius=6,
            font=AppStyles.FONTS['button']
        ).pack(pady=5)
        
        ctk.CTkButton(
            btn_frame,
            text="🎵 Solo Audio",
            command=lambda: [dialog.destroy(), self.download_handler.download_playlist_audio(url)],
            fg_color=AppStyles.COLORS['success'],
            hover_color="#1e5a24",
            width=220,
            height=38,
            corner_radius=6,
            font=AppStyles.FONTS['button']
        ).pack(pady=5)
    
    def on_cancel(self):
        """Callback para cancelar descarga"""
        self.download_handler.cancel_download()
    
    def on_progress(self, data):
        """Callback de progreso desde downloader"""
        self.progress_callbacks.on_progress(data)
    
    # ========== VERIFICACIONES INICIALES ==========
    
    def run_startup_checks(self):
        """Ejecuta verificaciones al iniciar"""
        def check():
            yt_dlp_ok = check_yt_dlp()
            ffmpeg_ok = check_ffmpeg()
            
            if yt_dlp_ok and ffmpeg_ok:
                self.root.after(0, lambda: self.ui.set_system_status(
                    "✅ Requisitos verificados - Listo para descargar", "green"
                ))
            else:
                missing = []
                if not yt_dlp_ok:
                    missing.append("yt-dlp")
                if not ffmpeg_ok:
                    missing.append("ffmpeg")
                
                self.root.after(0, lambda: self.ui.set_system_status(
                    f"❌ Faltan: {', '.join(missing)}", "red"
                ))
        
        threading.Thread(target=check, daemon=True).start()
    
    def run(self):
        """Inicia la aplicación"""
        self.root.mainloop()