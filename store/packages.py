"""Fixed catalogue transactions. The privileged entry accepts IDs and plan hashes only."""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess as sp
import sys
import tempfile

if __name__ == '__main__':
    # Executed with python -I. Import solely from the installed package.
    sys.path.insert(0, '/usr/share/klart-store')

from core import BY_ID, fetch_codium

STATE = Path('/var/lib/klart-store')
APT = '/usr/bin/apt-get'
DPKG = '/usr/bin/dpkg'
NAME = re.compile(r'[a-z0-9][a-z0-9+.-]*(?::[a-z0-9-]+)?')
ENV = dict(os.environ, LC_ALL='C', DEBIAN_FRONTEND='noninteractive')
# Never remove system-wide Flatpak support for a per-user app.
SPECIAL = {'backup','studio'}


def output(*args):
    run = sp.run(args, env=ENV, capture_output=True, text=True, errors='replace')
    if run.returncode:
        raise RuntimeError(run.stderr.strip()[-450:] or 'Kunde inte läsa paketsystemet.')
    return run.stdout.splitlines()


def installed():
    rows = output('/usr/bin/dpkg-query','-W','-f=' + '$' + r'{binary:Package} $' + r'{db:Status-Status}\n')
    return {r.split()[0] for r in rows if r.endswith(' installed')}


def names(values):
    return {v for v in values if isinstance(v,str) and NAME.fullmatch(v)}


def receipt(key):
    try:
        data = json.loads((STATE/key).read_text())
    except FileNotFoundError:
        return set()
    if not isinstance(data,list) or len(names(data)) != len(data):
        raise RuntimeError('Ogiltigt installationskvitto.')
    return names(data)


def record(key, packages):
    if not packages:
        (STATE/key).unlink(missing_ok=True)
        return
    STATE.mkdir(mode=0o755,exist_ok=True)
    with tempfile.NamedTemporaryFile('w',dir=STATE,delete=False) as f:
        json.dump(sorted(packages),f)
    try:
        os.chmod(f.name,0o644)
        os.replace(f.name,STATE/key)
    finally:
        Path(f.name).unlink(missing_ok=True)


def simulate(*args):
    rows = output(APT,'-s',*args)
    result = {'Inst':set(),'Conf':set(),'Remv':set(),'Purg':set()}
    for line in rows:
        parts = line.split()
        if parts and parts[0] in result:
            if len(parts)<2 or not NAME.fullmatch(parts[1]):
                raise RuntimeError('Oväntat svar från APT.')
            result[parts[0]].add(parts[1])
    return result


def purge_set(packages, auto=False):
    change = simulate(*(['--auto-remove'] if auto else []),'purge',*sorted(packages))
    if change['Inst'] or change['Conf']:
        raise RuntimeError('Åtgärden kräver andra systemändringar. Inget har tagits bort.')
    return change['Purg'] | change['Remv']


def plan(app):
    """Only the main package, our new companions and provably unused new dependencies."""
    if app.key in SPECIAL:
        raise ValueError('Programmet har inget eget Debianpaket att ta bort.')
    present = installed()
    primary = app.packages[0]
    if primary not in present:
        raise RuntimeError('Hittade inget motsvarande Debianpaket. Kontrollera installationskällan.')
    tracked = receipt(app.key) & present
    # Some separate tools (zip and unzip) can have independent uses.
    targets = {primary} | ((set(app.packages[1:]) & tracked) - {'zip','unzip'})
    if targets & set(output('/usr/bin/apt-mark','showhold')):
        raise RuntimeError('Paketet är låst i APT.')
    if tracked - targets:
        automatic = names(output('/usr/bin/apt-mark','showauto'))
        targets |= tracked & automatic & purge_set(targets,auto=True)
    actual = purge_set(targets)
    if actual != targets:
        extra = ', '.join(sorted(actual-targets))
        raise RuntimeError('Avinstallationen stoppades för att skydda andra paket. '+extra)
    return tuple(sorted(targets))


def fingerprint(packages):
    return hashlib.sha256('\n'.join(sorted(packages)).encode()).hexdigest()


def purge(app, confirmed):
    targets = plan(app)
    if fingerprint(targets) != confirmed:
        raise RuntimeError('Paketlistan har ändrats. Granska den på nytt.')
    # dpkg cannot silently expand this list if the package database changes.
    sp.run([DPKG,'--purge',*targets],env=ENV,check=True)
    if set(targets) & installed():
        raise RuntimeError('Alla paket kunde inte tas bort.')
    record(app.key,set())


def install(app):
    if app.key=='studio':
        raise ValueError('AI-studion ingår i butiken.')
    with tempfile.TemporaryDirectory(prefix='klart-') as tmp:
        args = list(app.packages)
        if app.key=='codium':
            path = Path(tmp)/'codium.deb'
            fetch_codium(path)
            args = [str(path)]
        if app.key=='backup' and set(args) <= installed():
            return
        sp.run([APT,'--error-on=any','update'],check=True,env=ENV)
        before = installed()
        options = ['--no-remove','--no-install-recommends','install',*args]
        new = simulate(*options)['Inst'] - before
        sp.run([APT,'-y','-o','Dpkg::Options::=--force-confold',*options],env=ENV,check=True)
        if app.key!='backup':
            after = installed()
            if app.packages[0] not in after:
                raise RuntimeError('Kunde inte bekräfta installationen.')
            old = receipt(app.key) if app.packages[0] in before else set()
            record(app.key,(new | old) & after)


if __name__=='__main__':
    try:
        if os.geteuid()!=0 or not sys.flags.isolated:
            raise RuntimeError('Kör via KLART Programbutik.')
        os.chdir('/')
        ENV['PATH']='/usr/sbin:/usr/bin:/sbin:/bin'
        action,key,*rest = sys.argv[1:]
        if action=='install' and not rest:
            install(BY_ID[key])
        elif action=='purge' and len(rest)==1:
            purge(BY_ID[key],rest[0])
        else:
            raise ValueError('Ogiltig åtgärd.')
    except (OSError,ValueError,KeyError,RuntimeError,sp.SubprocessError) as exc:
        sys.exit(str(exc))
