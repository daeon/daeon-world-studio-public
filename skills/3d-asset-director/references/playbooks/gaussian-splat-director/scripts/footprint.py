"""Estimate pre-clip area and supplied buffer bytes. JSON via stdin."""
import json, math, sys

def integer(x, lo=0):
    if type(x) is not int or x < lo:
        raise ValueError('invalid integer')
    return x

def estimate(data):
    w,h=data['viewport']
    pixels=integer(w,1)*integer(h,1)
    capacity=integer(data['capacity'])
    stride=integer(data['stride'],1)
    count=area=0
    for group in data['groups']:
        n=integer(group['n'])
        x,y=group['u']
        z,t=group['v']
        if not all(type(a) in (int,float) and math.isfinite(a) for a in (x,y,z,t)):
            raise ValueError('non-finite axes')
        count+=n
        area+=4*n*abs(x*t-y*z)
    if count>capacity:
        raise ValueError('more drawn than allocated')
    return dict(records=count,preclip_screens=area/pixels,capacity_bytes=capacity*stride,
                supplied_bytes=capacity*stride+sum(integer(x) for x in data.get('extra_bytes',[])))

if __name__=='__main__':
    print(json.dumps(estimate(json.load(sys.stdin)),allow_nan=False))
