#!/usr/bin/env python3
"""Wildlife Short Studio 3.0. Run in a unique local job directory with a reviewed film.cpp."""
import argparse, csv, json, math, re, shutil, subprocess as sp
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import unicodedata
from urllib.parse import urlparse

HERE=Path(__file__).resolve().parent
V2=HERE.parent/'assets'/'v2'
FPS=30

def check(condition,msg):
    if not condition: raise ValueError(msg)

def number(n):
    return type(n) in (float,int) and math.isfinite(n) and n>0

def clean(s):
    return ' '.join(s.replace('*','').replace('|',' ').split())

def safe_text(s):
    return isinstance(s,str) and clean(s) and not re.search(r'[{}\\\x00-\x1f]',s)

def split_frames(total,weights):
    # Round cumulative edges, so no per-shot rounding residue is lost.
    denom=sum(weights)
    pts=[round(total*sum(weights[:i])/denom) for i in range(len(weights)+1)]
    return [b-a for a,b in zip(pts,pts[1:])]

def compile_plan(doc,style="auto"):
    check(isinstance(doc,dict) and doc.get('format')=='wildlife-2d-v2','format must be wildlife-2d-v2')
    for key in ['title','species','answer','habitat']:
        check(safe_text(doc.get(key)),'Missing/unsafe '+key)
    cap=doc.get('max_scenes',16)
    shots=doc.get('scenes')
    check(type(cap)==int and 1<=cap<=16 and isinstance(shots,list) and 1<=len(shots)<=cap,'Need 1–16 scenes within max_scenes')
    facts=doc.get('facts')
    check(isinstance(facts,dict) and facts,'Missing facts')
    for k,f in facts.items():
        check(re.fullmatch(r'F[1-9]\d*',k) and isinstance(f,dict) and f.get('level') in ('observed','supported','folk','hypothesis'),f'Bad fact {k}')
        check(safe_text(f.get('claim')) and safe_text(f.get('locator')),f'Missing claim or locator at {k}')
        u=urlparse(f.get('url',''))
        check(u.scheme in ['http','https'] and u.hostname and not re.search(r'\s',f['url']),f'Bad source URL {k}')
    check(style in ("auto","atlas","story"),"Unknown style")
    if style=="auto":
        # Short clauses are the story format. Accept 2.0 two-line layouts unchanged.
        style="atlas" if any("|" in line or len(clean(line).split())>6 or len(clean(line))>27
                              for s in shots if isinstance(s,dict) and isinstance(s.get("lines"),list) for line in s["lines"] if isinstance(line,str)) else "story"
    story=style=="story"
    lengths=[];cueweights=[]
    for i,s in enumerate(shots,1):
        tag=f'Scene {i:02d} '
        check(isinstance(s,dict) and s.get('id')==f'{i:02d}',tag+'out of order')
        for k in ['action','sfx','start','end']:
            check(safe_text(s.get(k)),tag+'missing '+k)
        refs=s.get('facts')
        check(isinstance(refs,list) and refs and all(isinstance(v,str) and v in facts for v in refs),tag+'unknown facts')
        check(s.get('view') in ['wide','medium','diagram','detail'],tag+'view')
        check(s.get('join') in (['open'] if i==1 else ['match','scene']),tag+'join')
        if s['join']=='match': check(shots[i-2]['end']==s['start'],tag+'state discontinuity')
        if s.get('label') is not None: check(safe_text(s['label']) and len(s['label'])<=42,tag+'bad label')
        if s['view']=='diagram': check('mô phỏng' in (s.get('label') or '').lower(),tag+'missing Mô phỏng')
        lines=s.get('lines')
        check(isinstance(lines,list) and len(lines)>0,tag+'lines missing')
        weights=[]
        for line in lines:
            check(safe_text(line) and len(clean(line))<=72 and re.fullmatch(r'[^*]*(?:\*[^*|]+\*[^*]*)?',line) and len(line.split('|'))<=2 and all(clean(v) for v in line.split('|')),tag+'bad caption')
            if story:
                check("|" not in line and len(clean(line).split())<=6 and len(clean(line))<=27,tag+"use shorter story clauses: "+line)
                weights.append(max(.65,len(clean(line).split())/3.95+.07+.12*len(re.findall(r'[,?!…\.]',line)),len(clean(line))/18+.04))
                continue
            weights.append(max(1.2,len(clean(line).split())/3.65+0.18+0.09*len(re.findall(r'[,?!…\.]',line))))
        if 'cue_weights' in s:
            w=s['cue_weights']
            check(isinstance(w,list) and len(w)==len(lines) and all(number(y) for y in w),tag+'cue_weights')
            weights=w
        cueweights.append(weights)
        sec=s.get('seconds',sum(weights))
        check(number(sec),tag+'seconds')
        lengths.append(sec)
    check(shots[0]['view']=='wide','Open on the habitat')
    check(3*sum(s['view']=='detail' for s in shots)<=len(shots),'Too many close-ups')
    check(all(not (s['view']=='detail' and shots[i-1]['view']=='detail') for i,s in enumerate(shots)),'Two consecutive close-ups')
    auto=doc.get('duration_s') is None
    duration=doc.get('duration_s') if not auto else max(60,min(120,round(sum(lengths))))
    check(number(duration) and 60<=duration<=120,'duration_s must be 60–120')
    total=round(FPS*duration)
    timeline=[];cues=[];pos=0
    for shot,n,w in zip(shots,split_frames(total,lengths),cueweights):
        end=pos+n;timeline.append(dict(shot,first=pos,stop=end,frames=n))
        lines=shot['lines']
        for line,span in zip(lines,split_frames(n,w)):
            pad=0 if story else 1
            visible=span-2*pad
            check(visible>=(17 if story else 30) and len(clean(line).split())*30/visible<=5.2 and len(clean(line))*30/visible<=21,
                  f"Caption too fast, rewrite {shot['id']}: {line}")
            cues.append(dict(scene=shot['id'],first=pos+pad,stop=pos+span-pad,text=clean(line),style=line))
            pos+=span
    check(pos==total and 1800<=pos<=3600,'Wrong timeline')
    return dict(format=doc['format'],style=style,title=doc['title'],fps=FPS,total_frames=total,duration_s=total/30,
                voice='separate',timing='estimated',scenes=timeline,cues=cues)

def save(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf8')

def clock(f):
    ms=round(f*1000/FPS)
    return f'00:{ms//60000:02d}:{ms//1000%60:02d},{ms%1000:03d}'

def write_texts(out,doc,plan):
    from typeset import build_ass
    out.mkdir(parents=True,exist_ok=True)
    ass,wrapped=build_ass(plan)
    srt=[];narr=[]
    for i,(cue,text) in enumerate(zip(plan['cues'],wrapped),1):
        check(cue['text']==' '.join(text.split()),'Subtitle and narration disagree')
        srt.append(f"{i}\n{clock(cue['first'])} --> {clock(cue['stop'])}\n{text}\n")
    for s in plan['scenes']: narr.append(' '.join(clean(x) for x in s['lines']))
    check(len(wrapped)==len(plan['cues']) and ' '.join(narr)==' '.join(x['text'] for x in plan['cues']),'Incomplete narration')
    for p,text in [('vi.srt','\n'.join(srt)),('captions.ass',ass),('narration.txt','\n\n'.join(narr)+'\n')]:
        (out/p).write_text(text,encoding='utf8')
    save(out/'timeline.json',plan);save(out/'sources.json',doc['facts'])
    with (out/'scenes.csv').open('w',encoding='utf-8-sig',newline='') as f:
        keys=['id','first','stop','frames','view','join','action','sfx']
        w=csv.DictWriter(f,fieldnames=keys,extrasaction='ignore')
        w.writeheader()
        for s in plan['scenes']:
            w.writerow({k:("'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v) for k,v in s.items()})

def run(*args,cwd=None,**kwargs):
    return sp.run(list(map(str,args)),check=True,cwd=cwd,**kwargs)

def probe(p):
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(p)]))

def verify(file,w,frames,audio=False):
    d=probe(file)
    v=next(x for x in d['streams'] if x['codec_type']=='video')
    check(v['codec_name']=='h264' and v['pix_fmt']=='yuv420p' and v['r_frame_rate']=='30/1' and v['width']==w and v['height']==w*16//9 and int(v['nb_frames'])==frames and abs(float(v['duration'])-frames/30)<0.002,str(file)+' video mismatch')
    a=[x for x in d['streams'] if x['codec_type']=='audio']
    check(len(a)==int(audio),str(file)+' audio stream count')
    if a: check(abs(float(a[0]['duration'])-frames/30)<.034 and a[0]['codec_name']=='aac',str(file)+' audio mismatch')
    return {'file':file.name,'width':w,'height':w*16//9,'duration_s':float(v['duration']),'frames':int(v['nb_frames']),'audio':bool(a)}

FF=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-y','-filter_threads','1']
CODEC=['-c:v','libx264','-crf','16','-preset','veryfast','-pix_fmt','yuv420p',
       '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709']

def render(folder,out,plan,mode,jobs,audio=None,reuse:Path|None=None):
    from PIL import Image
    for tool in ['ffmpeg','ffprobe','g++']: check(shutil.which(tool),'Missing '+tool)
    check((folder/'film.cpp').is_file(),'Missing reviewed film.cpp')
    width=360 if mode in ('proof','draft') else 1080
    h=width*16//9
    if audio:
        ad=probe(audio);aud=[a for a in ad['streams'] if a['codec_type']=='audio']
        check(len(aud)==1 and abs(float(ad['format']['duration'])-plan['duration_s'])<=.0334,'Provide one synced ambience track, duration mismatch')
    import os
    binary=out/('paint.exe' if os.name=='nt' else 'paint')
    def cached(s):
        return reuse and (reuse/'shots'/(s['id']+'.mp4')).is_file()
    if not all(cached(s) for s in plan['scenes']):
        run('g++','-O3','-ffast-math','-std=c++17','-I',V2,'-I',folder,V2/'entry.cpp','-o',binary,'-lcairo' if os.name=='nt' else '-l:libcairo.so.2')
    shots=plan['scenes']
    def draw(s,idx=-1):
        return [str(binary),str(s['motion_slot']),str(s['first']),str(s['frames']),str(width),str(idx)]
    if mode=='proof':
        # Read three real frames per shot to compare pose, evidence and the next cut.
        def preview(s):
            if cached(s) and (reuse/(s['id']+'.png')).is_file():
                shutil.copyfile(reuse/(s['id']+'.png'),out/(s['id']+'.png'))
                return
            image=Image.new('RGB',(3*width,h))
            for col,i in enumerate([0,s['frames']//2,s['frames']-1]):
                raw=sp.check_output(draw(s,i))
                image.paste(Image.frombytes('RGB',(width,h),raw,'raw','BGRX'),(col*width,0))
            image.save(out/(s['id']+'.png'))
        with ThreadPoolExecutor(jobs) as pool: list(pool.map(preview,shots))
        return
    clipdir=out/'shots';clipdir.mkdir(exist_ok=True)
    def clip(s):
        target=clipdir/(s['id']+'.mp4')
        if cached(s):
            shutil.copyfile(reuse/'shots'/target.name,target)
            verify(target,width,s['frames'])
            print('REUSED',s['id'],s['frames'],flush=True)
            return
        with sp.Popen(draw(s),stdout=sp.PIPE) as p:
            try:
                run(*FF,'-f','rawvideo','-pix_fmt','bgr0','-s',f'{width}x{h}','-r','30','-i','pipe:0',
                    '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',*CODEC,'-threads','2','-an',target,stdin=p.stdout)
            finally: p.stdout.close()
            check(p.wait()==0,'Drawing failed at '+s['id'])
        verify(target,width,s['frames'])
        print('OK',s['id'],s['frames'],flush=True)
    with ThreadPoolExecutor(jobs) as pool: list(pool.map(clip,shots))
    (out/'list.txt').write_text(''.join("file 'shots/%s.mp4'\nduration %.9f\n"%(s['id'],s['frames']/30) for s in shots))
    inputs=['-f','concat','-safe','1','-i','list.txt']
    mix=['-map','0:v:0','-c:v','copy']
    if audio:
        inputs+=['-i',str(audio)]
        mix+=['-map','1:a:0','-af','aresample=48000,apad,atrim=end_sample='+str(plan['total_frames']*1600),'-ar','48000','-ac','2','-c:a','aac','-b:a','192k']
    print(json.dumps(dict(stage="muxing",status="started")),flush=True)
    if reuse and (reuse/'clean.mp4').is_file():
        shutil.copyfile(reuse/'clean.mp4',out/'clean.mp4')
    else:
        run(*FF,*inputs,*mix,'-movflags','+faststart','clean.mp4',cwd=out)
    print(json.dumps(dict(stage="ass",status="started")),flush=True)
    (out/'fonts').mkdir(exist_ok=True)
    shutil.copyfile(V2.parent/'Inter_700Bold.ttf',out/'fonts/Inter.ttf')
    run(*FF,'-threads','3','-i','clean.mp4','-vf','ass=captions.ass:fontsdir=fonts',*CODEC,'-threads','5','-c:a','copy',
        '-movflags','+faststart','subtitled.mp4',cwd=out)
    print(json.dumps(dict(stage='checking',status='started')),flush=True)
    reports=[]
    for name in ['clean.mp4','subtitled.mp4']:
        reports.append(verify(out/name,width,plan['total_frames'],bool(audio)))
    save(out/'checks.json',{'stage':mode,'technical_checks':'passed','manual_review':'pending','outputs':reports})
    print(reports)

if __name__=="__main__":
    raise SystemExit("Run python3 renderer/run.py from the project root.")
