"""Cut a take at its pauses: hear every voiced piece alone, then give consecutive pieces to lines so that the words fit best. -> voice/line<i>.wav"""
import sys,json,importlib.util as iu,numpy as np,soundfile as sf,librosa
R='/home/claude/hangeulvillage-shorts/'; S='/tmp/claude-0/s/233974929518/scratchpad/ep02'; sys.path[:0]=[R+'tools',R+'radar']
sp=iu.spec_from_file_location('rm',R+'radar/make.py'); rm=iu.module_from_spec(sp); sp.loader.exec_module(rm)
from faster_whisper import WhisperModel
m=WhisperModel('large-v3-turbo',device='cpu',compute_type='int8'); SR=44100
def lev(a,b):
    p=list(range(len(b)+1))
    for i,x in enumerate(a):
        q=[i+1]
        for j,z in enumerate(b): q.append(min(p[j+1]+1,q[j]+1,p[j]+(x!=z)))
        p=q
    return p[-1]
for n in sys.argv[1:]:
    L=json.load(open(f'{S}/take/{n}.json')); y,sr=sf.read(f'{S}/take/{n}.wav',dtype='float32'); y=librosa.resample(y,orig_sr=sr,target_sr=SR); h=441
    e=np.sqrt(np.convolve(y**2,np.ones(h*2)/(h*2),'same'))[::h]; q=e>.006; seg=[]
    for k in np.where(q)[0]:
        if seg and k-seg[-1][1]<=22: seg[-1][1]=k
        else: seg.append([k,k])
    seg=[s for s in seg if s[1]-s[0]>=8]; T=[]
    for a,b in seg:
        p=np.pad(y[max(0,a*h-2000):b*h+4000],8000); T.append(rm.hangulize(''.join(x.text for x in m.transcribe(librosa.resample(p,orig_sr=SR,target_sr=16000),language='ko',condition_on_previous_text=False,beam_size=1)[0])))
    want=[rm.hangulize(l['say']) for l in L]; K,N=len(seg),len(L); D=np.full((N+1,K+1),1e9); D[0,0]=0; B={}
    for i in range(1,N+1):
        for j in range(i,K+1):
            for a in range(max(i-1,j-9),j):
                if D[i-1,a]<1e9:
                    c=D[i-1,a]+lev(want[i-1],''.join(T[a:j]))
                    if c<D[i,j]: D[i,j]=c; B[i,j]=a
    j=K; cut=[]
    for i in range(N,0,-1): cut.append((B[i,j],j)); j=B[i,j]
    print(n,'pieces',K,'lines',N,'wrong syllables',int(D[N,K]),'of',sum(map(len,want)))
    for l,(a,b) in zip(L,cut[::-1]):
        if l['i']<0: continue
        d=lev(rm.hangulize(l['say']),''.join(T[a:b])); 
        if d>1: print('  ',l['i'],d,l['say'],'=>',''.join(T[a:b]))
        p=y[max(0,seg[a][0]*h-int(.07*SR)):seg[b-1][1]*h+int(.22*SR)].copy(); v=p[np.abs(p)>.02]; p=np.clip(p*(.11/np.sqrt((v**2).mean())),-.97,.97); g=int(.08*SR); p[-g:]*=np.linspace(1,0,g)**.7; p[:300]*=np.linspace(0,1,300); sf.write(f"{S}/voice/line{l['i']}.wav",p,SR)
