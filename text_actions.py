"""Text field shortcuts and context menus (no global keyboard hooks)."""
import tkinter as tk
from tkinter import ttk
from i18n import tr

# Tk on Win32 reports virtual-key codes, even for Cyrillic keysyms.
# https://learn.microsoft.com/en-us/windows/win32/inputdev/virtual-key-codes
VK_ACTIONS = {0x41:'all', 0x43:'copy', 0x56:'paste', 0x58:'cut'}
KEY_ACTIONS = {'a':'all', 'c':'copy', 'v':'paste', 'x':'cut',
               'cyrillic_ef':'all', 'cyrillic_es':'copy',
               'cyrillic_em':'paste', 'cyrillic_che':'cut',
               'ф':'all', 'с':'copy', 'м':'paste', 'ч':'cut'}
MENU_ITEMS = (('cut','Вирізати','Ctrl+X'), ('copy','Копіювати','Ctrl+C'),
              ('paste','Вставити','Ctrl+V'), ('delete','Видалити','Del'),
              ('all','Виділити все','Ctrl+A'))


def shortcut(event, windows=False):
    # Leave Alt/AltGr, Shift and ordinary typing to Tk.
    if event.state & (0x1 | 0x8 | 0x80 | 0x20000):
        return None
    if not event.state & 0x4:
        return None
    if windows and event.keycode in VK_ACTIONS:
        return VK_ACTIONS[event.keycode]
    return KEY_ACTIONS.get(event.keysym.lower())


def editable(widget):
    if isinstance(widget, ttk.Entry):
        return not widget.instate(('disabled',)) and not widget.instate(('readonly',))
    return str(widget.cget('state')) == 'normal'


def selection(widget):
    if isinstance(widget, tk.Text):
        r = widget.tag_ranges('sel')
        return (r[0], r[1]) if len(r) == 2 else None
    return (widget.index('sel.first'), widget.index('sel.last')) if widget.selection_present() else None


def perform(widget, action):
    """Never modify a disabled/read-only field or cut without copying first."""
    is_text = isinstance(widget, tk.Text)
    sel = selection(widget)
    if action == 'all':
        if is_text:
            widget.tag_remove('sel', '1.0', 'end')
            widget.tag_add('sel', '1.0', 'end-1c')
        else:
            widget.selection_range(0, 'end')
        return
    if action in ('cut', 'paste', 'delete') and not editable(widget):
        return
    if action in ('copy', 'cut'):
        if not sel: return
        value = widget.get(*sel) if is_text else widget.get()[sel[0]:sel[1]]
        try:
            widget.clipboard_clear()
            widget.clipboard_append(value)
        except tk.TclError:
            return
        if action == 'cut': widget.delete(*sel)
    elif action == 'delete':
        if sel: widget.delete(*sel)
        else: widget.delete('insert')
    elif action == 'paste':
        try: value = widget.clipboard_get()
        except tk.TclError: return
        if not value: return
        # Path fields are single-line; do not inject multiline clipboard text.
        if not is_text and ('\n' in value or '\r' in value):
            value = value.rstrip('\r\n')
            if '\n' in value or '\r' in value or not value: return
        pos = sel[0] if sel else widget.index('insert')
        if sel: widget.delete(*sel)
        widget.insert(pos, value)
        if is_text:
            widget.mark_set('insert', f'{pos}+{len(value)}c')
            widget.see('insert')
        else:
            widget.icursor(pos+len(value))


def make_menu(widget):
    menu = tk.Menu(widget, tearoff=False)
    write = editable(widget)
    selected = selection(widget) is not None
    for action, label, key in MENU_ITEMS:
        if action == 'all': menu.add_separator()
        enabled = (action == 'all' or (action == 'copy' and selected)
                   or (action == 'cut' and write and selected)
                   or (action in ('delete','paste') and write))
        menu.add_command(label=tr(label), accelerator=key,
                         state='normal' if enabled else 'disabled',
                         command=lambda a=action: perform(widget,a))
    return menu


def install(widget):
    """Install before class bindings; only handle supported local text widgets."""
    if getattr(widget, '_massio_text_actions', False): return
    widget._massio_text_actions = True
    windows = widget.tk.call('tk','windowingsystem') == 'win32'
    def key(event):
        action = shortcut(event, windows)
        if action:
            perform(widget, action)
            return 'break'  # avoid a second native paste/cut
    def popup(event):
        widget.focus_set()
        old = getattr(widget,'_massio_menu',None)
        if old is not None: old.destroy()
        menu = widget._massio_menu = make_menu(widget)
        try: menu.tk_popup(event.x_root,event.y_root)
        finally: menu.grab_release()
        return 'break'
    widget.bind('<Control-KeyPress>', key, add='+')
    widget.bind('<Button-3>', popup, add='+')
