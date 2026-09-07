from fractions import Fraction as F
from itertools import combinations
from math import sqrt


def mean(values):return sum(values,F(0))/len(values)


def score(values,prediction):return mean([(v-prediction)**2 for v in values])


def split_score(values,indices):
    y=tuple(F(v) for v in values);indices=tuple(indices)
    if not 2<=len(y)<=12 or not 0<len(indices)<len(y):raise ValueError('nonempty train and validation sets required; N at most 12')
    if any(type(i) is not int or not 0<=i<len(y) for i in indices) or len(set(indices))!=len(indices):raise ValueError('unique valid integer training indices required')
    selected=set(indices);train=[y[i] for i in indices];valid=[v for i,v in enumerate(y) if i not in selected]
    fitted=mean(train)
    return fitted,score(train,fitted),score(valid,fitted)


def curve(values,sizes):
    y=tuple(F(v) for v in values);rows=[]
    if not 2<=len(y)<=12:raise ValueError('population size must be 2 to 12')
    if any(type(n) is not int or not 1<=n<len(y) for n in sizes):raise ValueError('training sizes must leave validation observations')
    for n in sizes:
        records=[split_score(y,ids) for ids in combinations(range(len(y)),n)]
        train=mean([r[1] for r in records]);valid=mean([r[2] for r in records])
        variance=mean([(r[2]-valid)**2 for r in records])
        rows.append((n,len(records),train,valid,variance))
    return rows


if __name__=='__main__':
    y=(-3,-2,-1,0,0,1,2,3)
    print('n / splits / train MSE / validation MSE / split SD')
    for n,count,train,valid,var in curve(y,(1,2,4,6)):
        print(n,count,str(train),str(valid),round(sqrt(float(var)),6))
    first=split_score(y,(0,))[2];larger=split_score(y,(0,1))[2]
    print('one nested comparison:',str(first),str(larger))
    print('fixed identity baseline MSE:',str(score([F(v)-F(v) for v in y],F(0))))
