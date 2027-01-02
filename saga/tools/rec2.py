"""ep02 voices: short takes that start with the same anchor sentence; every take is compared with the speaker's first take and recorded again when the voice differs."""
import sys,json,os,re,subprocess,numpy as np,soundfile as sf
R='/home/claude/hangeulvillage-shorts'; S='/tmp/claude-0/s/233974929518/scratchpad'; sys.path[:0]=[S,R+'/tools']; os.chdir(R)
import gemini_tts as g, vcheck as v
EP='saga/ep02'; D=S+'/ep02'; os.makedirs(D,exist_ok=True)
L=[l.split('|') for l in open(EP+'/script.txt').read().splitlines() if l and l[0]!='#']
VOICE={'N':'Charon','T':'Achird','S':'Gacrux','W':'Despina','H':'Rasalgethi','A':'Kore'}; MAXC={'N':430,'S':380,'T':420}
ANCHOR={'N':'태수는 택배 일을 하는 사람입니다. 오늘도 사 층 계단을 오릅니다.','T':'네, 제가 한태수입니다. 오늘 배달은 여기까지예요.','S':'나는 괜찮아요. 여기서 혼자 지낸 지 이 년 됐어요.','W':'여보, 나 왔어. 오늘 저녁은 된장찌개야.','H':'어이, 왔냐. 오늘 물량이 장난 아니다.','A':'그래, 나다. 무슨 일이냐.'}
TAG={'저… 손이.':'저… <short pause> 손이.','…없어요. 어릴 때':'<short pause> 없어요. <breath> 어릴 때','아. 그러셨구나.':'아. <short pause> 그러셨구나.','언제… 언제 알았어요.':'<breath> 언제… 언제 알았어요.','안 먹는다니까.':'<sigh> 안 먹는다니까.','안 흉해요.':'<breath> 안 흉해요.'}
def speak(t):
    for a,b in TAG.items():
        if t.startswith(a): return b+t[len(a):]
    return t
def groups(w):
    it=[(i,l[2]) for i,l in enumerate(L) if l[1]==w]; m=MAXC.get(w,2000); out=[[]]; n=0
    for i,t in it:
        if n+len(t)>m and out[-1]: out.append([]); n=0
        out[-1].append((i,t)); n+=len(t)
    if len(out)>1 and sum(len(t) for _,t in out[-1])<m*.35: last=out.pop(); out[-1]+=last
    return out
def measure(y,sr):
    n=max(1,round(len(y)/sr/18)); p=np.array_split(y,n); return [v.emb(x,sr) for x in p],[v.feat(x,sr)[0] for x in p]
assert sorted(i for w in VOICE for c in groups(w) for i,_ in c)==list(range(len(L))),'a line is missing or doubled'
if sys.argv[1:2]==['ask']:
    import hashlib,time
    n=int(sys.argv[2]); want=sys.argv[3].split(',') if len(sys.argv)>3 else None; k2=0
    for w in VOICE:
        for k,c in enumerate(groups(w)):
            if want and f'{w}{k}' not in want: continue
            txt=' <long pause> '.join([ANCHOR[w]]+[speak(t) for _,t in c]); h=hashlib.sha1(f'{g.MODEL}|{VOICE[w]}|{n}|{txt}'.encode()).hexdigest()[:12]
            old=[f for f in os.listdir(g.JOBS) if h in f]
            print(w,k,len(c),'lines',len(txt),'chars','have' if any(f.endswith('.ogg') for f in old) else 'ask')
            if not old: json.dump({'voice':VOICE[w],'text':txt,'n':n,'at':time.time()},open(f'{g.JOBS}/{g._today()}_{h}.json','w'),ensure_ascii=False); k2+=1
    print('new',k2); sys.exit()
ref={}; rep=[]
for w in (sys.argv[1] if len(sys.argv)>1 else 'NSTWHA'):
    for k,c in enumerate(groups(w)):
        txt=' <long pause> '.join([ANCHOR[w]]+[speak(t) for _,t in c]); best=None
        for n in range(4):
            try: y,sr=g.take(txt,VOICE[w],n)
            except g.VoiceUnavailable as e: print(w,k,n,'NO RECORDING',str(e)[:200],flush=True); break
            E,F=measure(y,sr)
            if k==0: m=E[0]; f0=F[0]; sim=min(float(e@m) for e in E)
            else: m,f0=ref[w]; sim=min(float(e@m) for e in E)
            dp=max(abs(f/f0-1) for f in F); score=sim-dp; print(w,k,'try',n,'%.0fs sim %.2f pitch %s'%(len(y)/sr,sim,[round(x) for x in F]),flush=True)
            if best is None or score>best[0]: best=(score,y,sr,E,F,sim,dp)
            if sim>=.78 and dp<=.09: break
        if best is None: continue
        if k==0: e=np.mean(best[3],0); ref[w]=(e/np.linalg.norm(e),float(np.median(best[4])))
        sf.write(f'{D}/{w}{k}.wav',best[1],best[2]); json.dump([{'i':-1,'say':ANCHOR[w]}]+[{'i':i,'say':t} for i,t in c],open(f'{D}/{w}{k}.json','w'),ensure_ascii=False); rep.append((w,k,round(best[5],2),round(best[6],2)))
print('RESULT',rep); print(g.credit_note())
