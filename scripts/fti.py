"""One measured layout model, native Figma execution body, SVG, and text."""
import argparse
import html
import json
import sys
import textwrap
from pathlib import Path
from audit import report, table

INK='#152923'
MUTED='#365348'
PAPER='#FFF9ED'
COLORS=['#F7CE70','#BFE3CD','#F2BBAA','#D5DDF9']
W=1000

def validate(s):
    if not isinstance(s,dict):
        raise ValueError('spec must be an object')
    layouts={'process','timeline','comparison','rate'}
    mode=s.get('layout')
    if not isinstance(mode,str) or mode not in layouts:
        raise ValueError('choose process, timeline, comparison or rate')
    def require(o,k,maxlen):
        v=o.get(k)
        if not isinstance(v,str) or not v.strip() or len(v)>maxlen or any(ord(c)<32 for c in v):
            raise ValueError(f'{k}: nonempty single-line text, max {maxlen} characters')
    for k,n in [('title',80),('takeaway',150),('source',180)]:
        require(s,k,n)
    if 'source_date' in s:
        require(s,'source_date',10)
    rows=s.get('items')
    if not isinstance(rows,list) or not 2<=len(rows)<=6:
        raise ValueError('use 2–6 items')
    if mode=='comparison' and len(rows)!=2:
        raise ValueError('comparison needs exactly two sides')
    for r in rows:
        if not isinstance(r,dict):
            raise ValueError('each item must be an object')
        require(r,'label',52)
        require(r,'detail',130)
        if mode=='timeline':
            require(r,'date',24)
        if mode=='rate':
            a,b=r.get('numerator'),r.get('denominator')
            if type(b) is not int or b<=0 or 'numerator' not in r or (a is not None and (type(a) is not int or not 0<=a<=b)):
                raise ValueError('add a positive denominator and an integer numerator in range or explicit null')
    return s

def rate(r):
    a,b=r['numerator'],r['denominator']
    return 'Not reported' if a is None else f'{a/b:.0%} ({a}/{b})'

def layout(s):
    parts=[]
    def rect(x,y,w,h,color,r=0):
        parts.append(dict(type='rect',x=x,y=y,w=w,h=h,color=color,r=r))
    def text(x,y,value,size=24,color=INK,bold=False):
        parts.append(dict(type='text',x=x,y=y,value=value,size=size,color=color,bold=bold))
    def wrapped(x,y,value,size,columns,color=INK,bold=False):
        for line in textwrap.wrap(value,columns):
            text(x,y,line,size,color,bold)
            y+=round(size*1.28)
        return y
    mode=s['layout']
    rect(52,42,48,10,INK)
    text(112,31,{'rate':'DATA STORY','timeline':'TIMELINE  /  ORDER ONLY','process':'PROCESS','comparison':'SIDE BY SIDE'}[mode],20,MUTED,True)
    y=wrapped(52,75,s['title'],49,33,INK,True)
    y=wrapped(54,y+9,s['takeaway'],25,69,MUTED)+24
    if mode=='comparison':
        start=y
        bottoms=[]
        for i,r in enumerate(s['items']):
            x=52+i*460
            card_h=max(249,64+41*len(textwrap.wrap(r["label"],21))+29*len(textwrap.wrap(r["detail"],31)))
            rect(x,start,436,card_h,COLORS[i],20)
            yy=wrapped(x+24,start+25,r['label'],32,21,INK,True)
            wrapped(x+24,yy+10,r['detail'],23,31)
            bottoms.append(start+card_h)
        y=max(start+249,max(bottoms))+18
    else:
        for i,r in enumerate(s['items']):
            col=COLORS[i%4]
            if mode=='rate':
                row=max(125,32+31*len(textwrap.wrap(r["label"],45))+24*len(textwrap.wrap(r["detail"],57)))
                rect(52,y,896,row,'#EBEFE4',16)
                text(73,y+11,rate(r),32,INK,True)
                yy=wrapped(345,y+13,r['label'],24,45,INK,True)
                wrapped(345,yy,r['detail'],19,57,MUTED)
                if r['numerator'] is not None:
                    rect(74,y+73,242,11,'#AAB8AC',5)
                    if r['numerator']>0:
                        rect(74,y+73,242*r['numerator']/r['denominator'],11,'#14564A',5)
                    text(74,y+88,'0%',16,MUTED)
                    text(272,y+88,'100%',16,MUTED)
            else:
                row=max(125,36+37*len(textwrap.wrap(r["label"],46))+28*len(textwrap.wrap(r["detail"],55)))
                rect(52,y,896,row,'#F2EDDF',16)
                rect(63,y+10,176,105,col,12)
                wrapped(83,y+39,r.get('date',f'STEP {i+1:02}'),22,13,INK,True)
                yy=wrapped(262,y+15,r['label'],29,46,INK,True)
                wrapped(262,yy+2,r['detail'],22,55,MUTED)
                if i!=len(s['items'])-1:
                    rect(148,y+row,6,12,MUTED)
            y+=row+12
    rect(52,y+6,896,2,'#AAB8AC')
    y=wrapped(54,y+18,'Source: '+s['source']+(' | Source date: '+s['source_date'] if s.get('source_date') else ''),18,84,MUTED)
    return dict(width=W,height=y+40,background=PAPER,parts=parts)

def alternative(s):
    lines=[s['title'],s['takeaway']]
    for i,r in enumerate(s['items'],1):
        lead=r['date'] if s['layout']=='timeline' else str(i)
        measurement=f' [{rate(r)}]' if s['layout']=='rate' else ''
        lines.append(f"{lead}. {r['label']}{measurement}: {r['detail']}")
    return '\n'.join([*lines,'Source: '+s['source']+(' | Source date: '+s['source_date'] if s.get('source_date') else '')])+'\n'

def svg(s,d):
    e=html.escape
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title desc" viewBox="0 0 {d["width"]} {d["height"]}">',f'<title id="title">{e(s["title"])}</title>',f'<desc id="desc">{e(alternative(s))}</desc>',f'<rect width="100%" height="100%" fill="{d["background"]}"/>']
    for p in d['parts']:
        if p['type']=='rect':
            out.append(f'<rect x="{p["x"]}" y="{p["y"]}" width="{p["w"]}" height="{p["h"]}" rx="{p["r"]}" fill="{p["color"]}"/>')
        else:
            out.append(f'<text x="{p["x"]}" y="{p["y"]+p["size"]*.88}" font-family="Arial, sans-serif" font-size="{p["size"]}" font-weight="{700 if p["bold"] else 400}" fill="{p["color"]}">{e(p["value"])}</text>')
    return '\n'.join([*out,'</svg>',''])

def figma(s,d):
    return 'const d='+json.dumps(d,ensure_ascii=True)+';\nconst title='+json.dumps(s['title'],ensure_ascii=True)+r''';
const font = {family:'Inter',style:'Regular'}, bold={family:'Inter',style:'Bold'};
await figma.loadFontAsync(font); await figma.loadFontAsync(bold);
const color=(c)=>({type:'SOLID',color:{r:parseInt(c.slice(1,3),16)/255,g:parseInt(c.slice(3,5),16)/255,b:parseInt(c.slice(5,7),16)/255}});
const page=figma.createPage(); page.name='Infographic / '+title;
await figma.setCurrentPageAsync(page);
const frame=figma.createFrame(); page.appendChild(frame); frame.name=title;
frame.resize(d.width,d.height); frame.fills=[color(d.background)]; frame.clipsContent=false;
const ids=[]; const overflow=[];
for(const p of d.parts){
  const node=p.type==='rect'?figma.createRectangle():figma.createText();
  frame.appendChild(node); node.x=p.x; node.y=p.y; node.fills=[color(p.color)];
  if(p.type==='rect'){node.resize(p.w,p.h); node.cornerRadius=p.r;}
  else {node.fontName=p.bold?bold:font;node.fontSize=p.size;node.characters=p.value;node.name=p.value.slice(0,80);if(node.x+node.width>d.width-25)overflow.push(node.id);}
  ids.push(node.id);
}
figma.viewport.scrollAndZoomIntoView([frame]);
return {pageId:page.id,frameId:frame.id,nodeIds:ids,overflow};
'''

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('command',choices=['check','svg','figma','text','audit','table'])
    p.add_argument('spec',type=Path)
    p.add_argument('--out',type=Path)
    a=p.parse_args()
    try:
        s=validate(json.loads(a.spec.read_text()))
        if a.command=='check':
            print(f"OK: {s['layout']}, {len(s['items'])} items (structure checked, claims not verified)")
            return
        d=layout(s)
        data={'svg':lambda:svg(s,d),'figma':lambda:figma(s,d),'text':lambda:alternative(s),'audit':lambda:json.dumps(report(s,d),indent=2)+'\n','table':lambda:table(s)}[a.command]()
        if not a.out:
            if a.command=='audit':
                print(data,end='');return
            p.error('--out is required for this command')
        a.out.parent.mkdir(parents=True,exist_ok=True)
        with a.out.open('x',encoding='utf-8') as f:f.write(data)
    except (OSError,ValueError) as err:
        print(err,file=sys.stderr);sys.exit(2)

if __name__=='__main__':
    main()
