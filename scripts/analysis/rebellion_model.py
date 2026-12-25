def run(b,wing,ground,abroad,reach,ans,sweep=False,G=25,years=12,ai=False):
    a=b; low=calm=0; t=0; w=wing; spread=False; since=0; built=0; held=0; force_y=0; flips=0
    for m in range(1,years*12+1):
        if ai and m%6==0 and held>=36 or (ai and m==1):
            base=a-t-.0015*G
            new=ans
            r0=max(.3,reach*(.6 if spread else 1))
            if 20*a+.75*w+ground+abroad-10-45*r0<=5: new='col'
            elif base<=.65: new='rel'
            elif base<=.8 or reach>=.6: new='vil'
            else: new='hold'
            if new!=ans: ans=new; held=0; since=0; built=0; flips+=1
        held+=1; since+=1
        now,full={'hold':(0,0),'col':(.06,.18),'vil':(.03,.10),'rel':(-.05,-.25)}[ans]
        goal=full if since>=24 else now+(full-now)*since/24
        # an earned term fades over two years, never resets
        t = goal if abs(goal)>=abs(t) and goal*t>=0 else t+max(-abs(full or .18)/24,min(abs(full or .18)/24,goal-t))
        if ans=='vil': built=min(10,built+1)
        force_y+=ans in('col','vil')
        r=reach*(.6 if spread else 1); r=max(.3,r)
        ab=abroad*(.5 if ans=='vil' and built>=10 else 1)
        off={'hold':10,'col':10+45*r,'vil':10+(60*r if built>=10 else 0),'rel':10}[ans]
        if sweep and m%24 in range(6,12): w=max(0,w-40/6)
        else: w=min(wing,w+10/12)
        h=max(0,min(100,20*a+.75*w+ground+ab-off-max(0,(m-36)/12*3)))
        G=max(0,G+max(-1.5,min(2.5,h-G)))
        if G>=40: spread=True
        if G<25: spread=False
        a+=max(-.043,min(.043,b+t+.0015*G-a))
        if a>=1: return f'war {m/12:.0f}y'
        low=low+1 if G<=10 else 0
        calm=calm+1 if a<.4 else 0
        if low>=3 and m>=12: return f'won {m/12:.0f}y'+(f'*{flips}' if ai else '')
        if calm>=6: return f'calm {m/12:.0f}y'
    return f'{G:.0f} held'
ROWS=[(b,)+r for b in(.6,.75,.85) for r in((15,5,0),(30,10,0),(45,15,15))]
if __name__=='__main__':
  for sw in(False,True):
    print('sweeps',sw); print(' '*22+''.join(f'{x:>10}' for x in ['hold','relief','col.3','col.6','col1','vil.3','vil.6','vil1','ai.3','ai.6','ai1']))
    for b,w,g,ab in ROWS:
      r=[run(b,w,g,ab,.3,'hold',sw),run(b,w,g,ab,.3,'rel',sw)]+[run(b,w,g,ab,R,k,sw) for k in('col','vil') for R in(.3,.6,1)]+[run(b,w,g,ab,R,'hold',sw,years=25,ai=True) for R in(.3,.6,1)]
      print(f'{b:<6}{w:<5}{g:<5}{ab:<6}'+''.join(f'{x:>10}' for x in r))
