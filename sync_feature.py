"""Conservative PO synchronization. No third-party dependencies."""
import ast
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import tempfile


def run_sync(args, core):
    paths = [args.original_left, args.original_right, args.po_left, args.po_right]
    if len({p.resolve() for p in paths}) != 4:
        raise ValueError('Потрібні чотири різні вхідні файли.')
    if args.po_left.name.casefold() == args.po_right.name.casefold():
        raise ValueError('PO-файли повинні мати різні назви.')
    if args.output.exists():
        raise ValueError('Папка результату вже існує. Виберіть нову назву.')
    blobs = [p.read_bytes() for p in paths]
    v1, a = core.read_pack(blobs[0]); v2, b = core.read_pack(blobs[1])
    if v1 != 7 or v2 != 7:
        raise ValueError('Синхронізація призначена для двох файлів субтитрів типу 7.')
    left, right = ({r.key:r for r in seq} for seq in (a,b))
    def parse(data):
        # Reuse the verified v0.1 parser with a stable snapshot.
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'snapshot.po'; p.write_bytes(data)
            return core.po_read(p)
    pl, pr = map(parse, blobs[2:])
    for label, original, po in [('left',left,pl),('right',right,pr)]:
        bad = [k for k,e in po.items() if k not in original or not original[k].text or original[k].text != e[0]]
        if bad:
            raise ValueError(f'{label}: {len(bad)} ID/msgid не відповідають оригіналу; приклад {bad[0]}. Синхронізацію зупинено.')
    counts = Counter(); moves = [{},{}]; review=[]; changes=[]
    def note(kind,k,l,r,le,re_,details=None):
        counts[kind]+=1
        review.append(dict(reason=kind,id=k,original_left=l.text if l else None,original_right=r.text if r else None,
                           translation_left=le[1] if le else None,translation_right=re_[1] if re_ else None,
                           fuzzy_left=le[2] if le else None,fuzzy_right=re_[2] if re_ else None,details=details))
    for k in dict.fromkeys([*left,*right]):
        l,r=left.get(k),right.get(k); le,re_=pl.get(k),pr.get(k)
        if not l or not r:
            note('unique_id',k,l,r,le,re_); continue
        if not l.text and not r.text:
            counts['empty_both']+=1; continue
        if not l.text or not r.text:
            note('one_original_empty',k,l,r,le,re_); continue
        if l.text != r.text:
            note('different_original',k,l,r,le,re_,{'tags_differ':core.TAG.findall(l.text)!=core.TAG.findall(r.text)}); continue
        if l.prefix != r.prefix:
            note('different_metadata',k,l,r,le,re_); continue
        counts['eligible_originals']+=1
        if le is None or re_ is None:
            note('missing_po_entry',k,l,r,le,re_); continue
        lt,rt=le[1],re_[1]; lf,rf=le[2],re_[2]
        invalid={label:core.issues(l.text,t) for label,t,f in [('left',lt,lf),('right',rt,rf)] if t and not f and core.issues(l.text,t)}
        if invalid:
            note('invalid_approved_translation',k,l,r,le,re_,invalid); continue
        if lt and rt:
            if lt!=rt: note('translation_conflict',k,l,r,le,re_)
            elif lf or rf: counts['same_text_pending']+=1
            else: counts['same_approved']+=1
            continue
        if not lt and not rt:
            counts['both_untranslated']+=1; continue
        if lt:
            src,dst,source_fuzzy,target_fuzzy,target=lt,rt,lf,rf,1
        else:
            src,dst,source_fuzzy,target_fuzzy,target=rt,lt,rf,lf,0
        if source_fuzzy:
            counts['fuzzy_source_skipped']+=1; continue
        if target_fuzzy:
            note('fuzzy_target_empty',k,l,r,le,re_); continue
        moves[target][k]=src
        direction='left_to_right' if target==1 else 'right_to_left'
        counts[direction]+=1
        changes.append(dict(id=k,direction=direction,original=l.text,translation=src))
    def patch(data, entries, updates):
        if not updates: return data
        # Preserve BOM, line endings, comments, flags, msgid/msgctxt and other entries.
        bom=data.startswith(b'\xef\xbb\xbf'); txt=data.decode('utf-8-sig'); lines=txt.split('\n')
        key=None; spans=[]; i=0
        while i<len(lines):
            s=lines[i].strip()
            m=re.fullmatch(r'(msgctxt|msgid|msgstr)\s+(".*")',s)
            if not m: i+=1; continue
            field,lit=m.groups(); j=i+1; value=ast.literal_eval(lit)
            while j<len(lines) and lines[j].strip().startswith('"'):
                value+=ast.literal_eval(lines[j].strip()); j+=1
            if field=='msgctxt': key=value
            if field=='msgstr':
                if key in updates:
                    if value!='': raise ValueError(f'Захист: непорожній msgstr {key}')
                    end='\r' if lines[j-1].endswith('\r') else ''
                    spans.append((i,j,'msgstr '+core.po_quote(updates[key])+end,key))
                key=None
            i=j
        if {x[3] for x in spans}!=set(updates) or len(spans)!=len(updates):
            raise ValueError('Не вдалося однозначно знайти всі msgstr для зміни.')
        for start,end,new,key in reversed(spans): lines[start:end]=[new]
        result=(b'\xef\xbb\xbf' if bom else b'')+'\n'.join(lines).encode('utf-8')
        expected=dict(entries)
        for k,t in updates.items(): expected[k]=(entries[k][0],t,False)
        if parse(result)!=expected: raise ValueError('Контроль PO після зміни не пройдено.')
        return result
    out=[patch(data,entries,updates) for data,entries,updates in zip(blobs[2:],(pl,pr),moves)]
    # Ensure inputs have not changed during processing, e.g. by an open editor.
    if any(p.read_bytes()!=data for p,data in zip(paths,blobs)):
        raise ValueError('Вхідні файли змінилися під час аналізу. Збережіть і закрийте Poedit.')
    report=dict(version=core.VERSION,mode='apply' if args.apply else 'preview',created_utc=datetime.now(timezone.utc).isoformat(),
                inputs=[dict(role=role,path=str(p.resolve()),sha256=hashlib.sha256(data).hexdigest()) for role,p,data in zip(['original_left','original_right','po_left','po_right'],paths,blobs)],
                originals=dict(left=len(a),right=len(b),shared_ids=len(left.keys()&right.keys()),same_order=[x.key for x in a]==[x.key for x in b]),
                statistics=dict(counts),transfers=changes,manual_review=review,
                output_sha256={p.name:hashlib.sha256(d).hexdigest() for p,d in zip(paths[2:],out)})
    args.output.mkdir(parents=False,exist_ok=False)
    if args.apply:
        backups=args.output/'backups'; backups.mkdir()
        for p,data in zip(paths[2:],blobs[2:]): core.write_new(backups/p.name,data)
        for p,data in zip(paths[2:],out): core.write_new(args.output/p.name,data)
    core.write_new(args.output/'sync_report.json',(json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
    # Compact, human-readable log; detailed text/IDs remain in JSON.
    log=['Massio Snowdrop '+core.VERSION, 'Режим: '+report['mode'], 'Вхідні файли не змінено.', '']
    labels={'eligible_originals':'Ідентичний непорожній оригінал і метадані','left_to_right':'Перенесення зліва направо','right_to_left':'Перенесення справа наліво','translation_conflict':'Різні непорожні переклади','different_original':'Різні оригінали','one_original_empty':'Оригінал порожній лише з одного боку','empty_both':'Порожні оригінали з обох боків','fuzzy_source_skipped':'Пропущено чернетки fuzzy','same_text_pending':'Однаковий переклад із fuzzy','same_approved':'Однакові затверджені переклади','both_untranslated':'Обидва переклади порожні','missing_po_entry':'Відсутній запис PO','unique_id':'Унікальний ID','different_metadata':'Різні службові поля','invalid_approved_translation':'Некоректний затверджений переклад','fuzzy_target_empty':'Порожня ціль із fuzzy'}
    for key,label in labels.items(): log.append(f'{label}: {counts[key]}')
    log+=['','Докладні записи: sync_report.json.','Конфлікти вирішуйте вручну в Poedit.','Нові PO створено тільки в режимі --apply.']
    core.write_new(args.output/'sync_summary.txt',('\n'.join(log)+'\n').encode('utf-8-sig'))
    manual_kinds={'translation_conflict','invalid_approved_translation','fuzzy_target_empty','missing_po_entry'}
    manual=[r for r in review if r['reason'] in manual_kinds]
    conflict_lines=['Massio Snowdrop — конфлікти та проблеми PO', 'Не змінено автоматично. Пошук у Poedit за ID або оригіналом.', '']
    if not manual: conflict_lines.append('Конфліктів перекладу та інших проблем PO цієї категорії не виявлено.')
    for r in manual:
        conflict_lines.extend([f"ID: {r['id']} | {labels[r['reason']]}",f"EN ліворуч: {r['original_left']!r}",f"EN праворуч: {r['original_right']!r}",f"UA ліворуч (fuzzy={r['fuzzy_left']}): {r['translation_left']!r}",f"UA праворуч (fuzzy={r['fuzzy_right']}): {r['translation_right']!r}",f"Деталі: {r['details']}", ''])
    core.write_new(args.output/'sync_conflicts.txt',('\n'.join(conflict_lines)+'\n').encode('utf-8-sig'))
    print('\n'.join(log)); print('Результат:',args.output)
