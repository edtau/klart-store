"""Unprivileged UI actions. Never give the system helper a path from the user's home."""
from dataclasses import dataclass
import os
from pathlib import Path
import shutil
import subprocess as sp

from core import DATA, FLATREF, PIKA, PYTHON, ROOT, THEMES, available, settings
import packages

CACHE = Path(os.environ.get('XDG_CACHE_HOME') or Path.home()/'.cache')
CACHES = {
    'mail': ('thunderbird',),
    'gimp': ('gimp',),
    'keys': ('keepassxc',),
    'pdf': ('zathura',),
    'music': ('audacity',),
}
EDITOR_CACHE = ('Cache','Code Cache','GPUCache','CachedExtensionVSIXs','CachedData','logs')
PIKA_ROOT = '.var/app/'+PIKA


@dataclass(frozen=True)
class Removal:
    targets: tuple
    caches: tuple
    generated: tuple


def cache_paths(key):
    if key=='codium':
        return [(DATA,'editor/data/'+leaf) for leaf in EDITOR_CACHE]
    if key=='backup':
        return [(Path.home(),PIKA_ROOT+'/cache')]
    return [(CACHE,leaf) for leaf in CACHES.get(key,())]


def generated_files(key):
    if key=='backup':
        return [(Path.home(),PIKA_ROOT+'/config/gtk-4.0/gtk.css',
                 [(THEMES/mode/'gtk.css').read_bytes() for mode in ('light','dark')])]
    if key=='codium':
        return [(DATA,'editor/data/User/settings.json',
                 [settings(mode).encode() for mode in ('light','dark')])]
    return []


def regular(base, rel, directory):
    p = base/rel
    if not base.is_absolute() or p.resolve() != p or '..' in p.parts:
        return False
    return p.is_dir() if directory else p.is_file()


def matches(base,rel,versions):
    path = base/rel
    return (regular(base,rel,False) and path.stat().st_size <= max(map(len,versions))
            and path.read_bytes() in versions)


def preview(app):
    if app.key=='studio':
        raise ValueError('AI-studion ingår i programbutiken.')
    targets = (PIKA,) if app.key=='backup' else packages.plan(app)
    caches = tuple((base,rel) for base,rel in cache_paths(app.key) if regular(base,rel,True))
    generated = tuple(row for row in generated_files(app.key) if matches(*row))
    return Removal(targets,caches,generated)


def clean(app, removal):
    # All operations are under the current user. Recheck paths after authorization.
    failed = []
    for base,rel in removal.caches:
        try:
            if ((base,rel) not in cache_paths(app.key) or not regular(base,rel,True)
                    or not shutil.rmtree.avoids_symlink_attacks):
                failed.append(rel)
                continue
            flags = os.O_DIRECTORY | os.O_NOFOLLOW
            fd = os.open(base,flags)
            try:
                for part in Path(rel).parts[:-1]:
                    child = os.open(part,flags,dir_fd=fd)
                    os.close(fd)
                    fd = child
                shutil.rmtree(Path(rel).name,dir_fd=fd)
            finally:
                os.close(fd)
        except (OSError,RuntimeError):
            failed.append(rel)
    for base,rel,versions in removal.generated:
        try:
            if (base,rel,versions) in generated_files(app.key) and matches(base,rel,versions):
                (base/rel).unlink()
            else:
                failed.append(rel)
        except (OSError,RuntimeError):
            failed.append(rel)
    return failed


def run(cmd):
    proc = sp.run(cmd,stdin=sp.DEVNULL,capture_output=True,text=True,errors='replace')
    if proc.returncode:
        if proc.returncode==126 and cmd[0]=='/usr/bin/pkexec':
            raise RuntimeError('Åtgärden avbröts.')
        raise RuntimeError((proc.stderr or proc.stdout).strip()[-400:] or 'Åtgärden kunde inte genomföras.')


def admin(action,app,*args):
    run(['/usr/bin/pkexec',PYTHON,'-I',str(ROOT/'packages.py'),action,app.key,*args])


def install(app):
    if not app.packages:
        raise ValueError('AI-studion ingår redan.')
    if app.key!='backup' or not set(app.packages) <= packages.installed():
        admin('install',app)
    if app.key=='backup':
        run(['/usr/bin/flatpak','install','--user','--noninteractive','-y','--from',FLATREF])
    if not available(app):
        raise RuntimeError('Installationen kunde inte bekräftas.')


def uninstall(app, removal, cleanup):
    if app.key=='backup':
        run(['/usr/bin/flatpak','uninstall','--user','--noninteractive','-y',PIKA])
    elif app.key!='studio':
        admin('purge',app,packages.fingerprint(removal.targets))
    else:
        raise ValueError('AI-studion ingår i butiken.')
    if available(app):
        raise RuntimeError('Programmet finns fortfarande i sökvägen. Lokala filer har sparats.')
    return clean(app,removal) if cleanup else []
