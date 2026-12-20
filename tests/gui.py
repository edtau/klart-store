"""Integration with the GTK event loop on an isolated X11 server."""
import os
import sys
import time
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

tmp=TemporaryDirectory()
os.environ['XDG_CONFIG_HOME']=tmp.name
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'store'))
from main import Gtk, Gdk, Store, GLib
from studio import Studio
from luft import Options
from core import BY_ID

def pump(delay=.30):
    end=time.monotonic()+delay
    while time.monotonic()<end:
        while Gtk.events_pending():
            Gtk.main_iteration()
        time.sleep(.01)

def shot(win,name):
    pump()
    w,h=win.get_size()
    print(name,w,h,flush=True)
    pix=Gdk.pixbuf_get_from_window(win.get_window(),0,0,w,h)
    assert pix
    pix.savev('dist/'+name+'.png','png',[],[])

def dismiss():
    for dialog in Gtk.Window.list_toplevels():
        if isinstance(dialog, Gtk.MessageDialog):
            dialog.response(Gtk.ResponseType.CANCEL)
            return False
    return True

win=Store('light')
shot(win,'dag')
assert not win.busy and win.surface.image
assert len(win.rows.get_children())==13
from manage import Removal
win.ready={'calc'}
win.category('Installerade')
pump()
assert win.remove.get_visible()
shot(win,'installerade')
def capture_dialog():
    for dlg in Gtk.Window.list_toplevels():
        if isinstance(dlg,Gtk.MessageDialog):
            assert dlg.get_default_widget()==dlg.get_widget_for_response(Gtk.ResponseType.CANCEL)
            shot(dlg,'avinstallera')
            dlg.response(Gtk.ResponseType.CANCEL)
            return False
    return True
with patch('main.manage.preview',return_value=Removal(('galculator',),(),())), patch('main.manage.uninstall') as delete:
    GLib.timeout_add(350,capture_dialog)
    win.remove.clicked()
    pump(.8)
    assert not delete.called and not win.busy
win.ready={'studio'}
win.category('Installerade')
assert not win.remove.get_visible()
win.ready=set()
win.category('Alla program')
win.search.set_text('VS KOD')
pump()
assert win.current==BY_ID['codium']
win.pin.clicked()
assert 'codium' in Options().saved
win.search.set_text('xylophone')
pump()
assert win.current is None and not win.action.get_sensitive()
assert win.empty.get_mapped() and not win.detail.get_visible()
win.search.set_text('')
win.category('Sparade')
assert len(win.rows.get_children())==1
win.pin.clicked()
assert not Options().saved and not win.current
win.category('Alla program')
win.search.set_text('galculator')
win.search.emit('activate')
pump()
assert win.rows.get_selected_row()==win.get_focus()
with patch('main.sp.run') as start:
    GLib.timeout_add(100,dismiss)
    win.execute()
    assert not start.called
win.search.set_text('')
win.appearance(win.look)
win.combo.set_active(2)
win.pop.popdown()
win.category('Kod')
pump()
assert len(win.rows.get_children())==3 and win.mode=='dark'
shot(win,'natt')
win.category('Verktyg')
win.search.set_text('Pika Backup')
pump()
assert win.extra.get_visible()
win.search.set_text('')
win.category('Alla program')
win.appearance(win.look)
win.material.set_active(2)
win.pop.popdown()
pump()
assert not win.surface.image and Options().material=='solid'
shot(win,'solid')
win.appearance(win.look)
win.material.set_active(1)
win.combo.set_active(1)
win.pop.popdown()
win.resize(620,560)
pump(.6)
shot(win,'smal')
assert win.compact and win.categories.get_visible() and not win.rail.get_visible()
def check_layout(*items):
    previous=0
    for item in items:
        bounds=item.get_allocation()
        print(bounds.x,bounds.width,flush=True)
        assert bounds.width > 40 and bounds.x >= previous
        previous=bounds.x+bounds.width
    assert previous <= win.get_allocated_width()
check_layout(win.categories,win.search,win.small_look)
win.categories.set_active(4)
assert win.group=='Kontor'
win.appearance(win.small_look)
win.material.set_active(0)
win.pop.popdown()
win.resize(968,680)
pump(.6)
assert not win.compact and win.rail.get_mapped()
check_layout(win.heading,win.search,win.hint)
win.destroy()
s=Studio('dark',load=False)
shot(s,'studio')
s.destroy()
tmp.cleanup()
