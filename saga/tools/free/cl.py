import torch,time,soundfile as sf,numpy as np,librosa
from huggingface_hub import snapshot_download
for k in range(8):
    try: p=snapshot_download('Qwen/Qwen3-TTS-12Hz-1.7B-Base',max_workers=2); break
    except Exception as e: print('retry',str(e)[:80],flush=True); time.sleep(60)
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(2); m=Qwen3TTSModel.from_pretrained(p,device_map='cpu',dtype=torch.bfloat16); print('loaded',flush=True)
S='/tmp/claude-0/s/233974929518/scratchpad/free/'; src=open(S+'vd.py').read(); ns={}; exec(src[src.index("L=[("):src.index("D={")],ns); L=ns['L']
REF={'G':(6,1),'Y':(0,0),'N':(8,1),'B':(2,0)}
for w,(i,n) in REF.items():
    pr=m.create_voice_clone_prompt(ref_audio=f'{S}{i}_{w}{n}.wav',ref_text=L[i][1])
    for j,l in enumerate(L):
        if l[0]!=w or (j==i): continue
        for k in range(3):
            torch.manual_seed(11*k+3); a=time.time(); y,sr=m.generate_voice_clone(text=l[1],language='Korean',voice_clone_prompt=pr,max_new_tokens=300); sf.write(f'{S}c{j}_{w}{k}.wav',y[0],sr); print(j,w,k,'%.1fs in %.0fs'%(len(y[0])/sr,time.time()-a),flush=True)
print('done')
