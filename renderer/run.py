#!/usr/bin/env python3
"""Local contract test and reference renderer. Takes JSON, never a C++ path from the caller."""
from pathlib import Path
import argparse, json, sys, subprocess as sp, unicodedata
from jsonschema import Draft202012Validator, FormatChecker
BASE=Path(__file__).resolve().parent
ROOT=BASE.parent
sys.path.insert(0,str(BASE/'scripts'))
import studio

def fail(code, detail):
    raise ValueError(f'{code}: {detail}')

def read(path):
    if not path.is_file() or path.is_symlink() or path.stat().st_size>512*1024:
        fail('invalid_input',str(path.name))
    return json.loads(unicodedata.normalize('NFC',path.read_text(encoding='utf-8-sig')),
                      parse_constant=lambda x:fail("invalid_number",x))

def validate(name,data):
    schema=read(ROOT/'contracts'/f'{name}.schema.json')
    v=Draft202012Validator(schema,format_checker=FormatChecker())
    error=next(v.iter_errors(data),None)
    if error:fail("schema_invalid",f'{name}{error.json_path[1:]} {error.message[:260]}')

def assemble(ep,d):
    validate("episode",ep)
    validate("direction",d)
    catalog=read(BASE/'packs/catalog.json')
    key=d['pack']
    if key not in catalog:fail('needs_asset',key)
    pack=catalog[key]
    if pack['version']!=d['pack_version'] or ep['species']!=pack['species']:
        fail('needs_asset',key+' version or species')
    if len(ep['scenes'])!=len(d['shots']):fail('direction_invalid','scene count')
    for shot in ep['scenes']:
        if any(k in shot and shot[k]>120 for k in ('seconds',)) or any(x>120 for x in shot.get('cue_weights',[])):
            fail('timing_invalid',shot['id'])
    plan=studio.compile_plan(ep,'story')
    plan['pack']=key
    plan['pack_version']=pack['version']
    for s,row in zip(plan['scenes'],d['shots']):
        if s['id']!=row['id']:fail('direction_invalid',s['id']+' id')
        motion=row['motion']
        if motion not in pack['motions']:fail('needs_asset',s['id']+' '+motion)
        m=pack['motions'][motion]
        for field in ('view','start','end'):
            if m[field]!=s[field]:fail('direction_invalid',s['id']+' '+field)
        ratio=s['frames']/m['ref_frames']
        if not .68<=ratio<=1.5: fail('timing_invalid',s['id']+' motion speed')
        s.update(motion=motion,motion_slot=m['slot'])
    return plan,pack

def ambience(out,pack,plan):
    """Keep original sound cues when retiming a take. Other habitat uses a neutral wind bed."""
    audio=out/'ambience.wav'
    if plan['pack'] in ('koel','gecko','snake'):
        # Neutral habitat wind/forest bed, never imitating a species-specific call.
        beds={
            'koel':('pink',0.14,17,130,1850,0.41,0.49),
            'gecko':('brown',0.12,29,110,1400,0.27,0.38),
            'snake':('pink',0.11,43,95,1250,0.22,0.35),
        }
        color,amp,seed,hp,lp,tf,td=beds[plan['pack']]
        chain=(f'anoisesrc=color={color}:amplitude={amp}:sample_rate=48000:seed={seed},'
               f'highpass=f={hp},lowpass=f={lp},tremolo=f={tf}:d={td},'
               f'atrim=end_sample={plan["total_frames"]*1600},afade=t=in:d=0.25,'
               f'afade=t=out:st={plan["duration_s"]-.45}:d=0.45')
        studio.run(*studio.FF,'-f','lavfi','-i',chain,'-ac','2','-c:a','pcm_s16le',audio)
    elif plan['pack']=='tilapia':
        src=BASE/'packs'/'tilapia'/'original.flac'
        shots=plan['scenes']
        ranges=[pack['motions'][s['motion']] for s in shots]
        if all((a['ref_first'],a['ref_frames'])==(b['first'],b['frames']) for a,b in zip(ranges,shots)) and plan['total_frames']==2640:
            studio.run(*studio.FF,'-i',src,'-c:a','pcm_s16le',audio)
        else:
            parts=[]
            for i,(m,s) in enumerate(zip(ranges,shots)):
                a=m['ref_first']*1600
                b=m['ref_frames']*1600
                n=s['frames']*1600
                tempo=f',atempo={b/n:.9f}' if b!=n else ''
                parts.append(f'[0:a]atrim=start_sample={a}:end_sample={a+b},asetpts=PTS-STARTPTS{tempo},apad,atrim=end_sample={n},afade=t=in:ns=800,afade=t=out:ss={n-800}:ns=800[t{i}]')
            parts.append(''.join(f'[t{i}]' for i in range(len(parts)))+f'concat=n={len(parts)}:v=0:a=1[mix]')
            studio.run(*studio.FF,'-i',src,'-filter_complex',';'.join(parts),'-map','[mix]','-ar','48000','-ac','2','-c:a','pcm_s16le',audio)
    else:fail('needs_asset','sound bed')
    return audio

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('mode',choices=['plan','proof','draft','render'])
    ap.add_argument('project',type=Path)
    ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--jobs',type=int,choices=range(1,9),default=2)
    ap.add_argument('--reuse',type=Path,help='Verified scene cache supplied by the worker')
    a=ap.parse_args()
    ep=read(a.project/'episode.json')
    dr=read(a.project/'direction.json')
    plan,pack=assemble(ep,dr)
    out=a.out.resolve()
    out.mkdir(parents=True,exist_ok=False)
    studio.write_texts(out,ep,plan)
    studio.save(out/'episode.json',ep)
    studio.save(out/'direction.json',dr)
    print(plan['pack'],len(plan['scenes']),'scenes',plan['duration_s'],'s',plan['total_frames'],'frames',len(plan['cues']),'cues',flush=True)
    if a.mode!='plan':
        folder=BASE/'packs'/plan['pack']
        audio=ambience(out,pack,plan) if a.mode in ('draft','render') else None
        studio.render(folder,out,plan,a.mode,a.jobs,audio,a.reuse)
        (out/'paint.exe').unlink(missing_ok=True)
        (out/'paint').unlink(missing_ok=True)

if __name__=='__main__':
    try:main()
    except (ValueError, OSError, sp.CalledProcessError) as e:
        raise SystemExit(str(e))
