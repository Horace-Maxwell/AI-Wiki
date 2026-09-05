"""Generate the two teaching CDF comparisons from exact binomial sums.
Only standard-library arithmetic is used; build does not run this script or fetch data.
"""
from fractions import Fraction as F
from pathlib import Path
import json
import math

cases = [(100, F(1,2), 30, 70, 60), (30, F(1,100), -1, 4, 0)]
rows=[]
for n,p,start,end,focus in cases:
    values=[]
    for k in range(start,end+1):
        exact=sum((F(math.comb(n,j))*p**j*(1-p)**(n-j) for j in range(max(0,k+1))),F(0))
        z=(k+.5-n*float(p))/math.sqrt(n*float(p)*(1-float(p)))
        normal=.5*math.erfc(-z/math.sqrt(2))
        values.append({'k':k,'exact':float(exact),'normal':normal})
    rows.append({'n':n,'p':float(p),'start':start,'end':end,'focus':focus,'values':values})
root=Path(__file__).resolve().parents[1]
(root/'src/data/limit-illustration.json').write_text(json.dumps(rows,indent=2)+'\n')
