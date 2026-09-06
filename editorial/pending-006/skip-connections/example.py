from fractions import Fraction as F


def graph(rows):
    if not 1<=len(rows)<=24:raise ValueError('1 through 24 computed nodes required')
    checked=[]
    for node,row in enumerate(rows,1):
        if not 1<=len(row)<=4:raise ValueError('1 through 4 incoming edges required')
        edges=[]
        for parent,weight in row:
            if type(parent) is not int or not 0<=parent<node:raise ValueError('parents must precede the node')
            if type(weight) not in (int,F) or abs(weight)>16:raise ValueError('bounded rational edge weight required')
            edges.append((parent,F(weight)))
        checked.append(edges)
    return checked


def evaluate(rows,x=1):
    rows=graph(rows)
    if type(x) not in (int,F) or abs(x)>16:raise ValueError('bounded rational input required')
    values=[F(x)]
    for edges in rows:values.append(sum((values[p]*w for p,w in edges),F(0)))
    adjoints=[F(0)]*len(values);adjoints[-1]=F(1)
    for node in range(len(rows),0,-1):
        for parent,weight in rows[node-1]:adjoints[parent]+=adjoints[node]*weight
    edge_grads=[[adjoints[node]*values[p] for p,_ in edges] for node,edges in enumerate(rows,1)]
    return dict(values=values,input_derivative=adjoints[0],edge_derivatives=edge_grads)


def paths(rows):
    weights=[[F(1)]]
    for edges in graph(rows):
        count=sum(len(weights[parent]) for parent,_ in edges)
        if count>4096:raise ValueError('path audit exceeds 4096 paths')
        weights.append([previous*w for parent,w in edges for previous in weights[parent]])
    return weights[-1]


def chain(coefficients):
    return [[(i,1),(i,a)] for i,a in enumerate(coefficients)]


if __name__=='__main__':
    for coefficients in [(2,3),(-1,3)]:
        rows=chain(coefficients);r=evaluate(rows,2)
        print('branch slopes:',coefficients,'path contributions:',[str(v) for v in paths(rows)])
        print('output:',r['values'][-1],'input derivative:',r['input_derivative'])
    for slope in (F(0),F(1,2),F(-1,2)):
        d=evaluate(chain([slope]*20))['input_derivative']
        print('twenty blocks, branch slope:',slope,'derivative:',f'{float(d):.9f}')
    readout=evaluate([[(0,2)],[(0,-2),(1,1)]],2)
    print('concatenation-style readout derivative:',readout['input_derivative'])
