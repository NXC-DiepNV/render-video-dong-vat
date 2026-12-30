"""Offline integration example. It resolves only the published fixture titles."""
import argparse
import subprocess as sp
import sys
import unicodedata
from pathlib import Path
from compile_story import compile_story
from run import ROOT, BASE, read, validate, studio, fail

def normalize(s):
    return ' '.join(unicodedata.normalize('NFC',s).split()).casefold()

def resolve(title):
    validate('request',{'title':title})
    for name in ('tilapia','eggs','koel'):
        case=ROOT/'examples'/name
        if normalize(read(case/'request.json')['title'])==normalize(title):
            return case
    fail('fixture_title_unknown','Chỉ dùng tiêu đề trong examples/*/request.json')

def check_evidence(research,ev,expected_origin):
    validate('evidence',ev)
    if ev['origin']!=expected_origin: fail('needs_sources','origin')
    refs=set()
    ids=set()
    for src in ev['sources']:
        if src['id'] in ids: fail('needs_sources','duplicate evidence id')
        ids.add(src['id'])
        for ref in src['fact_ids']:
            if ref not in research['facts']:fail('needs_sources','unknown fact')
            if src['url']==research['facts'][ref]['url']: refs.add(ref)
    if refs!=set(research['facts']):fail('needs_sources','unlinked source')

def build(title,out):
    case=resolve(title)
    req={'title':unicodedata.normalize('NFC',' '.join(title.split()))}
    research=read(case/'research.json')
    evidence=read(case/'evidence.json')
    story=read(case/'story.json')
    check_evidence(research,evidence,'fixture')
    ep,dr=compile_story(req,research,story)
    out.mkdir(parents=True,exist_ok=False)
    for name,obj in [('request',req),('evidence',evidence),('research',research),('story',story),('episode',ep),('direction',dr)]:
        studio.save(out/(name+'.json'),obj)
    return case.name

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('title')
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--mode',choices=['plan','proof','draft','render'],default='plan')
    parser.add_argument('--jobs',type=int,choices=range(1,9),default=2)
    a=parser.parse_args()
    out=a.out.resolve()
    if out.exists():fail('output_exists','Use a fresh folder.')
    name=build(a.title,out/'input')
    print(f'FIXTURE: {name} | Không gọi AI | {out}',flush=True)
    sp.run([sys.executable,'-B',str(BASE/'run.py'),a.mode,str(out/'input'),'--out',str(out/'result'),'--jobs',str(a.jobs)],check=True)

if __name__=='__main__':
    try:main()
    except (ValueError,OSError,sp.CalledProcessError) as e:raise SystemExit(str(e))
