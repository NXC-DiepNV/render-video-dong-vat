from pathlib import Path
import tempfile,sys,unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'renderer'))
from demo import build,check_evidence,read,resolve,ROOT

class Examples(unittest.TestCase):
    def setUp(self):
        d=ROOT/'examples'/'tilapia'
        self.e=read(d/'evidence.json')
        self.r=read(d/'research.json')
    def test_offline(self):
        for key in ('tilapia','eggs','koel'):
            d=ROOT/'examples'/key
            with tempfile.TemporaryDirectory() as t:
                out=Path(t)/'data'
                title=read(d/'request.json')['title']
                self.assertEqual(build(title,out),key)
                self.assertEqual(read(out/'direction.json'),read(d/'direction.json'))
                with self.assertRaises(FileExistsError):build(title,out)
    def test_normalization(self):
        self.assertEqual(resolve('  TẠI  SAO chim Tu Hú có tên như vậy? ').name,'koel')
    def test_no_fallback(self):
        with self.assertRaisesRegex(ValueError,'fixture_title_unknown'):resolve('Rắn lục có màu xanh vì sao?')
    def test_mismatched_evidence(self):
        self.e['sources'][0]['url']='https://example.org'
        with self.assertRaisesRegex(ValueError,'needs_sources'):check_evidence(self.r,self.e,'fixture')
    def test_origin(self):
        with self.assertRaisesRegex(ValueError,'needs_sources'):check_evidence(self.r,self.e,'live')
    def test_missing_access_date_live(self):
        self.e['origin']='live'
        with self.assertRaisesRegex(ValueError,'schema_invalid'):check_evidence(self.r,self.e,'live')

if __name__=='__main__':unittest.main()
