"""Supply consecutive, zero-padded image paths in playback order. Requires Pillow."""
import json, sys, statistics
from PIL import Image, ImageChops, ImageStat

def rank(paths):
    if len(paths)<3: raise ValueError('need three or more frames')
    dims=None
    rows=[]
    prev=None
    for path in paths:
        with Image.open(path) as src:
            if dims and dims!=src.size: raise ValueError('viewport changed')
            dims=src.size
            img=src.convert('RGB').resize((320,180),Image.Resampling.BOX)
        if prev is not None:
            diff=ImageChops.difference(img,prev)
            def score(tile):return sum(ImageStat.Stat(tile).mean)/3
            rows.append([score(diff)]+[score(diff.crop((x,y,x+64,y+45))) for y in range(0,180,45) for x in range(0,320,64)])
        prev=img
    peaks=[]
    for i,row in enumerate(rows):
        other=rows[max(0,i-4):i]+rows[i+1:i+5]
        dev=[(v-statistics.median(c),k) for k,(v,c) in enumerate(zip(row,zip(*other)))]
        change,k=max(dev)
        if change>0:
            peaks.append(dict(frame=paths[i+1],region='whole' if not k else [(k-1)%5,(k-1)//5],excess=round(change,3)))
    return sorted(peaks,key=lambda p:-p['excess'])[:8]
if __name__=='__main__':print(json.dumps(rank(sys.argv[1:]),indent=2))
