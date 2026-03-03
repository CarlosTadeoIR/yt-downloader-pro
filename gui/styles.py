# gui/styles.py

import customtkinter as ctk

class AppStyles:
    """Clase para manejar todos los estilos de la aplicación - VERSIÓN COMPACTA"""
    
    # Colores (igual)
    COLORS = {
        'primary': '#4CAF50',
        'success': '#2E7D32',
        'error': '#B71C1C',
        'warning': '#FFA500',
        'info': '#1565C0',
        'playlist': '#6A1B9A',
        'bg_dark': '#1E1E1E',
        'bg_darker': '#2B2B2B',
        'text_primary': '#FFFFFF',
        'text_secondary': '#AAAAAA',
        'border': '#333333'
    }
    
    # Fuentes MÁS PEQUEÑAS
    FONTS = {
        'title': ('Arial', 22, 'bold'),        # Reducido de 20
        'subtitle': ('Arial', 17),              # Reducido de 11
        'normal': ('Arial', 17),                 # Reducido de 12
        'small': ('Arial', 15),                   # Reducido de 10
        'button': ('Arial', 20, 'bold')          # Reducido de 13
    }
    
    # Dimensiones MÁS COMPACTAS
    SIZES = {
        'window_width': 650,          # Reducido de 700
        'window_height': 550,          # Reducido de 600
        'entry_width': 400,            # Reducido de 450
        'entry_height': 32,            # Reducido de 35
        'button_width': 160,           # Reducido de 180
        'button_height': 36,           # Reducido de 40
        'progress_width': 400,         # Reducido de 450
        'padding': 10                  # Reducido de 15
    }

def create_title(parent, text):
    """Crea un título estilizado"""
    return ctk.CTkLabel(
        parent,
        text=text,
        font=AppStyles.FONTS['title'],
        text_color=AppStyles.COLORS['primary']
    )

def create_entry(parent, placeholder, **kwargs):
    """Crea un campo de entrada estilizado"""
    return ctk.CTkEntry(
        parent,
        width=AppStyles.SIZES['entry_width'],
        height=AppStyles.SIZES['entry_height'],
        placeholder_text=placeholder,
        border_color=AppStyles.COLORS['primary'],
        border_width=1,                 # Reducido de 2
        corner_radius=6,                 # Reducido de 8
        font=AppStyles.FONTS['normal'],
        **kwargs
    )

def create_button(parent, text, command, color_type='primary', **kwargs):
    """Crea un botón estilizado según su tipo"""
    color_map = {
        'primary': AppStyles.COLORS['primary'],
        'success': AppStyles.COLORS['success'],
        'info': AppStyles.COLORS['info'],
        'playlist': AppStyles.COLORS['playlist'],
        'error': AppStyles.COLORS['error'],
        'warning': AppStyles.COLORS['warning']
    }
    
    hover_map = {
        'primary': '#3d8c40',
        'success': '#1e5a24',
        'info': '#0d47a1',
        'playlist': '#4a1166',
        'error': '#8b0000',
        'warning': '#cc8400'
    }
    
    return ctk.CTkButton(
        parent,
        text=text,
        command=command,
        fg_color=color_map.get(color_type, color_map['primary']),
        hover_color=hover_map.get(color_type, hover_map['primary']),
        width=AppStyles.SIZES['button_width'],
        height=AppStyles.SIZES['button_height'],
        corner_radius=6,                 # Reducido de 8
        font=AppStyles.FONTS['button'],
        **kwargs
    )

def create_progress_bar(parent, color='primary'):
    """Crea una barra de progreso estilizada"""
    color_map = {
        'primary': AppStyles.COLORS['primary'],
        'warning': AppStyles.COLORS['warning']
    }
    
    return ctk.CTkProgressBar(
        parent,
        width=AppStyles.SIZES['progress_width'],
        height=8,                         # Reducido de 12
        corner_radius=4,                   # Reducido de 6
        fg_color=AppStyles.COLORS['bg_darker'],
        progress_color=color_map.get(color, color_map['primary']),
        border_width=0                     # Sin borde para ahorrar espacio
    )

def create_status_label(parent, text="", **kwargs):
    """Crea una etiqueta de estado"""
    return ctk.CTkLabel(
        parent,
        text=text,
        font=AppStyles.FONTS['small'],     # Usar fuente pequeña
        text_color=AppStyles.COLORS['text_secondary'],
        **kwargs
    )

def create_section_frame(parent, title=None):
    """Crea un frame con estilo de sección - MÁS COMPACTO"""
    frame = ctk.CTkFrame(
        parent,
        fg_color=AppStyles.COLORS['bg_dark'],
        corner_radius=6                    # Reducido de 10
    )
    
    if title:
        header = ctk.CTkFrame(frame, fg_color="transparent", height=20)  # Reducido de 30
        header.pack(fill="x", padx=8, pady=(5, 2))  # Padding reducido
        
        ctk.CTkLabel(
            header,
            text=title,
            font=AppStyles.FONTS['subtitle'],
            text_color=AppStyles.COLORS['primary']
        ).pack(side="left")
        
        ctk.CTkFrame(header, height=1, fg_color=AppStyles.COLORS['border']).pack(fill="x", pady=(3, 0))  # Reducido
    
    return frame