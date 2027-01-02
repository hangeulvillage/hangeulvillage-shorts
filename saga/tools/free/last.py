src=open('/tmp/claude-0/s/233974929518/scratchpad/free/chk.py').read().split("E={}")[0]; exec(src)
B={}
for i,(w,t,f) in enumerate(L):
    y,sr=sf.read(f'{S}free/voice/line{i}.wav',dtype='float32'); h=''.join(s.text for s in m.transcribe(librosa.resample(y,orig_sr=sr,target_sr=16000),language='ko',condition_on_previous_text=False)[0]); d=lev(rm.hangulize(t),rm.hangulize(h)); e=v.emb(y,sr); B.setdefault(w,[]).append(e); print(i,w,'%.1fs'%(len(y)/sr),'wrong',d,h if d else '','same as first %.2f'%float(B[w][0]@e))
K=list(B); print('different people', [(a+b,round(float(np.mean(B[a],0)@np.mean(B[b],0)),2)) for x,a in enumerate(K) for b in K[x+1:]])
