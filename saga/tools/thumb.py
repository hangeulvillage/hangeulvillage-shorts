from PIL import Image,ImageDraw,ImageFont,ImageEnhance,ImageFilter
import numpy as np
S='/tmp/claude-0/s/233974929518/scratchpad/'; im=Image.open('/root/.claude/projects/-home-claude/d8b8a04b-352e-502a-a424-cca4a7655837/tool-results/mcp-remote-devices-blob-1798889113541-t2b39q.jpg').convert('RGB').crop((0,97,1024,671)).resize((1280,718),Image.LANCZOS).resize((1280,720)).filter(ImageFilter.UnsharpMask(2,70,2))
F=lambda s:ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc',s,index=1)
def fit(t,w,s=200):
    while F(s).getlength(t)>w: s-=2
    return s
def mk(name,quote,l1,l2):
    a=ImageEnhance.Color(ImageEnhance.Contrast(ImageEnhance.Brightness(im).enhance(1.06)).enhance(1.08)).enhance(1.15); d=ImageDraw.Draw(a)
    q=fit(quote,560,62); w=F(q).getlength(quote); x0=1262-w-44; d.rounded_rectangle((x0,18,1262,18+q*1.5),26,fill='white',outline='black',width=5); d.text(((x0+1262)/2,18+q*.74),quote,font=F(q),fill=(200,20,20),anchor='mm')
    s1,s2=fit(l1,1230,104),fit(l2,1236,128)
    for t,y,s,c in ((l1,720-s2*1.14-s1*.56,s1,(255,255,255)),(l2,720-s2*.60,s2,(255,230,0))): d.text((640,y),t,font=F(s),fill=c,anchor='mm',stroke_width=14,stroke_fill='black')
    a.save(S+name,quality=93)
mk('tE1.jpg','“엄마는 돌아가셨어요”','이 말을 들은 할머니가','진짜 내 엄마였다')
mk('tE2.jpg','“엄마는 죽었어요”','35년 전 나를 버린 엄마가','문을 열어 줬다')
b=Image.new('RGB',(2560,720)); b.paste(Image.open(S+'tE1.jpg'),(0,0)); b.paste(Image.open(S+'tE2.jpg'),(1280,0)); b.resize((1800,506)).save(S+'tE.jpg')
