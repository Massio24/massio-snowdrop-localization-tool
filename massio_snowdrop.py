#!/usr/bin/env python3
"""Massio Snowdrop Localization Tool — Python 3.10+, stdlib only."""
import argparse
import ast
from collections import Counter
from dataclasses import dataclass
import hashlib
from pathlib import Path
import re
import struct
import sys
from target_languages import LANGUAGES

from app_version import ENGINE_VERSION as VERSION, PROJECT_ID
WIDTH = {6: 24, 7: 32}
TAG = re.compile(r'<[^<>\r\n]+>')
VAR = re.compile(r'\{[^{}\r\n]+\}|%(?:\d+\$)?[-+0 #]*\d*(?:\.\d+)?[diouxXeEfFgGcs]|\[pause\]')

@dataclass(frozen=True)
class Record:
    prefix: bytes
    text: str
    @property
    def key(self):
        return self.prefix[:16].hex().upper()


def header(data):
    if len(data) < 8:
        raise ValueError('Файл коротший за заголовок.')
    version, count = struct.unpack_from('<II', data)
    if version not in WIDTH or count > 2_000_000:
        raise ValueError(f'Непідтримуваний заголовок: {version}, {count}')
    return version, count, WIDTH[version]


def one(data, p, width):
    if p + width + 2 > len(data):
        raise ValueError('Неповний заголовок запису')
    length = struct.unpack_from('<H', data, p + width)[0]
    end = p + width + 2 + length
    if end > len(data):
        raise ValueError('Текст виходить за межі файла')
    return Record(data[p:p+width], data[p+width+2:end].decode('utf-8')), end


def read_pack(data):
    v, n, w = header(data)
    p, records, keys = 8, [], set()
    for i in range(n):
        try:
            r, p = one(data, p, w)
            if r.key in keys:
                raise ValueError('Повторний ID')
            keys.add(r.key)
            records.append(r)
        except (ValueError, UnicodeError, struct.error) as exc:
            raise ValueError(f'Запис {i+1}: {exc}') from exc
    if p != len(data):
        raise ValueError(f'Зайві байти після записів: {len(data)-p}')
    return v, records


def build(v, records):
    out = bytearray(struct.pack('<II', v, len(records)))
    for r in records:
        b = r.text.encode('utf-8')
        if len(r.prefix) != WIDTH[v] or len(b) > 65535:
            raise ValueError(f'Некоректний розмір запису {r.key}')
        out.extend(r.prefix)
        out.extend(struct.pack('<H', len(b)))
        out.extend(b)
    return bytes(out)


def get_reference(data, v, base, recover=False):
    if not recover:
        rv, rr = read_pack(data)
        if rv != v or {r.key for r in rr} != {r.key for r in base}:
            raise ValueError('ID або тип файла перекладу не збігаються з оригіналом.')
        return {r.key: r.text for r in rr}, []
    rv, n, w = header(data)
    if rv != v or n != len(base):
        raise ValueError('Відновлення неможливе: різні заголовки.')
    p, result, skipped = 8, {}, []
    for i, src in enumerate(base):
        try:
            r, q = one(data, p, w)
            if r.prefix[:16] != src.prefix[:16]:
                raise ValueError('ID не збігається')
            if i+1 < n and data[q:q+16] != base[i+1].prefix[:16]:
                # The next record itself may be damaged; current record can still be valid.
                if base[i+1].text or i+2 >= n or data.find(base[i+2].prefix[:16], q, q+w+2+16) < 0:
                    raise ValueError('Неочікувана межа наступного запису')
            if i+1 == n and q != len(data):
                raise ValueError('Неочікуваний кінець файла')
            result[src.key] = r.text
            p = q
        except (ValueError, UnicodeError, struct.error) as exc:
            # Conservative recovery: only a damaged empty source record, with a unique
            # following ID within the expected empty record size. No text is guessed.
            if src.text or i+1 == n:
                raise ValueError(f'Не вдалося зіставити запис {i+1}: {exc}') from exc
            nextid = base[i+1].prefix[:16]
            q = data.find(nextid, p+1, min(len(data), p+w+2+16))
            if q < 0 or q-p >= w+2 or data.find(nextid, q+1, min(len(data),p+w+2+16)) >= 0:
                raise ValueError(f'Небезпечне відновлення запису {i+1}') from exc
            skipped.append((i+1, src.key, w+2-(q-p)))
            p = q
    if p != len(data):
        raise ValueError('Не весь файл перекладу зіставлено.')
    return result, skipped


def po_quote(s):
    # gettext escape syntax; no unicode normalization.
    esc = {'\\':'\\\\', '"':'\\"', '\n':'\\n', '\r':'\\r', '\t':'\\t'}
    return '"'+''.join(esc.get(c, f'\\{ord(c):03o}' if ord(c)<32 or ord(c)==127 else c) for c in s)+'"'


def po_read(path):
    entries, current, flags, active = {}, {}, set(), None
    def finish():
        nonlocal current, flags, active
        if current:
            if 'msgid' not in current or 'msgstr' not in current:
                raise ValueError('Неповний PO-запис')
            if current['msgid'] or 'msgctxt' in current:
                key = current.get('msgctxt')
                if not key or key in entries:
                    raise ValueError(f'Відсутній або повторний msgctxt: {key}')
                entries[key] = (current['msgid'], current['msgstr'], 'fuzzy' in flags)
        current, flags, active = {}, set(), None
    for line_no, raw in enumerate(path.read_text(encoding='utf-8-sig').split('\n'), 1):
        line = raw.strip()
        if not line:
            finish(); continue
        if line.startswith('#'):
            if 'msgstr' in current:
                finish()
            if line.startswith('#,'):
                flags.update(x.strip() for x in line[2:].split(','))
            continue
        m = re.fullmatch(r'(msgctxt|msgid|msgstr)\s+(".*")', line)
        if m:
            k, literal = m.groups()
            if k in current or (k in ('msgctxt','msgid') and 'msgstr' in current):
                finish()
            active = k
        elif line.startswith('"') and active:
            k, literal = active, line
        else:
            raise ValueError(f'Непідтримуваний PO-синтаксис у рядку {line_no} (plural тощо).')
        try:
            value = ast.literal_eval(literal)
            if not isinstance(value,str): raise ValueError('Не текст')
        except (ValueError, SyntaxError) as exc:
            raise ValueError(f'Некоректні лапки PO: рядок {line_no}') from exc
        current[k] = current.get(k,'') + value
    finish()
    return entries


def issues(src, dst):
    found = []
    if TAG.findall(src) != TAG.findall(dst): found.append('теги / порядок тегів')
    if Counter(VAR.findall(src)) != Counter(VAR.findall(dst)): found.append('плейсхолдери')
    if '\x00' in dst and '\x00' not in src: found.append('нульовий символ')
    if len(dst.encode('utf-8')) > 65535: found.append('довжина UTF-8 понад 65535')
    return found


def write_new(path, data):
    # Never overwrite existing files, including game files.
    with path.open('xb') as f: f.write(data)


def export_po(args):
    v, base = read_pack(args.original.read_bytes())
    ref, skipped = ({}, []) if args.reference is None else get_reference(args.reference.read_bytes(), v, base, args.recover_reference)
    print('Записів:',len(base), 'пропущено пошкоджених:', len(skipped))
    for item in skipped: print('Пропущено:', *item)
    lines = ['msgid ""', 'msgstr ""']
    target = getattr(args, 'language', 'uk')
    if target not in LANGUAGES: raise ValueError('Непідтримувана цільова мова.')
    for field in [f'Project-Id-Version: {PROJECT_ID}\n',f'Language: {target}\n','MIME-Version: 1.0\n','Content-Type: text/plain; charset=UTF-8\n','Content-Transfer-Encoding: 8bit\n',f'Plural-Forms: {LANGUAGES[target][2]}\n']:
        lines.append(po_quote(field))
    seeded = 0
    for r in base:
        if not r.text: continue
        tr = ref.get(r.key,'')
        if tr == r.text: tr = ''
        lines.append('')
        if tr:
            seeded += 1
            lines.extend(['#. Чернетка зі стороннього перекладу; перевірити за оригіналом.', '#, fuzzy'])
        lines.extend(['msgctxt '+po_quote(r.key),'msgid '+po_quote(r.text),'msgstr '+po_quote(tr)])
    write_new(args.output, ('\n'.join(lines)+'\n').encode('utf-8'))
    print('Експортовано:', sum(bool(r.text) for r in base), 'чернеток:',seeded, '->',args.output)


def import_po(args):
    v, base = read_pack(args.original.read_bytes())
    entries = po_read(args.po)
    expected = {r.key:r for r in base if r.text}
    unknown = entries.keys()-expected.keys()
    if unknown: raise ValueError(f'Невідомі ID у PO: {len(unknown)}; приклад {next(iter(unknown))}')
    problems, output, changed, fuzzy = [], [], 0, 0
    for r in base:
        if r.key not in entries:
            output.append(r); continue
        src, dst, is_fuzzy = entries[r.key]
        if src != r.text:
            problems.append((r.key,'msgid не збігається з оригіналом')); output.append(r); continue
        if is_fuzzy:
            fuzzy += 1; output.append(r); continue
        if not dst or dst == src:
            output.append(r); continue
        bad = issues(src,dst)
        if bad:
            problems.append((r.key, ', '.join(bad))); output.append(r); continue
        changed += 1
        output.append(Record(r.prefix,dst))
    if problems:
        for k,msg in problems[:30]: print(k,msg,file=sys.stderr)
        raise ValueError(f'Збірку заблоковано: {len(problems)} проблем. Файл не створено.')
    data = build(v, output)
    if read_pack(data) != (v, output): raise ValueError('Внутрішня перевірка не пройшла.')
    write_new(args.output, data)
    print(f'Змінено: {changed}; fuzzy пропущено: {fuzzy}; записів: {len(base)} -> {args.output}')


def verify(args):
    data = args.original.read_bytes(); v, records = read_pack(data)
    if build(v,records) != data: raise ValueError('Побайтова перевірка не пройшла')
    print(f'Тип {v}; записів {len(records)}; непорожніх {sum(bool(r.text) for r in records)}; round-trip: OK')
    print('SHA-256:',hashlib.sha256(data).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=f'Massio Snowdrop Localization Tool {VERSION}')
    sub = parser.add_subparsers(dest='cmd',required=True)
    p = sub.add_parser('verify'); p.add_argument('original',type=Path); p.set_defaults(run=verify)
    p = sub.add_parser('export'); p.add_argument('original',type=Path); p.add_argument('output',type=Path); p.add_argument('--language',choices=LANGUAGES,default='uk',help='Target gettext catalog language'); p.add_argument('--reference',type=Path); p.add_argument('--recover-reference',action='store_true'); p.set_defaults(run=export_po)
    p = sub.add_parser('import'); p.add_argument('original',type=Path); p.add_argument('po',type=Path); p.add_argument('output',type=Path); p.set_defaults(run=import_po)
    p = sub.add_parser('sync', help='Безпечна двостороння синхронізація PO субтитрів')
    for name in ('original_left','original_right','po_left','po_right','output'):
        p.add_argument(name,type=Path)
    p.add_argument('--apply',action='store_true',help='Створити нові PO та резервні копії; без прапорця тільки звіт')
    def sync_run(args):
        import sync_feature
        sync_feature.run_sync(args,sys.modules[__name__])
    p.set_defaults(run=sync_run)
    args=parser.parse_args()
    try:
        if getattr(args,'recover_reference',False) and args.reference is None: raise ValueError('--recover-reference потребує --reference')
        args.run(args)
    except (ValueError,OSError,UnicodeError,struct.error) as exc:
        print('Помилка:',exc,file=sys.stderr); return 1
    return 0

if __name__ == '__main__':
    sys.exit(main())
