"""Start with python -m streamlit run app.py"""
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from dataclasses import replace
from model import Case, CASES, simulate, minimum, exposure, exact, sensitivity, monte_carlo

st.set_page_config(page_title="Oksigen balansı",layout="wide")
st.title("Çayda oksigen balansı")
st.caption("Streeter–Phelps modeli. Şərti şirin su ssenariləri. Elxan Mustafayev, M416a5. Müəllim — Əbilova Ülviyyə.")
name=st.sidebar.selectbox("Başlanğıc ssenarisi",list(CASES),index=1)
base=CASES[name]
values={}
for key,label,lo,hi,step in [
    ('load','Tam BOD, mq/L',0.,32.,.5),('oxygen','İlkin DO, mq/L',1.,12.,.1),
    ('temp','Temperatur, °C',5.,32.,1.),('kd','k₁ (20 °C), gün⁻¹',.05,.5,.01),
    ('kr','k₂ (20 °C), gün⁻¹',.1,1.,.01), ('speed','Sürət, m/s',.05,.8,.01),
    ('days','Müddət, gün',1.,20.,1.)]:
    values[key]=st.sidebar.slider(label,lo,hi,getattr(base,key),step,key=name+key)
p=Case(**values)
cut=st.sidebar.slider('Müqayisə həddi, mq/L',2.,8.,5.,.1)
df=simulate(p)
c,t,x=minimum(p)
a,b,duration=exposure(p,cut)
if c<0:
    st.error("Model mənfi DO verir. Aerob modelin tətbiq sahəsi aşılır. Sıfırdan sonrakı hissə fiziki proqnoz sayıla bilməz.")
cols=st.columns(4)
for col,title,v in zip(cols,['Minimum DO, mq/L','Vaxt, gün','Məsafə, km','Həddən aşağı, gün'],[c,t,x,duration]):
    col.metric(title,f'{v:.3f}')
if t in (0,p.days): st.info('Minimum seçilən intervalın sərhədindədir.')
if duration: st.write(f'Seçilmiş intervalda DO {a:.3f}–{b:.3f} günlər arasında həddən aşağıdır.')
tabs=st.tabs(['Dinamika','Beş sabit ssenari','Həssaslıq','Monte-Karlo','3D səth','Hesablama'])
with tabs[0]:
    axis=st.radio("Üfüqi ox",["Gün","Kilometr"],horizontal=True)
    key='day' if axis=='Gün' else 'km'
    fig=px.line(df,x=key,y=['DO','L','D'],labels={'value':'mq/L',key:axis,'variable':'Göstərici'})
    fig.add_hline(y=cut,line_dash="dot")
    fig.add_scatter(x=[t if axis=='Gün' else x],y=[c],mode="markers",name="Minimum")
    st.plotly_chart(fig)
    st.caption("L qalan tam biokimyəvi oksigen tələbatını, D isə oksigen defisitini göstərir.")
    st.download_button("CSV yüklə",df.to_csv(index=False).encode("utf-8-sig"),"balans.csv")
with tabs[1]:
    fig=go.Figure()
    for title,q in CASES.items():
        data=simulate(q)
        fig.add_scatter(x=data.day,y=data.DO,mode="lines",name=title)
    fig.add_hline(y=cut,line_dash="dot")
    fig.update_layout(xaxis_title="Gün",yaxis_title="DO, mq/L")
    st.plotly_chart(fig)
    st.caption("Müqayisədə hesabatın ilkin beş ssenarisi sabit qalır.")
with tabs[2]:
    st.write("Cari parametrlər ayrı-ayrılıqda ±10%, temperatur ±2 °C dəyişir.")
    sens=sensitivity(p)
    sens['variant']=sens.parameter+' = '+sens.value.round(4).astype(str)
    st.plotly_chart(px.bar(sens,x='change',y='variant',orientation='h',labels={'change':'Minimum DO fərqi, mq/L','variant':'Parametr'}))
    st.dataframe(sens)
with tabs[3]:
    st.write("II ssenari üçün sabit diapazonlar. L₀, k₁ və k₂ ±20%, DO₀ ±0,5 mq/L, T ±2 °C. Müstəqil bərabər paylanmalar.")
    count=st.select_slider("Təkrar sayı",[500,1000,5000,10000],value=5000)
    @st.cache_data
    def trials(n):
        return monte_carlo(n)
    mc=trials(count)
    st.metric("Həddən aşağı düşən sınaqlar",f"{(mc.DO_min<cut).mean():.2%}")
    st.plotly_chart(px.histogram(mc,x='DO_min',nbins=40,labels={'DO_min':'Minimum DO, mq/L'}))
    st.download_button("Sınaqları yüklə",mc.to_csv(index=False),"mc.csv")
with tabs[4]:
    times=np.linspace(0,p.days,101)
    temps=np.arange(10,31)
    z=np.array([exact(replace(p,temp=float(v)),times)[1] for v in temps])
    if z.min()<0: st.warning('Mənfi DO olan səth hissələri aerob modelin hüdudlarından kənardadır.')
    surface=go.Figure(go.Surface(x=times,y=temps,z=z,colorscale="Viridis"))
    surface.update_layout(scene=dict(xaxis_title="Gün",yaxis_title="T, °C",zaxis_title="DO, mq/L"),height=580)
    st.plotly_chart(surface)
with tabs[5]:
    st.write(f"RK45 və analitik DO arasında maksimal mütləq fərq {df.error.max():.3e} mq/L.")
    st.dataframe(df)
