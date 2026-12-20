"""Small fixed catalogue. All external commands use argument vectors."""
from dataclasses import dataclass
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess as sp
import tempfile
import urllib.request

ROOT = Path(__file__).resolve().parent
MAIN = str(ROOT / 'main.py')
THEMES = ROOT / 'themes'
PAL = json.loads((THEMES/'palett.json').read_text())
CONFIG = Path(os.environ.get('XDG_CONFIG_HOME') or Path.home()/'.config')
DATA = Path(os.environ.get('XDG_DATA_HOME') or Path.home()/'.local/share')/'klart-store'
PIKA = 'org.gnome.World.PikaBackup'
FLATREF = 'https://dl.flathub.org/repo/appstream/'+PIKA+'.flatpakref'
VERSION = '1.143.17232'
URL = f'https://github.com/VSCodium/vscodium/releases/download/{VERSION}/codium_{VERSION}_amd64.deb'
SHA = '988330df203f4d2dbfb9ee0052a0356a27af7c0a2a7ff606424c531ae4a7b538'
PYTHON = '/usr/bin/python3'

@dataclass(frozen=True)
class App:
    key: str
    name: str
    group: str
    desc: str
    command: str
    packages: tuple
    style: str
    source: str = 'Debian 13'

APPS = [
    App('codium','VSCodium','Kod','Skriv och felsök kod i en VS Code-baserad editor.','codium',('codium',),'Egen profil med KLART Dag och Natt, JetBrains Mono och avskalad sidopanel.','VSCodium · GitHub'),
    App('git','Git','Kod','Versionshantera projekt i terminalen.','git',('git',),'Egen färgprofil i KLART-terminalen.'),
    App('studio','KLART AI-studio','Kod','Välj en installerad Ollama-modell och testa lokala samtal.','ollama',(),'Ingår i butiken. Kräver lokal Ollama och en hämtad modell.','KLART OS'),
    App('pdf','Zathura','Kontor','Läs PDF-dokument med tangentbordet.','zathura',('zathura','zathura-pdf-poppler'),'Egen profil för menyer och sökfält. Dokumentets färger bevaras.'),
    App('calc','Galculator','Kontor','Växla mellan enkel och vetenskaplig kalkylator.','galculator',('galculator',),'KLART:s GTK 3-tema.'),
    App('mail','Thunderbird','Kontor','Hantera e-post, kalender och kontakter.','thunderbird',('thunderbird','thunderbird-l10n-sv-se'),'Två XPI-teman. Installera ett från fil under Tillägg och teman.'),
    App('gimp','GIMP','Skapa','Retuschera bilder och arbeta med lager.','gimp',('gimp',),'GTK 3. Välj systemtemat i GIMP om egna färger tar över.'),
    App('music','Audacity','Skapa','Spela in och redigera ljud i flera spår.','audacity',('audacity',),'GTK-delar följer KLART. Ljudspåren har egna färger.'),
    App('archive','Xarchiver','Verktyg','Öppna och packa arkiv.','xarchiver',('xarchiver','unzip','zip'),'KLART:s GTK 3-tema.'),
    App('tasks','LXTask','Verktyg','Se processer, minne och processorbelastning.','lxtask',('lxtask',),'KLART:s GTK 3-tema.'),
    App('disks','Diskar','Verktyg','Granska lagringsenheter och partitioner i GNOME Diskar.','gnome-disks',('gnome-disk-utility',),'KLART:s GTK 3-tema.'),
    App('backup','Pika Backup','Verktyg','Säkerhetskopiera personliga filer med Borg.','flatpak',('flatpak','xdg-desktop-portal-gtk'),'Valfri GTK 4-stilmall i appens egen profil. Kan påverkas av libadwaita.','Flathub · per användare'),
    App('keys','KeePassXC','Verktyg','Förvara lösenord i en lokal databas.','keepassxc',('keepassxc-full',),'Egen Qt-stilmall. Välj systemtema i appen vid behov.'),
]
BY_ID = {a.key:a for a in APPS}

def current_mode(prefs=None, now=None):
    if prefs is None:
        try:
            prefs = json.loads((CONFIG/'klart/preferences.json').read_text())
        except (OSError,ValueError):
            prefs = {}
    if not isinstance(prefs,dict):
        prefs = {}
    mode = prefs.get('appearance','auto')
    if mode in ('light','dark'):
        return mode
    def time(key,default):
        val = str(prefs.get(key,default))
        return val if re.fullmatch(r'(?:[01]\d|2[0-3]):[0-5]\d',val) else default
    start,end = time('light_from','07:00'),time('dark_from','19:00')
    t = now or datetime.now().strftime('%H:%M')
    day = start <= t < end if start < end else t >= start or t < end
    return 'light' if day else 'dark'

def select(group='', query='', installed=None):
    words = query.casefold().split()
    return [a for a in APPS if (not group or group==a.group)
            and (installed is None or a.key in installed)
            and all(word in ' '.join((a.name,a.desc,a.command,a.group,*a.packages)).casefold() for word in words)]

def available(a):
    if not shutil.which(a.command):
        return False
    if a.key=='backup':
        try:
            return sp.run(['flatpak','info','--user',PIKA],stdout=sp.DEVNULL,
                          stderr=sp.DEVNULL,timeout=5).returncode==0
        except (sp.TimeoutExpired,OSError):
            return False
    return True

def steps(a, deb=None):
    if a.key=='studio':
        return []
    pkgs=list(a.packages)
    if a.key=='codium':
        if not deb or not Path(deb).is_absolute():
            raise ValueError('Saknar verifierad paketfil.')
        pkgs=[str(deb)]
    commands=[['sudo','/usr/bin/apt-get','update'],
              ['sudo','/usr/bin/apt-get','--no-remove','install',*pkgs]]
    if a.key=='backup':
        commands.append(['flatpak','install','--user','--from',FLATREF])
    return commands

def fetch_codium(path):
    digest=hashlib.sha256()
    with urllib.request.urlopen(URL,timeout=90) as response,path.open('xb') as f:
        if not response.geturl().startswith('https://'):
            raise ValueError('Oväntad omdirigering.')
        while data:=response.read(1024*1024):
            digest.update(data)
            f.write(data)
            print(f'\rVSCodium   {f.tell()//1048576} MiB',end='',flush=True)
    if digest.hexdigest()!=SHA:
        raise ValueError('Fel kontrollsumma för VSCodium. Installationen har stoppats.')
    print('\nKontrollsumman stämmer.')

def install(a):
    if not a.packages:
        raise ValueError('AI-studion ingår. Installera Ollama från KLART OS.')
    with tempfile.TemporaryDirectory(prefix='klart-store-') as temp:
        path=Path(temp)/'codium.deb'
        if a.key=='codium':
            fetch_codium(path)
        for args in steps(a,path):
            sp.run(args,check=True)
    if not available(a):
        raise RuntimeError('Installationen kunde inte bekräftas.')
    print(a.name,'är installerat. Öppna via Programbutiken för KLART-temat.')

def owned(path, text, previous):
    """Only update a generated file or create a missing one."""
    if path.is_symlink() or (path.exists() and path.read_text() not in previous):
        return False
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile('w',dir=path.parent,delete=False) as f:
        f.write(text)
    os.replace(f.name,path)
    return True

def pika_theme(mode, home=None):
    path=(home or Path.home())/'.var/app'/PIKA/'config/gtk-4.0/gtk.css'
    versions={k:(THEMES/k/'gtk.css').read_text() for k in PAL}
    return owned(path,versions[mode],versions.values())

def settings(mode):
    return json.dumps({
        'workbench.colorTheme':'KLART Natt' if mode=='dark' else 'KLART Dag',
        'workbench.preferredDarkColorTheme':'KLART Natt',
        'workbench.preferredLightColorTheme':'KLART Dag',
        'workbench.iconTheme':None,'workbench.startupEditor':'none',
        'workbench.activityBar.location':'top','workbench.editor.showIcons':False,
        'editor.unicodeHighlight.allowedCharacters':{ch:True for ch in 'ÅÄÖåäö'},
        'workbench.layoutControl.enabled':False,'window.commandCenter':False,
        'editor.fontFamily':"'JetBrains Mono', monospace",'editor.fontSize':14,
        'editor.lineHeight':23,'editor.minimap.enabled':False,
        'editor.renderWhitespace':'selection','editor.bracketPairColorization.enabled':False,
        'terminal.integrated.fontFamily':'JetBrains Mono','telemetry.telemetryLevel':'off',
        'window.titleBarStyle':'custom','window.menuBarVisibility':'toggle',
        'breadcrumbs.enabled':True},indent=2)+'\n'

def editor(mode):
    base=DATA/'editor'
    flags=['--user-data-dir',str(base/'data'),'--extensions-dir',str(base/'extensions')]
    vsix=THEMES/'KLART-Editor.vsix'
    stamp=base/'installed'
    digest=hashlib.sha256(vsix.read_bytes()).hexdigest()
    base.mkdir(parents=True,exist_ok=True)
    if not stamp.exists() or stamp.read_text()!=digest or not list((base/'extensions').glob('klart.klart-editor-*/package.json')):
        sp.run(['codium',*flags,'--install-extension',str(vsix)],check=True,timeout=90)
        stamp.write_text(digest)
    owned(base/'data/User/settings.json',settings(mode),[settings(k) for k in PAL])
    return ['codium',*flags]

def launch(a,mode):
    env=os.environ.copy()
    folder=THEMES/mode
    cmd=[a.command]
    if a.key=='codium':
        cmd=editor(mode)
    elif a.key=='studio':
        cmd=[PYTHON,str(ROOT/'studio.py'),mode]
    elif a.key=='pdf':
        cmd+=['-c',str(folder)]
    elif a.key=='keys':
        cmd+=['-stylesheet',str(folder/'keepassxc.qss')]
    elif a.key=='backup':
        cmd+=['run','--user',PIKA]
    elif a.key=='git':
        env.update(GIT_CONFIG_COUNT='3',GIT_CONFIG_KEY_0='color.diff.new',
                   GIT_CONFIG_VALUE_0='#a3be8c',GIT_CONFIG_KEY_1='color.diff.old',
                   GIT_CONFIG_VALUE_1='#d08770',GIT_CONFIG_KEY_2='color.status.branch',
                   GIT_CONFIG_VALUE_2='#97c5d1')
        cmd=['foot','/bin/bash']
    elif Path('/usr/share/themes/KLART').is_dir():
        env['GTK_THEME']='KLART:dark' if mode=='dark' else 'KLART'
    sp.Popen(cmd,env=env,start_new_session=True)
