import sys,json,numpy as np,soundfile as sf,librosa,sherpa_onnx
S='/tmp/claude-0/s/233974929518/scratchpad'
ex=sherpa_onnx.SpeakerEmbeddingExtractor(sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=S+'/spk/m.onnx',num_threads=2))
def emb(y,sr):
    y=librosa.resample(y,orig_sr=sr,target_sr=16000); s=ex.create_stream(); s.accept_waveform(16000,y); s.input_finished(); v=np.array(ex.compute(s)); return v/np.linalg.norm(v)
def feat(y,sr):
    y=librosa.resample(y,orig_sr=sr,target_sr=16000); f,_,_=librosa.pyin(y,fmin=80,fmax=450,sr=16000,frame_length=1024); f=f[~np.isnan(f)]
    sc=librosa.feature.spectral_centroid(y=y,sr=16000)[0]; r=librosa.feature.rms(y=y)[0]; return float(np.median(f)) if len(f) else 0, float(np.median(sc[r>r.max()*.1]))
if __name__=='__main__':
    E={}
    for n in sys.argv[1:]:
        y,sr=sf.read(f'{S}/take/{n}.wav',dtype='float32'); d=len(y)/sr; w=int(30*sr); print(n,round(d))
        for k in range(0,len(y)-w//2,w):
            p=y[k:k+w]; E[f'{n}@{k//sr}']=emb(p,sr); print('  ',k//sr,'s pitch %.0f Hz, brightness %.0f'%feat(p,sr))
    K=list(E); print('similarity (rows) '); 
    for a in K: print(a.ljust(8),' '.join('%.2f'%(E[a]@E[b]) for b in K))
