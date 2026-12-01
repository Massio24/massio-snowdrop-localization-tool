"""Window branding: standard library only; native Windows grouping is best effort."""
import os
import ctypes
import tkinter as tk

APP_ID = 'MassioLocalizations.SnowdropLocalizationTool'


def set_process_app_id():
    """Set stable ID before Tk creates a window; return diagnostic on failure."""
    if os.name != 'nt':
        return None
    try:
        fn = ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID
        fn.argtypes = [ctypes.c_wchar_p]
        fn.restype = ctypes.c_long
        hr = fn(APP_ID)
        if hr < 0:
            return f'AppUserModelID HRESULT 0x{hr & 0xffffffff:08X}'
    except (AttributeError, OSError) as exc:
        return f'AppUserModelID: {exc}'
    return None


def set_window_icon(window, assets, default=False):
    """Use Tk's native photo icon support; use DIB ICO only as fallback on Windows."""
    images = []
    for size in (32, 16, 48, 64):
        try:
            images.append(tk.PhotoImage(master=window, file=str(assets / f'massio_icon_{size}.png')))
        except (tk.TclError, OSError):
            continue
    if images:
        try:
            window.iconphoto(default, *images)
            window._massio_icons = images
            return None
        except (tk.TclError, OSError) as exc:
            photo_error = str(exc)
    else:
        photo_error = 'PNG icon assets unavailable'
    if os.name == 'nt':
        try:
            ico = str(assets / 'massio_snowdrop.ico')
            if default:
                window.iconbitmap(default=ico)
            window.iconbitmap(ico)
            return None
        except (tk.TclError, OSError) as exc:
            return f'{photo_error}; ICO: {exc}'
    return photo_error
