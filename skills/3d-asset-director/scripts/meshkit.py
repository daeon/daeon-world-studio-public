"""Dependency-free rigid mesh kit. Metres, Y up, +Z asset front, CCW, linear colour."""
import json, math, struct
from pathlib import Path


def vec(p, n=3):
    v = tuple(float(x) for x in p)
    if len(v) != n or not all(map(math.isfinite, v)):
        raise ValueError(f"invalid vector {v}")
    return v


def normal(a,b,c):
    x,y,z = (i-j for i,j in zip(b,a))
    u,v,w = (i-j for i,j in zip(c,a))
    n = y*w-z*v, z*u-x*w, x*v-y*u
    length = math.hypot(*n)
    if length <= 1e-15:
        raise ValueError("degenerate triangle")
    return tuple(i/length for i in n)


def loft(rings, caps=True):
    """Equal rings bottom to top. Trace each from +X toward +Z. Use convex ends for caps."""
    rings = [list(r) for r in rings]
    if len(rings)<2 or len(rings[0])<3 or len(set(map(len,rings)))!=1:
        raise ValueError("need 2+ compatible rings of 3+ vertices")
    n = len(rings[0])
    points = [p for ring in rings for p in ring]
    faces = []
    for k in range(0,len(points)-n,n):
        for i in range(n):
            a,b = k+i,k+(i+1)%n
            faces.extend([(a,a+n,b+n),(a,b+n,b)])
    if caps:
        last = len(points)-n
        for i in range(1,n-1):
            faces.extend([(0,i,i+1),(last,last+i+1,last+i)])
    return points,faces


def lathe(profile, sides=24):
    """(height,radius) pairs from base to crown, positive radii."""
    if any(r<=0 for y,r in profile):
        raise ValueError("use custom fan for a pointed tip")
    angles = [math.tau*i/sides for i in range(sides)]
    return loft([[(r*math.cos(a),y,r*math.sin(a)) for a in angles] for y,r in profile])


def box(width,height,depth):
    if min(width,height,depth)<=0:
        raise ValueError("need positive dimensions")
    return loft([[(x*width/2,y,z*depth/2) for x,z in [(1,1),(-1,1),(-1,-1),(1,-1)]]
                 for y in (0,height)])


class Asset:
    def __init__(self):
        self.nodes = []
        self.origins = {}

    def add(self,name,mesh=None,at=(0,0,0),parent=None,rgb=(.5,.5,.5),metal=0,rough=.6):
        """Parent must be added first. Omit mesh for a socket or pivot."""
        if not isinstance(name,str) or not name or name in self.origins:
            raise ValueError(f"invalid or duplicate node {name}")
        base = (0,0,0) if parent is None else self.origins[parent]
        at = vec(at)
        node = dict(name=name,parent=parent,at=at)
        if mesh is not None:
            points,faces = mesh
            points = [vec(p) for p in points]
            color = vec(rgb)
            if not all(0<=v<=1 for v in (*color,metal,rough)):
                raise ValueError("PBR factors outside [0,1]")
            positions,normals = [],[]
            for f in faces:
                if len(f)!=3 or any(type(i)!=int or not 0<=i<len(points) for i in f):
                    raise ValueError(f"bad triangle {f}")
                tri = [points[i] for i in f]
                positions.extend(tri)
                normals.extend([normal(*tri)]*3)
            if not positions:
                raise ValueError("empty mesh")
            node.update(p=positions,n=normals,rgb=color,metal=metal,rough=rough)
        self.nodes.append(node)
        self.origins[name] = tuple(a+b for a,b in zip(at,base))

    def write(self,stem,limit=None):
        vertices = [tuple(a+b for a,b in zip(self.origins[o['name']],p))
                    for o in self.nodes for p in o.get('p',[])]
        count = len(vertices)//3
        if not count or (limit is not None and count>limit):
            raise ValueError(f"{count} triangles, limit {limit}")
        bounds = [[fn(axis) for axis in zip(*vertices)] for fn in (min,max)]
        data = dict(format="rigid-1",triangles=count,bounds=bounds,nodes=self.nodes)
        binary = glb(self.nodes)
        Path(str(stem)+".json").write_text(json.dumps(data,allow_nan=False))
        Path(str(stem)+".glb").write_bytes(binary)
        return count,bounds


def glb(nodes):
    blob = bytearray()
    doc = dict(asset=dict(version="2.0"),scene=0,scenes=[dict(nodes=[])],
               nodes=[],meshes=[],accessors=[],bufferViews=[],materials=[])
    def stream(values):
        off = len(blob)
        for v in values:
            blob.extend(struct.pack("<3f",*v))
        packed = list(struct.iter_unpack("<3f",blob[off:]))
        i = len(doc['accessors'])
        doc['bufferViews'].append(dict(buffer=0,byteOffset=off,byteLength=len(blob)-off,target=34962))
        doc['accessors'].append(dict(bufferView=i,componentType=5126,count=len(values),type="VEC3",
                                   min=list(map(min,zip(*packed))),max=list(map(max,zip(*packed)))))
        return i
    ids = {}
    for i,o in enumerate(nodes):
        node = dict(name=o['name'],translation=o['at'])
        ids[o['name']] = i
        if o['parent'] is None:
            doc['scenes'][0]['nodes'].append(i)
        else:
            doc['nodes'][ids[o['parent']]].setdefault('children',[]).append(i)
        if 'p' in o:
            idx = len(doc['meshes'])
            node['mesh'] = idx
            attrs = dict(POSITION=stream(o['p']),NORMAL=stream(o['n']))
            doc['meshes'].append(dict(primitives=[dict(attributes=attrs,material=idx)]))
            doc['materials'].append(dict(name=o['name'],pbrMetallicRoughness=dict(
                baseColorFactor=[*o['rgb'],1],metallicFactor=o['metal'],roughnessFactor=o['rough'])))
        doc['nodes'].append(node)
    doc['buffers'] = [dict(byteLength=len(blob))]
    js = json.dumps(doc,allow_nan=False,separators=(',',':')).encode()
    js += b' '*(-len(js)%4)
    return (struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(blob),len(js),b'JSON')
            +js+struct.pack('<I4s',len(blob),b'BIN\x00')+blob)
