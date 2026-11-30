import tempfile, unittest, subprocess, sys, json
from pathlib import Path
from unittest.mock import patch
import massio_snowdrop as core
from review_feature import Review, report_folder, po_stats
from massio_gui import App, ReviewWindow

class ReviewTests(unittest.TestCase):
    def test_review(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d); a=p/'a.locpackbin'; b=p/'b.locpackbin'; l=p/'left.po'; r=p/'right.po'
            ids=[f'{i:032X}' for i in range(1,5)]
            src=['Test<split norm="0.95">','Another','Third','Fourth']
            data=core.build(7,[core.Record(bytes.fromhex(k)+bytes(16),s) for k,s in zip(ids,src)])
            a.write_bytes(data); b.write_bytes(data)
            def write(path,values,flags):
                path.write_bytes(('\r\n\r\n'.join(('#, fuzzy\r\n' if f else '')+'msgctxt '+core.po_quote(k)+'\r\nmsgid '+core.po_quote(s)+'\r\nmsgstr '+core.po_quote(t) for k,s,t,f in zip(ids,src,values,flags))+'\r\n').encode('utf-8-sig'))
            write(l,['Тест<split norm="0.95">','Інше','Третє','Четверте'],[False,False,True,False])
            write(r,['Проба<split norm="0.95">','Ще','Третій',''],[False]*4)
            before=[x.read_bytes() for x in (l,r)]; out=p/'sync'
            subprocess.run([sys.executable,str(Path(core.__file__)),'sync',str(a),str(b),str(l),str(r),str(out),'--apply'],check=True,capture_output=True)
            self.assertEqual(report_folder(out/'backups'),out)
            with self.assertRaises(ValueError): report_folder(p)
            review=Review(out); self.assertEqual(set(review.conflicts),set(ids[:2]))
            with self.assertRaises(ValueError): review.decide(ids[0],'custom','Без тегу')
            review.decide(ids[0],'custom','Варіант<split norm="0.95">'); review.decide(ids[1],'both')
            dest=p/'resolved'; report=review.save(dest)
            self.assertEqual((report['changed_left'],report['changed_right']),(1,1))
            for f in (l,r):
                self.assertEqual((dest/'backups'/f.name).read_bytes(),(out/f.name).read_bytes())
                old=core.po_read(out/f.name); new=core.po_read(dest/f.name)
                self.assertEqual(new[ids[0]][1],'Варіант<split norm="0.95">')
                for k in ids[1:]: self.assertEqual(old[k],new[k])
            self.assertEqual([x.read_bytes() for x in (l,r)],before)
            self.assertEqual(po_stats(a,dest/'left.po')['approved'],3)
            self.assertEqual(po_stats(a,dest/'left.po')['fuzzy'],1)
            app=App(p/"gui-test-settings.json"); app.withdraw()
            try:
                app.last_sync=out
                win=ReviewWindow(app,Review(out)); app.update(); win.choose('left')
                self.assertEqual(win.review.decisions[ids[0]][0],'left')
                with patch('massio_gui.messagebox.askyesno',return_value=True): win.save()
                self.assertTrue((app.last_folder/'resolution_report.json').is_file())
                app.forms['stats']['original'].set(str(a)); app.forms['stats']['po'].set(str(l)); app.show_stats()
                self.assertIn('3 / 4',app.log.get('1.0','end'))
            finally: app.destroy()
            (out/'left.po').write_bytes(b'changed')
            with self.assertRaises(ValueError): Review(out)
            with self.assertRaises(ValueError): review.save(p/'stale')

if __name__=='__main__': unittest.main()
