from fractions import Fraction as F
from math import fsum, log2


def mutual_information(counts):
    table = [list(row) for row in counts]
    if not table or not table[0] or len(table)>32 or len(table[0])>32:
        raise ValueError('nonempty table up to 32 by 32 required')
    width = len(table[0])
    if any(len(row)!=width for row in table):
        raise ValueError('rectangular table required')
    if any(type(v) is not int or not 0 <= v <= 10**6 for row in table for v in row):
        raise ValueError('integer counts in [0,1000000] required')
    rows = list(map(sum,table)); total = sum(rows)
    if total == 0: raise ValueError('positive total required')
    cols = [sum(row[j] for row in table) for j in range(width)]
    terms = [float(F(v,total))*log2(float(F(v*total,rows[i]*cols[j])))
             for i,row in enumerate(table) for j,v in enumerate(row) if v]
    return fsum(terms)


if __name__ == '__main__':
    examples = {
        'independent': [[1,1],[1,1]],
        'perfect copy': [[2,0],[0,2]],
        'noisy copy, flip probability 1/4': [[3,1],[1,3]],
        'X versus X squared': [[0,1],[1,0],[0,1]],
        'X versus XOR(X,Y)': [[1,1],[1,1]],
        '(X,Y) versus XOR(X,Y)': [[1,0],[0,1],[0,1],[1,0]],
    }
    for name, table in examples.items():
        print(name+':', f'{mutual_information(table):.6f}', 'bits')
    pmi_mismatch = log2(float(F(1,2)))
    print('noisy-copy mismatch PMI:',f'{pmi_mismatch:.6f}','bits')
