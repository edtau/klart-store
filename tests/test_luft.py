import os
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'store'))
from core import select
from luft import Options, MATERIALS, MODES, sample, source, style, tint

class Luft(unittest.TestCase):
    def test_bad_preferences(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'prefs'
            for data in ('{','null','[false]', '{"material":"bad","mode":7,"saved":23}'):
                path.write_text(data)
                options=Options(path)
                self.assertEqual((options.material,options.mode,options.saved),('luft','auto',set()))

    def test_remember(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'prefs'
            options=Options(path)
            options.material='solid'
            options.saved={'git','pdf','removed'}
            options.mode='light'
            options.save()
            restored=Options(path)
            self.assertEqual(restored.saved,{'git','pdf'})
            self.assertEqual(restored.material,'solid')
            self.assertEqual(restored.effective({'appearance':'dark'}),'light')
            self.assertEqual(restored.effective({},'dark'),'dark')
            self.assertEqual(path.stat().st_mode & 0o077,0)

    def test_appearance(self):
        for mode in ('light','dark'):
            opacity=[tint(mode,kind)[1] for kind in MATERIALS]
            self.assertEqual(opacity[-1],1)
            self.assertEqual(opacity,sorted(set(opacity)))
            for material in MATERIALS:
                self.assertIsNotNone(style(mode,material))

    def test_source(self):
        self.assertIsNone(source({'flat':True}))
        ref=source({'wallpaper':'/missing/image.jpg'})
        self.assertIsNotNone(ref)
        pic=sample(ref[0])
        self.assertLessEqual(max(pic.get_width(),pic.get_height()),464)
        with tempfile.TemporaryDirectory() as d:
            bad=Path(d)/'image.png'
            bad.write_bytes(b'Not a PNG')
            self.assertIsNone(sample(bad))
            self.assertEqual(source({'wallpaper':str(bad)})[0],bad)
            self.assertEqual(source({'wallpaper':'foo.png'}),ref)

    def test_words(self):
        self.assertEqual([a.key for a in select(query='Kod    FELSÖK')],['codium'])
        self.assertEqual([a.key for a in select(query='pdf LÄS')],['pdf'])
        self.assertEqual(select('Kontor','GIMP'),[])
