"""Even out the timbre of one actor's takes: each ~18 s piece (cut in pauses) is moved to the mean colour of the reference take (OpenVoice v2 converter, MIT). Pitch, timing and acting stay."""
import sys,json,os,numpy as np,torch,librosa,hashlib
S='/tmp/claude-0/s/233974929518/scratchpad'; sys.path[:0]=[S+'/ov/OpenVoice']
from openvoice import utils; from openvoice.models import SynthesizerTrn; from openvoice.mel_processing import spectrogram_torch
h=utils.get_hparams_from_file(S+'/ov/ck/config.json'); M=SynthesizerTrn(0,h.data.filter_length//2+1,n_speakers=h.data.n_speakers,**h.model).eval()
r=M.load_state_dict(torch.load(S+'/ov/ck/checkpoint.pth',map_location='cpu',weights_only=True)['model'],strict=False); SR=22050
def spec(y): return spectrogram_torch(torch.FloatTensor(y)[None],h.data.filter_length,SR,h.data.hop_length,h.data.win_length,center=False)
@torch.no_grad()
def se(y): return M.ref_enc(spec(y).transpose(1,2)).unsqueeze(-1)
def pieces(y,t=18):
    hop=220; e=np.array([np.abs(y[i:i+hop]).max() for i in range(0,len(y)-hop,hop)]); q=np.convolve(e,np.ones(30)/30,'same'); out=[0]
    while len(y)-out[-1]>t*1.5*SR:
        a=(out[-1]+int((t-5)*SR))//hop; b=(out[-1]+int((t+5)*SR))//hop; out.append((a+int(np.argmin(q[a:b])))*hop)
    return list(zip(out,out[1:]+[len(y)]))
@torch.no_grad()
def convert(y,sr,tgt,tau=.3):
    y=librosa.resample(y,orig_sr=sr,target_sr=SR); o=np.zeros_like(y)
    for a,b in pieces(y):
        p=y[a:b]; s=spec(p); z=M.voice_conversion(s,torch.LongTensor([s.size(-1)]),sid_src=se(p),sid_tgt=tgt,tau=tau)[0][0,0].numpy(); n=min(len(z),b-a); o[a:a+n]=z[:n]
    return o,SR
