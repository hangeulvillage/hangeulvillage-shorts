"""How old and how alive a voice sounds, from sound alone: tremor (jitter, shimmer), hoarseness (HNR, CPPS), speed, pitch range between feelings."""
import parselmouth as pm, numpy as np, json, soundfile as sf
from parselmouth.praat import call
S='/tmp/claude-0/s/233974929518/scratchpad/'; K=json.load(open(S+'blind_key.json')); y,sr=sf.read(S+'blind.wav')
print('%-26s %5s %6s %7s %5s %5s %6s %6s'%('who','pitch','jitter','shimmer','HNR','CPPS','range','loudSD'))
for k in sorted(K,key=lambda k:k['who']):
    a=int((k['at']+.75)*sr); s=pm.Sound(y[a:a+int(k['sec']*sr)],sr); fl,ce=(75,300) if k['who'][0] in 'TNH' or k['who'] in('OLD_T',) else (100,500)
    p=s.to_pitch(None,fl,ce); f=p.selected_array['frequency']; f=f[f>0]; pp=call(s,'To PointProcess (periodic, cc)',fl,ce)
    j=call(pp,'Get jitter (local)',0,0,.0001,.02,1.3)*100; sh=call([s,pp],'Get shimmer (local)',0,0,.0001,.02,1.3,1.6)*100; h=call(call(s,'To Harmonicity (cc)',.01,fl,.1,1),'Get mean',0,0)
    c=0
    i=s.to_intensity().values[0]; i=i[i>i.max()-30]; st=12*np.log2(np.percentile(f,95)/np.percentile(f,5))
    print('%-26s %5.0f %6.2f %7.1f %5.1f %5.1f %6.1f %6.1f'%(k['who'],np.median(f),j,sh,h,c,st,i.std()))
