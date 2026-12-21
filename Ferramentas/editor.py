"""Editor de tradução do Sold Out, Python 3.11+."""
import sys, re, json, subprocess, traceback, contextlib, unicodedata, shutil, os
from pathlib import Path
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox

frozen = getattr(sys, 'frozen', False)
base = Path(sys.executable).parent if frozen else Path(__file__).resolve().parents[1]
log = base/'Edicoes/compilacao.txt'
token = re.compile(r'\{[a-fA-F0-9]{4}\}|[@#$]')
labels = {'pt-BR':'Interface', 'jennifer':'Introdução', 'repertorio':'Avaliações',
          'TALK':'Conversas', 'RM/R00':'Escritório'}


def normal(s):
    return unicodedata.normalize('NFD', s.casefold()).encode('ascii','ignore').decode()


class Catalogo:
    def __init__(self):
        self.limits = json.loads((base/'Ferramentas/limites.json').read_text('utf8'))
        self.files, self.raw, self.rows = {}, {}, {}
        for name in ('pt-BR','jennifer','repertorio','dialogos'):
            path = base/'Textos'/(name+'.json')
            self.raw[path] = path.read_bytes()
            data = self.files[path] = json.loads(self.raw[path])
            for group, table in (data.items() if name=='dialogos' else [(name,data)]):
                for k in (range(len(table)) if isinstance(table,list) else table):
                    self.rows[f'{group}:{k}'] = path, table, k
        if self.rows.keys()!=self.limits.keys():
            raise ValueError('Catálogo incompatível com Ferramentas/limites.json')

    def get(self,key):
        _,table,k = self.rows[key]
        return table[k]

    def check(self,key,v):
        n,w,codes = self.limits[key]
        flat = token.sub('~',v)
        meter = f'{len(flat)} de {n} posições'
        if w:
            meter += f'   •   até {w} por linha'
        if token.findall(v)!=codes:
            return meter,'Preserve os códigos na ordem original.'
        bad = re.sub(r'\{[a-fA-F0-9]{4}\}','',v)
        bad = re.sub(r'[a-zA-Z0-9 |ãáéíóúçêôâàõ?!.@#$,]','',bad)
        if bad:
            return meter,'Caractere sem fonte no jogo '+repr(bad[0])
        if len(flat)>n or (w and max(map(len,flat.split('|')))>w):
            return meter,'Reduza o texto ou ajuste as linhas.'
        if key.startswith('jennifer:'):
            total = sum(map(len,self.rows[key][1]))-len(self.get(key))+len(v)
            if v.count('|')>2 or total>664:
                return meter,'Introdução limitada a 3 linhas por página e 664 posições no total.'
        return meter,''

    def save(self,key,v):
        err = self.check(key,v)[1]
        if err:
            raise ValueError(err)
        path,table,k = self.rows[key]
        if path.read_bytes()!=self.raw[path]:
            raise ValueError('Arquivo alterado fora do editor. Reabra o programa.')
        if v==table[k]:
            return
        backup = base/'Backups'/datetime.now().strftime('%Y%m%d-%H%M%S-%f')
        backup.mkdir(parents=True)
        shutil.copy2(path,backup/path.name)
        old,table[k] = table[k],v
        try:
            raw = (json.dumps(self.files[path],ensure_ascii=False,indent=2)+'\n').encode()
            tmp = backup/(path.name+'.tmp')
            tmp.write_bytes(raw)
            tmp.replace(path)
            self.raw[path] = raw
        except Exception:
            table[k] = old
            raise


class Editor:
    key = None
    proc = None

    def __init__(self,root):
        self.root = root
        self.cat = Catalogo()
        root.title('Sold Out   •   Editor de tradução PT-BR')
        root.geometry('1040x630')
        root.minsize(880,520)
        root.protocol('WM_DELETE_WINDOW', self.close)
        root.option_add('*Font','{Segoe UI} 10')
        bar = ttk.Frame(root,padding=14)
        bar.pack(fill='x')
        ttk.Label(bar,text='SOLD OUT    /    Tradução',font=('Segoe UI',15,'bold')).pack(side='left')
        self.build = ttk.Button(bar,text='Gerar e verificar BIN, CUE e PPF',command=self.compile)
        self.build.pack(side='right')
        main = ttk.Panedwindow(root,orient='horizontal')
        main.pack(fill='both',expand=True,padx=14)
        left,right = ttk.Frame(main),ttk.Frame(main,padding=(16,0,0,0))
        main.add(left,weight=2)
        main.add(right,weight=3)
        self.query = tk.StringVar()
        self.groups = {'Todas as seções':''}
        for key in self.cat.rows:
            group = key.split(':')[0]
            self.groups[labels.get(group,group)] = group
        self.group = ttk.Combobox(left,values=list(self.groups),state='readonly')
        self.group.current(0)
        self.group.pack(fill='x')
        ttk.Label(left,text='Buscar texto ou código').pack(anchor='w',pady=(8,2))
        search = ttk.Entry(left,textvariable=self.query)
        search.pack(fill='x')
        self.count = ttk.Label(left)
        self.count.pack(anchor='w',pady=5)
        scroll = ttk.Scrollbar(left)
        scroll.pack(side='right',fill='y')
        self.list = tk.Listbox(left,width=43,exportselection=False,yscrollcommand=scroll.set,
                               selectbackground='#165d72',activestyle='none')
        self.list.pack(fill='both',expand=True)
        scroll.config(command=self.list.yview)
        self.list.bind('<<ListboxSelect>>',self.pick)
        self.query.trace_add('write',self.filter)
        self.group.bind('<<ComboboxSelected>>',self.filter)
        self.title = ttk.Label(right,font=('Segoe UI',12,'bold'))
        self.title.pack(anchor='w')
        self.box = tk.Text(right,undo=True,width=42,height=9,wrap='word',font=('Consolas',13),padx=9,pady=10)
        self.box.pack(fill='both',expand=True,pady=10)
        self.box.bind('<<Modified>>',self.update)
        self.meter = ttk.Label(right)
        self.meter.pack(anchor='w')
        ttk.Label(right,text='Enter insere uma quebra no jogo. Preserve os códigos e espaços.\nAjuste as linhas no emulador após gerar o disco.',foreground='#465972').pack(anchor='w',pady=10)
        buttons = ttk.Frame(right)
        buttons.pack(fill='x',pady=8)
        self.savebtn = ttk.Button(buttons,text='Salvar trecho  Ctrl+S',command=self.save)
        self.savebtn.pack(side='left')
        ttk.Button(buttons,text='Reverter edição',command=self.show).pack(side='left',padx=6)
        ttk.Button(buttons,text='Abrir pasta',command=lambda:os.startfile(base)).pack(side='right')
        self.status = ttk.Label(root,padding=12,foreground='#165d72')
        self.status.pack(fill='x')
        root.bind('<Control-s>',lambda e:self.save())
        root.bind('<Control-f>',lambda e:search.focus_set())
        self.filter()
        self.list.selection_set(0)
        self.pick()

    def filter(self,*args):
        group = self.groups[self.group.get()]
        q = normal(self.query.get())
        self.keys = [k for k in self.cat.rows if (not group or k.startswith(group+':'))
                     and q in normal(k+' '+self.cat.get(k))]
        self.list.delete(0,'end')
        for k in self.keys:
            self.list.insert('end',k+'   '+self.cat.get(k).replace('|',' ')[:48])
        self.count.config(text=f'{len(self.keys)} de {len(self.cat.rows)} trechos')
        if self.key in self.keys:
            i = self.keys.index(self.key)
            self.list.selection_set(i)
            self.list.see(i)

    def value(self):
        return self.box.get('1.0','end-1c').replace('\n','|')

    def confirm(self):
        if not self.key or self.value()==self.cat.get(self.key):
            return True
        opt = messagebox.askyesnocancel('Alterações','Salvar o trecho antes de continuar?')
        if opt is False:
            self.show()
            return True
        return opt and self.save()

    def pick(self,*args):
        sel = self.list.curselection()
        if sel:
            k = self.keys[sel[0]]
            if k!=self.key and self.confirm():
                self.key = k
                self.show()
            if k!=self.key or self.list.curselection()!=sel:
                self.filter()

    def show(self):
        if self.proc:return
        self.title.config(text=self.key)
        self.box.delete('1.0','end')
        self.box.insert('1.0',self.cat.get(self.key).replace('|','\n'))
        self.box.edit_reset()
        self.update()

    def update(self,*args):
        self.box.edit_modified(False)
        if self.key:
            meter,err = self.cat.check(self.key,self.value())
            self.meter.config(text=meter+'\n'+err,foreground='#a31e19' if err else '#16644b')

    def save(self):
        if self.proc:
            return False
        try:
            self.cat.save(self.key,self.value())
        except Exception as e:
            messagebox.showerror('Falha ao salvar',str(e))
            return False
        self.filter()
        self.status.config(text='Trecho salvo. Gere o disco para testar a mudança.')
        return True

    def compile(self):
        if not self.confirm():
            return
        cmd = [sys.executable]+([] if frozen else [__file__])+['--gerar']
        self.proc = subprocess.Popen(cmd,cwd=base,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        for widget in (self.savebtn,self.build,self.box,self.list):
            widget.config(state='disabled')
        self.status.config(text='Gerando e conferindo o disco…')
        self.poll()

    def poll(self):
        if self.proc.poll() is None:
            self.root.after(300,self.poll)
            return
        ok = self.proc.returncode==0
        self.proc = None
        for widget in (self.savebtn,self.build,self.box,self.list):
            widget.config(state='normal')
        self.status.config(text='Disco e patch verificados. Abra Edicoes/Sold-Out-PTBR.cue.' if ok else 'Falha na geração. Consulte Edicoes/compilacao.txt.')
        if not ok and log.exists():
            messagebox.showerror('Erro de compilação',log.read_text('utf8')[-650:])

    def close(self):
        if not self.proc and self.confirm():
            self.root.destroy()


if __name__=='__main__':
    if '--gerar' in sys.argv:
        log.parent.mkdir(exist_ok=True)
        with log.open('w',encoding='utf8') as stream, contextlib.redirect_stdout(stream), contextlib.redirect_stderr(stream):
            try:
                import compilar, verificar, conferir_falas
            except Exception:
                traceback.print_exc()
                sys.exit(1)
    else:
        root = tk.Tk()
        try:
            app = Editor(root)
        except Exception as e:
            root.withdraw()
            messagebox.showerror('Erro ao abrir o catálogo',str(e))
            sys.exit(1)
        root.mainloop()
