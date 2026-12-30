"""Portable triangle generators. Right-handed, outward CCW, metres. No dependencies."""
from itertools import product
from math import cos, sin, tau, hypot, isfinite
from meshkit import loft, vec


def sub(a,b):
    return tuple(x-y for x,y in zip(a,b))


def add(a,b):
    return tuple(x+y for x,y in zip(a,b))


def mul(a,k):
    return tuple(x*k for x in a)


def dot(a,b):
    return sum(x*y for x,y in zip(a,b))


def unit(v):
    n = hypot(*v)
    if n < 1e-11:
        raise ValueError("zero direction or folded path")
    return mul(v,1/n)


def cross(a,b):
    x,y,z = a
    u,v,w = b
    return y*w-z*v,z*u-x*w,x*v-y*u


def spline(points,steps=6):
    """Interpolate open Catmull-Rom controls. Optionally include radius as fourth component."""
    if len(points)<2 or steps<1 or len({len(p) for p in points})!=1:
        raise ValueError("incompatible control points")
    p = [points[0],*points,points[-1]]
    out = []
    for a,b,c,d in zip(p,p[1:],p[2:],p[3:]):
        for j in range(steps):
            t = j/steps
            out.append(tuple(.5*(2*y+(-x+z)*t+(2*x-5*y+4*z-w)*t*t+
                                (-x+3*y-3*z+w)*t**3) for x,y,z,w in zip(a,b,c,d)))
    return out+[tuple(points[-1])]


def sweep(path,sides=12,steps=1,caps=True):
    """Tube with transported frames. Pass [x,y,z,r] controls. Avoid tight self-crossings."""
    p = spline([vec(c,4) for c in path],steps)
    rings = []
    if sides<3:
        raise ValueError("need 3+ sides")
    for i,(x,y,z,r) in enumerate(p):
        if r<=0:
            raise ValueError("nonpositive interpolated radius")
        t = unit(sub(p[min(i+1,len(p)-1)][:3],p[max(i-1,0)][:3]))
        if not i:
            u = min([(1,0,0),(0,1,0),(0,0,1)],key=lambda axis:abs(dot(t,axis)))
        else:
            # Rotate the previous frame by the shortest tangent rotation.
            k = cross(prev,t)
            if dot(prev,t)<-.999999:
                raise ValueError("reversed tangent")
            u = add(add(u,cross(k,u)),mul(cross(k,cross(k,u)),1/(1+dot(prev,t))))
        u = unit(sub(u,mul(t,dot(t,u))))
        v = cross(u,t)
        prev = t
        rings.append([add((x,y,z),add(mul(u,r*cos(tau*j/sides)),mul(v,r*sin(tau*j/sides))))
                      for j in range(sides)])
    return loft(rings,caps)


def subdivide(mesh,levels=1,project=None):
    """Shared edge 1:4 subdivision. Optionally project all points onto a curved surface."""
    points,faces = map(list,mesh)
    if levels<0 or len(faces)*4**min(levels,16)>2000000:
        raise ValueError("subdivision budget")
    for _ in range(levels):
        cache,refined = {},[]
        def mid(i,j):
            k = min(i,j),max(i,j)
            if k not in cache:
                cache[k] = len(points)
                points.append(mul(add(points[i],points[j]),.5))
            return cache[k]
        for a,b,c in faces:
            x,y,z = mid(a,b),mid(b,c),mid(c,a)
            refined.extend([(a,x,z),(x,b,y),(z,y,c),(x,y,z)])
        faces = refined
        if project:
            points = [vec(project(p)) for p in points]
    return points,faces


def field(spec):
    """Compile a small constructive solid geometry tree to a signed field, inside negative."""
    op = spec['op']
    if op in ('union','intersection','subtract','blend'):
        a,b = field(spec['a']),field(spec['b'])
        if op=='union':
            return lambda p:min(a(p),b(p))
        if op=='intersection':
            return lambda p:max(a(p),b(p))
        if op=='subtract':
            return lambda p:max(a(p),-b(p))
        k = float(spec['radius'])
        if k<=0:
            raise ValueError("blend radius")
        def blend(p):
            x,y = a(p),b(p)
            return min(x,y)-max(0,k-abs(x-y))**2/(4*k)
        return blend
    center = vec(spec.get('center',[0,0,0]))
    if op=='sphere' and spec['radius']>0:
        return lambda p:hypot(*sub(p,center))-spec['radius']
    if op=='box':
        half = vec(spec['half'])
        if min(half)<=0:
            raise ValueError("box half extents")
        def box(p):
            q = sub(tuple(map(abs,sub(p,center))),half)
            return hypot(*(max(0,x) for x in q))+min(max(q),0)
        return box
    raise ValueError("unknown field or invalid radius")


def implicit(fn,low,high,n=20):
    """March six consistent tetrahedra per voxel. Require margin around a closed solid."""
    low,high = vec(low),vec(high)
    if not 3<=n<=72 or min(sub(high,low))<=0:
        raise ValueError("need ordered bounds and 3..72 cells per axis")
    step = mul(sub(high,low),1/n)
    points,values,verts,faces,edges = [],[],[],[],{}
    for ijk in product(range(n+1),repeat=3):
        p = tuple(a+b*i for a,b,i in zip(low,step,ijk))
        d = fn(p)
        if not isfinite(d) or ((0 in ijk or n in ijk) and d<=0):
            raise ValueError("field nonfinite or touching sampling bounds")
        points.append(p)
        epsilon = min(step)*1e-5
        values.append(d if abs(d)>epsilon else epsilon)
    def vertex(i,j):
        key = min(i,j),max(i,j)
        if key not in edges:
            t = values[i]/(values[i]-values[j])
            edges[key] = len(verts)
            verts.append(add(points[i],mul(sub(points[j],points[i]),t)))
        return edges[key]
    m = n+1
    corners = [0,m*m,m*m+m,m,1,m*m+1,m*m+m+1,m+1]
    for x,y,z in product(range(n),repeat=3):
        base = (x*m+y)*m+z
        ids = [base+i for i in corners]
        if all(values[i]>0 for i in ids) or all(values[i]<0 for i in ids):
            continue
        for a,b in [(1,2),(2,3),(3,7),(7,4),(4,5),(5,1)]:
            cell = [ids[i] for i in (0,a,b,6)]
            inside = [i for i in cell if values[i]<0]
            outside = [i for i in cell if values[i]>0]
            if not inside or not outside:
                continue
            cuts = [vertex(i,j) for i in inside for j in outside]
            if len(cuts)==4:
                cuts[2],cuts[3] = cuts[3],cuts[2]
            for k in range(1,len(cuts)-1):
                i,j,l = cuts[0],cuts[k],cuts[k+1]
                normal = cross(sub(verts[j],verts[i]),sub(verts[l],verts[i]))
                outward = sub(points[outside[0]],points[inside[0]])
                faces.append((i,j,l) if dot(normal,outward)>0 else (i,l,j))
    if not faces:
        raise ValueError("empty field, check grid spacing")
    return verts,faces
