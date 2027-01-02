import torch,time,soundfile as sf,sys,os
from huggingface_hub import snapshot_download
from qwen_tts import Qwen3TTSModel
torch.set_num_threads(2); m=Qwen3TTSModel.from_pretrained('/root/.cache/huggingface/hub/models--Qwen--Qwen3-TTS-12Hz-1.7B-VoiceDesign/snapshots/5ecdb67327fd37bb2e042aab12ff7391903235d3',device_map='cpu',dtype=torch.bfloat16); print('loaded',flush=True)
G='68세 한국 할머니의 목소리. 낮고 약간 쉬고 거친 노인 목소리, 숨이 조금 섞이고 말끝이 살짝 떨린다. 시장에서 오래 장사한 사람의 꾸밈없는 서울말. 성우처럼 읽지 않고 실제로 말하듯이 천천히. '
B='41세 한국 남자의 목소리. 낮고 지친 생활인의 목소리, 약간 허스키하다. 성우처럼 읽지 않고 가족에게 실제로 말하듯이. '
Y='55세 한국 남자의 목소리. 기름지고 능글맞은 중년 아저씨, 살짝 탁한 저음, 빠른 말투. 실제 사람이 말하듯이. '
N='60세 한국 남자 이야기꾼의 목소리. 낮고 부드럽고 차분하다. 늦은 밤 라디오에서 친구에게 이야기하듯 가까이서 천천히. '
X='60대 한국 남자의 목소리. 동네 아저씨, 걸걸하고 크다. '
D2='66세 한국 아주머니의 목소리. 걸걸하고 드센 시장 아주머니. '
L=[('Y','아니, 좋습니다. 그럼 우리 어머니가 대표로, 저 화면 한번 읽어 주실까요?','마이크에 대고 청중을 웃기려고, 비웃음을 감춘 친절한 말투.'),
('Y','천천히, 아는 글자만 읽으셔도 돼요.','비웃음이 새어 나온다.'),
('B','엄마, 앉아. 제발.','다급하게 속삭인다.'),
('N','웃음이 번졌습니다. 아들은 고개를 들지 못했어요.','낮고 무겁게.'),
('N','금자 씨는 마이크를 받았습니다. 그런데, 화면을 보지 않았어요.','긴장을 쌓으며 천천히.'),
('Y','아니, 거기 말고 화면이요, 화면.','당황해서 웃음이 굳는다.'),
('G','마흔일곱 쪽, 밑에서 세 번째 줄. 적힌 대로 읽을게요.','차분하고 또박또박.'),
('G','이주비 이자는, 조합원이, 부담한다.','아주 또렷하게, 천천히.'),
('N','웃음이, 앞줄부터 꺼졌습니다.','아주 조용하게.'),
('X','뭐라고? 조합원?','어리둥절해서 크게.'),
('D','우리가 내는 거잖아! 한 집에 육천만 원이야!','분노해서 소리친다.'),
('Y','오타예요, 오타! 글자 하나 틀릴 수도 있죠!','당황해서 소리를 높인다.'),
('G','오타는, 이렇게 안 생겨요.','조용하지만 단호하게.')]
D={'G':G,'B':B,'Y':Y,'N':N,'X':X,'D':D2}
for i,(w,t,f) in enumerate(L):
    for n in (0,1):
        torch.manual_seed(100*n+7); a=time.time(); y,sr=m.generate_voice_design(text=t,instruct=D[w]+f,language='Korean',max_new_tokens=400); sf.write(f'/tmp/claude-0/s/233974929518/scratchpad/free/{i}_{w}{n}.wav',y[0],sr); print(i,w,n,'%.1fs in %.0fs'%(len(y[0])/sr,time.time()-a),flush=True)
