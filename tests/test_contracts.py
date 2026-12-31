import copy,json,unittest,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'renderer'))
from run import assemble,read,studio
from compile_story import compile_story
from typeset import build_ass
from jsonschema import Draft202012Validator

def pair(name):
    path=ROOT/'examples'/name
    return read(path/'episode.json'),read(path/'direction.json')

class Story(unittest.TestCase):
    def setUp(self): self.e,self.d=pair('tilapia')
    def invalid(self):
        with self.assertRaises(ValueError):assemble(self.e,self.d)
    def test_schema_definitions(self):
        for path in (ROOT/'contracts').glob('*.schema.json'):
            Draft202012Validator.check_schema(read(path))
    def test_compiler(self):
        for case in ('tilapia','eggs','koel'):
            e,d=compile_story(*(read(ROOT/'examples'/case/(k+'.json')) for k in ('request','research','story')))
            self.assertEqual(d,pair(case)[1])
            p=assemble(e,d)[0]
            ref=assemble(*pair(case))[0]
            self.assertEqual(p['cues'],ref['cues'])
            self.assertEqual([s['motion_slot'] for s in p['scenes']],[s['motion_slot'] for s in ref['scenes']])
    def test_wrong_title(self):
        for v in ['','   ','x'*201]:
            with self.assertRaises(ValueError):
                compile_story({'title':v},{},{})
    def test_goldens(self):
        for key,shots,frames,cues in [('tilapia',15,2640,77),('eggs',12,2175,56),('koel',12,1980,51)]:
            ep,d=pair(key)
            p,_=assemble(ep,d)
            self.assertEqual((len(p['scenes']),p['total_frames'],len(p['cues'])),(shots,frames,cues))
            self.assertEqual(p['cues'][0]['first'],0)
            self.assertEqual(p['cues'][-1]['stop'],frames)
            self.assertTrue(all(x['stop']==y['first'] for x,y in zip(p['cues'],p['cues'][1:])))
            text=build_ass(p)[1]
            self.assertTrue(all('\n' not in x for x in text))
    def test_reordering(self):
        self.assertEqual(assemble(*pair('eggs'))[0]['scenes'][0]['motion_slot'],4)
        self.assertEqual(assemble(*pair('tilapia'))[0]['scenes'][0]['motion_slot'],1)
    def test_unknown_actor(self):
        self.d['pack']='eagle'
        self.invalid()
    def test_no_traversal(self):
        self.d['pack']='../tilapia'
        self.invalid()
    def test_invalid_motion(self):
        self.d['shots'][0]['motion']='eat'
        self.invalid()
    def test_no_model_code(self):
        self.d['shots'][0]['cpp']='dummy'
        self.invalid()
    def test_source(self):
        self.e['scenes'][3]['facts']=['F999']
        self.invalid()
    def test_discontinuous(self):
        self.e['scenes'][1]['start']='wrong'
        self.invalid()
    def test_motion_order(self):
        self.d['shots'].reverse()
        self.invalid()
    def test_subject(self):
        self.e['species']='Eudynamys scolopaceus'
        self.invalid()
    def test_bounds(self):
        for d in (59,121):
            self.e['duration_s']=d
            self.invalid()
    def test_max(self):
        self.e['scenes']+=self.e['scenes'][:2]
        self.invalid()
    def test_label(self):
        del self.e['scenes'][6]['label']
        self.invalid()
    def test_caption(self):
        self.e['scenes'][0]['lines']=['a b c d e f g']
        self.invalid()
    def test_version(self):
        self.d['pack_version']=2
        self.invalid()
    def test_ass(self):
        self.e['scenes'][0]['lines']=['{x}']
        self.invalid()
    def test_new_packs_registered(self):
        catalog=read(ROOT/'renderer/packs/catalog.json')
        for slug,species in [('gecko','Eublepharis macularius'),('snake','Python bivittatus')]:
            self.assertIn(slug,catalog)
            pack=catalog[slug]
            self.assertEqual(pack['species'],species)
            self.assertTrue((ROOT/'renderer/packs'/slug/'film.cpp').is_file())
            motions=list(pack['motions'].values())
            self.assertEqual([m['slot'] for m in motions],list(range(1,len(motions)+1)))
            self.assertEqual(motions[0]['view'],'wide')
if __name__=='__main__':unittest.main()
