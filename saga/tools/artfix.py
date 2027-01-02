import cv2,numpy as np,onnxruntime as ort,random
from PIL import Image,ImageDraw,ImageFont,ImageFilter
S='/tmp/claude-0/s/233974929518/scratchpad/lama/'; k=1.4; random.seed(4)
pen=lambda s:ImageFont.truetype(S+'pen.ttf',s)
# --- dinner: people who do not belong there
P=[[(208,436),(208,290),(252,235),(258,160),(300,146),(352,162),(354,240),(385,258),(432,251),(427,274),(388,285),(368,322),(359,386),(322,388),(300,405),(292,432)],
[(519,214),(512,190),(522,132),(560,126),(600,136),(604,190),(638,225),(634,262),(617,256),(600,232),(582,215),(550,212),(522,228)],
[(632,264),(645,240),(678,266),(668,160),(700,142),(752,152),(764,215),(803,256),(814,330),(814,392),(790,432),(769,446),(757,402),(737,340),(702,298),(660,284),(640,276)]]
im=cv2.imread('dinner.jpg'); m=np.zeros(im.shape[:2],np.uint8)
for p in P: cv2.fillPoly(m,[np.int32(np.array(p)*k)],255)
s=ort.InferenceSession(S+'l.onnx',providers=['CPUExecutionProvider'])
x0,y0,w,h=250,100,930,620; c=cv2.resize(im[y0:y0+h,x0:x0+w],(512,512),interpolation=cv2.INTER_AREA); cm=cv2.resize(m[y0:y0+h,x0:x0+w],(512,512),interpolation=cv2.INTER_NEAREST)
i=s.get_inputs(); r=s.run(None,{i[0].name:(c[...,::-1].transpose(2,0,1)[None]/255).astype(np.float32),i[1].name:(cm[None,None]>0).astype(np.float32)})[0][0].transpose(1,2,0)[...,::-1]
r=r*255 if r.max()<2 else r; r=cv2.resize(np.clip(r,0,255).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC); r+=np.random.default_rng(1).normal(0,2.5,r.shape[:2])[...,None]
full=im.astype(np.float32).copy(); full[y0:y0+h,x0:x0+w]=r; a=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),2)[...,None]
cv2.imwrite('dinner2.jpg',np.clip(im*(1-a)+full*a,0,255).astype(np.uint8),[1,93])
# --- boxes
b=Image.open('label.jpg').convert('RGB'); t=Image.new('L',b.size,0)
def ink(x,y,s,size,ang):
    g=Image.new('L',(620,130),0); ImageDraw.Draw(g).text((10,10),s,font=pen(size),fill=235,stroke_width=1,stroke_fill=235); g=g.rotate(ang,expand=False,resample=Image.BICUBIC); t.paste(255,(x,y),g)
for x,y,d in ((285,70,'12월 2일'),(715,66,'12월 4일'),(290,420,'11월 25일'),(722,418,'11월 27일')): ink(x,y,d,58,random.uniform(-1.5,2)); ink(x-6,y+62,'태수가 들고 온 것',76,random.uniform(-2,2.5))
t=t.filter(ImageFilter.GaussianBlur(.8)); A=np.asarray(t)[...,None]/255*.86; B=np.asarray(b).astype(float); Image.fromarray((B*(1-A)+B*.13*A).astype(np.uint8)).save('label_ink.jpg',quality=93)
# --- scarf name
b=Image.open('scarf.jpg').convert('RGB'); t=Image.new('L',b.size,0); ImageDraw.Draw(t).text((556,452),'다은',font=pen(74),fill=255,stroke_width=2,stroke_fill=255); A=np.asarray(t.filter(ImageFilter.GaussianBlur(.9)))[...,None]/255; B=np.asarray(b).astype(float); lum=B.mean(2,keepdims=True)/150
st=(.8+.2*np.sin((np.mgrid[0:b.size[1],0:b.size[0]].sum(0))*1.5))[...,None]; Image.fromarray(np.clip(B*(1-A)+np.array([178,38,34])*lum*st*A,0,255).astype(np.uint8)).save('scarf_ink.jpg',quality=93)
# --- calendar
c=cv2.imread('calendar.jpg'); x1,x2,y1,y2=412,916,138,664; R=c[y1:y2,x1:x2]; q=R.copy(); hs=cv2.cvtColor(R,cv2.COLOR_BGR2HSV); z=cv2.dilate(cv2.morphologyEx(R,cv2.MORPH_CLOSE,np.ones((23,23),np.uint8)),np.ones((1,1),np.uint8)); red=(R[...,2].astype(int)-R[...,1]>25).astype(np.uint8); z=cv2.inpaint(z,cv2.dilate(red,np.ones((9,9),np.uint8)),5,cv2.INPAINT_TELEA); z=cv2.GaussianBlur(z,(0,0),5); z=np.clip(z+np.random.default_rng(2).normal(0,2,z.shape[:2])[...,None],0,255).astype(np.uint8)
aa=np.zeros(R.shape[:2],np.float32); aa[8:-8,8:-8]=1; aa=cv2.GaussianBlur(aa,(0,0),3)[...,None]; c[y1:y2,x1:x2]=(R*(1-aa)+z*aa).astype(np.uint8)
L=Image.new('RGB',(1344*2,768*2),(255,255,255)); d=ImageDraw.Draw(L); F=lambda s:ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc',s,index=1)
gx,gy,cw,ch=422*2,150*2,69*2,79*2; G=(95,92,80); d.text((gx+3.5*cw,gy+20),'12월',font=F(56),fill=(70,68,60),anchor='mm')
for j,n in enumerate('일월화수목금토'): d.text((gx+(j+.5)*cw,gy+78),n,font=F(26),fill=(190,60,50) if j==0 else G,anchor='mm')
top=gy+104
for j in range(8): d.line([(gx+j*cw,top),(gx+j*cw,top+5*ch)],fill=(140,136,120),width=2)
for i2 in range(6): d.line([(gx,top+i2*ch),(gx+7*cw,top+i2*ch)],fill=(140,136,120),width=2)
vis={2,4,7,9,11,14,16,18,21}
for day in range(1,32):
    n=day+1; x=gx+(n%7)*cw; y=top+(n//7)*ch; d.text((x+10,y+4),str(day),font=F(28),fill=(190,60,50) if n%7==0 else G)
    if day in vis:
        pts=[(x+26+(30+random.uniform(-1,1)*2+t/14)*np.cos(t/10-1.5),y+24+(24+t/18)*np.sin(t/10-1.5)) for t in range(0,70)]; d.line(pts,fill=(196,44,36),width=5,joint='curve'); d.text((x+12,y+58),'태수',font=pen(50),fill=(60,58,90)); d.text((x+30,y+98),'온 날',font=pen(50),fill=(60,58,90))
L=np.asarray(L.resize((1344,768),Image.LANCZOS))[...,::-1]/255.; cv2.imwrite('calendar_ink.jpg',np.clip(c*L,0,255).astype(np.uint8),[1,93])
