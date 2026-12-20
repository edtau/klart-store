#!/usr/bin/python3
import argparse
import subprocess as sp
import sys
import threading
from core import (APPS, BY_ID, MAIN, PAL, PYTHON, THEMES, VERSION, available,
                  launch, pika_theme, select)
import manage
import gi
gi.require_version('Gtk','3.0')
gi.require_version('Gdk','3.0')
from gi.repository import Gdk, GLib, Gtk

from luft import DESKTOP, MATERIALS, MODES, Options, Surface, read, style

GROUPS = ('Alla program', 'Installerade', 'Sparade', 'Kod', 'Kontor', 'Skapa', 'Verktyg')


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
    def __init__(self, mode=None, options=None):
        super().__init__(title='KLART Programbutik')
        self.set_default_size(964, 704)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.options = options or Options()
        self.override = mode
        self.desktop = read(DESKTOP)
        self.mode = self.options.effective(self.desktop, mode)
        self.css = None
        self.surface = Surface(self.mode, self.options.material, self.desktop)
        self.add(self.surface)
        self.apply_theme()
        self.group = GROUPS[0]
        self.ready = set()
        self.current = None
        self.busy = False
        self.compact = False
        self.alive = True

        root = add(self.surface, box(False), True)
        self.rail = add(root, tag(box(), 'sidebar'))
        nav = add(self.rail, box(space=3, pad=18), True)
        nav.set_size_request(202, -1)
        brand = add(nav, label('KLART', 'brand'))
        brand.set_margin_start(14)
        brand.set_margin_top(13)
        brand.set_margin_bottom(32)
        self.buttons, self.totals = {}, {}
        for i, group in enumerate(GROUPS):
            if i == 3:
                sub = add(nav, label('KATEGORIER', 'section'))
                sub.set_margin_start(14)
                sub.set_margin_top(27)
                sub.set_margin_bottom(8)
            btn = add(nav, tag(Gtk.Button(), 'nav'))
            btn.connect('clicked', lambda _, g=group: self.category(g))
            line = box(False, 10)
            btn.add(line)
            add(line, label(group), True)
            self.totals[group] = add(line, label('', 'small'))
            self.buttons[group] = btn
        add(nav, box(), True)
        self.refresh = add(nav, button('Uppdatera listan', self.scan, 'subtle'))
        self.refresh.set_tooltip_text('Kontrollera installerade program igen  ·  F5')
        self.refresh.get_child().set_xalign(0)
        self.look = self.look_button()
        add(nav, self.look)
        self.look.get_child().set_xalign(0)

        main = add(root, tag(box(), 'sheet'), True)
        head = add(main, box(False, 14, 23))
        self.heading = add(head, label('Programbutik', 'title'), True)
        self.categories = add(head, Gtk.ComboBoxText())
        for group in GROUPS:
            self.categories.append_text(group)
        self.categories.set_active(0)
        self.categories.connect('changed', self.narrow_group)
        self.search = add(head, Gtk.Entry())
        self.search.set_width_chars(23)
        self.search.set_placeholder_text('Sök program eller uppgift')
        self.search.get_accessible().set_name('Sök i programbutiken')
        self.search.set_tooltip_text('Sök  ·  Ctrl + F')
        self.hint = add(head, label('Ctrl + F', 'small'))
        self.search.connect('changed', self.query_changed)
        self.search.connect('activate', lambda *_: self.focus_result())
        self.small_look = add(head, self.look_button())
        self.scroll = add(main, Gtk.ScrolledWindow(), True)
        self.scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self.scroll.set_min_content_height(110)
        self.rows = Gtk.ListBox()
        self.rows.set_activate_on_single_click(False)
        self.rows.connect('row-selected', self.choose)
        self.rows.connect('row-activated', self.activate)
        self.empty = label('', 'muted', True)
        self.empty.set_justify(Gtk.Justification.CENTER)
        self.empty.set_halign(Gtk.Align.CENTER)
        add(main, self.empty, True)
        self.empty.set_no_show_all(True)
        self.scroll.add(self.rows)

        panel = add(main, tag(box(), 'detail'))
        self.detail = add(panel, box(space=8, pad=22))
        actions = add(self.detail, box(False, 8))
        self.title = add(actions, label('', 'name'), True)
        self.pin = add(actions, button('Spara', self.toggle_saved, 'subtle'))
        self.remove = add(actions, button('Avinstallera', self.remove_clicked, 'subtle'))
        self.pin.set_tooltip_text('Lägg till eller ta bort från Sparade  ·  Ctrl + D')
        self.action = add(actions, button('Installera', self.execute, 'primary'))
        self.info = add(self.detail, label('', 'muted', True))
        self.info.set_max_width_chars(84)
        footer = add(self.detail, box(False, 6))
        self.origin = add(footer, label('', 'small', True), True)
        self.extra = add(footer, button('Teman', self.extras, 'subtle'))
        self.status = add(self.detail, label('', 'small', True))
        self.status.set_no_show_all(True)
        self.connect('key-press-event', self.key)
        self.connect('size-allocate', self.size_changed)
        self.resize_pending = False
        self.connect('destroy', self.teardown)
        self.transaction = False
        self.connect('delete-event', lambda *_: self.transaction)
        self.show_all()
        self.reflow(self, self.get_allocation(), force=True)
        self.category(self.group)
        self.scan()
        self.timer = GLib.timeout_add_seconds(20, self.tick)

    def teardown(self, *_):
        self.alive = False
        if hasattr(self, 'timer'):
            GLib.source_remove(self.timer)
        Gtk.StyleContext.remove_provider_for_screen(self.get_screen(), self.css)

    def size_changed(self, _widget, area):
        # GTK drops resize requests while allocating children.
        if (area.width < 790) != self.compact and not self.resize_pending:
            self.resize_pending = True
            GLib.idle_add(self.apply_size)

    def apply_size(self):
        self.resize_pending = False
        if self.alive:
            self.reflow(self, self.get_allocation())
        return False

    def reflow(self, _widget, area, force=False):
        compact = area.width < 790
        if compact == self.compact and not force:
            return
        self.compact = compact
        for widget in (self.rail, self.heading, self.hint):
            widget.set_visible(not compact)
        self.categories.set_visible(compact)
        self.small_look.set_visible(compact)
        self.search.set_width_chars(12 if compact else 23)
        self.search.set_hexpand(compact)
        self.search.set_placeholder_text('Sök' if compact else 'Sök program eller uppgift')

    def look_button(self):
        btn = tag(Gtk.Button(label='Utseende'), 'subtle')
        btn.connect('clicked', self.appearance)
        return btn

    def appearance(self, widget):
        pop = Gtk.Popover.new(widget)
        layout = box(space=9, pad=16)
        pop.add(layout)
        add(layout, label('Färgläge', 'name'))
        self.combo = add(layout, Gtk.ComboBoxText())
        for title in ('Följ KLART', 'Dag', 'Natt'):
            self.combo.append_text(title)
        self.combo.set_active(MODES.index(self.override or self.options.mode))
        add(layout, label('Bakgrund', 'name')).set_margin_top(8)
        self.material = add(layout, Gtk.ComboBoxText())
        for title in ('Luft', 'Mindre genomskinlig', 'Heltäckande'):
            self.material.append_text(title)
        self.material.set_active(MATERIALS.index(self.options.material))
        self.combo.connect('changed', self.change_theme)
        self.material.connect('changed', self.change_theme)
        if self.compact:
            add(layout, button('Uppdatera listan', lambda: (pop.popdown(), self.scan())))
        pop.connect('closed', lambda w: w.destroy())
        self.pop = pop
        pop.show_all()
        pop.popup()

    def persist(self):
        try:
            self.options.save()
        except OSError:
            self.message('Kunde inte spara valet på disken.')

    def change_theme(self, widget):
        if widget is self.combo:
            self.override = None
            self.options.mode = MODES[widget.get_active()]
        else:
            self.options.material = MATERIALS[widget.get_active()]
        self.persist()
        self.tick()

    def apply_theme(self):
        if self.css:
            Gtk.StyleContext.remove_provider_for_screen(self.get_screen(), self.css)
        self.css = style(self.mode, self.options.material)
        Gtk.StyleContext.add_provider_for_screen(self.get_screen(), self.css, 800)

    def tick(self):
        self.desktop = read(DESKTOP)
        mode = self.options.effective(self.desktop, self.override)
        if mode != self.mode or self.surface.material != self.options.material:
            self.mode = mode
            self.apply_theme()
        self.surface.update_surface(self.mode, self.options.material, self.desktop)
        return True

    def key(self, _widget, event):
        ctrl = bool(event.state & Gdk.ModifierType.CONTROL_MASK)
        k = event.keyval
        if k == Gdk.KEY_Escape or (ctrl and k == Gdk.KEY_f):
            if k == Gdk.KEY_Escape:
                self.search.set_text('')
            self.search.grab_focus()
            return True
        if ctrl and k == Gdk.KEY_d:
            self.toggle_saved()
            return True
        if k == Gdk.KEY_F5:
            self.scan()
            return True
        if k == Gdk.KEY_Down and self.search.has_focus():
            self.focus_result()
            return True
        return False

    def focus_result(self):
        row = self.rows.get_selected_row()
        if row:
            row.grab_focus()

    def scan(self, message='', installed=None):
        if self.busy:
            return
        self.lock(True, 'Kontrollerar installerade program …')
        def scanned(ready, error):
            if not self.alive:
                return
            self.ready = ready or set()
            feedback = message
            if installed:
                feedback = ('Installerat · '+installed.name if installed.key in self.ready
                            else message or 'Installationen blev inte klar.')
            self.lock(False, error or feedback)
            self.populate()
        async_call(lambda: {a.key for a in APPS if available(a)}, scanned)

    def message(self, message):
        self.status.set_text(message)
        self.status.set_visible(bool(message))
        self.detail.set_visible(bool(self.current or message))

    def lock(self, value, message):
        if not self.alive:
            return
        self.busy = value
        self.message(message)
        self.refresh.set_sensitive(not value)
        self.action.set_sensitive(not value and bool(self.current and
            (self.current.packages or self.current.key in self.ready)))
        self.extra.set_sensitive(not value)
        self.remove.set_sensitive(not value)

    def narrow_group(self, widget):
        name = widget.get_active_text()
        if name != self.group and name in GROUPS:
            self.category(name)

    def category(self, group):
        self.group = group
        self.categories.set_active(GROUPS.index(group))
        self.heading.set_text('Programbutik' if group == GROUPS[0] else group)
        for g, b in self.buttons.items():
            ctx = b.get_style_context()
            (ctx.add_class if g == group else ctx.remove_class)('active')
        self.populate(reset=True)

    def toggle_saved(self):
        if not self.current:
            return
        self.options.saved.symmetric_difference_update([self.current.key])
        self.persist()
        self.populate()

    def query_changed(self, _widget):
        self.populate(reset=True)

    def populate(self, reset=False):
        old = None if reset else self.current
        selected = self.rows.get_selected_row()
        focused = selected is not None and selected.has_focus()
        for row in self.rows.get_children():
            row.destroy()
        filters = {'Installerade': self.ready, 'Sparade': self.options.saved}
        for g, number in self.totals.items():
            visible = select(g if g in GROUPS[3:] else '', self.search.get_text(), filters.get(g))
            number.set_text(str(len(visible)))
            if g == self.group:
                shown = visible
        target = None
        for app in shown:
            row = Gtk.ListBoxRow()
            row.app = app
            h = box(False, 12, 14)
            h.set_margin_start(10)
            h.set_margin_end(10)
            text = add(h, box(space=4), True)
            add(text, label(app.name, 'name'))
            desc = add(text, label(app.desc, 'muted', True))
            desc.set_max_width_chars(62)
            ready = app.key in self.ready
            note = 'Installerat' if ready else ('Kräver Ollama' if app.key=='studio' else app.group)
            add(h, label(note, 'ready' if ready else 'small'))
            row.add(h)
            self.rows.add(row)
            if old == app or target is None:
                target = row
        self.rows.show_all()
        if target:
            self.rows.select_row(target)
            if focused:
                target.grab_focus()
        else:
            self.choose(self.rows, None)
        if reset:
            self.scroll.get_vadjustment().set_value(0)

    def choose(self, _list, row):
        a = self.current = row.app if row else None
        self.extra.set_visible(bool(a and a.key in ('mail','backup')))
        self.extra.set_label('Visa temafiler' if a and a.key=='mail' else 'Använd tema')
        self.pin.set_visible(bool(a))
        self.remove.set_visible(bool(a and a.key in self.ready and a.key!='studio'))
        saved = a and a.key in self.options.saved
        self.pin.set_label('Sparad' if saved else 'Spara')
        ctx = self.pin.get_style_context()
        (ctx.add_class if saved else ctx.remove_class)('saved')
        self.action.set_visible(bool(a and (a.packages or a.key in self.ready)))
        self.action.set_sensitive(bool(a and not self.busy and (a.packages or a.key in self.ready)))
        self.title.set_text(a.name if a else 'Inga träffar')
        self.info.set_text(a.style if a else 'Prova ett annat sökord eller välj Alla program.')
        self.origin.set_text((a.source+'   ·   '+(' '.join(a.packages) or 'Ollama')+
            (' '+VERSION if a.key=='codium' and a.key not in self.ready else '')) if a else '')
        self.action.set_label(('Öppna' if a.key in self.ready else 'Installera') if a else 'Välj program')
        self.scroll.set_visible(bool(a))
        self.empty.set_visible(not a)
        if not a:
            text = 'Inga program matchar sökningen.'
            if not self.search.get_text().strip():
                if self.group == 'Sparade':
                    text = 'Välj Spara vid ett program för att hitta det här.'
                elif self.group == 'Installerade':
                    text = 'Inga program från butiken hittades på datorn.'
            self.empty.set_text(text)
        self.detail.set_visible(bool(a) or self.status.get_visible())

    def activate(self,_list,row):
        if not self.busy:
            self.rows.select_row(row)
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

    def remove_clicked(self):
        app = self.current
        if self.busy or not app or app.key not in self.ready or app.key=='studio':
            return
        self.lock(True,'Kontrollerar beroenden …')
        def ready(removal,error):
            if not self.alive:
                return
            self.lock(False,error or '')
            if error or self.current != app:
                return
            self.confirm_removal(app,removal)
        async_call(lambda: manage.preview(app),ready)

    def confirm_removal(self,app,removal):
        flat = app.key=='backup'
        dlg = Gtk.MessageDialog(transient_for=self,modal=True,buttons=Gtk.ButtonsType.NONE,
                                text='Avinstallera '+app.name+'?')
        dlg.set_default_size(488,-1)
        scope = ('Bara ditt konto påverkas. Flatpak och dina säkerhetskopior finns kvar.'
                 if flat else 'Programmet och paketens systeminställningar tas bort för alla användare.')
        dlg.format_secondary_text(scope+' Stäng programmet först. Dina dokument och egna profiler sparas.')
        body = dlg.get_message_area()
        paths = [str(base/rel) for base,rel,*_ in removal.caches+removal.generated]
        option = Gtk.CheckButton.new_with_label('Rensa även cache och oförändrade KLART-filer')
        if paths:
            option.set_active(True)
            add(body,option)
        n = len(removal.targets)
        details = Gtk.Expander(label='Visa vad som tas bort')
        items = ['Pika Backup · Flatpak' if flat else str(n)+' paket',*removal.targets]
        if paths:
            items.extend(['','Vid vald rensning',*paths])
        listing = label('\n'.join(items),'muted',True)
        listing.set_selectable(True)
        listing.set_line_wrap_mode(2)
        listing.set_margin_top(6)
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.NEVER,Gtk.PolicyType.AUTOMATIC)
        scroll.set_min_content_height(min(155,24*len(items)))
        scroll.add(listing)
        details.add(scroll)
        add(body,details)
        dlg.add_button('Avbryt',Gtk.ResponseType.CANCEL)
        confirm = dlg.add_button('Avinstallera',Gtk.ResponseType.OK)
        tag(confirm,'destructive')
        dlg.set_default_response(Gtk.ResponseType.CANCEL)
        dlg.show_all()
        result = dlg.run()
        cleanup = option.get_active()
        dlg.destroy()
        if result==Gtk.ResponseType.OK:
            self.transact(app,removal,cleanup)

    def transact(self,app,removal=None,cleanup=False):
        self.transaction=True
        self.lock(True,('Avinstallerar ' if removal else 'Installerar ')+app.name+' …')
        def done(skipped,error):
            self.transaction=False
            self.busy=False
            if self.alive:
                message = error or ('Avinstallerat · ' if removal else 'Installerat · ')+app.name
                if skipped:
                    message += ' · Kunde inte rensa '+', '.join(skipped)
                self.scan(message)
        async_call(lambda: manage.uninstall(app,removal,cleanup) if removal else manage.install(app),done)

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
        text='Butiken installerar de här paketen med nödvändiga beroenden för alla användare. '
        text+=', '.join(a.packages)+'.'
        if a.key=='codium':
            text+=' VSCodium hämtas från GitHub och kontrolleras med SHA-256. Uppdateras separat.'
        if a.key=='backup':
            text+=' Pika Backup hämtas från Flathub för ditt konto. Flatpak kan lägga till en källa och körmiljö.'
        dlg=Gtk.MessageDialog(transient_for=self,modal=True,buttons=Gtk.ButtonsType.NONE,text='Installera '+a.name+'?')
        dlg.format_secondary_text(text)
        dlg.add_button('Avbryt',Gtk.ResponseType.CANCEL)
        dlg.add_button('Fortsätt',Gtk.ResponseType.OK)
        dlg.set_default_response(Gtk.ResponseType.CANCEL)
        answer=dlg.run()
        dlg.destroy()
        if answer!=Gtk.ResponseType.OK:
            return
        self.transact(a)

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
        manage.install(BY_ID[args.install])
    elif args.open:
        launch(BY_ID[args.open],Options().effective(read(DESKTOP), args.theme))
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
