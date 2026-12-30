"""Typeset the Vietnamese captions, labels and background shapes in libass."""
from pathlib import Path
from PIL import ImageFont
import re

import subprocess
from functools import lru_cache
script = r"""[Script Info]
Title: Wildlife 2D
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
WrapStyle: 2
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Note,Inter,68,&H00F1FBFF,&H00FFFFFF,&H00243E3B,&H00243E3B,-1,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
rows=[]
def ts(t):
    v=round(100*t)
    return f'0:{v//6000:02d}:{v//100%60:02d}.{v%100:02d}'
def add(start,end,tags,text,layer=0):
    rows.append(f'Dialogue: {layer},{ts(start)},{ts(end)},Note,,0,0,0,,{{{tags}}}{text}\n')
def rounded(start,end,x,y,w,h,r=24,color='363118',opacity='0A',fade=''):
    # Round all four corners with cubic paths.
    k=round(r*.446)
    path=(f'm {r} 0 l {w-r} 0 b {w-k} 0 {w} {k} {w} {r} l {w} {h-r} '
          f'b {w} {h-k} {w-k} {h} {w-r} {h} l {r} {h} b {k} {h} 0 {h-k} 0 {h-r} '
          f'l 0 {r} b 0 {k} {k} 0 {r} 0')
    add(start,end,rf'\an7\pos({x},{y})\bord0\shad0\1c&H{color}&\alpha&H{opacity}&{fade}\p1',path)
@lru_cache(maxsize=1)
def font():
    bundled = Path(__file__).resolve().parents[1]/'assets'/'Inter_700Bold.ttf'
    if bundled.is_file():
        return ImageFont.truetype(str(bundled),384),'Inter'
    path,family=subprocess.check_output(['fc-match','-f','%{file}\n%{family[0]}','Inter,Noto Sans,DejaVu Sans:style=Bold'],text=True).splitlines()
    return ImageFont.truetype(path,384),family

def measure(line,size=74):
    f,_=font()
    return round(size*f.getlength(line)/sum(f.getmetrics()))

def layout(original):
    line=' '.join(original.split())
    def width(s): return measure(s.replace('*',''))
    if '|' in line: return [part.strip() for part in line.split('|')]
    if width(line)<=898: return [line]
    candidates=[]
    for m in re.finditer(' ',line):
        i=m.start()
        if line[:i].count('*')%2==0:
            a,b=line[:i],line[i+1:]
            penalty=0 if a.endswith(('.','?',',','!')) else 90
            candidates.append((max(width(a),width(b))+penalty,[a,b]))
    if not candidates: raise ValueError('Shorten this caption: '+original)
    return min(candidates)[1]

def build_ass(plan):
    rows.clear()
    for shot in plan['scenes']:
        label=shot.get('label')
        if not label: continue
        a,b=shot['first']/30,shot['stop']/30
        if plan.get('style')=='story':
            if re.search(r'\d',label) and 'mô phỏng' not in label.lower():
                a=next((u['first']/30 for u in plan['cues'] if u['scene']==shot['id'] and '*' in u['style']),a)
            size=52 if 'mô phỏng' in label.lower() else 108
            while size>42 and measure(label,size)>890: size-=2
            if measure(label,size)>890: raise ValueError('Shorten label '+label)
            color='F7FCFF' if size<=52 else '41D7FF'
            add(a,b,rf'\an5\pos(540,246)\fs{size}\b900\bord9\shad2\3c&H100907&\1c&H{color}&',label,1)
            continue
        w=measure(label,42)+56
        if w>966: raise ValueError('Shorten label '+label)
        rounded(a,b,46,76,w,75,18,'38331B','08')
        add(a,b,rf'\an5\pos({46+w//2},112)\fs42',label,1)
    result=[]
    for cue in plan['cues']:
        start,end=cue['first']/30,cue['stop']/30
        if plan.get('style')=='story':
            line=cue['style']
            size=91
            while size>65 and measure(cue['text'],size)>858: size-=1
            if measure(cue['text'],size)>858:
                raise ValueError('Split story caption: '+cue['text'])
            result.append(cue['text'])
            def color(m): return r'{\1c&H41D7FF&}'+m[1]+r'{\1c&HFAFEFF&}'
            full=re.sub(r'\*([^*]+)\*',color,line)
            pos=rf'\an5\pos(540,1354)\fs{size}\b900\3c&H0C0705&\1c&HFAFEFF&'
            # Double stroke thickens the filled face as well as its black outline.
            add(start,end,pos+r'\bord12\shad3\4c&H0C0705&',full,1)
            thick=full.replace(r'\1c&H41D7FF&',r'\1c&H41D7FF&\3c&H41D7FF&').replace(r'\1c&HFAFEFF&',r'\1c&HFAFEFF&\3c&HFAFEFF&')
            add(start,end,pos+r'\bord1.7\shad0\3c&HFAFEFF&',thick,2)
            continue
        lines=layout(cue['style'])
        text=[l.replace('*','') for l in lines]
        result.append('\n'.join(text))
        size=74
        while size>56 and max(measure(x,size) for x in text)>870: size-=1
        if max(measure(x,size) for x in text)>870:
            raise ValueError('Split the caption into two cues: '+cue['text'])
        w=max(measure(x,size) for x in text)+90
        h=44+size*len(lines);y=1623
        fade=r'\fad(41,36)'
        rounded(start,end,540-w//2,y-h//2,w,h,30,'38331A','0C',fade)
        for j,l in enumerate(lines):
            l=re.sub(r'\*([^*]+)\*',lambda m:r'{\1c&H84DBFF&}'+m[1]+r'{\1c&HF1FBFF&}',l)
            add(start,end,rf'\an5\pos(540,{round(y-size*(len(lines)-1)/2+j*size)-3})\fs{size}'+fade,l,1)
    return script.replace('Note,Inter,','Note,'+font()[1]+',')+''.join(rows),result
