import cv2,numpy as np,glob,json
from PIL import Image,ImageDraw,ImageFont,ImageFilter
A='/home/claude/hangeulvillage-shorts/saga/sample_free/art/'; S='/tmp/claude-0/s/233974929518/scratchpad/free/'
SER=(glob.glob('/usr/share/fonts/**/NotoSerifCJK-Medium.ttc',recursive=True)+glob.glob('/usr/share/fonts/**/NotoSerifCJK*Regular*.ttc',recursive=True)+['/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'])[0]; F=lambda s,f='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc':ImageFont.truetype(f,s,index=1)
# 1. text on the projection screen of both hall pictures
for n,cx in (('hall1',1385),('hall2',1420)):
    im=Image.open(S+n+'.jpg').convert('RGB'); t=Image.new('L',im.size,0); d=ImageDraw.Draw(t)
    for k,(s,z) in enumerate((('이주비 이자는',54),('조합이',92),('부담한다',66)) if n=='hall1' else (('이주비 이자는',44),('조합이',78),('부담한다',52))): d.text((cx,((62,150,246) if n=='hall1' else (40,112,184))[k]),s,font=F(z),fill=255,anchor='mm')
    t=t.rotate(-1.2,center=(cx,150),resample=Image.BICUBIC).filter(ImageFilter.GaussianBlur(.9)); im.paste((28,52,120),(0,0),t.point(lambda v:int(v*.9))); 
    if n=='hall2':
        a=np.asarray(im).astype(np.float32); b=cv2.GaussianBlur(a,(0,0),2.2); m=np.zeros(a.shape[:2],np.float32); cv2.fillPoly(m,[np.int32([(592,232),(688,232),(692,330),(660,362),(600,362),(596,334),(640,318),(646,290),(640,272),(592,262)])],1); cv2.ellipse(m,(305,305),(44,60),0,0,360,1,-1); m=cv2.GaussianBlur(m,(0,0),4)[...,None]; im=Image.fromarray((a*(1-m)+b*m).astype(np.uint8))
    im.save(A+n+'.jpg',quality=95)
# 2. page 47
W,H=2048,1152; T=["제17조 (이주비의 대여)","① 이주비는 세대별로 금융기관을 통하여 대여하며, 대여 금액은","   세대당 삼억 원으로 한다.","② 이주비의 대여 기간은 이주 개시일부터 입주 지정일까지로 한다.","③ 이주비 이자는 조합원이 부담한다.","④ 이주비는 입주 지정일까지 금융기관에 상환하여야 한다.","⑤ 그 밖에 필요한 사항은 총회의 의결에 따른다."]
def page(mark,hl=True):
    im=Image.new('RGB',(W,H),(246,243,234)); d=ImageDraw.Draw(im); box=None
    for i,s in enumerate(T):
        y=64+i*98; f=F(56 if i else 62,SER); x=170
        if i==4:
            if hl: d.rectangle((160,y-4,160+f.getlength(s)*.9+24,y+86),fill=(255,232,120))
            for ch in s:
                w=f.getlength(ch); tight=.9; 
                if ch=='원': box=(x-2,y+6,x+w*tight+2,y+76)
                d.text((x,y),ch,font=f,fill=(30,30,34)); x+=w*tight
        else: d.text((x,y),s,font=f,fill=(30,30,34))
    d.text((W/2,1085),'- 47 -',font=F(44,SER),fill=(70,70,74),anchor='mm')
    if mark:
        cx,cy=(box[0]+box[2])/2,(box[1]+box[3])/2; pts=[(cx+(36+t/20)*np.cos(t/9-2),cy+(50+t/12)*np.sin(t/9-2)) for t in range(64)]; d.line(pts,fill=(206,32,30),width=6,joint='curve'); print('원 at',cx/W,cy/H)
    a=np.asarray(im).astype(np.float32)
    if mark: y5=64+6*98-14; a[y5:]*=np.clip(1-(np.arange(H-y5)/26),.03,1)[:,None,None]
    yy,xx=np.mgrid[0:H,0:W]; a*=(1-.16*((xx/W-.35)**2+(yy/H-.4)**2)*2)[...,None]; a+=np.random.default_rng(1).normal(0,2,a.shape[:2])[...,None]; return np.clip(a,0,255).astype(np.uint8)[...,::-1]
cv2.imwrite(A+'page0.jpg',page(False,False),[1,95]); cv2.imwrite(A+'page.jpg',page(False),[1,95]); cv2.imwrite(A+'page_mark.jpg',page(True),[1,95])
# 3. both versions together
im=Image.new('RGB',(W,H),(24,30,46)); d=ImageDraw.Draw(im)
for y,lab,a,b,c,col in ((40,'강당 화면','조합','','이 부담한다',(235,240,250)),(480,'도장 찍는 종이','조합','원','이 부담한다',(250,246,234))):
    d.rounded_rectangle((120,y,W-120,y+390),28,fill=col); d.text((180,y+34),lab,font=F(78),fill=(52,60,84)); x=230; f=F(176,'/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc')
    for s,k in ((a,(28,32,44)),(b,(214,28,28)),(c,(28,32,44))): d.text((x,y+112),s,font=f,fill=k); x+=f.getlength(s)
im.save(A+'compare.jpg',quality=95)
