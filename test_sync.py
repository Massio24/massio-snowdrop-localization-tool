"""Regression tests for sync, runnable with py -3 -m unittest -v test_sync."""
import contextlib
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
import massio_snowdrop as m
from sync_feature import run_sync

class SyncTests(unittest.TestCase):
    def test_transfer_conflicts_and_protection(self):
        with TemporaryDirectory() as d:
            d=Path(d); a=d/'left.bin'; b=d/'right.bin'; pl=d/'left.po'; pr=d/'right.po'
            orig=['Test','Again','Conflict','Draft','<split norm="0.95">Tag','Different','','','Same','Blank fuzzy','Metadata','Missing']
            rr=orig.copy(); rr[5]='[sighs] Different'; rr[6]='[sighs]'
            def records(texts,right=False):
                return [m.Record(i.to_bytes(16,'little')+bytes([1 if right and i==10 else 0])*16,t) for i,t in enumerate(texts)]
            a.write_bytes(m.build(7,records(orig))); b.write_bytes(m.build(7,records(rr,True)))
            def makepo(path,texts,translations,fuzzy,missing=()):
                lines=['msgid ""','msgstr ""','"Language: uk\\n"']
                for i,t in enumerate(texts):
                    if not t or i in missing: continue
                    lines+=['','#. Preserve this comment']+(['#, fuzzy'] if i in fuzzy else [])+[f'msgctxt "{i.to_bytes(16,"little").hex().upper()}"','msgid '+m.po_quote(t),'msgstr '+m.po_quote(translations.get(i,''))]
                path.write_bytes(b'\xef\xbb\xbf'+('\r\n'.join(lines)+'\r\n').encode())
            makepo(pl,orig,{0:'Тест',2:'Один',3:'Чернетка',4:'Без тегу',5:'Інакше',8:'Однаково',9:'Текст',10:'Дані',11:'Пропуск'},{3})
            makepo(pr,rr,{1:'Знову',2:'Два',8:'Однаково'},{9},(11,))
            old=[p.read_bytes() for p in (a,b,pl,pr)]
            def run(name,apply):
                out=d/name
                with contextlib.redirect_stdout(io.StringIO()): run_sync(SimpleNamespace(original_left=a,original_right=b,po_left=pl,po_right=pr,output=out,apply=apply),m)
                return out,json.loads((out/'sync_report.json').read_text())
            preview,report=run('preview',False)
            self.assertFalse((preview/pl.name).exists())
            out,actual=run('apply',True)
            self.assertEqual(report['statistics'],actual['statistics'])
            expected={'left_to_right':1,'right_to_left':1,'translation_conflict':1,'fuzzy_source_skipped':1,'invalid_approved_translation':1,'different_original':1,'one_original_empty':1,'empty_both':1,'same_approved':1,'fuzzy_target_empty':1,'different_metadata':1,'missing_po_entry':1}
            for k,n in expected.items(): self.assertEqual(actual['statistics'][k],n,k)
            self.assertEqual([p.read_bytes() for p in (a,b,pl,pr)],old)
            self.assertEqual((out/'backups'/pl.name).read_bytes(),old[2]); self.assertEqual((out/'backups'/pr.name).read_bytes(),old[3])
            self.assertEqual((out/pr.name).read_bytes(),old[3].replace(b'msgstr ""\r\n\r\n#. Preserve this comment\r\nmsgctxt "01000000000000000000000000000000"', 'msgstr "Тест"\r\n\r\n#. Preserve this comment\r\nmsgctxt "01000000000000000000000000000000"'.encode(),1))
            with self.assertRaises(ValueError): run('apply',True)
            # Wrong original text blocks output entirely.
            pl.write_bytes(old[2].replace(b'msgid "Test"',b'msgid "Wrong"'))
            with self.assertRaises(ValueError): run('bad',True)
            self.assertFalse((d/'bad').exists())

if __name__=='__main__': unittest.main()
