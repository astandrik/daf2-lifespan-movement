"""Regenerate the whole-record, selection and seven-record figures for D."""
import os,sys,csv,json
from fractions import Fraction as F
from pathlib import Path
os.environ.setdefault("SOURCE_DATE_EPOCH","1798390800")
os.environ.setdefault('MPLBACKEND','Agg')
import numpy as np
import matplotlib.pyplot as plt
import orx_figstyle as fs
fs.use_style()
plt.rcParams['svg.hashsalt']='daf2-unsplit-2026'
src,dst=map(Path,sys.argv[1:])
dst.mkdir(exist_ok=True,parents=True)
m=json.loads((src/'metrics.json').read_text())
blue=fs.PALETTE['blue']
red=fs.PALETTE['red']
navy='#173448'
grey='#50667b'
sea='#00665f'
grid='#dae4e8'
def axes(a):
    a.spines[['right','top']].set_visible(False)
    a.set_axisbelow(True)
    a.grid(False,axis='x')
    a.grid(True,axis='y',color=grid,lw=.55)
    a.tick_params(length=2,pad=3,labelsize=8,colors=navy)
    a.axhline(0,color=grey,lw=.8,zorder=1)
def save(f,name):
    fs.save(f,str(dst/name),formats=('pdf',))
def first():
    fig=plt.figure(figsize=(5.5,2.45))
    ax=fig.add_axes([.121,.245,.828,.702])
    axes(ax)
    for key,col,style in [('S_full',blue,'-'),('S_inject',red,'--')]:
        w=m[key]
        y1=100*w['c']/w['N']
        y2=50*(w['t']+w['v'])/w['N']
        ax.plot([0,100],[y1,y2],color=col,ls=style,lw=1.7)
        ax.plot([0,100],[y1,y2],color=col,marker='o' if style=='-' else 's',ms=3,ls='none')
    t=m['S_full']
    root=100*F(-2*t['c'],t['t']+t['v']-2*t['c'])
    ax.scatter([float(root)],[0],marker='o',color=navy,s=20,zorder=3)
    ax.plot([float(root),float(root)-8],[0,9],lw=.7,color=navy)
    ax.text(float(root)-9,8,f'{float(root):.2f}%',ha='right',va='center',fontsize=8.4,color=navy)
    ax.text(4,-16,'All controls retain equal weight',fontsize=8.5,color=blue,weight='bold')
    ax.text(41,-58,'Adverse choice of 768 controls',fontsize=8.5,color=red,weight='bold')
    ax.set_yticks([-60,-40,-20,0])
    ax.set_xticks(range(0,101,20))
    ax.set_xlabel('Weight on the mean (%)')
    ax.set_ylabel('Minimum score × 100')
    ax.set_xlim(-2,102);ax.set_ylim(-72,15)
    save(fig,'switch')
def schedule():
    rows=m['S_full']['rounds']
    v=sorted((24007*c+144489*(t+v))*100/(312985*768)for t,v,c in rows)
    fig=plt.figure(figsize=(5.5,2.38))
    ax=fig.add_axes([.132,.258,.83,.674])
    axes(ax)
    n=sum(j<0 for j in v)
    assert n==182 and len(rows)==377 and 0 not in v
    ax.fill_between(np.arange(n)+1,0,v[:n],color=red,alpha=.19)
    ax.fill_between(np.arange(n,len(rows))+1,0,v[n:],color=blue,alpha=.19)
    ax.plot(np.arange(n)+1,v[:n],color=red,lw=1.35)
    ax.plot(np.arange(n,len(rows))+1,v[n:],color=blue,lw=1.35)
    ax.text(63,.57,'182 below zero',fontsize=8.6,color=red,weight='bold')
    ax.text(245,-.82,'195 above zero',fontsize=8.6,color=blue,weight='bold')
    ax.set_xlim(-4,382);ax.set_ylim(-1.72,1.28)
    ax.set_xlabel('Round, sorted by score')
    ax.set_ylabel('Score × 100')
    ax.set_xticks([1,100,182,280,377]);ax.set_yticks([-1.5,-1,-.5,0,.5,1])
    save(fig,'rounds')

def gap():
    fig=plt.figure(figsize=(5.5,2.38))
    ax=fig.add_axes([.135,.245,.82,.685])
    axes(ax)
    left=81
    x=np.array([left,100])
    r=100*288978/312985
    ax.axvspan(1000/11,1400/15,color='#e9f0eb',zorder=0)
    ax.plot(x,(-1400+15*x)/24,c=red,ls='--',lw=1.6)
    ax.plot(x,(-1000+11*x)/24,c=blue,lw=1.6)
    ax.axvline(r,c=navy,ls=':',lw=1)
    ax.scatter([r,r],[(-1400+15*r)/24,(-1000+11*r)/24],s=15,color=[red,blue],zorder=4)
    ax.text(81.5,-2.00,'Whole links',weight='bold',color=blue,fontsize=8.5)
    ax.text(87.8,-5.88,'Split links',weight='bold',color=red,fontsize=8.5)
    ax.text(91.84,3.5,'Statzer cutoff',ha='right',color=navy,fontsize=8.2)
    ax.set_xlim(81,100);ax.set_ylim(-8.3,5.1)
    ax.set_xticks([82,85,88,91,94,97,100]);ax.set_yticks([-8,-6,-4,-2,0,2,4])
    ax.set_xlabel('Weight on the mean (%)');ax.set_ylabel('Minimum score × 100')
    save(fig,'gap')
first()
schedule()
gap()

def boundary():
    fig=plt.figure(figsize=(5.5,2.80))
    ax=fig.add_axes([.153,.222,.799,.739])
    axes(ax)
    base=256/377
    start=288978/312985
    kink=25825/26242
    w=np.sort(np.r_[np.linspace(.92,1.,200),start,kink])
    r=np.maximum((801*w-226)/(796-43*w),(754*w-226)/(796-106*w))
    ax.set_xlim(92,100.16)
    ax.set_ylim(100*base,78.4)
    ax.fill_between(100*w,100*base,100*r,where=(r>=base),color='#d4ebea',lw=0)
    ax.fill_between(100*w,np.maximum(100*r,100*base),78.4,color='#f8e7df',lw=0)
    ax.plot(100*w,100*r,color=navy,lw=1.55)
    ax.plot([100*start,100*kink,100],[100*base,4700/63,8800/115],
            marker='o',markersize=4,lw=0,color=navy,clip_on=False,zorder=4)
    ax.text(92.46,75.9,'A deficit is possible',fontsize=8.7,color='#913e20',weight='bold')
    ax.text(97.24,69.65,'Positive for every lottery',fontsize=8.1,color=sea,ha='center',weight='bold')
    ax.annotate('92.33%',(start*100,100*base),xytext=(92.27,70.94),
                arrowprops=dict(arrowstyle='-',color=grey,lw=.7),color=navy,fontsize=8)
    ax.annotate('76.52%',(100,8800/115),xytext=(99.22,77.15),ha='right',
                arrowprops=dict(arrowstyle='-',color=grey,lw=.7),color=navy,fontsize=8)
    ax.set_xticks([92,94,96,98,100])
    ax.set_yticks([68,70,72,74,76,78])
    ax.set_xlabel('Weight on the mean (%)')
    ax.set_ylabel('Control inclusion cap (%)')
    save(fig,'cap')
boundary()

def link_amount():
    w=288978/312985
    low,high=24454/24007,457027/144489
    fig=plt.figure(figsize=(5.5,2.34))
    ax=fig.add_axes([.108,.258,.859,.707])
    axes(ax)
    xs=np.array([0,low,2,3,high,4])
    ys=100*(-14+15*w+2*(1-w)*np.maximum(0,2-xs)+w*np.maximum(0,xs-3))/24
    ys[[1,4]]=0
    ax.axhline(0,color=grey,lw=.8)
    ax.fill_between(xs[1:5],ys[1:5],0,color='#f3dbcc')
    ax.plot(xs,ys,color=navy,linewidth=1.7)
    ax.plot(xs[[0,2,3,5]],ys[[0,2,3,5]],'o',color=navy,ms=4,zorder=4)
    for b,end,dy,align in [(low,1.22,1.16,'left'),(high,2.94,1.66,'right')]:
        ax.plot([b],[0],marker='o',color=red,ms=4,zorder=4)
        ax.annotate(f'{b:.3f}',(b,0),xytext=(end,dy),ha=align,fontsize=8.3,
                    color=navy,arrowprops=dict(arrowstyle='-',color=grey,lw=.7))
    ax.text(.12,2.7,'Synthetic records',fontsize=8.3,weight='bold',color=navy)
    ax.text(.12,2.14,'At the exact Statzer weight',fontsize=8.2,color=grey)
    ax.set_xticks([0,1,2,3,4])
    ax.set_yticks([-1,0,1,2,3])
    ax.set_xlim(-.05,4.07)
    ax.set_ylim(-1,3.55)
    ax.set_ylabel('Minimum score × 100')
    ax.set_xlabel('Units on the specified link (out of four)')
    save(fig,'amount')
link_amount()
