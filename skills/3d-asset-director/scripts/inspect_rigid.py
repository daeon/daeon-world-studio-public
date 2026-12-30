"""Check meshkit GLB files after float32 packing. Not a general glTF validator."""
import argparse,json,math,struct
from pathlib import Path
from meshkit import normal,vec


def check(ok,message):
    if not ok:
        raise ValueError(message)


def read(path,collect=None):
    raw = Path(path).read_bytes()
    magic,version,size,length,kind = struct.unpack_from('<4sIII4s',raw)
    check((magic,version,size,kind)==(b'glTF',2,len(raw),b'JSON'),'invalid GLB')
    doc = json.loads(raw[20:20+length])
    size,kind = struct.unpack_from('<I4s',raw,20+length)
    blob = memoryview(raw)[28+length:]
    check(kind==b'BIN\0' and size==len(blob)==doc['buffers'][0]['byteLength'],'binary size mismatch')
    def stream(index):
        a = doc['accessors'][index]
        v = doc['bufferViews'][a['bufferView']]
        check(a['componentType']==5126 and a['type']=='VEC3' and not a.get('byteOffset')
              and 'byteStride' not in v and a['count']*12==v['byteLength'],'unexpected stream')
        off = v.get('byteOffset',0)
        data = [vec(p) for p in struct.iter_unpack('<3f',blob[off:off+v['byteLength']])]
        check(len(data)==a['count'] and a['min']==list(map(min,zip(*data)))
              and a['max']==list(map(max,zip(*data))),'bad accessor bounds')
        return data
    vertices,seen,anchors,parts = [],set(),{},{}
    def visit(i,origin,parent):
        node = doc['nodes'][i]
        name = node['name']
        check(i not in seen and name not in anchors,'duplicate node')
        check(not {'matrix','rotation','scale','skin'}.intersection(node),'only meshkit translations supported')
        seen.add(i)
        world = tuple(x+y for x,y in zip(origin,vec(node['translation'])))
        anchors[name] = dict(parent=parent,position=world)
        if 'mesh' in node:
            prim, = doc['meshes'][node['mesh']]['primitives']
            check('indices' not in prim and prim.get('mode',4)==4,'expected expanded triangles')
            p,n = [stream(prim['attributes'][k]) for k in ('POSITION','NORMAL')]
            check(len(p)==len(n) and len(p)%3==0,'incomplete triangles')
            for j in range(0,len(p),3):
                face = normal(*p[j:j+3])
                check(all(math.dist(face,v)<.001 for v in n[j:j+3]),f'{name} normal mismatch at {j}')
            parts[name] = dict(bounds=[list(map(fn,zip(*p))) for fn in (min,max)],
                               triangles=len(p)//3)
            if collect is not None:
                collect(name,world,p)
            vertices.extend(tuple(x+y for x,y in zip(world,v)) for v in p)
        for child in node.get('children',[]):
            visit(child,world,name)
    for root in doc['scenes'][doc['scene']]['nodes']:
        visit(root,(0,0,0),None)
    check(vertices and len(seen)==len(doc['nodes']),'empty or unreachable geometry')
    return dict(triangles=len(vertices)//3,anchors=anchors,parts=parts,
                bounds=[list(map(fn,zip(*vertices))) for fn in (min,max)])


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path')
    parser.add_argument('--limit',type=int)
    parser.add_argument('--match',help='reference GLB with the same anchors and bounds')
    parser.add_argument('--tolerance',type=float,default=.0001,help='metres')
    args = parser.parse_args()
    report = read(args.path)
    if args.limit is not None:
        check(report['triangles']<=args.limit,'over triangle budget')
    if args.match:
        ref = read(args.match)
        check(report['anchors'].keys()==ref['anchors'].keys(),'node set changed')
        for name,a in report['anchors'].items():
            b = ref['anchors'][name]
            check(a['parent']==b['parent'] and math.dist(a['position'],b['position'])<=args.tolerance,
                  f'{name} moved or reparented')
        check(report['parts'].keys()==ref['parts'].keys(),'mesh set changed')
        for name,item in report['parts'].items():
            for got,want in zip(item['bounds'],ref['parts'][name]['bounds']):
                check(math.dist(got,want)<=args.tolerance,
                      f'{name} local bounds changed by {math.dist(got,want):.6g} m')
        check(all(math.dist(a,b)<=args.tolerance for a,b in zip(report['bounds'],ref['bounds'])),
              'bounds changed')
    print(json.dumps(report,indent=2))
