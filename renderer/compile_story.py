"""Turn the researched data and selected story into two renderer input files."""
import argparse
from pathlib import Path
from run import BASE, read, validate, assemble, fail, studio

def compile_story(request,research,story):
    for kind,value in [('request',request),('research',research),('story',story)]:
        validate(kind,value)
    pack=read(BASE/'packs/catalog.json').get(story['pack'])
    if not pack or pack['version']!=story['pack_version'] or pack['species']!=research['species']:
        fail('needs_asset','pack/version/species')
    ep=dict(format='wildlife-2d-v2',title=request['title'].strip(),habitat=pack['habitat'],
            duration_s=story['duration_s'],scenes=[],**research)
    dr=dict(version=1,pack=story['pack'],pack_version=pack['version'],shots=[])
    for i,beat in enumerate(story['scenes'],1):
        scene_id=f'{i:02d}'
        fields=dict(beat)
        name=fields.pop('motion')
        action=pack['motions'].get(name)
        if not action:fail('needs_asset',scene_id+' '+name)
        ep['scenes'].append(dict(id=scene_id,**fields,**{k:action[k] for k in ('action','view','start','end')}))
        dr['shots'].append(dict(id=scene_id,motion=name))
    assemble(ep,dr)
    return ep,dr

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',type=Path)
    p.add_argument('--out',required=True,type=Path)
    a=p.parse_args()
    ep,dr=compile_story(*(read(a.input/(k+'.json')) for k in ('request','research','story')))
    a.out.mkdir(parents=True,exist_ok=False)
    studio.save(a.out/'episode.json',ep)
    studio.save(a.out/'direction.json',dr)
    print(ep['title'],len(ep['scenes']),dr['pack'])
if __name__=='__main__':
    try:main()
    except (OSError,ValueError) as e:raise SystemExit(str(e))
