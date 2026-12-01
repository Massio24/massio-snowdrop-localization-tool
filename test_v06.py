import tempfile, unittest, subprocess, sys, time
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace
import massio_snowdrop as core
from massio_gui import App, engine_command
from i18n import load_language, save_language, load_target, save_target, set_language, tr, error_text
from target_languages import LANGUAGES

class V06Tests(unittest.TestCase):
    def test_all_catalog_headers_and_default(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); a=p/'a.locpackbin'; rid='00'*15+'01'
            data=core.build(7,[core.Record(bytes.fromhex(rid)+bytes(16),'Original {name}')]); a.write_bytes(data)
            for code,(_,_,plural) in LANGUAGES.items():
                out=p/f'{code}.po'; core.export_po(SimpleNamespace(original=a,output=out,reference=None,recover_reference=False,language=code))
                raw=out.read_text(encoding='utf-8'); self.assertIn(f'Language: {code}\\n',raw); self.assertIn(f'Plural-Forms: {plural}\\n',raw)
                self.assertEqual(core.po_read(out)[rid][0:2],('Original {name}',''))
                built=p/f'{code}.locpackbin'; core.import_po(SimpleNamespace(original=a,po=out,output=built)); self.assertEqual(built.read_bytes(),data)
            out=p/'default.po'; core.export_po(SimpleNamespace(original=a,output=out,reference=None,recover_reference=False)); self.assertIn('Language: uk\\n',out.read_text())
            with self.assertRaises(ValueError): core.export_po(SimpleNamespace(original=a,output=p/'bad.po',reference=None,recover_reference=False,language='invalid'))
            self.assertFalse((p/'bad.po').exists()); self.assertEqual(a.read_bytes(),data)
    def test_preferences(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'settings.json'; save_language('en',p); save_target('pl',p); self.assertEqual(load_language(p),'en'); self.assertEqual(load_target(p),'pl')
            save_language('uk',p); self.assertEqual(load_target(p),'pl'); save_target('ja',p); self.assertEqual(load_language(p),'uk')
            p.write_text('{"target_language": []}'); self.assertEqual(load_target(p),'uk')
    def test_names_and_gui_export(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); prefs=p/'settings.json'; save_language('en',prefs); app=App(prefs); app.withdraw()
            try:
                self.assertIsNotNone(app.brand_image); self.assertEqual(app.brand_image.width(),64)
                f=app.forms['import']; f['original'].set(str(p/'subtitles.locpackbin')); self.assertTrue(Path(f['out'].get()).name.startswith('subtitles_'))
                f['out'].set(str(p/'custom.locpackbin')); f['original'].set(str(p/'menus.locpackbin')); self.assertEqual(f['out'].get(),str(p/'custom.locpackbin'))
                app.new_name('import'); self.assertTrue(Path(f['out'].get()).name.startswith('menus_'))
                a=p/'source.locpackbin'; a.write_bytes(core.build(6,[core.Record(bytes.fromhex('00'*15+'01')+bytes(8),'Test')]))
                f=app.forms['export']; f['original'].set(str(a)); self.assertTrue(Path(f['out'].get()).name.startswith('source_')); f['out'].set(str(p/'polish.po'))
                app.target_combo.set(app.target_labels['pl']); app.change_target(); self.assertEqual(load_target(prefs),'pl')
                app.language.set('Українська'); app.change_language(); self.assertEqual(app.target_combo.get(),'Польська (pl)'); self.assertEqual(app.forms['export']['out'].get(),str(p/'polish.po'))
                app.language.set('English'); app.change_language(); self.assertEqual(app.target_combo.get(),'Polish (pl)')
                app.launch('export'); deadline=time.monotonic()+15
                while app.busy and time.monotonic()<deadline: app.update(); time.sleep(.02)
                self.assertFalse(app.busy); self.assertEqual(app.last_result[2],0); self.assertIn('Language: pl\\n',(p/'polish.po').read_text())
            finally: app.destroy()
            app=App(prefs); app.withdraw()
            try: self.assertEqual(app.target_code,'pl'); self.assertEqual(app.target_combo.get(),'Polish (pl)')
            finally: app.destroy()
    def test_diagnostics_and_confirmation(self):
        set_language('en')
        try:
            self.assertEqual(tr('Зберегти 1 рішення у нових PO?\nВхідні файли не змінюються.\n{dest}').splitlines()[0],'Save 1 decision in new PO files?')
            self.assertEqual(error_text('Запис 1: Повторний ID'),'Record 1: Duplicate ID')
            self.assertEqual(error_text('Збірку заблоковано: 2 проблем. Файл не створено.'),'Build blocked: 2 issues. No file was created.')
        finally: set_language('uk')
if __name__=='__main__': unittest.main()
