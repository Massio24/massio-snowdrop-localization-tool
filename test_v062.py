import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
import tkinter as tk
from tkinter import ttk
from unittest.mock import patch
from i18n import set_language, save_language
from massio_gui import App, ReviewWindow
from text_actions import shortcut, perform, make_menu, install, selection

class ShortcutTests(unittest.TestCase):
    def test_windows_codes_and_layouts(self):
        for k, latin, cyr, action in [(65,'a','Cyrillic_ef','all'),(67,'c','Cyrillic_es','copy'),(86,'v','Cyrillic_em','paste'),(88,'x','Cyrillic_che','cut')]:
            for sym in (latin,cyr,'??'):
                self.assertEqual(shortcut(SimpleNamespace(state=4,keycode=k,keysym=sym),True),action)
            self.assertEqual(shortcut(SimpleNamespace(state=4,keycode=0,keysym=cyr),False),action)
            for state in (0,5,12,132,0x20004):
                self.assertIsNone(shortcut(SimpleNamespace(state=state,keycode=k,keysym=latin),True))
        self.assertIsNone(shortcut(SimpleNamespace(state=4,keycode=90,keysym='z'),True))

class WidgetTests(unittest.TestCase):
    def setUp(self):
        self.root=tk.Tk(); self.root.geometry('400x240'); self.root.update()
    def tearDown(self):
        self.root.destroy(); set_language('uk')
    def test_entry_paste_cut_copy_and_selection(self):
        e=ttk.Entry(self.root); e.pack(); install(e); install(e); e.insert(0,'old'); self.root.update(); e.focus_force(); self.root.update()
        e.clipboard_clear(); e.clipboard_append('C:/Тест/plik.po')
        e.event_generate('<Control-KeyPress-a>'); self.root.update(); self.assertEqual(selection(e),(0,3))
        e.event_generate('<Control-KeyPress-v>'); self.root.update(); self.assertEqual(e.get(),'C:/Тест/plik.po')
        perform(e,'all'); perform(e,'copy'); self.assertEqual(e.clipboard_get(),e.get()); perform(e,'cut'); self.assertEqual(e.get(),'')
        perform(e,'paste'); self.assertEqual(e.get(),'C:/Тест/plik.po')
        perform(e,'all'); e.clipboard_clear(); e.clipboard_append('one\ntwo'); perform(e,'paste'); self.assertEqual(e.get(),'C:/Тест/plik.po')
        perform(e,'delete'); self.assertEqual(e.get(),'')
    def test_readonly_and_context_language(self):
        t=tk.Text(self.root); t.pack(); t.insert('1.0','Original\nТекст'); t.configure(state='disabled'); install(t)
        perform(t,'all'); perform(t,'copy'); self.assertEqual(t.clipboard_get(),'Original\nТекст')
        for a in ('paste','cut','delete'): perform(t,a)
        self.assertEqual(t.get('1.0','end-1c'),'Original\nТекст')
        for lang, labels in [('uk',['Вирізати','Копіювати','Вставити','Видалити','Виділити все']),('en',['Cut','Copy','Paste','Delete','Select all'])]:
            set_language(lang); m=make_menu(t); ids=[0,1,2,3,5]
            self.assertEqual([m.entrycget(i,'label') for i in ids],labels)
            self.assertEqual([m.entrycget(i,'state') for i in ids],['disabled','normal','disabled','disabled','normal']); m.destroy()
    def test_editable_multiline_menu(self):
        t=tk.Text(self.root); t.pack(); t.insert('1.0','Old'); install(t); perform(t,'all'); t.clipboard_clear(); t.clipboard_append('Може, інші\nпішли...')
        set_language('en'); m=make_menu(t); m.invoke(2); self.assertEqual(t.get('1.0','end-1c'),'Може, інші\nпішли...'); m.destroy()
        perform(t,'all'); perform(t,'cut'); self.assertEqual(t.get('1.0','end-1c'),''); perform(t,'paste'); self.assertEqual(t.get('1.0','end-1c'),'Може, інші\nпішли...')
    def test_readonly_entry(self):
        e=ttk.Entry(self.root); e.insert(0,'keep'); e.state(['readonly']); install(e); perform(e,'all'); perform(e,'copy'); self.assertEqual(e.clipboard_get(),'keep')
        for a in ('paste','cut','delete'): perform(e,a)
        self.assertEqual(e.get(),'keep')

class IntegrationTests(unittest.TestCase):
    def test_app_and_review_after_language_switch(self):
        with tempfile.TemporaryDirectory() as d:
            prefs=Path(d)/'settings.json'; save_language('uk',prefs); app=App(prefs); app.update()
            def walk(w):
                yield w
                for c in w.winfo_children(): yield from walk(c)
            try:
                for lang in ('Українська','English','Українська'):
                    app.language.set(lang); app.change_language(); app.update()
                    fields=[w for w in walk(app.outer) if isinstance(w,(ttk.Entry,tk.Text)) and not isinstance(w,ttk.Combobox)]
                    self.assertGreater(len(fields),10); self.assertTrue(all(getattr(w,'_massio_text_actions',False) for w in fields))
                    self.assertEqual(str(app.log.cget('state')),'disabled')
                review=SimpleNamespace(conflicts={'id':('Original','Перший','Другий')},decisions={})
                win=ReviewWindow(app,review); app.update()
                for t in win.texts:
                    self.assertTrue(t._massio_text_actions); self.assertEqual(str(t.cget('state')),'disabled')
                    before=t.get('1.0','end-1c'); perform(t,'all'); perform(t,'cut'); self.assertEqual(t.get('1.0','end-1c'),before)
                self.assertTrue(win.custom._massio_text_actions); perform(win.custom,'all'); win.custom.clipboard_clear(); win.custom.clipboard_append('Власний'); perform(win.custom,'paste'); self.assertEqual(win.custom.get('1.0','end-1c'),'Власний'); win.destroy()
            finally: app.destroy()
if __name__=='__main__': unittest.main()
