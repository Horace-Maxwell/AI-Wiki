from fractions import Fraction as F


def binary_matrix(rows):
    rows=[list(row) for row in rows]
    if not 1<=len(rows)<=64 or not 1<=len(rows[0])<=16 or any(len(row)!=len(rows[0]) for row in rows):
        raise ValueError('a nonempty binary matrix with at most64 rows and16 labels required')
    if any(type(v) is not int or v not in (0,1) for row in rows for v in row):
        raise ValueError('integer zero/one labels required; missing labels are not negatives')
    return rows


def fit_constant_relevance(labels, alpha=1):
    labels=binary_matrix(labels);n=len(labels);width=len(labels[0])
    if type(alpha) not in (int,F) or not 0<alpha<=1000:
        raise ValueError('positive rational smoothing at most1000 required')
    alpha=F(alpha)
    return [(sum(row[j] for row in labels)+alpha)/(n+2*alpha) for j in range(width)]


def predict_constant(probabilities, count, threshold=F(1,2)):
    probabilities=list(probabilities)
    if not 1<=len(probabilities)<=16 or any(type(p) not in (int,F) or not 0<=p<=1 for p in probabilities):
        raise ValueError('bounded rational label probabilities required')
    if type(count) is not int or not 1<=count<=64 or type(threshold) not in (int,F) or not 0<=threshold<=1:
        raise ValueError('bounded count and rational threshold required')
    return [[int(p>=threshold) for p in probabilities] for _ in range(count)]


def metrics(truth, prediction):
    truth=binary_matrix(truth);prediction=binary_matrix(prediction)
    if len(truth)!=len(prediction) or len(truth[0])!=len(prediction[0]):raise ValueError('matching matrices required')
    n=len(truth);width=len(truth[0]);counts=[]
    for j in range(width):
        tp=sum(a[j]==1 and b[j]==1 for a,b in zip(truth,prediction))
        fp=sum(a[j]==0 and b[j]==1 for a,b in zip(truth,prediction))
        fn=sum(a[j]==1 and b[j]==0 for a,b in zip(truth,prediction));counts.append((tp,fp,fn))
    def f1(tp,fp,fn):return F(2*tp,2*tp+fp+fn) if 2*tp+fp+fn else F(0)
    totals=[sum(row[j] for row in counts) for j in range(3)]
    return dict(hamming=F(totals[1]+totals[2],n*width),
                subset_accuracy=F(sum(a==b for a,b in zip(truth,prediction)),n),
                micro_f1=f1(*totals),macro_f1=sum((f1(*row) for row in counts),F(0))/width)


if __name__=='__main__':
    train=[[1,1,0],[1,1,0],[1,0,0],[0,1,0],[0,0,1],[0,0,0]]
    test=[[1,1,0],[1,0,0],[0,0,1],[0,0,0]]
    p=fit_constant_relevance(train);pred=predict_constant(p,len(test))
    print('fitted probabilities:',*[str(v) for v in p]);print('predicted label vector:',pred[0])
    for name,guess in [('fitted constant model',pred),('all-negative baseline',[[0]*3 for _ in test])]:
        print(name)
        for key,value in metrics(test,guess).items():print(key,value)
