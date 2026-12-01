import tempfile, unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch, Mock
import tkinter as tk
import massio_snowdrop as core
import window_brand as brand
from app_version import PROJECT_ID, APP_VERSION
from massio_gui import App
from i18n import save_language

class PatchTests(unittest.TestCase):
    def test_project_header(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); src=p/'source.locpackbin'; out=p/'export.po'
            raw=core.build(6,[core.Record(bytes.fromhex('00'*15+'01')+bytes(8),'Original')]); src.write_bytes(raw)
            core.export_po(SimpleNamespace(original=src,output=out,reference=None,recover_reference=False,language='pl'))
            self.assertIn(f'Project-Id-Version: {PROJECT_ID}\\n',out.read_text())
            self.assertIn('Language: pl\\n',out.read_text())
            built=p/'build.locpackbin'; core.import_po(SimpleNamespace(original=src,po=out,output=built)); self.assertEqual(raw,built.read_bytes())
    def test_windows_id_and_fallback_mock(self):
        shell=Mock(); shell.SetCurrentProcessExplicitAppUserModelID.return_value=0
        with patch.object(brand.os,'name','nt'), patch.object(brand.ctypes,'windll',SimpleNamespace(shell32=shell),create=True):
            self.assertIsNone(brand.set_process_app_id()); shell.SetCurrentProcessExplicitAppUserModelID.assert_called_once_with(brand.APP_ID)
            shell.SetCurrentProcessExplicitAppUserModelID.return_value=-1
            self.assertIn('FFFFFFFF',brand.set_process_app_id())
        win=Mock(); assets=Path(__file__).parent
        with patch.object(brand.os,'name','nt'),patch.object(brand.tk,'PhotoImage',return_value=object()):
            self.assertIsNone(brand.set_window_icon(win,assets,True)); win.iconbitmap.assert_not_called()
            win.iconphoto.side_effect=tk.TclError('mock error'); self.assertIsNone(brand.set_window_icon(win,assets,True)); self.assertEqual(win.iconbitmap.call_count,2)
    def test_gui_brand_and_build_names(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); prefs=p/'settings.json'; save_language('en',prefs); app=App(prefs); app.withdraw()
            try:
                self.assertIn(APP_VERSION,app.title()); self.assertIsNotNone(app.brand_image)
                self.assertEqual([x.width() for x in app._massio_icons],[32,16,48,64]); self.assertNotIn('Branding warning',app.log.get('1.0','end'))
                f=app.forms['import']; f['original'].set(str(p/'subtitles.locpackbin')); self.assertTrue(Path(f['out'].get()).name.startswith('subtitles_'))
                f['out'].set(str(p/'manual.locpackbin')); f['original'].set(str(p/'menus.locpackbin')); self.assertEqual(f['out'].get(),str(p/'manual.locpackbin'))
            finally: app.destroy()
if __name__=='__main__': unittest.main()
