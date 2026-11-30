"""Massio Snowdrop Localization Tool 0.4.0 — Tkinter frontend for the 0.2 engine."""
from pathlib import Path
from datetime import datetime
import os
import sys
import subprocess
import threading
import queue
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinter.scrolledtext import ScrolledText
import json
from review_feature import Review, report_folder, po_stats

VERSION = '0.4.0'
HERE = Path(__file__).resolve().parent
CORE = HERE / 'massio_snowdrop.py'
BG = '#101b27'; PANEL = '#192a39'; FG = '#edf3f7'; MUTED = '#a8bdcb'; ACCENT = '#75dbc9'

def stamp():
    return datetime.now().strftime('%Y%m%d_%H%M%S_%f')

def engine_command(action, values, apply=False):
    if action not in ('verify', 'export', 'import', 'sync'):
        raise ValueError('Невідома операція')
    args = [sys.executable, '-X', 'utf8', str(CORE), action, *map(str, values)]
    if apply:
        if action != 'sync': raise ValueError('apply лише для sync')
        args.append('--apply')
    return args

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Massio Snowdrop Localization Tool • ' + VERSION)
        self.geometry('1150x790'); self.minsize(850, 650); self.configure(bg=BG)
        self.project = tk.StringVar(value=str(HERE.parent))
        self.status = tk.StringVar(value='Готово до роботи')
        self.forms = {}; self.buttons = []; self.busy = False; self.events = queue.Queue()
        self.last_folder = None; self.last_sync = None; self.last_result = None
        self.style = ttk.Style(self); self.style.theme_use('clam')
        self.style.configure('.', font=('Segoe UI', 11), background=BG, foreground=FG)
        self.style.configure('TFrame', background=BG)
        self.style.configure('TLabel', background=BG, foreground=FG)
        self.style.configure('Muted.TLabel', foreground=MUTED)
        self.style.configure('TButton', padding=(10,7), background=PANEL, foreground=FG, bordercolor='#31465a')
        self.style.map('TButton', background=[('active','#30495b'),('disabled','#1c2630')], foreground=[('disabled','#87949d')])
        self.style.configure('Accent.TButton', background='#16695e', foreground='white')
        self.style.map('Accent.TButton', background=[('active','#207d70'),('disabled','#1c2630')])
        self.style.configure('TEntry', fieldbackground='#253848', foreground=FG, insertcolor=FG, padding=5)
        self.style.configure('TNotebook', background=BG, borderwidth=0)
        self.style.configure('TNotebook.Tab', padding=(12,9), background=PANEL, foreground=FG)
        self.style.map('TNotebook.Tab', background=[('selected','#26504f')], foreground=[('selected','white')])
        self.style.configure('TCombobox', fieldbackground=PANEL, foreground=FG)
        self.style.map('TCombobox', fieldbackground=[('readonly',PANEL)], foreground=[('readonly',FG)])
        outer=ttk.Frame(self,padding=18); outer.pack(fill='both',expand=True)
        ttk.Label(outer,text='MASSIO  /  SNOWDROP',font=('Segoe UI',23,'bold'),foreground=ACCENT).pack(anchor='w')
        ttk.Label(outer,text='Localization Tool  v0.4.0 Alpha  •  рушій 0.2.0  •  Massio Localizations',style='Muted.TLabel').pack(anchor='w',pady=(0,13))
        row=ttk.Frame(outer); row.pack(fill='x',pady=(0,12))
        ttk.Label(row,text='Папка проєкту').pack(side='left',padx=(0,8))
        ttk.Entry(row,textvariable=self.project).pack(side='left',fill='x',expand=True)
        self.btn(row,'Обрати…',self.choose_project).pack(side='left',padx=5)
        self.btn(row,'Завантажити шляхи',self.reset_paths).pack(side='left')
        self.tabs=ttk.Notebook(outer); self.tabs.pack(fill='x')
        self.make_tab('sync','Синхронізація','Два англійські оригінали та їхні PO. Вихідні копії — у новій папці.',[
            ('left','Оригінал: звичайні','bin'),('right','Оригінал: розширені','bin'),('pl','PO: звичайні','po'),('pr','PO: розширені','po'),('out','Папка для результатів','dir')])
        f=self.forms['sync']['frame']; r=ttk.Frame(f); r.pack(fill='x',pady=8)
        self.btn(r,'Попередній аналіз',lambda:self.launch('sync'),True).pack(side='left')
        self.btn(r,'Створити нові PO',lambda:self.launch('sync',True)).pack(side='left',padx=8)
        ttk.Label(r,text='Вхідні PO не перезаписуються.',style='Muted.TLabel').pack(side='left')
        for key,title,desc,fields in [
            ('verify','Перевірка','Перевірка формату, round-trip та SHA-256.',[('original','Файл LOCPACKBIN','bin')]),
            ('export','Експорт PO','Створення чистого PO з англійського оригіналу.',[('original','Оригінал LOCPACKBIN','bin'),('out','Новий PO-файл','savepo')]),
            ('import','Збирання','Збирання LOCPACKBIN із затверджених перекладів; fuzzy пропускаються.',[('original','Оригінал LOCPACKBIN','bin'),('po','Переклад PO','po'),('out','Новий LOCPACKBIN','savebin')])]:
            self.make_tab(key,title,desc,fields)
            r=ttk.Frame(self.forms[key]['frame']); r.pack(fill='x',pady=8)
            self.btn(r,{'verify':'Перевірити','export':'Експортувати','import':'Зібрати файл'}[key],lambda k=key:self.launch(k),True).pack(side='left')
            if key in ('export','import'):
                self.btn(r,'Нова назва результату',lambda k=key:self.new_name(k)).pack(side='left',padx=8)
        reports=ttk.Frame(self.tabs,padding=12); self.tabs.add(reports,text='Звіти та конфлікти')
        ttk.Label(reports,text='Перегляд звітів та ручне вирішення конфліктів затверджених перекладів.').pack(anchor='w',pady=(0,8))
        self.report_path=tk.StringVar(value='Папку звіту ще не вибрано')
        ttk.Label(reports,textvariable=self.report_path,wraplength=790,style='Muted.TLabel').pack(anchor='w',pady=(0,8))
        r=ttk.Frame(reports); r.pack(fill='x')
        self.btn(r,'Відкрити папку звіту…',self.choose_report).pack(side='left')
        self.btn(r,'Статистика',lambda:self.show_report('sync_summary.txt')).pack(side='left',padx=5)
        self.btn(r,'Конфлікти',lambda:self.show_report('sync_conflicts.txt')).pack(side='left')
        self.btn(r,'Автоматичні перенесення',self.show_transfers).pack(side='left',padx=5)
        r=ttk.Frame(reports); r.pack(fill='x',pady=8)
        self.btn(r,'Вирішити конфлікти…',self.open_review,True).pack(side='left')
        self.make_tab('stats','Прогрес PO','Статистика за англійським оригіналом: затверджені, чернетки, порожні та помилки.',[('original','Оригінал LOCPACKBIN','bin'),('po','Переклад PO','po')])
        self.btn(self.forms['stats']['frame'],'Розрахувати прогрес',self.show_stats,True).pack(anchor='w',pady=8)
        ttk.Label(outer,text='Журнал виконання / перегляд звітів',font=('Segoe UI',11,'bold')).pack(anchor='w',pady=(12,5))
        self.log=ScrolledText(outer,wrap='word',height=12,bg='#0b141e',fg=FG,insertbackground=FG,font=('Consolas',11),relief='flat',padx=10,pady=8)
        self.log.configure(state='disabled')
        r=ttk.Frame(outer); r.pack(side='bottom',fill='x',pady=(8,0))
        self.btn(r,'Папка результату',self.open_result).pack(side='left')
        self.btn(r,'Копіювати журнал',self.copy_log).pack(side='left',padx=5)
        self.btn(r,'Очистити',lambda:self.display('')).pack(side='left')
        ttk.Label(r,textvariable=self.status,foreground=ACCENT).pack(side='right')
        self.log.pack(fill='both',expand=True)
        self.reset_paths(); self.display('Оберіть операцію. Для синхронізації спочатку запустіть попередній аналіз.\nЗбережіть і закрийте PO у Poedit перед виконанням.\n')
        self.protocol('WM_DELETE_WINDOW',self.close); self.poll_id=self.after(100,self.poll)

    def btn(self,parent,label,command,accent=False):
        b=ttk.Button(parent,text=label,command=command,style='Accent.TButton' if accent else 'TButton'); self.buttons.append(b); return b
    def make_tab(self,key,title,desc,fields):
        f=ttk.Frame(self.tabs,padding=12); self.tabs.add(f,text=title); self.forms[key]={'frame':f}
        ttk.Label(f,text=desc,style='Muted.TLabel',wraplength=790).pack(anchor='w',pady=(0,8))
        grid=ttk.Frame(f); grid.pack(fill='x'); grid.columnconfigure(1,weight=1)
        for i,(name,label,kind) in enumerate(fields):
            v=tk.StringVar(); self.forms[key][name]=v
            ttk.Label(grid,text=label).grid(row=i,column=0,sticky='w',padx=(0,10),pady=3)
            ttk.Entry(grid,textvariable=v).grid(row=i,column=1,sticky='ew',pady=3)
            b=self.btn(grid,'…',lambda v=v,k=kind:self.browse(v,k)); b.configure(width=4); b.grid(row=i,column=2,padx=(5,0))
    def browse(self,v,kind):
        current=Path(v.get() or self.project.get()); initial=current if current.is_dir() else current.parent
        kw={'parent':self,'initialdir':str(initial) if initial.is_dir() else self.project.get()}
        if kind=='dir': p=filedialog.askdirectory(**kw)
        elif kind.startswith('save'):
            ext='.po' if kind=='savepo' else '.locpackbin'; p=filedialog.asksaveasfilename(**kw,defaultextension=ext,initialfile=current.name,filetypes=[('Файли '+ext,'*'+ext),('Усі файли','*')])
        else:
            ext='.po' if kind=='po' else '.locpackbin'; p=filedialog.askopenfilename(**kw,filetypes=[('Файли '+ext,'*'+ext),('Усі файли','*')])
        if p: v.set(p)
    def choose_project(self):
        p=filedialog.askdirectory(parent=self,initialdir=self.project.get())
        if p: self.project.set(p); self.reset_paths()
    def reset_paths(self):
        p=Path(self.project.get()); orig=p/'01_Original_EN'; po=p/'04_PO_Files'; out=p/'07_Testing'
        defaults={'sync':{'left':orig/'subtitles_nocc.locpackbin','right':orig/'subtitles.locpackbin','pl':po/'subtitles_nocc_review.po','pr':po/'subtitles_review.po','out':out},'verify':{'original':orig/'menus.locpackbin'},'stats':{'original':orig/'menus.locpackbin','po':po/'menus_review.po'},'export':{'original':orig/'menus.locpackbin','out':out/('menus_export_'+stamp()+'.po')},'import':{'original':orig/'menus.locpackbin','po':po/'menus_review.po','out':out/('menus_build_'+stamp()+'.locpackbin')}}
        for key,vals in defaults.items():
            for field,path in vals.items(): self.forms[key][field].set(str(path))
    def new_name(self,key):
        f=self.forms[key]; src=Path(f['original'].get()); out=Path(f['out'].get()); ext='.po' if key=='export' else '.locpackbin'
        f['out'].set(str(out.parent/(src.stem+'_'+stamp()+ext)))
    def display(self,text):
        self.log.configure(state='normal'); self.log.delete('1.0','end'); self.log.insert('end',text); self.log.configure(state='disabled')
    def copy_log(self):
        self.clipboard_clear(); self.clipboard_append(self.log.get('1.0','end-1c'))
    def launch(self,action,apply=False):
        if self.busy: return
        f=self.forms[action]
        try:
            keys={'sync':('left','right','pl','pr'),'verify':('original',),'export':('original',),'import':('original','po')}[action]
            values=[]
            for k in keys:
                if not f[k].get().strip(): raise ValueError('Заповніть усі поля вхідних файлів.')
                p=Path(f[k].get()).expanduser().resolve()
                if not p.is_file(): raise ValueError('Файл не знайдено:\n'+str(p))
                values.append(p)
            output=None
            if action!='verify':
                if not f['out'].get().strip(): raise ValueError('Вкажіть шлях результату.')
                output=Path(f['out'].get()).expanduser().resolve()
                if action=='sync':
                    if not output.is_dir(): raise ValueError('Оберіть наявну папку для результатів.')
                    output=output/('sync_'+('apply_' if apply else 'preview_')+stamp())
                    if apply and not messagebox.askyesno('Підтвердження','Створити нові PO і резервні копії?\nВхідні файли залишаться без змін.\n\n'+str(output),parent=self): return
                elif not output.parent.is_dir(): raise ValueError('Папка результату не існує.')
                if output.exists(): raise ValueError('Результат уже існує. Оберіть нову назву.')
                values.append(output)
            cmd=engine_command(action,values,apply)
        except (ValueError,OSError) as e:
            messagebox.showerror('Перевірка шляхів',str(e),parent=self); return
        self.busy=True; self.last_result=None; self.status.set('Виконується…'); self.display('Виконується: '+action+'\n'+ '\n'.join(map(str,values))+'\n')
        for b in self.buttons: b.state(['disabled'])
        def work():
            try:
                kwargs={'cwd':str(HERE),'capture_output':True,'text':True,'encoding':'utf-8','errors':'replace'}
                if os.name=='nt': kwargs['creationflags']=subprocess.CREATE_NO_WINDOW
                r=subprocess.run(cmd,**kwargs); self.events.put((action,output,r.returncode,r.stdout+r.stderr))
            except Exception as e: self.events.put((action,output,-1,str(e)))
        threading.Thread(target=work,daemon=True).start()
    def poll(self):
        try:
            action,output,code,log=self.events.get_nowait()
        except queue.Empty: pass
        else:
            self.busy=False; self.last_result=(action,output,code)
            for b in self.buttons: b.state(['!disabled'])
            self.display(log or '(немає повідомлень)'); self.status.set('Виконано успішно' if code==0 else 'Помилка — див. журнал')
            if code==0 and output:
                self.last_folder=output if action=='sync' else output.parent
                if action=='sync': self.last_sync=output; self.report_path.set(str(output))
            if code!=0: self.last_folder=None
        self.poll_id=self.after(100,self.poll)
    def choose_report(self):
        p=filedialog.askdirectory(parent=self,initialdir=str(self.last_sync or Path(self.project.get())/'07_Testing'))
        if p:
            try:
                chosen=report_folder(p)
                text=(chosen/'sync_summary.txt').read_text(encoding='utf-8-sig')
            except (ValueError,OSError,UnicodeError) as e:
                messagebox.showerror('Звіт',str(e),parent=self); return
            self.last_sync=chosen; self.report_path.set(str(chosen)); self.display(text)
    def show_report(self,name):
        try:
            if self.last_sync is None: raise ValueError('Спочатку виконайте синхронізацію або оберіть папку звіту.')
            self.display((self.last_sync/name).read_text(encoding='utf-8-sig').replace('Деталі: None','Деталі: додаткових відомостей немає'))
        except (ValueError,OSError,UnicodeError) as e: messagebox.showerror('Звіт',str(e),parent=self)
    def show_transfers(self):
        try:
            if self.last_sync is None: raise ValueError('Спочатку оберіть папку звіту.')
            r=json.loads((self.last_sync/'sync_report.json').read_text(encoding='utf-8-sig')); moves=r['transfers']
            lines=['Перенесення: '+str(len(moves))+' | режим: '+str(r['mode']), '']
            for m in moves[:1000]: lines.extend([m['id']+' | '+('Звичайні → розширені' if m['direction']=='left_to_right' else 'Розширені → звичайні'),m['original'],m['translation'],''])
            if len(moves)>1000: lines.append('Показано перші 1000; повний перелік у sync_report.json.')
            self.display('\n'.join(lines))
        except (ValueError,OSError,KeyError,TypeError) as e: messagebox.showerror('Звіт',str(e),parent=self)
    def show_stats(self):
        try:
            f=self.forms['stats']
            c=po_stats(f['original'].get(),f['po'].get())
            pct=100*c['approved']/c['total'] if c['total'] else 0
            lines=[f"Затверджено змінених перекладів: {c['approved']} / {c['total']} ({pct:.2f}%)", '',
                   f"Чернетки fuzzy: {c['fuzzy']}",f"Порожні: {c['empty']}",f"Збігаються з англійським: {c['same']}",
                   f"Некоректні: {c['invalid']}",f"Відсутні в PO: {c['missing']}",f"Невідомі ID: {c['unknown']}", '',
                   'Показник консервативний: незмінені назви й терміни не зараховуються як перекладені.']
            self.display('\n'.join(lines)); self.status.set('Статистику розраховано')
        except (ValueError,OSError,UnicodeError) as e: messagebox.showerror('Статистика',str(e),parent=self)
    def open_review(self):
        try:
            if not self.last_sync: raise ValueError('Спочатку оберіть звіт режиму apply.')
            review=Review(self.last_sync)
            if not review.conflicts:
                messagebox.showinfo('Конфлікти','Немає конфліктів двох затверджених коректних перекладів. Інші проблеми перегляньте у звіті та Poedit.',parent=self); return
            ReviewWindow(self,review)
        except (ValueError,OSError,UnicodeError,KeyError,TypeError) as e: messagebox.showerror('Конфлікти',str(e),parent=self)
    def open_result(self):
        p=self.last_folder or self.last_sync
        if not p: messagebox.showinfo('Результат','Ще немає успішного результату.',parent=self); return
        try:
            if os.name=='nt': os.startfile(str(p))
            else: subprocess.Popen(['xdg-open',str(p)])
        except OSError as e: messagebox.showerror('Папка',str(e),parent=self)
    def close(self):
        if self.busy: messagebox.showinfo('Виконання','Операція ще виконується. Закрийте вікно після завершення.',parent=self)
        else: self.destroy()
    def destroy(self):
        if getattr(self,'poll_id',None):
            self.after_cancel(self.poll_id); self.poll_id=None
        super().destroy()

class ReviewWindow(tk.Toplevel):
    def __init__(self, app, review):
        super().__init__(app); self.app=app; self.review=review; self.keys=list(review.conflicts); self.index=0
        self.title('Massio • Менеджер конфліктів'); self.geometry('920x730'); self.minsize(700,620); self.configure(bg=BG)
        self.transient(app); self.grab_set(); self.protocol('WM_DELETE_WINDOW',self.cancel)
        outer=ttk.Frame(self,padding=15); outer.pack(fill='both',expand=True)
        ttk.Label(outer,text='Вирішення конфліктів',font=('Segoe UI',19,'bold'),foreground=ACCENT).pack(anchor='w')
        self.info=tk.StringVar(); ttk.Label(outer,textvariable=self.info).pack(anchor='w',pady=(5,8))
        self.texts=[]
        for label in ('Англійський оригінал','Звичайні субтитри','Розширені субтитри'):
            ttk.Label(outer,text=label).pack(anchor='w'); t=ScrolledText(outer,height=3,wrap='word',bg=PANEL,fg=FG,font=('Segoe UI',11)); t.pack(fill='both',expand=True,pady=(2,5)); self.texts.append(t)
        r=ttk.Frame(outer); r.pack(fill='x',pady=4)
        for label,choice in [('Обрати звичайні','left'),('Обрати розширені','right'),('Залишити різними','both'),('Пропустити','skip')]:
            ttk.Button(r,text=label,command=lambda c=choice:self.choose(c)).pack(side='left',padx=(0,4))
        ttk.Label(outer,text='Власний переклад для обох файлів').pack(anchor='w')
        self.custom=ScrolledText(outer,height=3,wrap='word',bg=PANEL,fg=FG,insertbackground=FG,font=('Segoe UI',11)); self.custom.pack(fill='both',expand=True)
        ttk.Button(outer,text='Підтвердити власний переклад',command=lambda:self.choose('custom')).pack(anchor='w',pady=4)
        r=ttk.Frame(outer); r.pack(fill='x',pady=6)
        ttk.Button(r,text='← Попередній',command=lambda:self.go(-1)).pack(side='left')
        ttk.Button(r,text='Наступний →',command=lambda:self.go(1)).pack(side='left',padx=4)
        ttk.Button(r,text='Зберегти нові PO…',style='Accent.TButton',command=self.save).pack(side='right')
        self.load()
    def load(self):
        k=self.keys[self.index]; texts=self.review.conflicts[k]; d=self.review.decisions.get(k)
        names={'left':'звичайні','right':'розширені','custom':'власний','both':'залишити різними'}
        self.info.set(f'{self.index+1}/{len(self.keys)} | Рішень: {len(self.review.decisions)} | {k} | '+(names[d[0]] if d else 'не вирішено'))
        for t,value in zip(self.texts,texts):
            t.configure(state='normal'); t.delete('1.0','end'); t.insert('1.0',value); t.configure(state='disabled')
        self.custom.delete('1.0','end'); self.custom.insert('1.0',d[1] if d and d[0]=='custom' else texts[1])
    def go(self,delta):
        self.index=max(0,min(len(self.keys)-1,self.index+delta)); self.load()
    def choose(self,choice):
        try: self.review.decide(self.keys[self.index],choice,self.custom.get('1.0','end-1c'))
        except ValueError as e: messagebox.showerror('Переклад',str(e),parent=self); return
        self.load()
    def save(self):
        try:
            dest=self.review.folder.parent/('resolve_'+stamp())
            if not self.review.decisions: raise ValueError('Підтвердьте хоча б одне рішення.')
            if not messagebox.askyesno('Підтвердження',f'Зберегти {len(self.review.decisions)} рішень у нових PO?\nВхідні файли не змінюються.\n{dest}',parent=self): return
            result=self.review.save(dest)
            self.app.last_folder=dest
            self.app.display(f"Збережено рішень: {len(result['decisions'])}\nЗмінено звичайних: {result['changed_left']}\nЗмінено розширених: {result['changed_right']}\nНерозглянутих: {result['unreviewed']}\nРезультат: {dest}")
            self.app.status.set('Рішення збережено'); self.destroy()
        except (ValueError,OSError,UnicodeError) as e: messagebox.showerror('Збереження',str(e),parent=self)
    def cancel(self):
        if self.review.decisions and not messagebox.askyesno('Закриття','Закрити без збереження рішень?',parent=self): return
        self.destroy()

if __name__=='__main__': App().mainloop()
