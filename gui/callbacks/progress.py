# gui/callbacks/progress.py

class ProgressCallbacks:
    """Callbacks para manejar el progreso"""
    
    def __init__(self, download_handler):
        self.download_handler = download_handler
    
    def on_progress(self, data):
        """Callback de progreso principal"""
        self.download_handler.update_progress(data)