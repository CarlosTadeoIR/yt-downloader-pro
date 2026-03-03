# gui/handlers/download_handler.py

import threading
import os
import shutil
from core.downloader import DownloadCancelled

class DownloadHandler:
    """Maneja todas las operaciones de descarga"""
    
    def __init__(self, downloader, ui_handler, callbacks):
        self.downloader = downloader
        self.ui = ui_handler
        self.callbacks = callbacks
        
        self.cancel_requested = False
        self.current_download_file = None
        self.current_playlist_folder = None
        
        self.is_playlist_active = False
        self.playlist_total = 0
        self.playlist_current = 0
        self._counted_video_ids = set()
    
    # ========== AUDIO INDIVIDUAL ==========
    
    def download_audio(self, url, current_format=None):
        """Inicia descarga de audio"""
        self._prepare_download(url)
        
        thread = threading.Thread(
            target=self._download_audio_thread,
            args=(url,),
            daemon=True
        )
        thread.start()
    
    # gui/handlers/download_handler.py

# Añadir este método en la clase DownloadHandler

    def _download_audio_thread(self, url):
        try:
            # Antes de descargar, limpiar archivos parciales conflictivos
            self._cleanup_partial_files(url, "audio")
            
            self.downloader.download_audio(url)
            
            if not self.cancel_requested:
                self.ui.root.after(0, lambda: self.ui.set_status_message(
                    "✅ Audio descargado correctamente", "green"
                ))
                
        except Exception as e:
            error_msg = str(e)
            
            # Manejar error específico 416
            if "HTTP Error 416" in error_msg:
                self.ui.root.after(0, lambda: self.ui.set_status_message(
                    "⚠ Archivo parcial corrupto. Intenta borrar archivos .part y reintenta", "orange"
                ))
                # Intentar limpiar archivos temporales
                self._force_cleanup_temp_files(url)
            else:
                self.ui.root.after(0, lambda err=error_msg: self.ui.set_status_message(
                    f"❌ Error: {err[:100]}", "red"
                ))
                
        finally:
            self._finish_download()

    def _cleanup_partial_files(self, url, download_type):
        """Limpia archivos parciales que podrían causar conflictos"""
        try:
            import glob
            # Obtener título del video para buscar archivos relacionados
            info = self.downloader.get_video_info(url)
            if info and info.get('title'):
                title = info.get('title', '')
                # Buscar archivos temporales con ese título
                for ext in ['*.part', '*.temp', '*.ytdl', '*.webp', '*.jpg']:
                    pattern = os.path.join("Audio", f"*{title}*{ext}")
                    for f in glob.glob(pattern):
                        try:
                            os.remove(f)
                            print(f"Limpiado archivo parcial: {f}")
                        except:
                            pass
        except:
            pass

    def _force_cleanup_temp_files(self, url):
        """Fuerza limpieza de archivos temporales después de error 416"""
        try:
            import glob
            # Limpiar todos los archivos .part en Audio y Video
            for folder in ["Audio", "Video"]:
                for pattern in ['*.part', '*.temp', '*.ytdl']:
                    for f in glob.glob(os.path.join(folder, pattern)):
                        try:
                            os.remove(f)
                            print(f"Forzada limpieza: {f}")
                        except:
                            pass
        except:
            pass
        
    # ========== VIDEO INDIVIDUAL ==========
    
    def download_video(self, url, current_format=None, is_youtube=False, is_twitch=False):
        """Inicia descarga de video"""
        self._prepare_download(url)
        
        thread = threading.Thread(
            target=self._download_video_thread,
            args=(url, current_format, is_youtube, is_twitch),
            daemon=True
        )
        thread.start()
    
    def _download_video_thread(self, url, current_format, is_youtube, is_twitch):
        try:
            format_id = None
            if (is_youtube or is_twitch) and current_format != "best":
                formats = self.downloader.get_video_formats(url)
                format_id = formats.get(current_format)
            
            self.downloader.download_video(url, format_id)
            
            if not self.cancel_requested:
                self.ui.root.after(0, lambda: self.ui.set_status_message(
                    "✅ Video descargado correctamente", "green"
                ))
                
        except DownloadCancelled:
            self.cleanup_individual()
            self.ui.root.after(0, self._reset_after_cancel)
            
        except Exception as e:
            self.ui.root.after(0, lambda err=str(e): self.ui.set_status_message(
                f"❌ Error: {err[:100]}", "red"
            ))
            
        finally:
            self._finish_download()
    
    # ========== PLAYLIST VIDEO ==========
    
    def download_playlist_video(self, url):
        """Inicia descarga de playlist en video"""
        self._prepare_download(url, is_playlist=True)
        
        thread = threading.Thread(
            target=self._download_playlist_video_thread,
            args=(url,),
            daemon=True
        )
        thread.start()
    
    def _download_playlist_video_thread(self, url):
        try:
            self.is_playlist_active = True
            self.playlist_current = 0
            self._counted_video_ids.clear()
            
            title, self.playlist_total = self.downloader.get_playlist_info(url)
            
            if self.playlist_total > 0:
                self.ui.root.after(0, lambda: self.ui.update_global_progress(
                    0, f"Playlist: 0/{self.playlist_total} videos"
                ))
            
            self.current_playlist_folder = self.downloader.get_playlist_folder(url)
            self.downloader.download_playlist_video(url)
            
            if not self.cancel_requested:
                self.ui.root.after(0, lambda: self.ui.set_status_message(
                    f"✅ Playlist descargada ({self.playlist_total} videos)", "green"
                ))
                
        except DownloadCancelled:
            self.cleanup_playlist()
            self.ui.root.after(0, self._reset_after_cancel)
            
        except Exception as e:
            self.ui.root.after(0, lambda err=str(e): self.ui.set_status_message(
                f"❌ Error: {err[:100]}", "red"
            ))
            
        finally:
            self._finish_download(is_playlist=True)
    
    # ========== PLAYLIST AUDIO ==========
    
    def download_playlist_audio(self, url):
        """Inicia descarga de playlist en audio"""
        self._prepare_download(url, is_playlist=True)
        
        thread = threading.Thread(
            target=self._download_playlist_audio_thread,
            args=(url,),
            daemon=True
        )
        thread.start()
    
    def _download_playlist_audio_thread(self, url):
        try:
            self.is_playlist_active = True
            self.playlist_current = 0
            self._counted_video_ids.clear()
            
            title, self.playlist_total = self.downloader.get_playlist_info(url)
            
            if self.playlist_total > 0:
                self.ui.root.after(0, lambda: self.ui.update_global_progress(
                    0, f"Playlist Audio: 0/{self.playlist_total}"
                ))
            
            self.downloader.download_playlist_audio(url)
            
            if not self.cancel_requested:
                self.ui.root.after(0, lambda: self.ui.set_status_message(
                    f"✅ Playlist de audio descargada ({self.playlist_total})", "green"
                ))
                
        except DownloadCancelled:
            self.cleanup_playlist()
            self.ui.root.after(0, self._reset_after_cancel)
            
        except Exception as e:
            self.ui.root.after(0, lambda err=str(e): self.ui.set_status_message(
                f"❌ Error: {err[:100]}", "red"
            ))
            
        finally:
            self._finish_download(is_playlist=True)
    
    # ========== MÉTODOS AUXILIARES ==========
    
    def _prepare_download(self, url, is_playlist=False):
        """Prepara la interfaz para una descarga"""
        self.cancel_requested = False
        self.ui.disable_download_buttons()
        self.ui.update_current_file("Preparando descarga...")
        self.ui.show_progress_bars(is_playlist)
    
    def _finish_download(self, is_playlist=False):
        """Limpia después de una descarga"""
        self.is_playlist_active = False
        self.ui.root.after(0, lambda url=self.ui.w['url_entry'].get(): 
                          self.ui.enable_download_buttons(url))
        self.ui.root.after(0, self.ui.hide_progress_bars)
        self.ui.root.after(0, lambda: self.ui.update_progress_info(""))
        self.ui.root.after(0, lambda: self.ui.update_current_file(""))
    
    def _reset_after_cancel(self):
        """Restablece UI después de cancelar - VERSIÓN MEJORADA"""
        self.cancel_animation_active = False
        
        # Limpiar UI inmediatamente
        self.ui.update_progress_bar(0)
        self.ui.update_global_progress(0, "")
        self.ui.hide_progress_bars()
        self.ui.update_progress_info("")
        self.ui.update_current_file("")
        self.ui.set_status_message("⛔ Descarga cancelada", "orange")
        
        # Forzar limpieza de cualquier proceso pendiente de yt-dlp
        import gc
        gc.collect()  # Recolectar basura para liberar recursos
        
        # Reactivar botones
        self.ui.root.after(100, lambda url=self.ui.w['url_entry'].get(): 
                        self.ui.enable_download_buttons(url))
        
        self.cancel_requested = False
        self.is_playlist_active = False
        self.current_download_file = None
    
    # ========== CANCELACIÓN ==========
    

    def cancel_download(self):
        """Cancela la descarga actual con feedback visual"""
        self.cancel_requested = True
        
        # Mostrar mensaje de cancelación
        self.ui.root.after(0, lambda: self.ui.set_status_message(
            "🛑 Cancelando descarga...", "orange"
        ))
        self.ui.root.after(0, lambda: self.ui.update_current_file("Cancelando, espera..."))
        
        # Iniciar animación de puntos suspensivos
        self._start_cancel_animation()
        
    def _start_cancel_animation(self):
        """Animación simple mientras se cancela"""
        self.cancel_animation_active = True
        self.cancel_dots = 0
        
        def animate():
            if not self.cancel_animation_active:
                return
            
            self.cancel_dots = (self.cancel_dots % 3) + 1
            dots = "." * self.cancel_dots
            
            self.ui.root.after(0, lambda d=dots: self.ui.set_status_message(
                f"🛑 Cancelando descarga{d}", "orange"
            ))
            
            if self.cancel_animation_active:
                self.ui.root.after(500, animate)  # Cada 500ms
        
        animate()
    
    def cleanup_individual(self):
        """Limpia archivos temporales de descarga individual"""
        if self.current_download_file and os.path.exists(self.current_download_file):
            try:
                os.remove(self.current_download_file)
            except:
                pass
    
    def cleanup_playlist(self):
        """Limpia carpeta de playlist cancelada"""
        if self.current_playlist_folder and os.path.exists(self.current_playlist_folder):
            shutil.rmtree(self.current_playlist_folder, ignore_errors=True)
    
    # ========== PROGRESS CALLBACK ==========
    
    def update_progress(self, data):
        """Callback de progreso desde el downloader"""
        if self.cancel_requested:
            raise DownloadCancelled()
        
        status = data.get("status")
        
        if status == "downloading":
            self._handle_downloading_progress(data)
        elif status == "finished" and self.is_playlist_active:
            self._handle_finished_playlist_item(data)
    
    def _handle_downloading_progress(self, data):
        """Maneja progreso de descarga"""
        filename = data.get("filename", "")
        self.current_download_file = filename
        self.ui.root.after(0, lambda f=filename: self.ui.update_current_file(f))
        
        total = data.get("total_bytes") or data.get("total_bytes_estimate")
        downloaded = data.get("downloaded_bytes", 0)
        
        if total:
            percent = downloaded / total
            self.ui.root.after(0, lambda p=percent: self.ui.update_progress_bar(p))
            
            self._update_speed_info(data, downloaded, total)
    
    def _update_speed_info(self, data, downloaded, total):
        """Actualiza información de velocidad y ETA"""
        speed = data.get("speed", 0)
        if not speed:
            return
            
        try:
            speed_value = float(speed) if speed not in (None, "N/A") else 0
        except (ValueError, TypeError):
            speed_value = 0
        
        speed_mb = speed_value / 1024 / 1024 if speed_value > 0 else 0
        downloaded_mb = downloaded / 1024 / 1024
        total_mb = total / 1024 / 1024
        eta = data.get("eta", 0)
        
        if eta and eta != "N/A":
            try:
                eta_value = int(eta)
                minutos = eta_value // 60
                segundos = eta_value % 60
                eta_str = f"{minutos}:{segundos:02d}"
                text = f"{downloaded_mb:.1f}/{total_mb:.1f} MB - {speed_mb:.1f} MB/s - ETA: {eta_str}"
            except (ValueError, TypeError):
                text = f"{downloaded_mb:.1f}/{total_mb:.1f} MB - {speed_mb:.1f} MB/s"
        else:
            text = f"{downloaded_mb:.1f}/{total_mb:.1f} MB - {speed_mb:.1f} MB/s"
        
        self.ui.root.after(0, lambda t=text: self.ui.update_progress_info(t))
    
    def _handle_finished_playlist_item(self, data):
        """Maneja un item completado en playlist"""
        info = data.get("info_dict", {})
        video_id = info.get("id")
        video_title = info.get("title", "Video")
        
        if video_id and video_id not in self._counted_video_ids:
            self._counted_video_ids.add(video_id)
            self.playlist_current += 1
            
            if self.playlist_total > 0:
                global_percent = self.playlist_current / self.playlist_total
                
                if "Audio" in self.ui.w['global_progress_label'].cget("text"):
                    text = f"Audio {self.playlist_current} de {self.playlist_total}"
                else:
                    text = f"Video {self.playlist_current} de {self.playlist_total}: {video_title[:40]}..."
                
                self.ui.root.after(0, lambda p=global_percent, t=text: 
                                 self.ui.update_global_progress(p, t))