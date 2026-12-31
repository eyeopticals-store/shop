import cv2,numpy as np,sys
# name:(threshold, [lens centres in crop900 coords], kind)
F={'armani-black':('armani-black-2026-12-1',150),'armani-bluegrey':('armani-bluegrey-2026-12-1',185),'gucci-blue':('gucci-blue-2026-12-1',165),
'swarovski':('swarovski-burgundy-2026-12-1',150),'miumiu':('miumiu-black-2026-12-1',150),'rayban-7056':('rayban-7056-navy-2026-12-1',165),'olivia':('olivia-brown-navy-2026-12-1',165),
'moscot-blue':('moscot-sun-2026-12-8',130),'moscot-aviator':('moscot-sun-2026-12-4',130),'moscot-round':('moscot-sun-2026-12-15',165)}
W=1400
def load(k):
    n,t=F[k];a=cv2.imread(f'products/{n}.jpg');m=a.min(2)<100;c=m.sum(1)
    ys=np.where(c>25)[0];p=40
    y0=max(0,ys[0]-p);c=a[y0:ys[-1]+p];s=W/c.shape[1]
    return cv2.resize(c,(W,int(c.shape[0]*s)),interpolation=cv2.INTER_CUBIC),t
def outer(a,t):
    g=cv2.GaussianBlur(a.min(2).astype(np.float32),(0,0),1.2)
    m=(g<t).astype(np.uint8);h,w=m.shape
    n,l,st,_=cv2.connectedComponentsWithStats(m);i=1+np.argmax(st[1:,4]);m=(l==i).astype(np.uint8)
    f=np.zeros((h+2,w+2),np.uint8);b=cv2.copyMakeBorder(m,1,1,1,1,cv2.BORDER_CONSTANT,value=0)
    ff=np.zeros((h+4,w+4),np.uint8);cv2.floodFill(b,ff,(0,0),2)
    return (b[1:-1,1:-1]!=2).astype(np.uint8)
def radial(a,c,rmin,rmax,sm=4,NA=360,prior=None,band=None,sign=1):
    g=cv2.GaussianBlur(a.min(2).astype(np.float32),(0,0),1.5);R=np.arange(rmin,rmax);th=np.arange(NA)*2*np.pi/NA
    X=c[0]+np.outer(np.cos(th),R);Y=c[1]+np.outer(np.sin(th),R)
    P=cv2.remap(g,X.astype(np.float32),Y.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    E=np.zeros_like(P);E[:,3:-3]=(P[:,:-6]-P[:,6:])*sign
    # reward: light inside, dark for a while outside
    E=np.clip(E,0,90)
    if prior is not None:
        for i in range(NA): E[i,abs(R-prior[i])>band]=-200
    M=NA*2;S=np.zeros((M,len(R)));B=np.zeros((M,len(R)),int);S[0]=E[0]
    for i in range(1,M):
        best=np.full(len(R),-1e9);bk=np.zeros(len(R),int)
        for d in range(-6,7):
            v=np.full(len(R),-1e9)
            if d>=0: v[d:]=S[i-1][:len(R)-d]
            else: v[:d]=S[i-1][-d:]
            v=v-sm*abs(d);k=v>best;best[k]=v[k];bk[k]=(np.arange(len(R))-d)[k]
        S[i]=best+E[i%NA];B[i]=bk
    r=int(np.argmax(S[-1]));path=[0]*M
    for i in range(M-1,-1,-1): path[i]=r;r=B[i][r]
    rr=np.array([R[path[NA//2+((i-NA//2)%NA)]] for i in range(NA)],float)
    q=np.concatenate([rr[-6:],rr,rr[:6]]);k=np.exp(-np.arange(-6,7)**2/8.);k/=k.sum();rr=np.convolve(q,k,'valid')
    return np.stack([c[0]+np.cos(th)*rr,c[1]+np.sin(th)*rr],1)
