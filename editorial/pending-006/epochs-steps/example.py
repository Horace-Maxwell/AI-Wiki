from fractions import Fraction as F


def train_epochs(n, batch_size, accumulation, epochs, drop_last=False, flush=True):
    if type(n) is not int or not 0<=n<=64 or type(epochs) is not int or not 0<=epochs<=5:
        raise ValueError('bounded dataset size and epoch count required')
    if type(batch_size) is not int or not 1<=batch_size<=64 or type(accumulation) is not int or not 1<=accumulation<=16:
        raise ValueError('positive bounded batch and accumulation sizes required')
    if type(drop_last) is not bool or type(flush) is not bool:raise ValueError('Boolean policies required')
    theta=F(0);records=[];fetched=used=discarded=microbatches=0
    for epoch in range(1,epochs+1):
        pending=[];gradient_sum=F(0);count=0
        for start in range(0,n,batch_size):
            ids=list(range(start,min(start+batch_size,n)))
            if drop_last and len(ids)<batch_size:continue
            fetched+=len(ids);microbatches+=1;count+=1
            pending.extend(ids);gradient_sum+=sum((theta-i for i in ids),F(0))
            if count==accumulation:
                theta-=F(1,10)*gradient_sum/len(pending)
                records.append(dict(epoch=epoch,ids=pending.copy(),theta=theta));used+=len(pending)
                pending=[];gradient_sum=F(0);count=0
        if pending:
            if flush:
                theta-=F(1,10)*gradient_sum/len(pending)
                records.append(dict(epoch=epoch,ids=pending.copy(),theta=theta));used+=len(pending)
            else:discarded+=len(pending)
    return dict(theta=theta,microbatches=microbatches,fetched=fetched,used=used,
                discarded_gradients=discarded,steps=len(records),records=records)


if __name__=='__main__':
    for drop_last,flush in [(False,True),(True,True),(False,False)]:
        result=train_epochs(10,4,2,2,drop_last,flush)
        print('drop_last:',drop_last,'flush:',flush,'microbatches/steps/fetched/used/discarded:',
              *[result[k] for k in ('microbatches','steps','fetched','used','discarded_gradients')])
        print('examples per update:',[len(r['ids']) for r in result['records']],
              'final theta:',result['theta'],f'({float(result["theta"]):.6f})')
    batches=[list(range(0,4)),list(range(4,8)),list(range(8,10))]
    naive=sum(F(sum(b),len(b)) for b in batches)/len(batches)
    weighted=F(sum(sum(b) for b in batches),sum(map(len,batches)))
    print('equal average of batch target means:',naive,'example-weighted target mean:',weighted)
