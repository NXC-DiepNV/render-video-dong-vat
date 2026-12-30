"""Verify a draft or full render folder. Optional full decode. Never mutates the output."""
from pathlib import Path
import argparse, json, subprocess as sp,sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'renderer'))
from run import assemble,read,studio
from typeset import build_ass

def verify(folder,decode=False):
    plan,_=assemble(read(folder/'episode.json'),read(folder/'direction.json'))
    saved=read(folder/'timeline.json')
    studio.check(saved==plan,'timeline mismatch')
    frames=plan['total_frames']
    counts=read(folder/'checks.json')
    studio.check(counts['stage'] in ['draft','render'],'unsupported stage')
    w=1080 if counts['stage']=='render' else 360
    for s in plan['scenes']:
        studio.verify(folder/'shots'/(s['id']+'.mp4'),w,s['frames'],False)
    for name in ['subtitled.mp4','clean.mp4']:
        path=folder/name
        studio.verify(path,w,frames,True)
        audio=next(t for t in studio.probe(path)['streams'] if t['codec_type']=='audio')
        studio.check(audio['sample_rate']=='48000' and audio['channels']==2,'audio parameters')
        if decode:
            sp.run(['ffmpeg','-v','error','-xerror','-nostdin','-i',str(path),'-f','null','-'],check=True)
    a,b=[sp.check_output(['ffmpeg','-v','error','-nostdin','-i',str(folder/n),'-map','0:a','-f','hash','-']) for n in ['subtitled.mp4','clean.mp4']]
    studio.check(a==b,'audio differs')
    txt=' '.join((folder/'narration.txt').read_text(encoding='utf8').split())
    studio.check(txt==' '.join(c['text'] for c in plan['cues']),'voice text mismatch')
    srt=(folder/'vi.srt').read_text(encoding='utf8').strip().split('\n\n')
    studio.check(len(srt)==len(plan['cues']),'srt count')
    for i,(cue,line) in enumerate(zip(plan['cues'],srt),1):
        expected=[str(i),studio.clock(cue['first'])+' --> '+studio.clock(cue['stop']),cue['text']]
        studio.check(line.splitlines()==expected,'srt timing mismatch '+str(i))
    studio.check((folder/'captions.ass').read_text(encoding='utf8')==build_ass(plan)[0],'ass mismatch (check font)')
    print(json.dumps(dict(stage=counts['stage'],seconds=frames/30,shots=len(plan['scenes']),frames=frames,cues=len(srt),full_decode=decode,technical_checks='passed',content_review='manual')))
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('folder',type=Path)
    ap.add_argument('--decode',action='store_true')
    args=ap.parse_args()
    verify(args.folder,args.decode)
