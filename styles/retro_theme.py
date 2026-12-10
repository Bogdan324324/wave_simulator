import os
import ctypes
from tkinter import ttk


class RetroTheme:
    BG_COLOR = "#C0C0C0"
    ACTIVE_BG = "#A0A0A0"
    TEXT_COLOR = "#000000"
    TITLE_BG = "#000080"
    TITLE_FG = "#FFFFFF"

    @staticmethod
    def _load_custom_font():
        """Пробует загрузить ретро-шрифт без установки в систему (только Windows)"""
        try:
            font_path = os.path.join(
                os.path.dirname(__file__), "assets", "Perfect DOS VGA 437.ttf"
            )
            if os.path.exists(font_path):
                FR_PRIVATE = 0x10
                ctypes.windll.gdi32.AddFontResourceExW(font_path, FR_PRIVATE, 0)
                return "Perfect DOS VGA 437"
        except (AttributeError, OSError):
            pass
        return "MS Sans Serif"

    @staticmethod
    def apply(root):
        font_family = RetroTheme._load_custom_font()
        style = ttk.Style(root)
        style.theme_use('classic')

        style.configure('TFrame', background=RetroTheme.BG_COLOR)
        style.configure(
            'TLabel',
            background=RetroTheme.BG_COLOR,
            foreground=RetroTheme.TEXT_COLOR,
            font=(font_family, 11),
        )
        style.configure(
            'TButton',
            font=(font_family, 11),
            relief='raised',
            borderwidth=2,
        )
        style.configure(
            'TLabelframe',
            background=RetroTheme.BG_COLOR,
            borderwidth=2,
            relief='groove',
        )
        style.configure(
            'TLabelframe.Label',
            background=RetroTheme.BG_COLOR,
            font=(font_family, 11, 'bold'),
        )