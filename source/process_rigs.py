import sys, os, glob, io, json, base64
from PIL import Image, ImageFilter, ImageDraw, ImageChops
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
SHEETS0 = {
 'pony.png':('pony',['body','front','hind']), 'oliphaunt.png':('oliphaunt',['body','front','hind']), 'pack_pony.png':('packpony',['body','front','hind']),
 'cart.png':('cart',['cart','wheel']), 'raft.png':('ferry',['raft']), 'swan_ship.png':('swanship',['ship']), 'elven_boat.png':('boat',['boat']),
 'spider.png':('spider',['body','leg']), 'trolls.png':('trolls',['t1','t2','t3']),
 'bilbo.png':('bilbo',['seated']), 'farmer.png':('farmer',['body','arm','leg']), 'gimli.png':('gimli',['body','arm','leg','prop']),
 'gollum.png':('gollum',['body','arm','leg']), 'horse.png':('horse',['body','front','hind']), 'lady.png':('lady',['body','arm','prop']),
 'rider.png':('rider',['body','arm','leg']), 'strider.png':('strider',['body','arm','leg']),
 'a_clean_high_contrast_black_and_white_vector_ink_i.png': ('gollum',    ['body','arm','leg']),
 'a_clean_vector_silhouette_illustration_on_a_pure_w.png': ('merry',     ['body','arm','leg']),
 'a_clean_vector_style_black_and_white_silhouette_il.png': ('glorfindel',['body','arm','leg']),
 'a_clean_vector_style_silhouette_illustration_on_a.png':  ('sam',       ['body','arm','leg']),
 'a_clean_vector_style_silhouette_sheet_on_a_plain_w.png': ('frodo',     ['body','arm','leg','prop']),
 'a_clean_white_background_illustration_of_three_det.png': ('trolls',    ['t1','t2','t3']),
 'a_crisp_black_silhouette_vector_on_a_white_backgro.png': ('legolas',   ['body','arm','leg']),
 'a_detailed_black_and_white_ink_illustration_on_a_w.png': ('cart',      ['cart','wheel']),
 'a_high_contrast_black_and_white_detailed_ink_engra.png': ('horse',     ['body','front','hind']),
 'a_high_contrast_black_and_white_vector_ink_illustr.png': ('pony',      ['body','front','hind']),
 'a_high_contrast_black_and_white_vector_ink_silhoue.png': ('tom',       ['body','arm','leg']),
 'a_high_contrast_black_and_white_vector_ink_style_i.png': ('lady',      ['body','arm','prop']),
 'a_high_contrast_black_and_white_vector_silhouette.png':  ('faramir',   ['body','arm','leg']),
 'a_high_contrast_black_and_white_vector_stencil_ill.png': ('elf',       ['body','arm','foot']),
 'a_high_contrast_black_silhouette_vector_illustrati.png': ('boromir',   ['body','arm','leg']),
 'a_high_contrast_silhouette_illustration_on_a_pure.png':  ('gandalf',   ['body','arm','foot','prop']),
 'a_high_contrast_vector_silhouette_on_a_white_backg.png': ('pippin',    ['body','arm','leg']),
 'a_highly_detailed_black_and_white_ink_engraving_st.png': ('oliphaunt', ['body','front','hind']),
 'a_highly_detailed_black_and_white_ink_etching_line.png': ('ferry',     ['raft']),
 'a_highly_detailed_black_and_white_ink_illustration.png': ('spider',    ['body','leg']),
}
def solid(im, CL=5, OP=0, LINES=0):
    px = im.convert('RGB')
    r,g,b = px.split()
    mn = ImageChops.darker(ImageChops.darker(r,g),b)
    dark = mn.point(lambda v: 255 if v < 200 else 0)
    # coloured dots count as inside the body
    hsv = px.convert('HSV'); h,s,v = hsv.split()
    col = s.point(lambda q: 255 if q > 120 else 0)
    m = ImageChops.lighter(dark, col)
    if OP: m = m.filter(ImageFilter.MinFilter(OP)).filter(ImageFilter.MaxFilter(OP))
    m = m.filter(ImageFilter.MaxFilter(CL)).filter(ImageFilter.MinFilter(CL))
    W,H = m.size
    pad = Image.new('L',(W+4,H+4),0); pad.paste(m,(2,2))
    ImageDraw.floodfill(pad,(0,0),128)
    filled = pad.crop((2,2,W+2,H+2)).point(lambda q: 0 if q==128 else 255)
    if LINES:
        def fillh(mm):
            W,H=mm.size; pad=Image.new('L',(W+4,H+4),0); pad.paste(mm,(2,2)); ImageDraw.floodfill(pad,(0,0),128)
            return pad.crop((2,2,W+2,H+2)).point(lambda q: 0 if q==128 else 255)
        rough=fillh(filled.filter(ImageFilter.MaxFilter(25)).filter(ImageFilter.MinFilter(25))).filter(ImageFilter.MinFilter(LINES+12))
        closed=fillh(filled.filter(ImageFilter.MaxFilter(LINES)).filter(ImageFilter.MinFilter(LINES)))
        filled=ImageChops.lighter(filled, ImageChops.multiply(closed,rough))
    return filled
def dots(im, box):
    px = im.convert('RGB').crop(box); W,H = px.size; d = px.load()
    red=[];blue=[]
    for y in range(0,H,2):
        for x in range(0,W,2):
            r,g,b = d[x,y]
            if r>170 and g<90 and b<90: red.append((x,y))
            elif b>150 and r<90 and g<130: blue.append((x,y))
    c = lambda L: [sum(p[0] for p in L)/len(L), sum(p[1] for p in L)/len(L)] if len(L)>=4 else None
    return c(red), c(blue)
def runs(m, GAP=18):
    W,H = m.size; d = m.load()
    occ = [sum(1 for y in range(0,H,3) if d[x,y]) for x in range(W)]
    rs=[]; s=None; gap=0
    for x,v in enumerate(occ+[0]*30):
        if v>0:
            if s is None: s=x
            gap=0; e=x
        elif s is not None:
            gap+=1
            if gap>=GAP: rs.append((s,e)); s=None
    out=[]
    for a,b in rs:
        bb = m.crop((a,0,b+1,H)).getbbox()
        if not bb: continue
        area = sum(occ[a:b+1])
        out.append(((a+bb[0],bb[1],a+bb[2],bb[3]),area))
    big = max(o[1] for o in out)
    return [o[0] for o in out if o[1] > big*0.01]
def components(m, n):
    from collections import deque
    sm=m.resize((m.width//2,m.height//2)); W2,H2=sm.size; d=sm.load(); lab=[0]*(W2*H2); comps=[]
    for y0 in range(H2):
        for x0 in range(W2):
            if d[x0,y0]<128 or lab[y0*W2+x0]: continue
            cid=len(comps)+1; q=deque([(x0,y0)]); lab[y0*W2+x0]=cid; xs=[];ys=[]
            while q:
                x,y=q.popleft(); xs.append(x); ys.append(y)
                for nx,ny in ((x+1,y),(x-1,y),(x,y+1),(x,y-1),(x+1,y+1),(x-1,y-1),(x+1,y-1),(x-1,y+1)):
                    if 0<=nx<W2 and 0<=ny<H2 and d[nx,ny]>=128 and not lab[ny*W2+nx]: lab[ny*W2+nx]=cid; q.append((nx,ny))
            comps.append({'id':cid,'n':len(xs),'box':[min(xs),min(ys),max(xs),max(ys)]})
    comps.sort(key=lambda c:-c['n']); main=comps[:n]; rest=comps[n:]
    owner={c['id']:c['id'] for c in main}
    def dist(a,b):
        ax=max(0,max(a[0]-b[2],b[0]-a[2])); ay=max(0,max(a[1]-b[3],b[1]-a[3])); return ax+ay
    for c in rest:
        best=min(main,key=lambda mc:dist(mc['box'],c['box'])); owner[c['id']]=best['id']
    main.sort(key=lambda c:c['box'][0]+c['box'][2])
    out=[]
    for mc in main:
        ids={k for k,v in owner.items() if v==mc['id']}
        lm=Image.new('L',(W2,H2)); p=lm.load()
        for i,l in enumerate(lab):
            if l in ids: p[i%W2,i//W2]=255
        lm=lm.resize(m.size,Image.NEAREST).filter(ImageFilter.MaxFilter(5))
        pm=ImageChops.multiply(m,lm); bb=pm.getbbox(); out.append((bb,pm.crop(bb)))
    return out
def topjoint(mask):
    W,H = mask.size; d = mask.load(); band = max(3,int(H*0.04)); xs=[]
    for y in range(band):
        for x in range(W):
            if d[x,y]: xs.append(x)
    return [sum(xs)/len(xs), band*0.5]
def colx(mask, frac):
    W,H = mask.size; d=mask.load(); y=min(H-1,int(H*frac)); xs=[x for x in range(W) if d[x,y]]
    return (sum(xs)/len(xs)) if xs else W/2
ONLY=set(sys.argv[3].split(',')) if len(sys.argv)>3 else None
SHEETS={k:v for k,v in SHEETS0.items() if (not ONLY or v[0] in ONLY) and os.path.exists(os.path.join(src,k))}
RIGS=json.loads(open(os.path.join(out,'rigs.js')).read()[len('window.RIGS='):-2]) if ONLY else {}
for f,(name,roles) in SHEETS.items():
    im = Image.open(os.path.join(src,f))
    m = solid(im, 29 if name=='horse_old' else 11 if name=='horse' else 7 if name in ('packpony','pony') else 9 if name in ('pony','oliphaunt','spider','trolls','cart','ferry','gollum') else 5, 9 if name=='horse' else 5 if name in ('pony','packpony') else 0, 11 if name in ('pony','packpony') else 0)
    if name=='horse_old':
        g=im.convert('L').load(); pts=[(x,y) for y in range(0,430,2) for x in range(960,1200,2) if g[x,y]<150]
        pts=sorted(set(pts))
        def cross(o,a,b): return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
        lo=[];up=[]
        for p in pts:
            while len(lo)>=2 and cross(lo[-2],lo[-1],p)<=0: lo.pop()
            lo.append(p)
        for p in reversed(pts):
            while len(up)>=2 and cross(up[-2],up[-1],p)<=0: up.pop()
            up.append(p)
        ImageDraw.Draw(m).polygon(lo[:-1]+up[:-1],fill=255)
    rb = runs(m)
    if len(rb)==len(roles): pieces=[(b,m.crop(b)) for b in rb]
    else:
        pieces=[(b,m.crop(b)) for b in rb]
        while len(pieces)<len(roles):
            best=None
            for i,(b,pm) in enumerate(pieces):
                sp=components(pm,2)
                if len(sp)<2: continue
                areas=[sum(1 for v in q[1].resize((q[1].width//4+1,q[1].height//4+1)).getdata() if v>128) for q in sp]
                r=min(areas)/max(areas)
                if best is None or r>best[0]: best=(r,i,[((b[0]+q[0][0],b[1]+q[0][1],b[0]+q[0][2],b[1]+q[0][3]),q[1]) for q in sp])
            pieces=pieces[:best[1]]+best[2]+pieces[best[1]+1:]
            print('  split run',best[1],'ratio %.2f'%best[0])
    if name=='cart':
        b=pieces[1][0]; px=im.convert('L').crop(b).point(lambda v:255 if v<150 else 0).filter(ImageFilter.MaxFilter(3))
        pieces[1]=(b,px)
    boxes = [p[0] for p in pieces]
    # uniform scale per sheet: largest piece height -> 360 px
    tallest = max(b[3]-b[1] for b in boxes); k = min(1.0, 360/tallest) if name not in ('ferry','cart','trolls','oliphaunt','spider','swanship','boat') else min(1.0, 520/max(b[2]-b[0] for b in boxes))
    entry={'k':k}
    for role,box in zip(roles,boxes):
        pm = pieces[roles.index(role)][1]
        red,blue = dots(im, box)
        w,h = pm.size; nw,nh = max(1,round(w*k)), max(1,round(h*k))
        pm2 = pm.resize((nw,nh), Image.LANCZOS)
        rgba = Image.new('RGBA',(nw,nh),(0,0,0,0)); rgba.putalpha(pm2)
        b = io.BytesIO(); rgba.save(b,'WEBP',quality=90,method=6); rgba.save(os.path.join(out,f'{name}-{role}.png'))
        p={'w':nw,'h':nh,'data':'data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode()}
        if red: p['red']=[red[0]*k,red[1]*k]
        if blue: p['blue']=[blue[0]*k,blue[1]*k]
        if role in ('arm','leg','front','hind','foot'):
            p['top']=[c*k for c in topjoint(pm)]
            p['kneeX']=colx(pm,0.5)*k; p['botX']=colx(pm,0.97)*k
        if role=='body':
            # saddle for animals: highest point of the back between the two dots
            if red and blue:
                sx = int((red[0]*0.45+blue[0]*0.55)); d=pm.load(); sy=next((y for y in range(pm.size[1]) if d[min(pm.size[0]-1,sx),y]),0)
                p['saddle']=[sx*k, sy*k]
        entry[role]=p
        print(name, role, (nw,nh), 'red',p.get('red'),'blue',p.get('blue'), 'top',p.get('top'), 'saddle',p.get('saddle'))
    RIGS[name]=entry
js='window.RIGS='+json.dumps(RIGS)+';\n'
open(os.path.join(out,'rigs.js'),'w').write(js)
print('rigs.js', len(js)//1024, 'KB')
