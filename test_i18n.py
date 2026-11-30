import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from i18n import load_language, save_language, tr, set_language, error_text
from massio_gui import App, ReviewWindow

class LanguageTests(unittest.TestCase):
    def test_settings(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'settings.json'
            self.assertEqual(load_language(p),'uk')
            save_language('en',p); self.assertEqual(load_language(p),'en')
            p.write_text('{'); self.assertEqual(load_language(p),'uk')
            p.write_text('[]'); self.assertEqual(load_language(p),'uk')
        set_language('en')
        try:
            self.assertEqual(error_text('Некоректний переклад: теги / порядок тегів'),'Invalid translation: tags / tag order')
        finally: set_language('uk')
    def test_switch(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'settings.json'; app=App(p); app.withdraw()
            try:
                self.assertEqual(app.tabs.tab(0,'text'),'Синхронізація')
                app.forms['sync']['pl'].set('custom path/текст.po')
                app.tabs.select(2); app.display('Не змінювати текст перекладу')
                app.language.set('English'); app.change_language(); app.update()
                self.assertEqual([app.tabs.tab(i,'text') for i in range(6)],['Synchronization','Verification','Export PO','Build','Reports & conflicts','PO progress'])
                self.assertEqual(app.forms['sync']['pl'].get(),'custom path/текст.po')
                self.assertEqual(app.tabs.index('current'),2)
                self.assertEqual(app.log.get('1.0','end-1c'),'Не змінювати текст перекладу')
                self.assertEqual(load_language(p),'en')
                with patch('massio_gui.po_stats',return_value=dict(approved=1,total=2,fuzzy=0,empty=1,same=0,invalid=0,missing=0,unknown=0)):
                    app.show_stats(); self.assertIn('Approved changed translations: 1 / 2 (50.00%)',app.log.get('1.0','end'))
                app.language.set('Українська'); app.change_language(); self.assertEqual(app.tabs.tab(0,'text'),'Синхронізація')
                self.assertEqual(load_language(p),'uk')
            finally: app.destroy()
if __name__=='__main__': unittest.main()
