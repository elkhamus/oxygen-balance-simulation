"""Şirin su üçün Streeter–Phelps modeli. Zaman gün, konsentrasiya mq/L ilədir."""
from dataclasses import dataclass, replace
import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

@dataclass(frozen=True)
class Case:
    load: float = 14.0   # qarışmadan sonra qalan tam karbon tələbatı
    oxygen: float = 7.5
    temp: float = 20.0
    kd: float = 0.23      # 20 °C-də, təbii eksponent
    kr: float = 0.45
    speed: float = 0.25
    days: float = 10.0

    def __post_init__(self):
        if not all(np.isfinite(v) for v in vars(self).values()):
            raise ValueError("Bütün parametrlər sonlu olmalıdır.")
        if min(self.load, self.oxygen) < 0 or not 0 <= self.temp <= 35:
            raise ValueError("Konsentrasiyaları və temperaturu yoxlayın.")
        if min(self.kd, self.kr, self.speed, self.days) <= 0:
            raise ValueError("Sürət, əmsallar və müddət müsbət olmalıdır.")

    @property
    def rates(self):
        return self.kd*1.047**(self.temp-20), self.kr*1.024**(self.temp-20)

CASES = {"I. Aşağı yük": Case(load=5), "II. Orta yük": Case(),
         "III. Yüksək yük": Case(load=24), "IV. Yay": Case(temp=28),
         "V. Təmizləmədən sonra": Case(load=6)}

def saturation(t):
    return 14.652 - 0.41022*t + 0.007991*t**2 - 0.000077774*t**3

def exact(p, t):
    """expm1 yaxın əmsallarda dəqiqlik itkisini azaldır."""
    a, b = p.rates
    t = np.asarray(t)
    cs = saturation(p.temp)
    load = p.load*np.exp(-a*t)
    gap = abs(b-a)
    factor = t if gap == 0 else -np.expm1(-gap*t)/gap
    deficit = (cs-p.oxygen)*np.exp(-b*t) + a*p.load*np.exp(-min(a,b)*t)*factor
    return load, cs-deficit

def simulate(p, n=1001, rtol=1e-9):
    """RK45 üsulunu analitik həll ilə eyni çıxış nöqtələrində müqayisə et."""
    t = np.linspace(0, p.days, n)
    a, b = p.rates
    cs = saturation(p.temp)

    def rhs(t, y):
        L, D = y
        return -a*L, a*L-b*D

    sol = solve_ivp(rhs, (0, p.days), [p.load, cs-p.oxygen],
                    method="RK45", t_eval=t, rtol=rtol, atol=rtol/100)
    if not sol.success:
        raise RuntimeError(sol.message)
    L, C = exact(p, t)
    return pd.DataFrame(dict(day=t, km=86.4*p.speed*t, L=L, DO=C,
                             D=cs-C, L_RK=sol.y[0], DO_RK=cs-sol.y[1],
                             error=np.abs(C-(cs-sol.y[1])),
                             consumption=a*L, reaeration=b*(cs-C)))

def minimum(p):
    """Müsbət yük üçün DO törəməsi ən çox bir dəfə işarə dəyişir."""
    a,b = p.rates
    def slope(t):
        L,C = exact(p,t)
        return b*(saturation(p.temp)-C)-a*L
    if slope(0) >= 0:
        t = 0.
    elif slope(p.days) <= 0:
        t = p.days
    else:
        t = brentq(slope,0,p.days)
    return float(exact(p,t)[1]), t, 86.4*p.speed*t

def exposure(p, threshold=5.0):
    """Həddən aşağı interval və müddət, müşahidə pəncərəsi ilə məhduddur."""
    c,t,_ = minimum(p)
    f = lambda x: exact(p,x)[1]-threshold
    if c >= threshold:
        return None,None,0.
    start = 0. if f(0)<=0 else brentq(f,0,t)
    end = p.days if f(p.days)<=0 else brentq(f,t,p.days)
    return start,end,end-start

def sensitivity(p=Case()):
    rows=[]
    for name in ('load','oxygen','kd','kr','speed','temp'):
        value = getattr(p,name)
        delta = 2. if name=='temp' else value*.1
        for sign in (-1,1):
            v=value+sign*delta
            if name=='temp' and not 0<=v<=35:
                continue
            c,t,x = minimum(replace(p,**{name:v}))
            rows.append([name,v,c,c-minimum(p)[0],t,x])
    return pd.DataFrame(rows,columns=['parameter','value','DO_min','change','day','km'])

def monte_carlo(n=5000, seed=2026):
    """II ssenari ətrafında müstəqil bərabər paylanmalar."""
    rng=np.random.default_rng(seed)
    ranges=[(11.2,16.8),(7,8),(18,22),(.184,.276),(.36,.54)]
    samples=np.column_stack([rng.uniform(lo,hi,n) for lo,hi in ranges])
    results=[minimum(Case(*v)) for v in samples]
    return pd.DataFrame(np.column_stack((samples,results)),
                        columns=['load','oxygen','temp','kd','kr','DO_min','day','km'])
