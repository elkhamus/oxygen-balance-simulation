"""Hesabatdakı rəqəmləri, cədvəlləri və elmi qrafikləri yenidən yarat."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from matplotlib.colors import LinearSegmentedColormap
from model import (np,pd,Case,CASES,simulate,minimum,exposure,monte_carlo,
                   sensitivity,exact,brentq,saturation)
out=Path('results')
out.mkdir(exist_ok=True)
colors=['#007d78','#195594','#c34322','#9b4c97','#75942b']
ink='#15384b'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':12,'text.color':ink,
  'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#a6bdc5',
  'axes.labelcolor':ink,'xtick.color':ink,'ytick.color':ink,'axes.labelpad':8,
  'lines.linewidth':2.8,'legend.frameon':False,'savefig.dpi':175})
def start(y='DO, mq/L',x='Zaman, gün'):
    f,ax=plt.subplots(figsize=(9.2,5.1),layout='constrained')
    ax.set(xlabel=x,ylabel=y)
    ax.grid(axis='y',color='#dce6ec')
    ax.set_axisbelow(True)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x,_:f'{x:g}'.replace('.',',')))
    return ax
def save(name):
    plt.savefig(out/(name+'.png'),bbox_inches='tight',pad_inches=.12)
    plt.close()
def limit(ax):
    ax.axhline(5,ls='--',lw=1.5,color='#79582d')
    ax.text(9.95,5.09,'5 mq/L',ha='right',va='bottom',color='#79582d',fontsize=10)
def draw():
    A=simulate(Case())
    mc=monte_carlo()
    mc.to_csv(out/'mc.csv',index=False)
    s=sensitivity()
    s.to_csv(out/'sensitivity.csv',index=False)
    summary=[]
    ax=start()
    for i,(name,p) in enumerate(CASES.items()):
        df=simulate(p)
        df.to_csv(out/f'case{i+1}.csv',index=False)
        c,t,x=minimum(p)
        summary.append([name,p.load,p.temp,c,t,x,*exposure(p),df.error.max()])
        ax.plot(df.day,df.DO,label=name,c=colors[i],ls='--' if i==4 else '-')
        ax.scatter(t,c,s=40,c=colors[i],zorder=4)
    limit(ax)
    ax.set(xlim=(0,10),ylim=(2,9.3))
    ax.legend(loc='upper center',ncol=3,fontsize=10.5)
    save('cases')
    summary=pd.DataFrame(summary,columns='case load T DO_min day km start end duration max_error'.split())
    summary.to_csv(out/'summary.csv',index=False)
    print(summary.to_string(index=False))
    print('Monte-Karlo',int((mc.DO_min<5).sum()),'/',len(mc))
    c,t,x=minimum(Case())
    ax=start('Konsentrasiya, mq/L')
    for col,lab,color in [('L','Qalan tələbat, L',colors[2]),('DO','Həll olmuş oksigen, DO',colors[1]),('D','Defisit, D',colors[0])]:
        ax.plot(A.day,A[col],label=lab,color=color)
    ax.set(xlim=(0,10),ylim=(0,15))
    ax.legend()
    save('base')
    ax=start('Oksigen axını, mq/(L·gün)')
    ax.plot(A.day,A.consumption,c=colors[2],label='Biokimyəvi sərf')
    ax.plot(A.day,A.reaeration,c=colors[0],label='Atmosferdən daxilolma')
    ax.scatter(t,exact(Case(),t)[0]*.23,c=ink,zorder=4)
    ax.axvline(t,c=ink,ls=':',lw=1.4)
    ax.text(t+.18,2.55,'Tarazlıq anı\n2,552 gün')
    ax.set(xlim=(0,10),ylim=(0,3.5))
    ax.legend()
    save('rates')
    ax=start()
    for i in (1,3):
        name=list(CASES)[i]
        p=CASES[name]
        df=simulate(p)
        ax.plot(df.day,df.DO,c=colors[i],label=f'{p.temp:.0f} °C')
        ax.fill_between(df.day,df.DO,5,where=df.DO<5,color='#f4d4dd',alpha=.8)
    limit(ax)
    ax.set(xlim=(0,10),ylim=(3,8.5))
    ax.legend(loc='upper center',ncol=2)
    save('summer')
    ax=start(x='Qarışma nöqtəsindən məsafə, km')
    for i in (2,4):
        name=list(CASES)[i]
        df=simulate(CASES[name])
        ax.plot(df.km,df.DO,c=colors[i],label=name)
        ax.fill_between(df.km,df.DO,5,where=df.DO<5,color='#ffe2d6')
    ax.axhline(5,c=ink,ls='--',lw=1.3)
    ax.set(xlim=(0,216),ylim=(2,9.7))
    ax.legend(loc='upper center',ncol=2)
    save('treatment')
    ax=start('Sınaqların sayı','Minimum DO, mq/L')
    ax.hist(mc.DO_min,bins=36,color=colors[0],edgecolor='white')
    ax.axvline(5,c=colors[2],ls='--')
    ax.text(3.1,ax.get_ylim()[1]*.84,'2 369 sınaqda\nDO < 5 mq/L',color=colors[2])
    save('hist')
    ax=start('','Minimum DO fərqi, mq/L')
    labels=['L₀','DO₀','k₁','k₂','Sürət','Temperatur']
    y=np.arange(len(labels))
    for i,txt in enumerate(['Azalma','Artım']):
        ax.barh(y+.34*(i-.5),s.change.to_numpy()[i::2],height=.32,color=colors[i+1],label=txt)
    ax.set_yticks(y,labels)
    ax.axvline(0,c=ink,lw=1)
    ax.invert_yaxis()
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x,_:f'{x:g}'.replace('.',',')))
    ax.legend(ncol=2,bbox_to_anchor=(.5,1),loc='lower center')
    save('sens')
    f=plt.figure(figsize=(9.2,5.7))
    ax=f.add_subplot(projection='3d')
    X,Y=np.meshgrid(np.linspace(0,10,101),np.linspace(10,30,41))
    Z=np.array([exact(Case(temp=v),X[0])[1] for v in Y[:,0]])
    surf=ax.plot_surface(X,Y,Z,cmap='viridis',linewidth=0,antialiased=True)
    ax.set(xlabel='Gün',ylabel='T, °C',zlabel='DO, mq/L')
    ax.set_box_aspect([1.8,1,1])
    ax.view_init(27,-128)
    f.colorbar(surf,ax=ax,shrink=.67,pad=.11,label='DO, mq/L')
    save('surface')
    ax=start('Minimum DO, mq/L','Başlanğıc tələbat L₀, mq/L')
    loads=np.linspace(2,25,151)
    for j,T in enumerate([20,28]):
        fun=lambda l:minimum(Case(load=l,temp=T))[0]
        root=brentq(lambda l:fun(l)-5,0,30)
        ax.plot(loads,[fun(l) for l in loads],label=f'{T} °C',c=colors[j+1])
        ax.scatter(root,5,c=colors[j+1],s=55,zorder=4)
        ax.text(root+.22,5.22,f'{root:.2f}'.replace('.',','),c=colors[j+1])
    ax.axhline(5,c=ink,ls=':',lw=1.4)
    ax.set(xlim=(2,25),ylim=(0,8))
    ax.legend()
    save('limit')
if __name__=='__main__':
    draw()
