import os,sys,unittest,tempfile,zipfile,json,hashlib
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'store'))
import core,main,studio
from core import BY_ID,THEMES,APPS

class Tests(unittest.TestCase):
    def test_catalogue(self):
        self.assertEqual(len(APPS),len(BY_ID))
        self.assertEqual(len(APPS),13)
        self.assertEqual(core.select(query='ThUNDerbird'),[BY_ID['mail']])
        self.assertEqual(core.select('Kod',installed={'git','pdf'}),[BY_ID['git']])
        self.assertEqual(core.select(query='XXXXX'),[])
    def test_clock(self):
        for t,mode in [('06:59','dark'),('07:00','light'),('18:59','light'),('19:00','dark')]:
            self.assertEqual(core.current_mode({},t),mode)
        self.assertEqual(core.current_mode({'appearance':'light'},'23:00'),'light')
        self.assertEqual(core.current_mode({'light_from':'20:00','dark_from':'09:00'},'05:30'),'light')
    def test_plans(self):
        for a in APPS:
            steps=core.steps(a,'/tmp/codium.deb')
            if a.key=='studio':
                self.assertEqual(steps,[])
                continue
            self.assertIn('--no-remove',steps[1])
            self.assertNotIn('-y',steps[1])
            self.assertEqual(steps[0],['sudo','/usr/bin/apt-get','update'])
        self.assertEqual(core.steps(BY_ID['backup'])[-1][0:3],['flatpak','install','--user'])
        self.assertRaises(ValueError,core.steps,BY_ID['codium'])
    def test_swedish(self):
        for mode in core.PAL:
            settings=json.loads(core.settings(mode))
            self.assertEqual(set(settings['editor.unicodeHighlight.allowedCharacters']),set('åäöÅÄÖ'))
            self.assertNotIn('editor.unicodeHighlight.invisibleCharacters',settings)
    def test_hash_rejection(self):
        import io
        with patch.object(core.urllib.request,'urlopen') as get,patch.object(core.sp,'run') as run:
            stream=io.BytesIO(b'invalid')
            stream.geturl=lambda:core.URL
            get.return_value=stream
            self.assertRaises(ValueError,core.install,BY_ID['codium'])
            run.assert_not_called()
    def test_themes(self):
        for mode,c in core.PAL.items():
            main.style(mode)
            path=THEMES/mode
            for f in ('gtk.css','zathurarc','keepassxc.qss'):
                self.assertIn(c['paper'],(path/f).read_text())
            with zipfile.ZipFile(THEMES/('KLART-'+mode+'.xpi')) as z:
                self.assertIn('theme',json.loads(z.read('manifest.json')))
            with zipfile.ZipFile(THEMES/'KLART-Editor.vsix') as z:
                data=json.loads(z.read('extension/'+mode+'.json'))
                self.assertEqual(data['name'],json.loads(core.settings(mode))['workbench.colorTheme'])
                self.assertEqual(data['colors']['editor.background'],c['paper'])
    def test_preserve(self):
        with tempfile.TemporaryDirectory() as name:
            home=Path(name)
            self.assertTrue(core.pika_theme('light',home))
            self.assertTrue(core.pika_theme('dark',home))
            path=next(home.rglob('gtk.css'))
            path.write_text('own')
            self.assertFalse(core.pika_theme('dark',home))
            self.assertEqual(path.read_text(),'own')
    def test_local(self):
        data={'models':[{'name':'model:cloud'},{'name':'other','remote_host':'example'},{'name':'small'}]}
        self.assertEqual(studio.local_names(data),['small'])
        with patch.object(studio,'api',return_value={'remote_model':'other'}):
            self.assertRaises(RuntimeError,studio.chat,'foo',[])
        with patch.object(studio,'api',side_effect=[{},{'message':{'content':'ok'}}]):
            self.assertEqual(studio.chat('foo',[]),'ok')
    def test_launch(self):
        for a in APPS:
            with patch.object(core.sp,'Popen') as start,patch.object(core,'editor',return_value=['codium']):
                core.launch(a,'dark')
                self.assertIsInstance(start.call_args.args[0],list)
                self.assertNotIn('shell',start.call_args.kwargs)

if __name__=='__main__':
    unittest.main()
