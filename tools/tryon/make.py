# Cuts the try-on pictures (try/frames/*.webp) out of products/*.jpg. Run from the repo root: python3 tools/tryon/make.py
# Needs numpy and opencv. The printed sizes go into the FR list in try/index.html.
import sys,json;sys.path.insert(0,'tools/tryon')
from cutlib import *
P=lambda s:np.array([float(v) for v in s.replace(',',' ').split()]).reshape(-1,2)
OUT={'moscot-blue':P("70,80 80,70 120,62 180,57 240,51 300,47 360,47 420,52 480,61 540,73 590,86 620,95 650,107 670,111 720,113 750,111 770,107 800,97 830,88 870,80 920,70 980,61 1040,57 1100,57 1160,60 1220,68 1280,77 1320,82 1340,88 1347,100 1347,140 1344,158 1332,172 1326,185 1321,215 1315,255 1305,300 1297,338 1285,375 1270,405 1252,430 1230,450 1200,463 1160,473 1120,479 1080,483 1040,482 1000,479 960,473 910,462 880,448 862,432 840,402 815,355 795,310 775,265 755,215 747,183 735,170 715,165 695,167 681,178 672,200 655,245 640,285 620,330 598,370 575,405 555,430 530,447 500,460 450,470 400,477 350,478 300,476 250,470 210,461 180,449 160,433 140,405 125,365 115,325 107,280 100,230 95,195 90,178 82,163 74,150 70,135"),
'moscot-aviator':P("60,130 70,122 120,106 180,87 230,70 300,62 380,54 450,54 540,56 640,58 760,57 860,52 940,48 1010,46 1080,49 1170,54 1230,70 1300,90 1335,102 1345,115 1345,165 1340,180 1325,190 1318,205 1313,250 1308,300 1300,345 1290,380 1275,415 1250,445 1220,465 1180,484 1120,497 1040,501 970,497 920,484 885,462 850,425 820,380 795,325 775,270 763,225 765,195 775,170 760,158 740,154 700,152 660,156 635,166 629,175 640,205 643,235 636,275 620,320 600,365 575,405 545,440 510,470 470,492 420,506 350,513 290,510 245,502 200,485 165,458 140,425 125,390 112,330 102,280 94,230 85,215 65,200 60,185"),
'moscot-round':P("66,92 80,82 130,73 200,63 280,52 360,47 430,50 490,60 550,75 595,91 620,93 660,89 710,86 760,90 790,93 815,90 860,74 920,58 980,51 1050,48 1130,51 1210,62 1290,74 1325,84 1333,92 1335,130 1333,155 1322,170 1315,195 1302,240 1285,300 1265,350 1245,398 1215,440 1185,468 1140,485 1090,496 1030,500 970,496 910,478 870,450 830,405 800,350 780,295 766,240 757,200 748,175 730,163 705,159 680,164 665,175 657,195 650,230 640,270 625,315 600,375 575,415 540,448 490,478 440,495 380,502 310,498 250,486 225,475 200,450 170,410 145,372 120,310 102,250 90,200 80,175 68,160 65,130")}
LENS={'moscot-blue':[P("205,94 260,80 320,75 400,76 470,84 530,99 570,114 600,138 620,163 626,190 623,225 612,270 592,325 565,372 530,412 490,435 430,449 370,455 300,452 240,442 205,422 175,385 158,340 147,285 141,230 142,170 150,135 170,110"),P("980,87 1060,84 1130,90 1190,101 1235,120 1262,145 1275,180 1275,220 1268,290 1258,350 1240,390 1215,425 1180,445 1120,458 1060,461 990,457 930,443 890,418 860,375 835,325 812,265 800,210 803,165 818,138 850,112 910,94")],
'moscot-aviator':[P("280,95 340,87 420,84 490,88 540,105 570,135 595,175 610,215 610,255 595,310 575,360 545,410 505,455 450,482 380,496 300,494 250,480 200,430 155,375 145,320 137,250 140,200 150,165 180,130 220,110"),P("900,84 980,77 1060,77 1140,87 1200,105 1240,132 1262,170 1268,220 1266,280 1262,330 1250,365 1215,410 1175,460 1140,473 1080,483 1010,485 950,475 905,450 865,405 835,350 810,290 795,235 797,195 815,150 840,118 865,98")],
'moscot-round':[P("370,70 440,76 500,92 550,122 580,150 597,190 603,240 598,300 585,345 555,400 510,440 450,470 385,480 310,470 250,442 205,397 170,345 150,290 145,240 152,185 170,145 210,110 270,83 320,73"),P("1040,71 1110,79 1180,102 1225,140 1250,195 1256,250 1248,305 1225,360 1190,410 1140,445 1080,470 1020,479 960,474 900,448 855,403 825,350 807,290 804,240 810,190 830,145 870,108 930,83 980,73")]}
HOLE={'moscot-aviator':P("578,99 600,95 700,92 780,92 810,94 821,98 808,118 797,130 785,131 750,124 700,121 660,124 620,132 603,132 592,118")}
CUT={'armani-black':["150,0 150,104 200,99 250,95 340,91 360,0"],'armani-bluegrey':["1110,0 1110,74 1180,78 1270,86 1280,0"],'rayban-7056':["150,0 150,89 220,82 300,77 310,0","1170,0 1170,76 1240,84 1310,94 1320,0"],'olivia':["1290,0 1298,104 1318,124 1335,137 1400,141 1400,0"]}
ADD={'miumiu':["118,150 135,138 200,133","1250,128 1280,142"],'rayban-7056':["124,140 138,115 170,103",""],'olivia':["96,150 110,125 145,113",""]}
C={'armani-black':[(380,280),(1030,280)],'armani-bluegrey':[(380,270),(1030,275)],'gucci-blue':[(355,285),(1025,285)],'swarovski':[(370,290),(1050,290)],'miumiu':[(350,290),(1050,295)],'rayban-7056':[(360,270),(1025,270)],'olivia':[(340,310),(1040,300)]}
DIST={'rayban-7056':69,'olivia':72,'moscot-aviator':74}   # lens width + bridge, mm (printed on the frame); others assumed 71
TINT={'moscot-blue':((58,96,222),.52,.46),'moscot-aviator':((20,27,38),.88,.74),'moscot-round':((78,78,104),.74,.56)} # rgb, alpha top/bottom
def fill(sh,p): m=np.zeros(sh,np.uint8);cv2.fillPoly(m,[np.round(p*16).astype(int)],255,cv2.LINE_AA,4);return m.astype(np.float32)/255
def smooth(m,s,e=1.2): # round off the polygon, then a soft ~2px edge
    b=cv2.GaussianBlur(m,(0,0),s);return np.clip((cv2.GaussianBlur((b>.5).astype(np.float32),(0,0),e)),0,1)
def spline(p,n=10): # closed centripetal-ish Catmull-Rom
    a,b,c,d=np.roll(p,1,0),p,np.roll(p,-1,0),np.roll(p,-2,0);L=np.hypot(*(c-b).T)[:,None]+1e-6
    m1=(c-a)/(np.roll(L,1,0)+L)*L;m2=(d-b)/(np.roll(L,-1,0)+L)*L;o=[]
    for t in np.arange(n)/n: o.append((2*t**3-3*t**2+1)*b+(t**3-2*t**2+t)*m1+(-2*t**3+3*t**2)*c+(t**3-t**2)*m2)
    return np.stack(o,1).reshape(-1,2)
def trim(m,ls):
    """The frame stands on a table, so its reflection sticks to the bottom rim. Columns where a gap shows between rim
    and reflection mark that zone; there the rim's lower edge is a smooth curve fitted to the clean parts beside it."""
    for p in ls:
        x0,x1=int(p[:,0].min())+15,int(p[:,0].max())-15;cx=(x0+x1)//2;lm=fill(m.shape,p)>.5;yb={};gap=[];bot={}
        for x in range(x0,x1):
            y=np.where(lm[:,x])[0][-1]+3;r=np.where(m[y:,x]==0)[0]
            yb[x]=y+(r[0] if len(r) else 0);bot[x]=np.where(m[:,x])[0][-1]
            if bot[x]>yb[x]+1: gap.append(x)
        if not gap: continue
        g0,g1=min(gap)-6,max(gap)+6;mid=[x for x in range(cx-20,cx+20)]
        # gap columns nearest the outside give a true rim edge too
        xs=[x for x in range(max(x0,g0-60),min(x1,g1+60)) if x<g0 or x>g1 or x in set(gap)];ys=[yb[x] for x in xs]
        w=[1.]*len(xs);xs+=mid;ys+=[bot[x]-5 for x in mid];w+=[1.5]*len(mid)
        f=np.poly1d(np.polyfit((np.array(xs)-cx)/200,ys,6,w=w));print('  zone',g0,g1,'fit err',round(float(np.abs(f((np.array(xs)-cx)/200)-ys).max()),1))
        for x in range(g0,g1+1): m[int(round(f((x-cx)/200))):,x]=0
    return m
meta={}
for k in F:
    a,t=load(k);sh=a.shape[:2]
    if k in OUT: o=smooth(fill(sh,spline(OUT[k])),2);ls=[spline(p) for p in LENS[k]]
    else:
        m=outer(a,t)
        ls=[]
        for i,c in enumerate(C[k]):
            p=radial(a,c,110,330);q=ADD.get(k,["",""])[i]
            if q: p=np.vstack([p,P(q)])
            ls.append(cv2.convexHull(p.astype(np.float32))[:,0])
        m=trim(m,ls)
        m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
        m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((17,1),np.uint8))
        for c in CUT.get(k,[]): cv2.fillPoly(m,[P(c).astype(int)],0)
        n,l,st,_=cv2.connectedComponentsWithStats(m);m=(l==1+np.argmax(st[1:,4])).astype(np.float32)
        o=smooth(cv2.erode(m,np.ones((3,3))),2.5)
    L=[smooth(fill(sh,p),4 if k not in OUT else 3) for p in ls];lens=np.maximum(*L)
    if k in HOLE: o=o*(1-smooth(fill(sh,HOLE[k]),1.5))
    fr=o*(1-lens)
    # clean colours at the edges: replace colours outside the solid frame by the nearest frame colour
    solid=(fr>.97).astype(np.uint8);solid=cv2.erode(solid,np.ones((3,3)))
    rgb=cv2.cvtColor(a,cv2.COLOR_BGR2RGB).astype(np.float32)
    _,lab=cv2.distanceTransformWithLabels(1-solid,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
    idx=np.zeros((lab.max()+1,2),int);ys,xs=np.where(solid>0);idx[lab[ys,xs]]=np.stack([ys,xs],1);nn=idx[lab];near=rgb[nn[...,0],nn[...,1]]
    col=np.where(solid[...,None]>0,rgb,near)
    # lens layer
    yy=np.linspace(0,1,sh[0])[:,None]*np.ones(sh)
    if k in TINT: c,a0,a1=TINT[k];lc=np.ones(sh+(3,))*np.array(c);la=a0+(a1-a0)*yy
    else: lc=np.full(sh+(3,),255.);la=np.full(sh,.035)
    X=np.arange(sh[1])[None,:]*np.ones(sh);Y=np.arange(sh[0])[:,None]*np.ones(sh);gl=np.zeros(sh)
    for p in ls: # soft diagonal reflection
        x0,y0=p.min(0);x1,y1=p.max(0);u=((X-x0)/(x1-x0)+(Y-y0)/(y1-y0)*.55);gl=np.maximum(gl,np.exp(-((u-.42)/.13)**2)*(1-np.clip((Y-y0)/(y1-y0),0,1))*(X>x0-5)*(X<x1+5))
    g=gl*(.13 if k not in TINT else .16);la2=la+g*(1-la);lc=(lc*(la*(1-g))[...,None]+255*g[...,None])/np.maximum(la2,1e-4)[...,None]
    LA=lens*la2*(1-fr);A=fr+LA;rgbo=(col*fr[...,None]+lc*LA[...,None])/np.maximum(A,1e-4)[...,None];rgbo=np.where(A[...,None]>.004,rgbo,near)
    # level + centre
    b=[(p.min(0)+p.max(0))/2 for p in ls];ang=np.degrees(np.arctan2(b[1][1]-b[0][1],b[1][0]-b[0][0]));mid=(b[0]+b[1])/2;dist=np.hypot(*(b[1]-b[0]))
    TW,TH=1024,512;S=1024/1440;M=cv2.getRotationMatrix2D(tuple(map(float,mid)),ang,S);M[0,2]+=TW/2-mid[0];M[1,2]+=TH/2-mid[1]
    w=lambda im,v:cv2.warpAffine(im.astype(np.float32),M,(TW,TH),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE if v is None else cv2.BORDER_CONSTANT,borderValue=0)
    A2=w(A,0);rgb2=w(rgbo,None);im=np.dstack([rgb2[...,::-1],A2*255]).clip(0,255).round().astype(np.uint8)
    cv2.imwrite(f'try/frames/{k}.webp',im,[cv2.IMWRITE_WEBP_QUALITY,88])
    mm=DIST.get(k,71)/(dist*S);xs=np.where((A2>.5).any(0))[0]
    row=[int(np.where(A2[:, x]>.5)[0].mean()) for x in (xs[0]+6,xs[-1]-6)]
    hc=np.median(col[(X<np.where(fr.max(0)>.9)[0][0]+60)&(fr>.95)],0)
    meta[k]=dict(mm=round(TW*mm,1),x0=round((xs[0]-TW/2)*mm,1),x1=round((xs[-1]-TW/2)*mm,1),hy=[round((TH/2-r)*mm,1) for r in row],c=[int(v) for v in hc])
    print(k,round(ang,2),meta[k],'total mm',round((xs[-1]-xs[0])*mm))
json.dump(meta,open('/tmp/tryon-meta.json','w'),default=float)
