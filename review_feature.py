"""Explicit conflict decisions and PO statistics; standard library only."""
import ast
import hashlib
import json
from pathlib import Path
import re
import tempfile
from collections import Counter
import massio_snowdrop as core


def digest(data):
    return hashlib.sha256(data).hexdigest()


def parse(data):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / 'snapshot.po'
        p.write_bytes(data)
        return core.po_read(p)


def report_folder(path):
    p = Path(path).resolve()
    if p.name == 'backups' and (p.parent / 'sync_report.json').is_file():
        p = p.parent
    if not all((p / n).is_file() for n in ('sync_summary.txt', 'sync_conflicts.txt', 'sync_report.json')):
        raise ValueError('У папці немає повного звіту синхронізації. Оберіть папку sync_apply або sync_preview.')
    return p


def patch(data, entries, updates):
    if not updates:
        return data
    bom = data.startswith(b'\xef\xbb\xbf')
    lines = data.decode('utf-8-sig').split('\n')
    key = None; spans = []; i = 0
    while i < len(lines):
        m = re.fullmatch(r'(msgctxt|msgid|msgstr)\s+(".*")', lines[i].strip())
        if not m:
            i += 1; continue
        field, lit = m.groups(); j = i + 1; value = ast.literal_eval(lit)
        while j < len(lines) and lines[j].strip().startswith('"'):
            value += ast.literal_eval(lines[j].strip()); j += 1
        if field == 'msgctxt': key = value
        if field == 'msgstr':
            if key in updates:
                if entries[key][2] or value != entries[key][1]:
                    raise ValueError('Захист запису: ' + key)
                end = '\r' if lines[j-1].endswith('\r') else ''
                spans.append((i, j, 'msgstr ' + core.po_quote(updates[key]) + end, key))
            key = None
        i = j
    if len(spans) != len(updates) or {s[3] for s in spans} != set(updates):
        raise ValueError('Не вдалося однозначно знайти записи PO.')
    for start, end, new, _ in reversed(spans): lines[start:end] = [new]
    result = (b'\xef\xbb\xbf' if bom else b'') + '\n'.join(lines).encode('utf-8')
    expected = dict(entries)
    for k,t in updates.items(): expected[k] = (entries[k][0], t, False)
    if parse(result) != expected: raise ValueError('Контроль змін PO не пройдено.')
    return result


class Review:
    def __init__(self, folder):
        self.folder = report_folder(folder)
        self.report_bytes = (self.folder / 'sync_report.json').read_bytes()
        self.report = json.loads(self.report_bytes.decode('utf-8-sig'))
        if self.report['mode'] != 'apply':
            raise ValueError('Для редагування потрібен звіт режиму apply. Спочатку створіть нові PO.')
        roles = {i['role']: i for i in self.report['inputs']}
        self.originals = [Path(roles[r]['path']) for r in ('original_left','original_right')]
        self.original_hashes = [roles[r]['sha256'] for r in ('original_left','original_right')]
        names = [Path(roles[r]['path']).name for r in ('po_left','po_right')]
        if names[0].casefold() == names[1].casefold(): raise ValueError('Однакові назви PO.')
        self.paths = [self.folder / n for n in names]
        self.blobs = [p.read_bytes() for p in self.paths]
        if any(digest(b) != self.report['output_sha256'].get(p.name) for p,b in zip(self.paths,self.blobs)):
            raise ValueError('PO змінилися після синхронізації. Створіть новий звіт; старий не можна застосувати.')
        orig = [p.read_bytes() for p in self.originals]
        if [digest(b) for b in orig] != self.original_hashes: raise ValueError('Англійські оригінали змінилися.')
        packs = [core.read_pack(b) for b in orig]
        if any(v != 7 for v,_ in packs): raise ValueError('Потрібні оригінали субтитрів типу 7.')
        bases = [{r.key:r for r in records} for _,records in packs]
        self.entries = [parse(b) for b in self.blobs]
        self.conflicts = {}
        for item in self.report['manual_review']:
            if item['reason'] != 'translation_conflict': continue
            k = item['id']; l,r = [e.get(k) for e in self.entries]; a,b = [x.get(k) for x in bases]
            if not l or not r or not a or not b or a.prefix != b.prefix or a.text != b.text or l[0] != a.text or r[0] != b.text: continue
            if l[2] or r[2] or not l[1] or not r[1] or l[1] == r[1]: continue
            if core.issues(l[0],l[1]) or core.issues(r[0],r[1]): continue
            if (l[1],r[1]) != (item['translation_left'],item['translation_right']): continue
            self.conflicts[k] = (l[0],l[1],r[1])
        self.decisions = {}

    def decide(self, key, choice, custom=''):
        src,l,r = self.conflicts[key]
        if choice == 'skip': self.decisions.pop(key,None); return
        if choice not in ('left','right','custom','both'): raise ValueError('Невідоме рішення.')
        text = {'left':l,'right':r,'custom':custom,'both':None}[choice]
        if text is not None:
            if not text.strip(): raise ValueError('Переклад не може бути порожнім.')
            bad = core.issues(src,text)
            if bad: raise ValueError('Некоректний переклад: '+', '.join(bad))
        self.decisions[key] = (choice,text)

    def save(self, output):
        output = Path(output).resolve()
        if output.exists(): raise ValueError('Папка результату вже існує.')
        if not self.decisions: raise ValueError('Спочатку підтвердьте хоча б одне рішення.')
        if any(p.read_bytes() != b for p,b in zip(self.paths,self.blobs)) or (self.folder/'sync_report.json').read_bytes()!=self.report_bytes:
            raise ValueError('Вхідні PO або звіт змінилися. Відкрийте новий звіт.')
        if [digest(p.read_bytes()) for p in self.originals] != self.original_hashes: raise ValueError('Оригінали змінилися.')
        updates = [{},{}]; decisions=[]
        for k,(choice,t) in self.decisions.items():
            src,l,r=self.conflicts[k]
            if t is not None:
                for i,old in enumerate((l,r)):
                    if old != t: updates[i][k]=t
            decisions.append(dict(id=k,choice=choice,original=src,before=[l,r],after=[l,r] if t is None else [t,t]))
        results = [patch(b,e,u) for b,e,u in zip(self.blobs,self.entries,updates)]
        if any(p.read_bytes() != b for p,b in zip(self.paths,self.blobs)): raise ValueError('PO змінилися під час підготовки.')
        output.mkdir(); (output/'backups').mkdir()
        for p,old,new in zip(self.paths,self.blobs,results):
            core.write_new(output/'backups'/p.name,old); core.write_new(output/p.name,new)
        log=dict(source_report=str(self.folder),decisions=decisions,changed_left=len(updates[0]),changed_right=len(updates[1]),unreviewed=len(self.conflicts)-len(self.decisions),output_sha256={p.name:digest(b) for p,b in zip(self.paths,results)})
        core.write_new(output/'resolution_report.json',(json.dumps(log,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
        return log


def po_stats(original, po):
    _, records = core.read_pack(Path(original).read_bytes())
    entries = core.po_read(Path(po))
    base = {r.key:r.text for r in records if r.text}
    counts = Counter()
    for k,src in base.items():
        e = entries.get(k)
        if e is None: counts['missing']+=1
        elif e[0]!=src: counts['invalid']+=1
        elif e[2]: counts['fuzzy']+=1
        elif not e[1]: counts['empty']+=1
        elif core.issues(src,e[1]): counts['invalid']+=1
        elif e[1]==src: counts['same']+=1
        else: counts['approved']+=1
    return dict(total=len(base),unknown=len(entries.keys()-base.keys()),**{k:counts[k] for k in ('missing','invalid','fuzzy','empty','same','approved')})
