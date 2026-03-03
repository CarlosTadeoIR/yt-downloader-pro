# gui/handlers/url_handler.py

import threading
from core.downloader import Downloader

class URLHandler:
    """Maneja la detección y análisis de URLs"""
    
    def __init__(self, downloader, ui_handler, callbacks):
        self.downloader = downloader
        self.ui = ui_handler
        self.callbacks = callbacks
        self.url_check_after_id = None
        self.is_youtube_url = False
        self.is_twitch_url = False
        
    def check_url_type(self, event=None, url_callback=None):
        """Detecta el tipo de URL con bloqueo total mientras analiza"""
        url = url_callback() if url_callback else ""
        
        # Cancelar verificación anterior
        if self.url_check_after_id:
            self.ui.root.after_cancel(self.url_check_after_id)
        
        if not url:
            self.ui.reset_ui_state()
            return
        
        # Bloquear todos los botones mientras analiza
        self.ui.disable_all_buttons()
        self.ui.hide_quality_selector()
        
        # Mostrar mensaje según dominio
        if "youtube.com" in url or "youtu.be" in url:
            if "list=" in url:
                self.ui.set_status_message("📋 Analizando playlist... (espera un momento)", "yellow")
            else:
                self.ui.set_status_message("🎬 Analizando video... (espera un momento)", "lightblue")
        elif "twitch.tv" in url:
            self.ui.set_status_message("📺 Analizando stream de Twitch... (espera un momento)", "purple")
        else:
            self.ui.set_status_message("🌐 Analizando sitio... (espera un momento)", "lightblue")
        
        # Verificación detallada en segundo plano
        self.url_check_after_id = self.ui.root.after(100, 
            lambda: self._verify_url_type_thread(url))
    
    def _verify_url_type_thread(self, url):
        """Inicia hilo para verificación detallada"""
        thread = threading.Thread(target=self._verify_url_type, args=(url,), daemon=True)
        thread.start()
    
    def _verify_url_type(self, url):
        """Verificación detallada en segundo plano"""
        try:
            self.is_youtube_url = self.downloader.is_youtube(url)
            self.is_twitch_url = "twitch.tv" in url
            
            if self.is_youtube_url:
                self._handle_youtube(url)
            elif self.is_twitch_url:
                self._handle_twitch(url)
            else:
                self._handle_other_site(url)
                
        except Exception as e:
            if "DownloadCancelled" not in str(e):
                self.ui.root.after(0, lambda err=str(e): self._handle_error(err))
    
    def _handle_youtube(self, url):
        """Manejo específico para YouTube"""
        if "list=" in url:
            # Es playlist
            title, count = self.downloader.get_playlist_info(url)
            self.ui.root.after(0, lambda t=title, c=count: 
                self.ui.activate_playlist_mode(t, c))
        else:
            # Es video individual
            formats = self.downloader.get_video_formats(url)
            info = self.downloader.get_video_info(url)
            
            if info and info.get('title'):
                video_title = info.get('title', 'Video')
                
                if formats:
                    quality_list = list(formats.keys())
                    self.ui.root.after(0, lambda ql=quality_list, vt=video_title: 
                        self.ui.activate_video_mode(ql, vt, "lightblue", "🎬"))
                else:
                    self.ui.root.after(0, lambda vt=video_title: 
                        self.ui.activate_video_mode([], vt, "lightblue", "🎬"))
    
    def _handle_twitch(self, url):
        """Manejo específico para Twitch"""
        info = self.downloader.get_video_info(url)
        formats = self.downloader.get_video_formats(url)
        
        if info and info.get('title'):
            video_title = info.get('title', 'Stream')
            
            if formats:
                quality_list = list(formats.keys())
                self.ui.root.after(0, lambda ql=quality_list, vt=video_title: 
                    self.ui.activate_video_mode(ql, vt, "purple", "📺"))
            else:
                self.ui.root.after(0, lambda vt=video_title: 
                    self.ui.activate_video_mode([], vt, "purple", "📺"))
        else:
            self.ui.root.after(0, lambda: 
                self.ui.activate_video_mode([], "Twitch", "purple", "📺"))
    
    def _handle_other_site(self, url):
        """Manejo para otros sitios"""
        if self.downloader.is_valid_url(url):
            site_name = self._get_site_name(url)
            info = self.downloader.get_video_info(url)
            
            if info and info.get('title'):
                self.ui.root.after(0, lambda sn=site_name, vt=info.get('title', ''): 
                    self.ui.activate_other_site_mode(sn, vt))
            else:
                self.ui.root.after(0, lambda sn=site_name: 
                    self.ui.activate_other_site_mode(sn))
        else:
            self.ui.root.after(0, lambda: 
                self.ui.activate_error_mode("❌ Sitio no soportado"))
    
    def _handle_error(self, error_msg):
        """Maneja errores de verificación"""
        self.ui.enable_all_buttons()
        self.ui.set_status_message(f"⚠ Error: {error_msg[:50]}...", "orange")
    
    def _get_site_name(self, url):
        """Obtiene el nombre del sitio de la URL"""
        if "facebook.com" in url or "fb.com" in url or "fb.watch" in url:
            return "Facebook"
        elif "vimeo.com" in url:
            return "Vimeo"
        elif "dailymotion.com" in url:
            return "Dailymotion"
        elif "twitter.com" in url or "x.com" in url:
            return "Twitter/X"
        elif "instagram.com" in url:
            return "Instagram"
        elif "tiktok.com" in url:
            return "TikTok"
        elif "twitch.tv" in url:
            return "Twitch"
        elif "soundcloud.com" in url:
            return "SoundCloud"
        elif "bandcamp.com" in url:
            return "Bandcamp"
        else:
            return "Sitio web"