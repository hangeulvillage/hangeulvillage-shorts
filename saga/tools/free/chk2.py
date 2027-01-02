src=open('/tmp/claude-0/s/233974929518/scratchpad/free/chk.py').read().split("E={}")[0]; exec(src)
import parselmouth as pm
def dyn(y,sr,w):
    f=pm.Sound(y.astype(float),sr).to_pitch(None,70,400 if w in 'GXD' else 260).selected_array['frequency']; f=f[f>0]; return float(np.median(f)),12*np.log2(np.percentile(f,92)/np.percentile(f,8))
REF={'G':(6,1),'Y':(0,0),'N':(8,1),'B':(2,0)}
for w,(i,n) in REF.items():
    y,sr=sf.read(f'{S}free/{i}_{w}{n}.wav',dtype='float32'); r=v.emb(y,sr); print('REF',w,i,'pitch %.0f range %.1f'%dyn(y,sr,w))
    for f in sorted(glob.glob(f'{S}free/c*_{w}?.wav')):
        j=int(re.search(r'c(\d+)_',f).group(1)); y,sr=sf.read(f,dtype='float32'); h=''.join(s.text for s in m.transcribe(librosa.resample(y,orig_sr=sr,target_sr=16000),language='ko',condition_on_previous_text=False)[0]); d=lev(rm.hangulize(L[j][1]),rm.hangulize(h)); print(f[-10:],'same %.2f'%float(r@v.emb(y,sr)),'pitch %.0f range %.1f'%dyn(y,sr,w),'wrong',d,h if d else '',flush=True)
