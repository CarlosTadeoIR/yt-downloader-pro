# core/downloader.py

import yt_dlp
import os


class DownloadCancelled(Exception):
    """Excepción personalizada para cuando se cancela una descarga"""
    pass


class Downloader:

    def __init__(self, progress_callback=None):
        self.progress_callback = progress_callback

    def is_youtube(self, url):
        return "youtube.com" in url or "youtu.be" in url

    def is_playlist(self, url):
        return "list=" in url and self.is_youtube(url)

    def is_valid_url(self, url):
        """Verifica si la URL es accesible y soportada"""
        if not url.startswith(('http://', 'https://')):
            return False
            
        ydl_opts = {
            "quiet": True,
            "skip_download": True,
            "ignoreerrors": True
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                return info is not None
        except:
            return False

    def get_playlist_info(self, url):
        ydl_opts = {
            "quiet": True,
            "skip_download": True,
            "ignoreerrors": True
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
        except Exception:
            return None, 0

        if not info:
            return None, 0

        entries = info.get("entries", [])
        valid_entries = [e for e in entries if e is not None]

        title = info.get("title", "Playlist")
        total = len(valid_entries)

        return title, total

    def get_video_info(self, url):
        """Obtiene información básica de un video"""
        ydl_opts = {
            "quiet": True,
            "skip_download": True
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                return info
        except Exception:
            return None

    def get_video_formats(self, url):
        """Solo devuelve formatos si es YouTube"""
        if not self.is_youtube(url):
            return {}
            
        ydl_opts = {
            "quiet": True,
            "skip_download": True
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
        except Exception:
            return {}

        formats = {}

        for f in info.get("formats", []):
            if f.get("vcodec") == "none":
                continue

            height = f.get("height")
            ext = f.get("ext")

            if not height:
                continue

            resolution = f"{height}p"

            if resolution not in formats:
                formats[resolution] = {
                    "format_id": f["format_id"],
                    "ext": ext
                }
            else:
                if ext == "mp4":
                    formats[resolution] = {
                        "format_id": f["format_id"],
                        "ext": ext
                    }

        ordered = dict(sorted(
            formats.items(),
            key=lambda x: int(x[0].replace("p", ""))
        ))

        return {k: v["format_id"] for k, v in ordered.items()}

    def get_playlist_folder(self, url):
        """Obtiene el nombre de la carpeta para la playlist"""
        try:
            title, _ = self.get_playlist_info(url)
            if title:
                # Limpiar el título para usarlo como nombre de carpeta
                invalid_chars = '<>:"/\\|?*'
                for char in invalid_chars:
                    title = title.replace(char, '-')
                return os.path.join("Video", title)
        except:
            pass
        return os.path.join("Video", "Playlist")

    def _progress_hook(self, d):
        if self.progress_callback:
            self.progress_callback(d)

    # -----------------------
    # AUDIO INDIVIDUAL
    # -----------------------
# core/downloader.py

# En el método download_audio, añadir reintentos para errores de red:

    def download_audio(self, url, max_retries=3):
        os.makedirs("Audio", exist_ok=True)
        
        ydl_opts = {
            "format": "bestaudio[ext=m4a]/bestaudio/best",
            "outtmpl": os.path.join("Audio", "%(title)s.%(ext)s"),
            "writethumbnail": True,
            "prefer_ffmpeg": True,
            "nopart": True,
            "progress_hooks": [self._progress_hook],
            "postprocessor_args": ["-id3v2_version", "3"],
            "postprocessors": [
                {"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "192"},
                {"key": "EmbedThumbnail"},
                {"key": "FFmpegMetadata"},
            ],
            # Añadir opciones para manejar errores de red
            "retries": 10,
            "fragment_retries": 10,
            "continuedl": True,  # Continuar descargas parciales
            "xff": "default",  # Manejar headers
        }
        
        for attempt in range(max_retries):
            try:
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    ydl.download([url])
                break  # Éxito, salir del bucle
            except Exception as e:
                if "getaddrinfo failed" in str(e) and attempt < max_retries - 1:
                    # Error de DNS, esperar y reintentar
                    import time
                    time.sleep(2 * (attempt + 1))  # Espera progresiva
                    continue
                else:
                    raise  # Re-lanzar otras excepciones

    # -----------------------
    # VIDEO INDIVIDUAL
    # -----------------------
    def download_video(self, url, format_id=None):
        os.makedirs("Video", exist_ok=True)

        format_string = (
            f"{format_id}+bestaudio[ext=m4a]"
            if format_id
            else "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best"
        )

        ydl_opts = {
            "outtmpl": os.path.join("Video", "%(title)s.%(ext)s"),
            "progress_hooks": [self._progress_hook],
            "format": format_string,
            "nopart": True,
            "postprocessors": [
                {"key": "FFmpegVideoConvertor", "preferedformat": "mp4"},
                {"key": "FFmpegMetadata"},
            ],
            "postprocessor_args": ["-movflags", "+faststart"],
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

    # -----------------------
    # PLAYLIST VIDEO (limitado a 720p)
    # -----------------------
    def download_playlist_video(self, url):
        os.makedirs("Video", exist_ok=True)

        ydl_opts = {
            "outtmpl": os.path.join(
                "Video",
                "%(playlist_title)s",
                "%(playlist_index)s - %(title)s.%(ext)s"
            ),
            "format": "bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720][ext=mp4]/best[height<=720]",
            "ignoreerrors": True,
            "nopart": True,
            "progress_hooks": [self._progress_hook],
            "postprocessors": [
                {"key": "FFmpegVideoConvertor", "preferedformat": "mp4"},
                {"key": "FFmpegMetadata"},
            ],
            "postprocessor_args": ["-movflags", "+faststart"],
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

    # -----------------------
    # PLAYLIST AUDIO
    # -----------------------
    def download_playlist_audio(self, url):
        os.makedirs("Audio", exist_ok=True)

        ydl_opts = {
            "outtmpl": os.path.join(
                "Audio",
                "%(playlist_title)s",
                "%(playlist_index)s - %(title)s.%(ext)s"
            ),
            "format": "bestaudio[ext=m4a]/bestaudio/best",
            "ignoreerrors": True,
            "nopart": True,
            "writethumbnail": True,
            "prefer_ffmpeg": True,
            "progress_hooks": [self._progress_hook],
            "postprocessor_args": ["-id3v2_version", "3"],
            "postprocessors": [
                {"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "192"},
                {"key": "EmbedThumbnail"},
                {"key": "FFmpegMetadata"},
            ],
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
    # core/downloader.py (solo añadir este método si no existe)

    def is_valid_url(self, url):
        """Verifica si la URL es accesible y soportada - AHORA CON LISTA DE SITIOS SOPORTADOS"""
        if not url.startswith(('http://', 'https://')):
            return False
        
        # Lista de dominios soportados (ampliada)
        supported_domains = [
            'youtube.com', 'youtu.be',
            'facebook.com', 'fb.com', 'fb.watch',
            'vimeo.com',
            'dailymotion.com',
            'twitter.com', 'x.com',
            'instagram.com',
            'tiktok.com',
            'twitch.tv',
            'soundcloud.com',
            'bandcamp.com',
            'vrak.tv'
        ]
        
        # Verificación rápida de dominio
        for domain in supported_domains:
            if domain in url:
                return True
                
        # Si no está en la lista, intentamos verificar con yt-dlp
        ydl_opts = {
            "quiet": True,
            "skip_download": True,
            "ignoreerrors": True
        }
        
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                return info is not None
        except:
            return False