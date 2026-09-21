"""Original bounded HNSW teaching implementation, following v4 algorithms1–5."""
import heapq
import json
import math
import numpy as np

class HNSW:
    def __init__(self,dimension,m=4,ef_construction=20,seed=29,heuristic=True):
        if type(dimension) is not int or not 1<=dimension<=32 or type(m) is not int or not 2<=m<=32:
            raise ValueError('dimension1..32 and M2..32 required')
        if type(ef_construction) is not int or not m<=ef_construction<=1000:raise ValueError('efConstruction must be M..1000')
        self.dimension=dimension;self.m=m;self.efc=ef_construction;self.heuristic=heuristic
        self.rng=np.random.default_rng(seed);self.vectors=[];self.levels=[];self.graph=[]
        self.entry=None;self.top=-1;self.distance_calls=0
    def vector(self,x):
        x=np.asarray(x,dtype=float)
        if x.shape!=(self.dimension,) or not np.isfinite(x).all() or np.max(np.abs(x))>1e6:raise ValueError('bounded vector of matching dimension required')
        return x.copy()
    def distance(self,a,b):
        self.distance_calls+=1
        return float(np.sum((a-b)**2))
    def layer_search(self,q,entries,ef,level):
        visited=set(entries);candidates=[];best=[]
        for i in sorted(visited):
            d=self.distance(q,self.vectors[i]);heapq.heappush(candidates,(d,i));heapq.heappush(best,(-d,-i))
        while len(best)>ef:heapq.heappop(best)
        while candidates:
            dist,i=heapq.heappop(candidates)
            if len(best)>=ef and dist>-best[0][0]:break
            for j in sorted(self.graph[level][i]):
                if j in visited:continue
                visited.add(j);d=self.distance(q,self.vectors[j]);worst=(-best[0][0],-best[0][1])
                if len(best)<ef or (d,j)<worst:
                    heapq.heappush(candidates,(d,j));heapq.heappush(best,(-d,-j))
                    if len(best)>ef:heapq.heappop(best)
        return [i for _,i in sorted((-d,-i) for d,i in best)]
    def select(self,q,candidates,capacity):
        ordered=sorted(set(candidates),key=lambda i:(self.distance(q,self.vectors[i]),i))
        if not self.heuristic:return ordered[:capacity]
        selected=[];rejected=[]
        for i in ordered:
            if len(selected)>=capacity:break
            dq=self.distance(q,self.vectors[i])
            if all(dq<self.distance(self.vectors[i],self.vectors[j]) for j in selected):selected.append(i)
            else:rejected.append(i)
        # extendCandidates=False; keepPrunedConnections=True.
        selected.extend(rejected[:capacity-len(selected)])
        return selected
    def add(self,x,level=None):
        q=self.vector(x)
        if len(self.vectors)>=500:raise ValueError('teaching capacity500 exceeded')
        if level is None:level=min(12,int(-math.log(1-self.rng.random())/math.log(self.m)))
        if type(level) is not int or not 0<=level<=12:raise ValueError('level must be0..12')
        index=len(self.vectors);self.vectors.append(q);self.levels.append(level)
        while len(self.graph)<=level:self.graph.append({})
        for layer in range(level+1):self.graph[layer][index]=set()
        if self.entry is None:self.entry=index;self.top=level;return index
        entries=[self.entry]
        for layer in range(self.top,level,-1):entries=self.layer_search(q,entries,1,layer)
        for layer in range(min(self.top,level),-1,-1):
            found=self.layer_search(q,entries,self.efc,layer);neighbors=self.select(q,found,self.m)
            self.graph[layer][index].update(neighbors)
            for j in neighbors:
                self.graph[layer][j].add(index)
                capacity=2*self.m if layer==0 else self.m
                if len(self.graph[layer][j])>capacity:
                    self.graph[layer][j]=set(self.select(self.vectors[j],self.graph[layer][j],capacity))
            entries=found
        if level>self.top:self.entry=index;self.top=level
        return index
    def search(self,x,k=5,ef=10):
        q=self.vector(x)
        if type(k) is not int or type(ef) is not int or not 1<=k<=ef<=1000:raise ValueError('1<=k<=ef<=1000 required')
        self.distance_calls=0
        if self.entry is None:return dict(ids=[],distance_calls=0)
        entries=[self.entry]
        for layer in range(self.top,0,-1):entries=self.layer_search(q,entries,1,layer)
        result=self.layer_search(q,entries,ef,0)[:k]
        return dict(ids=result,distance_calls=self.distance_calls)

def fixture():
    rng=np.random.default_rng(31);return rng.normal(size=(120,4)),rng.normal(size=(20,4))

def demo():
    x,queries=fixture();index=HNSW(4);index.distance_calls=0
    for row in x:index.add(row)
    build_calls=index.distance_calls
    exact=[sorted(range(len(x)),key=lambda i:(float(np.sum((q-x[i])**2)),i))[:5] for q in queries]
    rows=[]
    for ef in [5,10,30,120]:
        runs=[index.search(q,5,ef) for q in queries]
        rows.append(dict(ef=ef,recall_at5=float(np.mean([len(set(r['ids'])&set(e))/5 for r,e in zip(runs,exact)])),
                         mean_distance_calls=float(np.mean([r['distance_calls'] for r in runs]))))
    return dict(rows=rows,levels=[len(layer) for layer in index.graph],
                directed_edges=[sum(len(v) for v in layer.values()) for layer in index.graph],
                build_distance_calls=build_calls,
                scope='120 synthetic vectors,20 separate queries; sequential insertion, M4, efConstruction20, level cap12, no deletion/filtering/concurrency.')

if __name__=='__main__':print(json.dumps(demo(),sort_keys=True,allow_nan=False))
