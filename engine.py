import math, random, statistics, hashlib, json, sqlite3, tempfile, pathlib, collections, time, heapq, re, itertools, hmac
from statistics import mean, median

def result(metrics, chart, points, columns, rows, note):
    return dict(metrics=metrics, chart=chart, points=points, columns=columns, rows=rows, note=note)
def pct(x): return f'{100*x:.1f}%'
def f(x): return f'{x:.3f}'
def mae(a,b): return mean(abs(x-y) for x,y in zip(a,b))
def accuracy(a,b): return mean(x==y for x,y in zip(a,b))
def sigmoid(x): return 1/(1+math.exp(-max(-30,min(30,x))))
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def percentile(a,q): return sorted(a)[min(len(a)-1,max(0,math.ceil(q*len(a))-1))]

def run(s):
    r=random.Random(155);n=28;actual=[];pred=[];pixels=[];threshold=.58+.045*s
    for y in range(n):
        for x in range(n):
            defect=(x-10)**2+(y-13)**2<=20 or (x-21)**2+(y-6)**2<=8;v=max(0,min(1,r.gauss(.77 if defect else .31,.13)));actual.append(defect);pred.append(v>threshold);pixels.append((x,y,v))
    tp=sum(a and b for a,b in zip(actual,pred));union=sum(a or b for a,b in zip(actual,pred));rows=[];points=[]
    for y in range(n):
        a=sum(actual[y*n:(y+1)*n]);b=sum(pred[y*n:(y+1)*n]);rows.append((y,a,b,b-a));points.append((str(y),a,b))
    assert 0<=tp<=union
    return result([('Image resolution',f'{n} × {n}','Synthetic grayscale pixels'),('Mask IoU',pct(tp/union),'Threshold segmentation'),('True defect pixels',str(sum(actual)),'Generated mask'),('Detected pixels',str(sum(pred)),'Estimated mask')],('Defect pixels by image row','Truth','Predicted'),points,['Row','True pixels','Detected','Difference'],rows,'Threshold-based segmentation of generated image pixels, not U-Net or OpenCV; no real industrial validation.')
