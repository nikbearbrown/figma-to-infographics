"""Narrow, offline audit of the generated model; human judgments stay pending."""
import csv
import io
import re
from decimal import Decimal, localcontext

def contrast(a,b):
    def lum(h):
        parts=[int(h[i:i+2],16)/255 for i in (1,3,5)]
        lin=lambda x:x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
        return sum(w*lin(x) for w,x in zip((.2126,.7152,.0722),parts))
    l1,l2=sorted((lum(a),lum(b)))
    return (l2+.05)/(l1+.05)

def report(s,d):
    findings=[]
    def add(rule,status,detail):
        findings.append(dict(rule=rule,status=status,detail=detail))
    brief=['audience','question','primary_outcome']
    missing=[key for key in brief if not isinstance(s.get(key),str) or not s[key].strip()]
    allowed={'accuracy','takeaway','recall','engagement'}
    if not missing and s['primary_outcome'] not in allowed:
        missing.append('primary_outcome: use accuracy, takeaway, recall or engagement')
    add('FI-01','review' if missing else 'pass','Missing or invalid: '+', '.join(missing) if missing else 'Brief fields present; appropriateness not checked.')
    date=s.get('source_date','')
    valid_date=False
    if isinstance(date,str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}',date):
        from datetime import date as Date
        try:Date.fromisoformat(date);valid_date=True
        except ValueError:pass
    add('FI-02','pass' if valid_date else 'review','Source recorded; date syntax checked, claims not verified.' if valid_date else 'Add a source or fixture-version date as YYYY-MM-DD; do not invent one.')
    if s['layout']=='rate':
        add('FI-08','pass','Known rates are computed from explicit numerator/denominator pairs. Null numerator has no quantitative mark.')
        add('FI-07','pass','Starter rate template uses a common 0–100% scale. Confirm marks in the actual export.')
    else:
        add('FI-08','not_applicable','No quantitative marks in this template. Any numbers in prose remain unverified.')
    backgrounds=[]
    scores=[]
    for k in d['parts']:
        if k['type']=='rect':
            backgrounds.append(k)
            continue
        x,y=k['x'],k['y']+k['size']/2
        bg=next((b['color'] for b in reversed(backgrounds) if b['x']<=x<b['x']+b['w'] and b['y']<=y<b['y']+b['h']),d['background'])
        scores.append(contrast(k['color'],bg))
    minimum=min(scores)
    add('FI-11','pass' if minimum>=4.5 else 'review',f'Lowest modeled text/background pair: {minimum:.2f}:1 at text origin. Inspect line extents, graphical boundaries and color reliance in the export.')
    add('FI-12','pending','Generate text equivalent; for rates generate the companion CSV and verify both are available to recipients.')
    add('FI-05','pending','Cold reader: compare title and strongest visual feature without coaching.')
    add('FI-13','pending','Independently check 3 marks (or all if fewer), or trace the sequence and direction to source.')
    add('FI-15','pending','Test the stated outcome with readers. This tool does not test comprehension, memory or access.')
    return {'scope':'Generated layout model. Not a source check, Figma export audit, or accessibility certification.', 'findings':findings}

def table(s):
    if s['layout']!='rate':
        raise ValueError('table is available only for rate data')
    buf=io.StringIO(newline='')
    w=csv.writer(buf,lineterminator='\n')
    w.writerow(['label','numerator','denominator','rate_percent','status','source','source_date'])
    def cell(v):
        return "'"+v if isinstance(v,str) and v.lstrip().startswith(('=','+','-','@')) else v
    for r in s['items']:
        a,b=r['numerator'],r['denominator']
        with localcontext() as ctx:
            ctx.prec=28
            exact='' if a is None else format(Decimal(a)*100/Decimal(b),'.2f')
        w.writerow([cell(r['label']),a,b,exact,'not reported' if a is None else 'reported',cell(s['source']),cell(s.get('source_date',''))])
    return buf.getvalue()
