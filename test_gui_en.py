import json, tempfile, time, unittest
from pathlib import Path
from unittest.mock import patch
import massio_snowdrop as core
from massio_gui import App, ReviewWindow
from review_feature import Review
from i18n import save_language

class EnglishGuiTests(unittest.TestCase):
    def test_english_workflow(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); prefs=p/'settings.json'; save_language('en',prefs)
            a=p/'a.locpackbin'; b=p/'b.locpackbin'; pl=p/'left.po'; pr=p/'right.po'
            ids=[f'{i:032X}' for i in (1,2)]
            src=['Test','Another']
            data=core.build(7,[core.Record(bytes.fromhex(k)+bytes(16),s) for k,s in zip(ids,src)])
            a.write_bytes(data); b.write_bytes(data)
            def po(path,values):
                path.write_text('\n\n'.join('msgctxt '+core.po_quote(k)+'\nmsgid '+core.po_quote(s)+'\nmsgstr '+core.po_quote(t) for k,s,t in zip(ids,src,values))+'\n',encoding='utf-8')
            po(pl,['Тест','Інше']); po(pr,['Проба','']); before=[x.read_bytes() for x in (a,b,pl,pr)]
            app=App(prefs); app.withdraw()
            def fields(action,**values):
                for k,v in values.items(): app.forms[action][k].set(str(v))
            def run(action,apply=False):
                app.launch(action,apply); deadline=time.monotonic()+15
                while app.busy and time.monotonic()<deadline: app.update(); time.sleep(.02)
                self.assertFalse(app.busy); self.assertEqual(app.last_result[2],0,app.log.get('1.0','end')); return app.last_result[1]
            def log(): return app.log.get('1.0','end')
            try:
                self.assertEqual(app.tabs.tab(0,'text'),'Synchronization')
                fields('verify',original=a); run('verify'); self.assertIn('Type 7; records 2; nonempty 2',log())
                fields('export',original=a,out=p/'export.po'); run('export'); self.assertIn('Exported: 2 drafts: 0',log())
                fields('sync',left=a,right=b,pl=pl,pr=pr,out=p)
                with patch('massio_gui.messagebox.askyesno',return_value=True): out=run('sync',True)
                self.assertIn('Standard to closed captions: 1',log()); app.show_report('sync_conflicts.txt'); self.assertIn('Different nonempty translations',log()); self.assertIn('Проба',log())
                win=ReviewWindow(app,Review(out)); app.update(); self.assertEqual(win.title(),'Massio • Conflict manager'); win.choose('left'); self.assertIn('Decisions: 1',win.info.get())
                with patch('massio_gui.messagebox.askyesno',return_value=True) as confirm: win.save()
                self.assertIn('Save 1 decision in new PO files?',confirm.call_args.args[1])
                self.assertIn('Decisions saved: 1',log()); resolved=app.last_folder/'right.po'; self.assertEqual(core.po_read(resolved)[ids[0]][1],'Тест')
                fields('import',original=b,po=resolved,out=p/'built.locpackbin'); run('import'); self.assertIn('Changed: 2; fuzzy skipped: 0; records: 2',log())
                self.assertEqual([x.read_bytes() for x in (a,b,pl,pr)],before)
            finally: app.destroy()
if __name__=='__main__': unittest.main()
