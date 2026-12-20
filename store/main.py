#!/usr/bin/python3
import argparse
import subprocess as sp
import sys
import threading
from core import (APPS, BY_ID, MAIN, PAL, PYTHON, THEMES, VERSION, available,
                  current_mode, install, launch, pika_theme, select)
import gi
gi.require_version('Gtk','3.0')
gi.require_version('Gdk','3.0')
from gi.repository import Gdk, GLib, Gtk

def style(mode):
    css = Gtk.CssProvider()
    css.load_from_data(('''
    * {{font-family: Inter, sans-serif; font-size: 14px; color:{ink};}}
    window, .surface, list, row, textview, text {{background:{paper};}}
    .sidebar, .sidebar button, .detail {{background:{panel};}}
    .sidebar {{border-right:1px solid {line};}}
    .detail {{border-top:1px solid {line};}}
    .title {{font-size:24px; font-weight:600; letter-spacing:-0.6px;}}
    .name {{font-size:16px; font-weight:600;}}
    .small {{font-size:12px; color:{muted};}}
    .brand {{font-size:13px; font-weight:bold; letter-spacing:2px; color:{accent};}}
    .muted {{color:{muted};font-size:13px;}}
    .ready {{color:{mark};font-size:12px;font-weight:bold;}}
    button,entry,combobox button {{background:{paper};border:1px solid {line};border-radius:4px;
        min-height:22px;padding:7px 12px;box-shadow:none;text-shadow:none;}}
    .sidebar button {{border-color:transparent;padding:6px 10px;}}
    button:hover,.sidebar button:hover,row:hover {{background:{tabs};}}
    .sidebar button.active, row:selected {{background:{sel};}}
    button.primary {{background:{accent};border-color:{accent};}}
    button.primary label {{color:{paper};font-weight:bold;}}
    button.primary:hover {{background:{mark};}}
    button:disabled label {{color:{dim};}}
    row {{border-bottom:1px solid {line};}}
    entry:focus,button:focus {{border-color:{mark};}}
    selection {{background:{sel};color:{ink};}}
    scrollbar slider {{background:{dim};min-width:5px;border-radius:4px;}}
    ''').format(**PAL[mode]).encode())
    return css

def tag(widget,*names):
    for name in names:
        widget.get_style_context().add_class(name)
    return widget

def box(vertical=True,space=0,pad=0):
    b=Gtk.Box(orientation=Gtk.Orientation.VERTICAL if vertical else Gtk.Orientation.HORIZONTAL,spacing=space)
    b.set_border_width(pad)
    return b

def add(parent,child,expand=False):
    parent.pack_start(child,expand,True,0)
    return child

def label(text,cls='',wrap=False):
    l=Gtk.Label(label=text,xalign=0)
    if cls:
        tag(l,cls)
    if wrap:
        l.set_line_wrap(True)
        l.set_max_width_chars(55)
    return l

def button(text,action,cls=''):
    btn=Gtk.Button(label=text)
    if cls:
        tag(btn,cls)
    btn.connect('clicked',lambda *_:action())
    return btn

def async_call(work,done):
    def run():
        try:
            result,error=work(),None
        except Exception as exc:
            result,error=None,str(exc)
        GLib.idle_add(done,result,error)
    threading.Thread(target=run,daemon=True).start()

class Store(Gtk.Window):
    def __init__(self,mode=None):
        super().__init__(title='KLART Programbutik')
        self.set_default_size(910,685)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.override=mode
        self.mode=mode or current_mode()
        self.css=style(self.mode)
        Gtk.StyleContext.add_provider_for_screen(self.get_screen(),self.css,800)
        self.group='Alla program'
        self.ready=set()
        self.current=None
        self.busy=False
        root=box(False)
        self.add(root)
        rail=add(root,tag(box(),'sidebar'))
        nav=add(rail,box(space=4,pad=16),True)
        nav.set_size_request(170,-1)
        brand=add(nav,label('KLART','brand'))
        brand.set_margin_top(13)
        add(nav,label('Programbutik','name')).set_margin_bottom(30)
        self.buttons={}
        for g in ('Alla program','Installerade','Kod','Kontor','Skapa','Verktyg'):
            btn=add(nav,button(g,lambda name=g:self.category(name)))
            btn.get_child().set_xalign(0)
            self.buttons[g]=btn
        add(nav,box(),True)
        add(nav,label('UTSEENDE','small'))
        self.combo=add(nav,Gtk.ComboBoxText())
        for s in ['Följ KLART','Dag','Natt']:
            self.combo.append_text(s)
        self.combo.set_active([None,'light','dark'].index(mode))
        self.combo.connect('changed',self.change_theme)
        add(nav,label('0.1.0   /   Debian 13','small')).set_margin_top(8)
        main=add(root,box(),True)
        head=add(main,box(space=14,pad=22))
        line=add(head,box(False,10))
        self.heading=add(line,label('','title'),True)
        self.count=add(line,label('','small'))
        searchbar=add(head,box(False,12))
        add(searchbar,label('Sök','muted'))
        self.search=add(searchbar,Gtk.Entry(),True)
        add(searchbar,label('Ctrl + F','small'))
        self.search.set_placeholder_text('Sök efter program eller uppgift')
        self.search.connect('changed',lambda *_:self.populate())
        scroll=add(main,Gtk.ScrolledWindow(),True)
        scroll.set_policy(Gtk.PolicyType.NEVER,Gtk.PolicyType.AUTOMATIC)
        scroll.set_min_content_height(145)
        self.rows=Gtk.ListBox()
        self.rows.connect('row-selected',self.choose)
        self.rows.connect('row-activated',self.activate)
        scroll.add(self.rows)
        panel=add(main,tag(box(),'detail'))
        self.detail=add(panel,box(space=9,pad=20))
        self.title=add(self.detail,label('','name'))
        self.info=add(self.detail,label('','muted',True))
        self.origin=add(self.detail,label('','small',True))
        actions=add(self.detail,box(False,10))
        self.action=add(actions,button('Installera',self.execute,'primary'))
        self.extra=add(actions,button('Teman',self.extras))
        self.refresh=add(actions,button('Uppdatera listan',self.scan))
        self.status=add(self.detail,label('','small',True))
        self.status.set_no_show_all(True)
        self.connect('key-press-event',self.key)
        self.show_all()
        self.category(self.group)
        self.scan()
        self.rows.grab_focus()
        GLib.timeout_add_seconds(30,self.tick)

    def key(self,_widget,event):
        if event.keyval==Gdk.KEY_Escape:
            self.search.set_text('')
            self.search.grab_focus()
            return True
        if event.state & Gdk.ModifierType.CONTROL_MASK and event.keyval==Gdk.KEY_f:
            self.search.grab_focus()
            return True
        return False

    def change_theme(self,widget):
        self.override=[None,'light','dark'][widget.get_active()]
        self.tick()

    def tick(self):
        mode=self.override or current_mode()
        if mode!=self.mode:
            Gtk.StyleContext.remove_provider_for_screen(self.get_screen(),self.css)
            self.mode=mode
            self.css=style(mode)
            Gtk.StyleContext.add_provider_for_screen(self.get_screen(),self.css,800)
        return True

    def scan(self,message=''):
        if self.busy:
            return
        self.lock(True,'Kontrollerar installerade program …')
        def scanned(ready,error):
            self.ready=ready or set()
            self.lock(False,error or message)
            self.populate()
        async_call(lambda:{a.key for a in APPS if available(a)},scanned)

    def lock(self,value,message):
        self.busy=value
        self.status.set_text(message)
        self.status.set_visible(bool(message))
        self.refresh.set_sensitive(not value)
        self.action.set_sensitive(not value and bool(self.current and (self.current.packages or self.current.key in self.ready)))
        self.extra.set_sensitive(not value)

    def category(self,group):
        self.group=group
        for g,b in self.buttons.items():
            ctx=b.get_style_context()
            (ctx.add_class if g==group else ctx.remove_class)('active')
        self.heading.set_text(group)
        self.populate()

    def populate(self):
        old=self.current
        for row in self.rows.get_children():
            row.destroy()
        filt=self.ready if self.group=='Installerade' else None
        shown=select('' if self.group in ('Alla program','Installerade') else self.group,self.search.get_text(),filt)
        self.count.set_text(f'{len(shown)} av {len(APPS)}')
        target=None
        for app in shown:
            row=Gtk.ListBoxRow()
            row.app=app
            h=box(False,12,13)
            h.set_margin_start(10)
            h.set_margin_end(10)
            text=add(h,box(space=4),True)
            add(text,label(app.name,'name'))
            add(text,label(app.desc,'muted',True))
            ready=app.key in self.ready
            add(h,label('Installerat' if ready else ('Kräver Ollama' if app.key=='studio' else app.group),'ready' if ready else 'small'))
            row.add(h)
            self.rows.add(row)
            if old==app or target is None:
                target=row
        self.rows.show_all()
        if target:
            self.rows.select_row(target)
        else:
            self.choose(self.rows,None)

    def choose(self,_list,row):
        a=self.current=row.app if row else None
        self.extra.set_visible(bool(a and a.key in ('mail','backup')))
        self.extra.set_label('Visa temafiler' if a and a.key=='mail' else 'Använd tema')
        self.action.set_sensitive(bool(a and not self.busy and (a.packages or a.key in self.ready)))
        self.title.set_text(a.name if a else 'Inga träffar')
        self.info.set_text(a.style if a else 'Prova ett annat sökord eller välj Alla program.')
        self.origin.set_text((a.source+'   ·   '+(' '.join(a.packages) or 'Ollama')+
            (' '+VERSION if a.key=='codium' and a.key not in self.ready else '')) if a else '')
        self.action.set_label(('Öppna' if a.key in self.ready else 'Installera') if a else 'Välj program')

    def activate(self,_list,row):
        if row.app.key in self.ready and not self.busy:
            self.execute()

    def extras(self):
        self.status.show()
        try:
            if self.current.key=='mail':
                sp.Popen(['xdg-open',str(THEMES)])
            elif pika_theme(self.mode):
                self.status.set_text('Stilmallen har sparats. Starta om Pika Backup.')
            else:
                self.status.set_text('Din befintliga stilmall är bevarad.')
        except (OSError,ValueError) as exc:
            self.status.set_text(str(exc))

    def execute(self):
        a=self.current
        if not a or self.busy:
            return
        mode=self.mode
        if a.key in self.ready:
            self.lock(True,'Öppnar '+a.name+' …')
            async_call(lambda:launch(a,mode),lambda _,error:self.lock(False,error or ''))
            return
        if not a.packages:
            return
        text='Paketlistorna uppdateras. Granska beroenden och utrymme i terminalen innan du godkänner.'
        if a.key=='codium':
            text+=' VSCodium hämtas från GitHub och kontrolleras med SHA-256. Uppdateras separat.'
        if a.key=='backup':
            text+=' Flatpak kan lägga till Flathub för ditt konto och hämta en separat körmiljö.'
        dlg=Gtk.MessageDialog(transient_for=self,modal=True,buttons=Gtk.ButtonsType.NONE,text='Installera '+a.name+'?')
        dlg.format_secondary_text(text)
        dlg.add_button('Avbryt',Gtk.ResponseType.CANCEL)
        dlg.add_button('Fortsätt',Gtk.ResponseType.OK)
        dlg.set_default_response(Gtk.ResponseType.CANCEL)
        answer=dlg.run()
        dlg.destroy()
        if answer!=Gtk.ResponseType.OK:
            return
        self.lock(True,'Slutför installationen i terminalen och stäng sedan terminalfönstret.')
        def done(_,error):
            self.busy=False
            self.scan(error or ('Installerat · '+a.name if available(a) else 'Installationen blev inte klar.'))
        async_call(lambda:sp.run(['foot','--hold',PYTHON,'-B',MAIN,'--install',a.key],check=True),done)

def main():
    parser=argparse.ArgumentParser(description='KLART Programbutik')
    exclusive=parser.add_mutually_exclusive_group()
    exclusive.add_argument('--install',choices=BY_ID)
    exclusive.add_argument('--open',choices=BY_ID)
    exclusive.add_argument('--list',action='store_true')
    parser.add_argument('--theme',choices=PAL)
    args=parser.parse_args()
    if args.list:
        for a in APPS:
            print(a.key,a.name,a.source,sep='\t')
    elif args.install:
        install(BY_ID[args.install])
    elif args.open:
        launch(BY_ID[args.open],args.theme or current_mode())
    else:
        if not Gtk.init_check()[0]:
            raise RuntimeError('Öppna programbutiken från skrivbordet i KLART OS.')
        win=Store(args.theme)
        win.connect('destroy',Gtk.main_quit)
        Gtk.main()

if __name__=='__main__':
    try:
        main()
    except (OSError,ValueError,RuntimeError,sp.SubprocessError) as exc:
        sys.exit(str(exc))
