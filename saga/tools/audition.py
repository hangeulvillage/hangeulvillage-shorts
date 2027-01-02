import json,os,sys,time,glob
J='/home/claude/hangeulvillage-shorts/voice_jobs/'; day=time.strftime('%Y%m%d',time.gmtime(time.time()+32400))
vid=lambda k:json.load(open(f'{J}20270102_design{k}.txt'))['id']
A={
'S':(['S1','S2','S3','ko-kr-storyteller-2','ko-kr-concierge-8'],[("따갑지요? 다 됐어요. 어릴 때도 여기 다쳤었나 보네. 흉이 있네.","tender and careful, close to him, bandaging his knee"),("아… 그러셨구나. 고생… 많으셨겠네.","almost no voice, swallowing tears, trying not to show it"),("아이고, 기사님! 거기 앉아 봐요. 얼른.","startled and worried")]),
'T':(['T1','T2','ko-kr-csagent-6','ko-kr-techagent-11','ko-kr-techagent-2','ko-kr-training-11'],[("다음부터 그런 거 주지 마세요. 저, 삶은 달걀 안 먹습니다.","cold and blunt, holding something back"),("안 울었어요. 봐 주는 사람이 없어서.","low, flat, hurt"),("왜 갔어요… 나 두고.","voice breaking, like a hurt boy")]),
'N':(['N1','ko-kr-tutor-1','ko-kr-storyteller-1','ko-kr-csagent-12'],[("태수는 차에 돌아와서도 시동을 걸지 못했습니다. 그 어머니는 태수가 열 살 때, 달걀 두 개를 삶아 놓고 집을 나갔습니다.","quiet, close, telling a friend late at night")]),
'H':(['H1','ko-kr-assistant-12','ko-kr-assistant-4'],[("야, 너 오늘 송장을 몇 번을 떨어뜨리냐. 혼자 사는 노인네가 뭘 그렇게 쓰나 몰라.","loud, teasing, at work")]),
'A':(['A1','ko-kr-csagent-3','ko-kr-commercial-3'],[("그걸… 네가 어디서 났어.","caught, defensive"),("네 엄마가 그렇게 말해 달라고 했어. 그래야 네가 안 찾는다고.","sharp, making excuses")]),
'W':(['W1','ko-kr-assistant-9','ko-kr-assistant-7','ko-kr-csagent-5'],[("왜 이렇게 늦었어. 밥 다 식었잖아. 손에 그거 뭐야? 달걀?","a little grumpy, at home")])}
if __name__=='__main__':
    for w,(vs,ts) in A.items():
        for v in vs: json.dump({'voice':v if '-' in v else vid(v),'turns':[{'text':t+(' <short pause>' if i+1<len(ts) else ''),'style':s} for i,(t,s) in enumerate(ts)],'at':time.time()},open(f'{J}{day}_aud_{w}_{v}.json','w'),ensure_ascii=False)
