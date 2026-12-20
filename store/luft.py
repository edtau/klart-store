"""KLART Luft. The only image source is the wallpaper, never a screen capture."""
import json
import os
from pathlib import Path
import tempfile

import cairo
import gi
gi.require_version('Gtk', '3.0')
gi.require_version('Gdk', '3.0')
gi.require_version('GdkPixbuf','2.0')
from gi.repository import Gdk, GdkPixbuf, GLib, Gtk

from core import BY_ID, CONFIG, PAL, THEMES, current_mode

PREFS = CONFIG / 'klart-store' / 'utseende.json'
DESKTOP = CONFIG / 'klart' / 'preferences.json'
MATERIALS = ('luft', 'mild', 'solid')
MODES = ('auto', 'light', 'dark')


def read(path):
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


class Options:
    def __init__(self, path=None):
        self.path = path or PREFS
        data = read(self.path)
        self.mode = data.get('mode') if data.get('mode') in MODES else 'auto'
        self.material = data.get('material') if data.get('material') in MATERIALS else 'luft'
        names = data.get('saved')
        self.saved = {key for key in BY_ID if key in names} if isinstance(names, list) else set()

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        data = dict(mode=self.mode, material=self.material, saved=sorted(self.saved))
        with tempfile.NamedTemporaryFile('w', dir=self.path.parent, delete=False) as out:
            json.dump(data, out)
        try:
            os.replace(out.name, self.path)
        finally:
            Path(out.name).unlink(missing_ok=True)

    def effective(self, desktop, override=None):
        return override or (current_mode(desktop) if self.mode == 'auto' else self.mode)


def source(desktop):
    if desktop.get('flat') is True:
        return None
    name = desktop.get('wallpaper')
    paths = [Path('/usr/share/klart/gryning.png'), THEMES/'gryning.png']
    if isinstance(name, str) and name.startswith('/'):
        paths.insert(0, Path(name))
    for path in paths:
        try:
            if path.suffix.lower() in ('.png','.jpg','.jpeg','.webp') and path.is_file():
                stat = path.stat()
                if 0 < stat.st_size <= 64 * 1024**2:
                    return path, stat.st_mtime_ns
        except (OSError,ValueError):
            continue
    return None


def sample(path):
    # Decode once at low resolution, then diffuse through a small intermediate.
    try:
        pix = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(path), 384, 384, True)
        pix = pix.apply_embedded_orientation()
        scale = 116 / max(pix.get_width(), pix.get_height())
        w = max(1, round(pix.get_width()*scale))
        h = max(1, round(pix.get_height()*scale))
        small = pix.scale_simple(w, h, GdkPixbuf.InterpType.BILINEAR)
        return small.scale_simple(w*4, h*4, GdkPixbuf.InterpType.BILINEAR)
    except (GLib.Error, OSError, ValueError):
        return None


def rgb(color):
    return tuple(int(color[i:i+2],16)/255 for i in (1,3,5))


def tint(mode, material):
    if material == 'solid':
        return PAL[mode]['paper'], 1.0
    return ('#edf4f6', .70 if material=='luft' else .89) if mode=='light' else (
        '#111d25', .84 if material=='luft' else .94)


class Surface(Gtk.Box):
    """Opaque backing and translucent internal layers. No animation or frame timer."""
    def __init__(self, mode, material, desktop):
        super().__init__(orientation=Gtk.Orientation.VERTICAL)
        self.mode = self.material = self.image = self.ref = None
        self.update_surface(mode, material, desktop)

    def update_surface(self, mode, material, desktop):
        ref = None if material == 'solid' else source(desktop)
        if (mode, material, ref) == (self.mode, self.material, self.ref):
            return
        self.mode = mode
        self.material = material
        if ref != self.ref:
            self.ref = ref
            self.image = sample(ref[0]) if ref else None
        self.queue_draw()

    def do_draw(self, cr):
        cr.save()
        w, h = self.get_allocated_width(), self.get_allocated_height()
        cr.set_source_rgb(*rgb('#29485b'))
        cr.paint()
        if self.image is not None:
            iw, ih = self.image.get_width(), self.image.get_height()
            k = max(w/iw,h/ih)
            cr.save()
            # Keep the right-hand shoreline visible on tall windows.
            cr.translate((w-k*iw)*.78, (h-k*ih)*.5)
            cr.scale(k,k)
            Gdk.cairo_set_source_pixbuf(cr,self.image,0,0)
            cr.get_source().set_extend(cairo.EXTEND_PAD)
            cr.get_source().set_filter(cairo.FILTER_BILINEAR)
            cr.paint()
            cr.restore()
        color, amount = tint(self.mode,self.material)
        cr.set_source_rgba(*rgb(color),amount)
        cr.paint()
        cr.restore()
        return Gtk.Box.do_draw(self, cr)


def style(mode, material='luft'):
    pal = dict(PAL[mode])
    light = mode == 'light'
    pal.update(
        ink='#192b34' if light else '#f0f5f6',
        muted='#324653' if light else '#d3e2e8',
        mark='#244e5e' if light else '#c2e8f0',
        edge='rgba(33,63,76,0.15)' if light else 'rgba(217,239,247,0.19)',
        rail='rgba(238,246,249,0.20)' if light else 'rgba(8,21,30,0.22)',
        sheet='rgba(255,255,255,0.37)' if light else 'rgba(13,25,32,0.30)',
        hover='rgba(255,255,255,0.56)' if light else 'rgba(171,209,220,0.10)',
        pick='rgba(205,226,233,0.87)' if light else 'rgba(63,94,105,0.85)',
        field='rgba(255,255,255,0.76)' if light else 'rgba(14,26,34,0.78)',
        foot='rgba(245,250,251,0.59)' if light else 'rgba(13,26,33,0.56)',
    )
    if material=='solid':
        pal.update(rail=pal['panel'],sheet=pal['paper'],pick=pal['sel'],
                   field=pal['paper'],foot=pal['panel'],hover=pal['tabs'])
    provider = Gtk.CssProvider()
    provider.load_from_data((THEMES/'luft.css').read_text().format(**pal).encode())
    return provider
