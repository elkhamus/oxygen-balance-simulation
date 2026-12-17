import numpy as np
import pytest
from model import Case, CASES, exact, simulate, minimum, exposure, monte_carlo, saturation

@pytest.mark.parametrize("p", [*CASES.values(),Case(kr=.23),Case(kr=.230000001)])
def test_agreement(p):
    df=simulate(p)
    assert df.error.max()<1e-7
    assert abs(df.L-df.L_RK).max()<1e-7
    assert df.DO.iloc[0]==pytest.approx(p.oxygen)
    assert (np.diff(df.L)<=0).all()
    c,t,x=minimum(p)
    assert abs(c-df.DO.min())<1e-4
    assert x==pytest.approx(t*86.4*p.speed)

def test_equal_rates():
    p=Case(kr=.23)
    cs=saturation(20)
    assert exact(p,2)[1]==pytest.approx(cs-(cs-p.oxygen+.23*p.load*2)*np.exp(-.46))

def test_window_edges():
    assert minimum(Case(load=0))[1]==0
    assert minimum(Case(days=.5))[1]==.5
    assert exposure(Case())[2]==0
    p=Case(load=24)
    a,b,d=exposure(p)
    assert np.allclose(exact(p,[a,b])[1],5)
    assert d==pytest.approx(6.32416424)
    assert exposure(Case(oxygen=3,days=.1))[2]==.1

def test_reproducible():
    assert monte_carlo(25).equals(monte_carlo(25))

@pytest.mark.parametrize('args',[dict(load=-1),dict(kr=0),dict(temp=45),dict(speed=np.nan)])
def test_invalid(args):
    with pytest.raises(ValueError):
        Case(**args)
