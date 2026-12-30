"""Report matched motion differences. No implicit pass threshold."""
import json, math, sys

def compare(data):
    a,b=data['a'],data['b']
    if len(a)!=len(b) or len(a)<2 or a[0]!=b[0]:
        raise ValueError('match initial conditions and lengths')
    peaks=[0,0,0]
    last=-math.inf
    for x,y in zip(a,b):
        for row in (x,y):
            if len(row)!=4 or not all(type(k) in (float,int) and math.isfinite(k) for k in row):
                raise ValueError('expected finite t, height, speed, reserve')
            if min(row[2:])<0:
                raise ValueError('negative speed or reserve')
        if x[0]!=y[0] or x[0]<=last:
            raise ValueError('timestamps must match and increase')
        last=x[0]
        dh,dv,dr=(x[i]-y[i] for i in (1,2,3))
        peaks=[max(p,abs(d)) for p,d in zip(peaks,(dh,dv,dr))]
    return dict(samples=len(a),height_m=dh,speed_mps=dv,reserve_Jkg=dr,
                mechanical_Jkg=9.81*dh+0.5*dv*(x[2]+y[2]),
                max_abs=dict(height_m=peaks[0],speed_mps=peaks[1],reserve_Jkg=peaks[2]))

if __name__=='__main__':
    print(json.dumps(compare(json.load(sys.stdin)),allow_nan=False))
