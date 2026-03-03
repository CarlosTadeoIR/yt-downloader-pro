# gui/handlers/ui_handler.py

import os
import re

class UIHandler:
    """Maneja el estado de la interfaz de usuario"""
    
    def __init__(self, root, widgets):
        self.root = root
        self.w = widgets  # widgets dictionary
        
    # ========== ESTADO DE BOTONES ==========
    
    def disable_all_buttons(self):
        """Desactiva todos los botones"""
        self.w['audio_button'].configure(state="disabled")
        self.w['video_button'].configure(state="disabled")
        self.w['playlist_button'].configure(state="disabled")
    
    def enable_all_buttons(self):
        """Activa todos los botones"""
        self.w['audio_button'].configure(state="normal")
        self.w['video_button'].configure(state="normal")
        self.w['playlist_button'].configure(state="normal")
    
    def disable_download_buttons(self):
        """Desactiva botones durante descarga"""
        self.w['audio_button'].configure(state="disabled")
        self.w['video_button'].configure(state="disabled")
        self.w['playlist_button'].configure(state="disabled")
    
    def enable_download_buttons(self, url=""):
        """Habilita botones según el contexto"""
        if not url:
            self.enable_all_buttons()
            return
        
        if "youtube.com" in url or "youtu.be" in url:
            if "list=" in url:
                self.w['audio_button'].configure(state="disabled")
                self.w['video_button'].configure(state="disabled")
                self.w['playlist_button'].configure(state="normal")
            else:
                self.w['audio_button'].configure(state="normal")
                self.w['video_button'].configure(state="normal")
                self.w['playlist_button'].configure(state="disabled")
        else:
            self.w['audio_button'].configure(state="normal")
            self.w['video_button'].configure(state="normal")
            self.w['playlist_button'].configure(state="disabled")
    
    # ========== SELECTOR DE CALIDAD ==========
    
    def update_quality_menu(self, quality_list):
        """Actualiza el menú de calidades"""
        if quality_list:
            video_qualities = [q for q in quality_list if 'audio' not in q.lower()]
            audio_qualities = [q for q in quality_list if 'audio' in q.lower()]
            
            def quality_sort_key(q):
                numbers = re.findall(r'\d+', q)
                return int(numbers[0]) if numbers else 0
            
            video_qualities.sort(key=quality_sort_key)
            sorted_qualities = video_qualities + audio_qualities
            
            self.w['quality_menu'].configure(values=sorted_qualities)
            
            if video_qualities:
                self.w['quality_var'].set(video_qualities[-1])
            elif sorted_qualities:
                self.w['quality_var'].set(sorted_qualities[-1])
            else:
                self.w['quality_var'].set("best")
        else:
            self.w['quality_menu'].configure(values=["best"])
            self.w['quality_var'].set("best")
        
        self.show_quality_selector()
    
    def show_quality_selector(self):
        """Muestra el selector de calidad"""
        if not self.w['quality_frame'].winfo_ismapped():
            self.w['quality_frame'].pack(fill="x", pady=5)
    
    def hide_quality_selector(self):
        """Oculta el selector de calidad"""
        self.w['quality_frame'].pack_forget()
    
    # ========== MENSAJES DE ESTADO ==========
    
    def set_status_message(self, message, color=None):
        """Establece mensaje de estado principal"""
        self.w['download_status'].configure(text=message)
        if color:
            self.w['download_status'].configure(text_color=color)
    
    def set_system_status(self, message, color=None):
        """Establece mensaje de estado del sistema"""
        self.w['status_label'].configure(text=message)
        if color:
            self.w['status_label'].configure(text_color=color)
    
    # ========== ACTIVACIÓN DE MODOS ==========
    
    def activate_playlist_mode(self, title, count):
        """Activa modo playlist"""
        self.w['playlist_button'].configure(state="normal")
        self.w['audio_button'].configure(state="disabled")
        self.w['video_button'].configure(state="disabled")
        self.hide_quality_selector()
        self.set_status_message(
            f"📋 Playlist: {title[:50] if title else 'YouTube'}... ({count} videos)",
            "yellow"
        )
    
    def activate_video_mode(self, quality_list, title, color, icon):
        """Activa modo video individual"""
        if quality_list:
            self.update_quality_menu(quality_list)
        else:
            self.hide_quality_selector()
        
        self.w['audio_button'].configure(state="normal")
        self.w['video_button'].configure(state="normal")
        self.w['playlist_button'].configure(state="disabled")
        self.set_status_message(f"{icon} {title[:50]}...", color)
    
    def activate_other_site_mode(self, site_name, title=""):
        """Activa modo para otros sitios"""
        self.hide_quality_selector()
        self.w['audio_button'].configure(state="normal")
        self.w['video_button'].configure(state="normal")
        self.w['playlist_button'].configure(state="disabled")
        
        if title:
            self.set_status_message(f"🌐 {site_name}: {title[:50]}...", "lightblue")
        else:
            self.set_status_message(f"🌐 {site_name} (soportado)", "lightblue")
    
    def activate_error_mode(self, message):
        """Activa modo de error"""
        self.enable_all_buttons()
        self.set_status_message(message, "red")
    
    def reset_ui_state(self):
        """Restablece UI al estado inicial"""
        self.hide_quality_selector()
        self.enable_all_buttons()
        self.set_status_message("")
    
    # ========== CONTROL DE PROGRESO ==========
    
    def show_progress_bars(self, is_playlist=False):
        """Muestra las barras de progreso"""
        self.w['progress_bar'].pack(pady=5)
        self.w['progress_bar'].set(0)
        self.w['cancel_button'].pack(pady=5)
        
        if is_playlist:
            self.w['playlist_container'].pack(fill="x", padx=8, pady=4)
            self.w['global_progress_bar'].pack(pady=5)
            self.w['global_progress_bar'].set(0)
    
    def hide_progress_bars(self):
        """Oculta las barras de progreso"""
        self.w['progress_bar'].pack_forget()
        self.w['global_progress_bar'].pack_forget()
        self.w['playlist_container'].pack_forget()
        self.w['cancel_button'].pack_forget()
    
    def update_progress_bar(self, percent):
        """Actualiza barra de progreso individual"""
        self.w['progress_bar'].set(percent)
    
    def update_global_progress(self, percent, text):
        """Actualiza progreso de playlist"""
        self.w['global_progress_bar'].set(percent)
        self.w['global_progress_label'].configure(text=text)
    
# gui/handlers/ui_handler.py

    def update_current_file(self, filename):
        """Actualiza nombre del archivo actual - SIN extensión y 50 chars máx"""
        if filename and filename != "Preparando descarga...":
            # Extraer solo el nombre base sin ruta
            basename = os.path.basename(filename)
            
            # Quitar extensiones temporales
            if basename.endswith('.part'):
                basename = basename[:-5]
            elif basename.endswith('.temp'):
                basename = basename[:-5]
            
            # Quitar la extensión final (.mp3, .mp4, .webm, etc)
            name_without_ext = os.path.splitext(basename)[0]
            
            # Limitar a 50 caracteres
            if len(name_without_ext) > 50:
                display_name = name_without_ext[:47] + "..."
            else:
                display_name = name_without_ext
            
            self.w['current_file_label'].configure(text=f" {display_name}")
        elif filename == "Preparando descarga...":
            self.w['current_file_label'].configure(text=" Preparando descarga...")
        else:
            self.w['current_file_label'].configure(text="")
    
    def update_progress_info(self, text):
        """Actualiza información detallada de progreso"""
        self.w['progress_info'].configure(text=text)