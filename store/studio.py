"""Small Ollama chat window for KLART OS, with in-memory context."""
from luft import DESKTOP, Options, Surface, read
import http.client
import json
import os
import subprocess as sp
import sys
import time
from main import Gtk, add, box, label, button, async_call, style

def api(path,payload=None):
    con=http.client.HTTPConnection('127.0.0.1',11434,timeout=300 if payload else 5)
    try:
        con.request('POST' if payload else 'GET','/api/'+path,
                    json.dumps(payload) if payload else None,{'Content-Type':'application/json'})
        response=con.getresponse()
        data=json.loads(response.read())
        if response.status!=200:
            raise RuntimeError(data.get('error','Ollama svarade med felkod '+str(response.status)))
        return data
    finally:
        con.close()

def local_names(data):
    return sorted(m['name'] for m in data.get('models',[]) if m.get('name')
                  and not m.get('remote_model') and not m.get('remote_host')
                  and not m['name'].lower().endswith((':cloud','-cloud')))

def models():
    try:
        return local_names(api('tags'))
    except ConnectionRefusedError:
        sp.Popen(['ollama','serve'],env=dict(os.environ,OLLAMA_HOST='127.0.0.1:11434',
                 OLLAMA_NO_CLOUD='1'),stdout=sp.DEVNULL,stderr=sp.DEVNULL,start_new_session=True)
        for _ in range(25):
            time.sleep(.2)
            try:
                return local_names(api('tags'))
            except ConnectionRefusedError:
                continue
        raise RuntimeError('Kunde inte starta Ollama.')

def chat(name,history):
    info=api('show',{'model':name})
    if info.get('remote_model') or info.get('remote_host') or name.endswith((':cloud','-cloud')):
        raise RuntimeError('Välj en lokal modell.')
    result=api('chat',{'model':name,'messages':history[-15:],'stream':False})
    return result['message']['content']

class Studio(Gtk.Window):
    def __init__(self,mode,load=True):
        super().__init__(title='KLART AI-studio')
        options=Options()
        self.css=style(mode,options.material)
        Gtk.StyleContext.add_provider_for_screen(self.get_screen(),self.css,800)
        self.set_default_size(740,550)
        root=box(space=15,pad=20)
        self.surface=Surface(mode,options.material,read(DESKTOP))
        self.add(self.surface)
        add(self.surface,root,True)
        row=add(root,box(False,10))
        add(row,label('AI-studio','title'),True)
        self.picker=add(row,Gtk.ComboBoxText())
        self.refresh=add(row,button('Läs in',self.reload))
        self.clear=add(row,button('Nytt samtal',self.reset))
        scroll=add(root,Gtk.ScrolledWindow(),True)
        self.view=Gtk.TextView(editable=False,wrap_mode=Gtk.WrapMode.WORD_CHAR,
                               left_margin=12,right_margin=12,top_margin=12)
        scroll.add(self.view)
        self.buffer=self.view.get_buffer()
        self.status=add(root,label('','muted',True))
        row=add(root,box(False,10))
        self.entry=add(row,Gtk.Entry(),True)
        self.entry.set_placeholder_text('Skriv en fråga')
        self.send=add(row,button('Skicka',self.ask,'primary'))
        self.entry.connect('activate',lambda *_:self.ask())
        self.picker.connect('changed',lambda *_:self.reset())
        self.reset()
        self.show_all()
        if load:
            self.reload()

    def reset(self):
        self.history=[]
        self.buffer.set_text('')
        self.status.set_text('Ollama på datorn · Samtalet sparas bara i minnet.')

    def lock(self,value):
        for w in [self.picker,self.clear,self.refresh,self.entry,self.send]:
            w.set_sensitive(not value)

    def reload(self):
        self.lock(True)
        self.status.set_text('Letar efter lokala modeller …')
        def done(names,error):
            self.lock(False)
            self.picker.remove_all()
            for name in names or []:
                self.picker.append_text(name)
            if names:
                self.picker.set_active(0)
            else:
                self.status.set_text(error or 'Hämta en modell via KLART AI med Super + A. Klicka sedan på Läs in.')
        async_call(models,done)

    def ask(self):
        name=self.picker.get_active_text()
        text=self.entry.get_text().strip()
        if not name or not text or not self.send.get_sensitive():
            return
        self.lock(True)
        self.status.set_text('Väntar på '+name+' …')
        history=self.history+[dict(role='user',content=text)]
        def done(reply,error):
            self.lock(False)
            if error:
                self.status.set_text(error)
                return
            self.history=history+[dict(role='assistant',content=reply)]
            self.buffer.insert(self.buffer.get_end_iter(),f'Du\n{text}\n\n{name}\n{reply}\n\n')
            self.view.scroll_to_iter(self.buffer.get_end_iter(),0,False,0,1)
            self.entry.set_text('')
            self.entry.grab_focus()
            self.status.set_text('Ollama · '+name)
        async_call(lambda:chat(name,history),done)

if __name__=='__main__':
    window=Studio(sys.argv[1])
    window.connect('destroy',Gtk.main_quit)
    Gtk.main()
