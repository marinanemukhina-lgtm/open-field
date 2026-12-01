"""Reproduce both synthetic examples in managed-gain.md, without dependencies.

Run with Python 3.10+: python examples/reproduce_managed_gain.py
This validates the worked calculations, not applicability to real situations.
"""
from fractions import Fraction
from math import exp, log
import json

STEPS_PER_UNIT = 1000

def interaction():
    c = Fraction(1, 6)
    flow = [c + k * x for x, k in [
        (Fraction(1, 7), Fraction(1, 10)),
        (Fraction(1, 4), Fraction(1, 10)),
        (Fraction(1, 7), Fraction(2, 5)),
        (Fraction(1, 4), Fraction(2, 5)),
    ]]
    y = [v / (1 + v) for v in flow]
    return {"exact_y": list(map(str, y)), "extra_gain": float(y[3]-y[2]-y[1]+y[0])}

def inputs(state, a):
    return (a[0] / 6 + .02 * sum(state[1:]),
            *(a[j] / 6 + .45 * state[0] for j in range(1, 6)))

def equilibrium(a):
    state = (.2,) * 6
    for _ in range(10000):
        new = tuple(q / (1 + q) for q in inputs(state, a))
        if max(abs(x-y) for x,y in zip(state, new)) < 1e-14:
            return new
        state = new
    raise ArithmeticError("equilibrium did not converge")

def velocity(state, a):
    return tuple((1-x)*q-x for x,q in zip(state, inputs(state, a)))

def step(state, a, dt):
    def shifted(v, scale):
        return tuple(x + vj * scale for x,vj in zip(state,v))
    k1 = velocity(state, a)
    k2 = velocity(shifted(k1, dt/2), a)
    k3 = velocity(shifted(k2, dt/2), a)
    k4 = velocity(shifted(k3, dt), a)
    avg = tuple((p+2*q+2*r+s)/6 for p,q,r,s in zip(k1,k2,k3,k4))
    return shifted(avg, dt)

def dlr(state):
    return exp(sum(map(log, state))/len(state))

def time_example():
    initial = (2,1,1,1,1,1)
    models = ((2.2,1,1,1,1,1),(2,1.2,1,1,1,1))
    start = equilibrium(initial)
    states = (start, start)
    baseline = dlr(start)
    dt = 1/STEPS_PER_UNIT
    switch_at = None
    gains = []
    for tick in range(1, 3*STEPS_PER_UNIT+1):
        previous = states
        states = tuple(step(s,a,dt) for s,a in zip(previous,models))
        if switch_at is None and dlr(previous[0]) < dlr(previous[1]) and dlr(states[0]) >= dlr(states[1]):
            lo, hi = 0, dt
            for _ in range(24):
                mid = (lo+hi)/2
                p, q = (step(s,a,mid) for s,a in zip(previous,models))
                if dlr(p) < dlr(q):
                    lo = mid
                else:
                    hi = mid
            switch_at = (tick-1)*dt + (lo+hi)/2
        if tick in (100, 1000, 3000):
            gains.append([100*(dlr(s)/baseline-1) for s in states])
    if switch_at is None:
        raise ArithmeticError("no ranking reversal detected")
    gains.append([100*(dlr(equilibrium(a))/baseline-1) for a in models])
    return {"switch_at":switch_at, "horizons":[.1,1,3,"equilibrium"], "gains_percent":gains}

if __name__ == "__main__":
    print(json.dumps({"interaction": interaction(), "time": time_example()}, indent=2))
