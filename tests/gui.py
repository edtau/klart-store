import sys,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'store'))
from main import Gtk,Gdk,Store
from studio import Studio

def pump():
    end=time.monotonic()+.35
    while time.monotonic()<end:
        while Gtk.events_pending():
            Gtk.main_iteration()
        time.sleep(.01)
def shot(win,name):
    pump()
    w,h=win.get_size()
    print(name,w,h)
    pix=Gdk.pixbuf_get_from_window(win.get_window(),0,0,w,h)
    assert pix
    pix.savev('dist/'+name+'.png','png',[],[])
win=Store('light')
shot(win,'dag')
win.search.set_text('kod')
pump()
assert len(win.rows.get_children())>0
win.search.set_text('xylophone')
pump()
assert win.current is None and not win.action.get_sensitive()
win.search.set_text('')
win.combo.set_active(2)
win.category('Kod')
pump()
assert len(win.rows.get_children())==3 and win.mode=='dark'
shot(win,'natt')
win.category('Verktyg')
win.search.set_text('Pika Backup')
pump()
assert win.extra.get_visible()
win.destroy()
s=Studio('dark',load=False)
shot(s,'studio')
s.destroy()
