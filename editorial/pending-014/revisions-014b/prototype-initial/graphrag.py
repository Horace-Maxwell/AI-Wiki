"""Original exhaustive modularity grouping for six authored nodes; no Leiden/LLM."""
import json

NODES = ['A','B','C','D','E','F']
EDGES = [('A','B',3,'s1'),('A','C',3,'s2'),('B','C',3,'s3'),('D','E',3,'s4'),('D','F',3,'s5'),('E','F',3,'s6'),('C','D',1,'s7')]


def partitions(n):
    if not isinstance(n,int) or n < 1 or n > 8:
        raise ValueError('enumeration restricted to 1..8 nodes')
    def grow(labels):
        if len(labels)==n:
            yield tuple(labels); return
        for label in range(max(labels)+2):
            yield from grow(labels+[label])
    yield from grow([0])


def modularity(nodes, edges, labels):
    if len(set(nodes)) != len(nodes) or len(labels) != len(nodes):
        raise ValueError('distinct nodes and one label per node required')
    degree = dict.fromkeys(nodes,0.); m = 0.; internal = {}
    group = dict(zip(nodes,labels))
    for a,b,w,source in edges:
        if a not in group or b not in group or a==b or not isinstance(w,(int,float)) or not 0 < w < float('inf'):
            raise ValueError('positive finite non-loop edges required')
        degree[a] += w; degree[b] += w; m += w
        if group[a]==group[b]:internal[group[a]]=internal.get(group[a],0)+w
    if m == 0:return 0.
    return sum(internal.get(c,0)/m-(sum(degree[n] for n in nodes if group[n]==c)/(2*m))**2 for c in set(labels))


def communities(nodes=NODES, edges=EDGES):
    candidates = list(partitions(len(nodes)))
    best = max(candidates,key=lambda p:modularity(nodes,edges,p))
    return best, modularity(nodes,edges,best), len(candidates)


def aggregate(labels, nodes=NODES, edges=EDGES):
    group = dict(zip(nodes,labels)); result = []
    for label in sorted(set(labels)):
        members = [n for n in nodes if group[n]==label]
        # Keep bridge sources too; community summaries alone may hide them.
        internal = [s for a,b,w,s in edges if a in members and b in members]
        bridges = [s for a,b,w,s in edges if (a in members)!=(b in members)]
        result.append(dict(members=members,internal_sources=internal,bridge_sources=bridges))
    return result


def demo():
    labels,q,count = communities()
    groups = aggregate(labels)
    local_sources = [s for a,b,w,s in EDGES if a=='A' or b=='A']
    global_sources = sorted(set(s for g in groups for key in ['internal_sources','bridge_sources'] for s in g[key]))
    return dict(nodes=NODES,edges=EDGES,labels=labels,modularity=q,partitions=count,communities=groups,
                local_sources=local_sources,global_sources=global_sources,source_coverage=[len(local_sources)/len(EDGES),len(global_sources)/len(EDGES)])


if __name__ == '__main__':
    print(json.dumps(demo(), allow_nan=False))
