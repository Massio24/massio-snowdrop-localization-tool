"""Smoke test of the GUI and subprocess interface; needs a graphical display."""
import json
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import patch
import massio_snowdrop as core
from massio_gui import App

class GuiTests(unittest.TestCase):
    def test_operations(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); a=p/'nocc.locpackbin'; b=p/'cc.locpackbin'; pl=p/'left.po'; pr=p/'right.po'
            rid='00000000000000000000000000000001'
            data=core.build(7,[core.Record(bytes.fromhex(rid)+bytes(16),'Test')]); a.write_bytes(data); b.write_bytes(data)
            def po(path,t): path.write_text(f'msgctxt "{rid}"\nmsgid "Test"\nmsgstr "{t}"\n',encoding='utf-8')
            po(pl,'Тест'); po(pr,''); before=[x.read_bytes() for x in (a,b,pl,pr)]
            app=App(p/"gui-test-settings.json"); app.withdraw()
            def fields(action,**values):
                for k,v in values.items(): app.forms[action][k].set(str(v))
            def run(action,apply=False):
                app.launch(action,apply); deadline=time.monotonic()+30
                while app.busy and time.monotonic()<deadline: app.update(); time.sleep(.02)
                self.assertFalse(app.busy); self.assertEqual(app.last_result[2],0,app.log.get('1.0','end')); return app.last_result[1]
            try:
                fields('verify',original=a); run('verify'); self.assertIn('round-trip: OK',app.log.get('1.0','end'))
                fields('export',original=a,out=p/'export.po'); run('export'); self.assertEqual(core.po_read(p/'export.po')[rid][1],'')
                fields('sync',left=a,right=b,pl=pl,pr=pr,out=p)
                preview=run('sync'); self.assertFalse((preview/'right.po').exists())
                self.assertEqual(json.loads((preview/'sync_report.json').read_text())['statistics']['left_to_right'],1)
                with patch('massio_gui.messagebox.askyesno',return_value=True): out=run('sync',True)
                self.assertEqual(core.po_read(out/'right.po')[rid][1],'Тест')
                self.assertEqual((out/'backups'/'right.po').read_bytes(),before[3])
                app.show_report('sync_conflicts.txt'); self.assertIn('не виявлено',app.log.get('1.0','end'))
                app.show_transfers(); self.assertIn('Тест',app.log.get('1.0','end'))
                fields('import',original=b,po=out/'right.po',out=p/'build.locpackbin'); run('import')
                self.assertEqual(core.read_pack((p/'build.locpackbin').read_bytes())[1][0].text,'Тест')
                self.assertEqual([x.read_bytes() for x in (a,b,pl,pr)],before)
                with patch('massio_gui.messagebox.showerror') as err: app.launch('import'); err.assert_called_once()
            finally: app.destroy()

if __name__=='__main__': unittest.main()
