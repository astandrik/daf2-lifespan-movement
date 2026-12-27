"""Rebuild figures without external inputs or interactive plotting."""
from pathlib import Path
from fractions import Fraction as F
import json,csv,os,sys
os.environ.setdefault('MPLBACKEND','Agg')
os.environ.setdefault('SOURCE_DATE_EPOCH','1798376400')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch,Circle
import numpy as np
import orx_figstyle as fs
fs.use_style()
plt.rcParams['svg.hashsalt']='daf2-ordered-margins'
plt.rcParams['axes.labelpad']=3
ink='#173448'
slate='#455E72'
light='#dde6eb'
sea='#006A69'
blue,orange=fs.PALETTE['blue'],fs.PALETTE['red']
source=Path(sys.argv[1])
out=Path(sys.argv[2])
def read(file):
    with (source/(file+'.csv')).open() as f:
        return list(csv.DictReader(f))
def save(fig,label):
    fs.save(fig,str(out/label))
def pp(x):
    return float(F(x))*100
def balance():
    rows=read('optima')
    values={(r['study'],r['rule']):pp(r['B']) for r in rows}
    w={r['study']:pp(r['independent']) for r in read('summary')}
    fig=plt.figure(figsize=(fs.TEXT,2.32))
    ax=fig.add_axes([.235,.248,.73,.705])
    ax.set_xlim(-101,85)
    ax.set_ylim(-.65,5.42)
    ax.set_yticks([4.62,3.79,2.96,1.70,.87,.04],
                  ['Lists only','With order','Paired dates']*2)
    ax.set_xticks([-100,-75,-50,-25,0,25,50,75])
    ax.axhline(2.34,linewidth=.55,color=light,zorder=0)
    ax.axvline(0,linewidth=.95,color=slate,zorder=0)
    ax.grid(False,axis='y')
    ax.grid(axis='x',color='#e5ecee',lw=.48,zorder=0)
    for key,y,color,dot,name in [('O',4.62,blue,'o','Oswal'),('S',1.70,orange,'s','Statzer')]:
        ax.text(-.265,(y-.83+.65)/6.07,name,transform=ax.transAxes,rotation=90,ha='center',va='center',fontsize=8.8,color=ink,weight='bold')
        for mode,z in [('free',y),('order',y-.83)]:
            a,b=values[key,mode],values[key,'same']
            ax.plot([a,b],[z,z],lw=2.6,color=color,solid_capstyle='butt',zorder=3)
            ax.vlines([a,b],z-.168,z+.168,lw=1.25,color=color,zorder=4)
        row=y-1.66
        ax.scatter([values[key,'rows']],[row],color=color,s=30,marker=dot,zorder=4)
        ax.scatter([w[key]],[row],marker='D',edgecolor=slate,facecolor='white',linewidth=1.05,s=23,zorder=4)
    ax.tick_params(axis='y',length=0,pad=4,colors=ink)
    ax.tick_params(axis='x',length=2,colors=ink)
    ax.spines[['left','right','top']].set_visible(False)
    ax.set_xlabel('Wins minus losses (percentage points)',color=ink)
    save(fig,'balance')

def ladder():
    N=5
    fig=plt.figure(figsize=(fs.TEXT,2.48))
    first=None
    for j,(start,title) in enumerate([(.113,'Reverse ranks'),(.594,'One rotation')]):
        a=fig.add_axes([start,.25,.372,.615],sharey=first)
        if j==0:first=a
        a.set_xlim(.48,5.52)
        a.set_ylim(.48,5.52)
        a.set_xticks(range(1,6))
        a.set_yticks(range(1,6))
        a.set_axisbelow(True)
        a.grid(color=light,lw=.48)
        a.axvspan(.48,2.5,ymin=0,ymax=(3.5-.48)/5.04,color='#e2ecf2',zorder=-2)
        a.plot([.48,2.5,2.5],[3.5,3.5,.48],color=slate,ls='--',lw=.82,zorder=1)
        a.tick_params(length=2,pad=3)
        a.spines[['right','top']].set_visible(False)
        a.set_xlabel('Lifespan rank')
        a.set_ylabel('Movement rank' if j==0 else '')
        if j==1:a.yaxis.label.set_visible(False)
        x=np.arange(1,6)
        a.scatter(x,6-x,marker='o',s=35,facecolor='white' if j else blue,
                  edgecolor=slate if j else blue,linewidth=.83,zorder=4)
        if j==1:
            a.scatter([1,2,3,4],[4,3,2,1],marker='s',s=31,color=orange,zorder=5)
            a.scatter([5],[5],marker='D',color=sea,s=30,zorder=5)
            a.annotate('Flat column',(5,5),(3.97,4.7),fontsize=7.2,ha='right',color=sea,
                       arrowprops=dict(arrowstyle='-',color=slate,lw=.7))
        fig.text(start,.934,'AB'[j]+'    '+title,fontsize=9.1,color=ink,weight='bold')
    save(fig,'rotation')

def timing():
    data=read('limits')
    time={(x['study'],x['rule']):float(F(x['hours'])) for x in data}
    fig=plt.figure(figsize=(fs.TEXT,2.56))
    a=fig.add_axes([.36,.222,.612,.745])
    a.set_xlim(-1,70)
    a.set_ylim(-.65,6.62)
    a.set_xticks([0,12,24,36,48,60])
    a.set_axisbelow(True)
    a.grid(axis='x',color=light,lw=.6)
    tags=[('O','free','O   Lists only'),('O','order','O   With order'),('O','plate','O   With plates'),
          ('O','rows','O   Paired dates'),('S','same','S    With order'),('S','rows','S    Paired dates'),
          ('SVhi','same','S    Missing V filled')]
    a.set_yticks(list(range(6,-1,-1)),[t[2] for t in tags])
    a.axhline(2.51,color=light,lw=.7)
    for row,(study,mode,_) in zip(range(6,-1,-1),tags):
        color=blue if study=='O' else orange
        val=time[study,mode]
        a.plot([0,val],[row,row],color=color,linewidth=1.6)
        a.scatter([val],[row],marker='o' if study=='O' else 's',s=21,color=color,zorder=4)
        a.text(val+2.0,row,f'{val:.1f}',va='center',fontsize=8,color=ink)
    a.set_xlabel('Error per date at the sign change (hours)')
    a.spines[['left','right','top']].set_visible(False)
    a.tick_params(axis='y',length=0,pad=4,colors=ink)
    save(fig,'timing')

def witness():
    fig=plt.figure(figsize=(fs.TEXT,2.18))
    ax=fig.add_axes([0,0,1,1]);ax.set_axis_off()
    ax.set_xlim(0,550);ax.set_ylim(0,218)
    def txt(x,y,s,color=ink,size=8.5,bold=False):
        ax.text(x,y,s,fontsize=size,va='center',ha='center',color=color,weight='bold' if bold else 'normal')
    def arc(x,y,xx,yy,color=slate,width=1.,ls='-'):
        ax.add_patch(FancyArrowPatch((x,y),(xx,yy),arrowstyle='-|>',mutation_scale=8,
                     linewidth=width,color=color,linestyle=ls,shrinkA=7,shrinkB=7,zorder=1))
    loc=[58,194,330,466]
    txt(60,198,'Block mass',ink,8.6,True)
    for idx,x in enumerate(loc):
        ax.add_patch(Circle((x,139),6,facecolor=ink,zorder=3))
        if idx==0:
            arc(x,185,x,139)
        else:
            txt(x,164,f'Date {4-idx}',ink,8.8,True)
            if idx>1:txt(x-68,159,['','',r'$[1/3,\,1]$',r'$[0,\,2/3]$'][idx],slate,8.4)
            arc(loc[idx-1],139,x,139)
    txt(126,160,'1',slate)
    for x,y,xx,amount,tag,col in [
        (194,139,194,'2/3','T',blue),(330,139,289,'1/3','T',blue),
        (330,139,371,'1/3','V',orange),(466,139,466,'2/3','V',orange)]:
        arc(x,y,xx,63,col,1.3)
        ax.add_patch(Circle((xx,63),5.7,facecolor=col,zorder=3))
        txt(xx,41,tag,col,8.5,True)
        txt(xx+(-16 if xx<x else 17),94,amount,col,8.4)
    txt(272,199,'Prefix capacities',slate,8.6,True)
    txt(326,17,'Selected dates route to the same endpoint in the other arm',ink,8.5)
    save(fig,'prefix')


def mixture():
    curves=read('path')
    sw=json.loads((source/'switch.json').read_text())
    fig=plt.figure(figsize=(fs.TEXT,2.53))
    ax=fig.add_axes([.119,.247,.825,.668])
    for tag,col,dot in [('O',blue,'o'),('S',orange,'s')]:
        h=[z for z in curves if z['study']==tag]
        xs=[0]+[float(F(row['right'])) for row in h]
        ys=[pp(h[0]['vleft'])]+[pp(r['vright']) for r in h]
        a=sw[tag]
        ax.plot([0,1],[pp(a['free_low']),pp(a['free_mean'])],color=col,ls='--',lw=1.2)
        ax.plot(xs,ys,color=col,marker=dot,lw=1.7,ms=3.5)
    ax.set_xlim(-.02,1.016)
    ax.set_ylim(-100,73)
    ax.set_xticks([0,.2,.4,.6,.8,1.])
    ax.set_yticks([-80,-40,0,40])
    ax.set_axisbelow(True)
    ax.grid(axis='y',lw=.5,color=light)
    ax.grid(False,axis='x')
    ax.axhline(0,color=slate,linewidth=.78)
    ax.set_xlabel('Weight on the mean')
    ax.set_ylabel('Minimum score × 100')
    ax.spines[['right','top']].set_visible(False)
    ax.text(.015,58,'Oswal',weight='bold',color=blue,fontsize=8.1)
    ax.text(.01,-16,'Statzer',weight='bold',color=orange,fontsize=8.1)
    for key,xy,style in [('linked',(.55,-58),'o'),('free_root',(.79,-78),'s')]:
        t=sw['S'][key]
        z=float(F(t['root'] if key=='linked' else t))
        ax.scatter([z],[0],s=16,marker=style,color=ink,zorder=4)
        ax.plot([xy[0]+.07,z],[xy[1]+6,0],lw=.7,color=ink,zorder=3)
        ax.text(*xy,f'{z:.3f}',color=ink,fontsize=8.1,va='center')
    ax.plot([],[],color=ink,lw=1.6,label='Paired dates')
    ax.plot([],[],color=ink,lw=1.1,ls='--',label='Lists only')
    ax.legend(frameon=False,ncol=2,loc='lower center',bbox_to_anchor=(.56,1.012),borderaxespad=0,fontsize=8)
    save(fig,'mixture')

if __name__=='__main__':
    out.mkdir(exist_ok=True,parents=True)
    balance()
    ladder()
    timing()
    witness()
    mixture()
