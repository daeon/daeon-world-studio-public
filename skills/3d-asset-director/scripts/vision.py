"""Measure orthographic references and compare aligned silhouettes. Requires NumPy and Pillow."""
import argparse
import json
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from inspect_rigid import read, check

# Horizontal and vertical world axes. Images look toward the origin from +Z, +X, +Y or -Z.
VIEWS = dict(front=(0,1,1),side=(2,1,-1),top=(0,2,1),back=(0,1,-1))


def save(obj,path):
    Path(path).write_text(json.dumps(obj,indent=2,allow_nan=False))


def calibrate(source,target,tol):
    spec = json.loads(Path(source).read_text())
    observations,views,spans = {},{},{}
    for view,r in spec['views'].items():
        h,v,sign = VIEWS[view]
        start,end = r['baseline_px']
        length = math.dist(start,end)
        check(length>0 and r['length_m']>0,"bad scale reference")
        mpp = r['length_m']/length
        spans[view] = mpp
        points = {}
        for key,p in r['points_px'].items():
            a,b = r['origin_px']
            coords = {h:(p[0]-a)*sign*mpp,v:(b-p[1])*mpp*(-1 if view=='top' else 1)}
            points[key] = {'xyz'[i]:x for i,x in coords.items()}
            for axis,x in points[key].items():
                observations.setdefault((key,axis),{})[view] = x
        views[view] = points
    check(views,"empty reference set")
    conflicts,known = [],{}
    for (key,axis),obs in observations.items():
        delta = max(obs.values())-min(obs.values())
        if delta>tol:
            conflicts.append(dict(id=key,axis=axis,spread_m=delta,values_m=obs))
        else:
            known.setdefault(key,{})[axis] = sum(obs.values())/len(obs)
    save(dict(metres_per_pixel=spans,observed_m=views,landmarks_m=known,
              conflicts=conflicts,tolerance_m=tol),target)
    check(not conflicts,f'{len(conflicts)} cross-view conflicts. See {target}')


def project(source,out,size,frame=None,only=None):
    triangles = []
    def collect(name,world,p):
        if only is None or name==only:
            triangles.append(np.array(p)+np.asarray(world))
    read(source,collect)
    check(triangles,"no matching mesh")
    p = np.vstack(triangles)
    if frame:
        spec = json.loads(Path(frame).read_text())
        center,span,size = np.array(spec['center_m']),spec['span_m'],spec['size_px']
    else:
        center = (p.min(axis=0)+p.max(axis=0))*.5
        span = float(np.ptp(p,axis=0).max()*1.15)
    check(span>0 and 32<=size<=4096,"bad camera")
    out.mkdir(parents=True,exist_ok=False)
    save(dict(center_m=center.tolist(),span_m=span,size_px=size),out/'frame.json')
    q = (p-center)*(size/span)
    check(float(abs(q).max())<size/2-1,"geometry would be clipped by locked camera")
    for view,(h,v,sign) in VIEWS.items():
        xy = np.stack((sign*q[:,h],q[:,v] if view=="top" else -q[:,v]),axis=1)+size/2
        mask = Image.new('L',(size,size),0)
        draw = ImageDraw.Draw(mask)
        for tri in xy.reshape((-1,6)):
            draw.polygon(tri.tolist(),fill=255)
        mask.save(out/(view+'.png'))


def mask(path,channel):
    with Image.open(path) as im:
        check(max(im.size)<=8192,"mask too large")
        if channel=='alpha':
            check('A' in im.getbands(),"missing alpha")
            result = np.asarray(im.getchannel('A'))>=128
        else:
            result = np.asarray(im.convert('L'))>=128
            if channel=='dark':
                result = ~result
    check(result.any() and not result.all(),f'empty or solid mask {path}')
    check(not any(line.any() for line in [result[0],result[-1],result[:,0],result[:,-1]]),
          f'cropped foreground {path}')
    return result


def register(source,view,spec_path,frame_path,target,channel):
    """Project a calibrated, axis-aligned reference mask onto a locked orthographic grid."""
    r = json.loads(spec_path.read_text())['views'][view]
    frame = json.loads(frame_path.read_text())
    n,center = frame['size_px'],frame['center_m']
    spacing = frame['span_m']/n
    mpp = r['length_m']/math.dist(*r['baseline_px'])
    check(0<spacing and 0<mpp and 32<=n<=4096,"invalid scale")
    h,v,sign = VIEWS[view]
    ox,oy = r['origin_px']
    # Pixel coordinates denote the centers of samples, including the projected datum.
    cx = ox + sign*center[h]/mpp
    cy = oy + (1 if view=='top' else -1)*center[v]/mpp
    scale = spacing/mpp
    data = mask(source,channel)
    l,t,right,b = box(data)
    check(l>cx-n*scale/2 and right-1<cx+n*scale/2 and t>cy-n*scale/2 and b-1<cy+n*scale/2,
          "locked frame would crop the reference")
    grid = (np.arange(n)-n/2)*scale
    xs = np.rint(grid+cx).astype(int)
    ys = np.rint(grid+cy).astype(int)
    xok = (xs>=0)&(xs<data.shape[1])
    yok = (ys>=0)&(ys<data.shape[0])
    result = np.zeros((n,n),dtype=bool)
    result[np.ix_(yok,xok)] = data[np.ix_(ys[yok],xs[xok])]
    check(result.any(),"reference too small for this resolution")
    Image.fromarray(result).save(target)


def box(m):
    y,x = np.nonzero(m)
    return [int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)]


def landmarks(m):
    x,y,r,b = box(m)
    out = {}
    for label,row in [('top',m[y]),('bottom',m[b-1]),
                           ('left',m[:,x]),('right',m[:,r-1])]:
        u = float(np.median(np.where(row)[0]))
        out[label] = {'top':[u,y],'bottom':[u,b-1],'left':[x,u],'right':[r-1,u]}[label]
    yy,xx = np.nonzero(m)
    out['centroid'] = [float(xx.mean()),float(yy.mean())]
    return out


def contour_error(a,b):
    """Symmetric Hausdorff distance between foreground boundary pixel centers."""
    def boundary(m):
        interior = m.copy()
        for axis in (0,1):
            interior &= np.roll(m,1,axis) & np.roll(m,-1,axis)
        return np.argwhere(m & ~interior).astype(float)
    first,second = boundary(a),boundary(b)
    def directed(p,q):
        try:
            from scipy.spatial import cKDTree
        except ImportError:
            check(len(p)*len(q)<=50000000,'install SciPy for large contour comparisons')
            distances = []
            block = max(1,500000//len(q))
            for i in range(0,len(p),block):
                diff = p[i:i+block,None,:]-q[None,:,:]
                distances.extend(np.sqrt(np.einsum('ijk,ijk->ij',diff,diff).min(axis=1)))
            distances = np.asarray(distances)
        else:
            distances = cKDTree(q).query(p)[0]
        return float(distances.max()),p[distances.argmax()][::-1].tolist()
    return max(directed(first,second),directed(second,first),key=lambda d:d[0])


def compare(ref,candidate,out,iou_floor,edge_limit,mpp,ref_channel='light',test_channel='light',
            density_floor=None,metric='rows'):
    a,b = mask(ref,ref_channel),mask(candidate,test_channel)
    check(a.shape==b.shape,'use identical pixel grids and aligned cameras')
    check(0<=iou_floor<=1 and edge_limit>=0 and (mpp is None or mpp>0),'invalid threshold')
    union = a|b
    iou = float((a&b).sum()/union.sum())
    x,y,r,d = box(union)
    def density(m):
        l,t,u,v = box(m)
        return float(m.sum()/((u-l)*(v-t)))
    def edges(m):
        return np.stack((m.argmax(1),m.shape[1]-1-m[:,::-1].argmax(1)),axis=1)
    # Corresponding row envelopes measure silhouette width independently of foreground area.
    rows = np.where(a.any(axis=1)&b.any(axis=1))[0]
    delta = np.abs(edges(a)[rows]-edges(b)[rows])
    edge = int(delta.max()) if len(rows) else int(a.shape[1])
    row = int(rows[delta.max(axis=1).argmax()]) if len(rows) and edge else None
    la,lb = landmarks(a),landmarks(b)
    drifts = {key:math.dist(la[key],lb[key]) for key in la}
    ratio = density(b)/density(a)
    xor = a^b
    failures = []
    if iou<iou_floor:
        failures.append('overlap')
    check(metric in ('rows','contour'),'invalid displacement metric')
    hausdorff,location = None,None
    if metric=='contour':
        hausdorff,location = contour_error(a,b)
        if hausdorff>edge_limit:
            failures.append('boundary distance')
    elif edge>edge_limit or max(drifts.values())>edge_limit:
        failures.append('row edge or landmark')
    if density_floor is not None and ratio<density_floor:
        failures.append('density')
    report = dict(passed=not failures,failures=failures,reference_box=box(a),candidate_box=box(b),
                  distance_metric=metric,hausdorff_px=hausdorff,worst_boundary_xy=location,
                  iou=iou,density_ratio=ratio,missing_px=int((a&~b).sum()),extra_px=int((b&~a).sum()),
                  changed_box=box(xor) if xor.any() else None,reference_points_px=la,
                  candidate_points_px=lb,drift_px=drifts,max_row_edge_px=edge,worst_row_px=row,
                  max_row_edge_m=edge*mpp if mpp else None,limits=dict(iou_min=iou_floor,
                  max_error_px=edge_limit,density_min=density_floor))
    # Exact categorical diagnostic. Coral = missing, cyan = extra, pale = shared.
    chart = np.zeros((*a.shape,3),dtype=np.uint8)
    chart[:]=[12,20,34]
    chart[a&b]=[191,204,217]
    chart[a&~b]=[255,97,80]
    chart[b&~a]=[35,214,238]
    out.mkdir(parents=True,exist_ok=False)
    for m,name in [(a,'reference'),(b,'candidate')]:
        Image.fromarray(m).save(out/(name+'.png'))
    Image.fromarray(chart).save(out/'difference.png')
    save(report,out/'metrics.json')
    return report


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    modes = cli.add_subparsers(dest='mode',required=True)
    cal = modes.add_parser('calibrate')
    cal.add_argument('source',type=Path)
    cal.add_argument('target',type=Path)
    cal.add_argument('--tolerance',type=float,required=True,help='metres')
    gen = modes.add_parser('project')
    gen.add_argument('source',type=Path)
    gen.add_argument('out',type=Path)
    gen.add_argument('--size',type=int,default=512)
    gen.add_argument('--frame',type=Path)
    gen.add_argument('--only')
    reg = modes.add_parser('register')
    reg.add_argument('source',type=Path)
    reg.add_argument('view',choices=list(VIEWS))
    for name in ('spec','frame','target'):
        reg.add_argument(name,type=Path)
    reg.add_argument('--channel',choices=['light','dark','alpha'],default='light')
    test = modes.add_parser('compare')
    for item in ('reference','candidate','out'):
        test.add_argument(item,type=Path)
    test.add_argument('--iou',type=float,required=True)
    test.add_argument('--px',type=float,required=True)
    test.add_argument('--mpp',type=float)
    test.add_argument('--metric',choices=['rows','contour'],default='rows')
    test.add_argument('--density-min',type=float)
    for key in ('reference','candidate'):
        test.add_argument('--'+key+'-channel',choices=['light','dark','alpha'],default='light')
    a = cli.parse_args()
    if a.mode=='calibrate':
        calibrate(a.source,a.target,a.tolerance)
    elif a.mode=='register':
        register(a.source,a.view,a.spec,a.frame,a.target,a.channel)
    elif a.mode=='project':
        project(a.source,a.out,a.size,a.frame,a.only)
    else:
        r = compare(a.reference,a.candidate,a.out,a.iou,a.px,a.mpp,a.reference_channel,
                    a.candidate_channel,a.density_min,a.metric)
        print(json.dumps({k:r[k] for k in ('passed','iou','max_row_edge_px','worst_row_px','hausdorff_px','failures')}))
        raise SystemExit(0 if r['passed'] else 1)
