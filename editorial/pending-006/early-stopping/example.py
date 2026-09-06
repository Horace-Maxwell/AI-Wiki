from fractions import Fraction as F


def scalar(x):
    if type(x) not in (int,F) or abs(x)>1000:raise ValueError('bounded rational required')
    return F(x)


class EarlyStop:
    def __init__(self, patience=2, min_delta=0):
        if type(patience) is not int or not 1<=patience<=32:raise ValueError('patience must be 1 through 32')
        delta=scalar(min_delta)
        if delta<0:raise ValueError('nonnegative min_delta required')
        self.patience,self.delta=patience,delta
        self.best=None;self.snapshot=None;self.bad=0;self.last=-1;self.stopped=False

    def observe(self, epoch, theta, metric):
        if self.stopped:raise ValueError('monitor already stopped')
        if type(epoch) is not int or not self.last<epoch<=64:raise ValueError('strictly increasing epoch required')
        theta,metric=scalar(theta),scalar(metric)
        if metric<0:raise ValueError('nonnegative loss required')
        if self.best is None or metric<self.best-self.delta:
            self.best=metric;self.snapshot=(epoch,theta);self.bad=0
        else:self.bad+=1
        self.last=epoch;self.stopped=self.bad>=self.patience
        return self.stopped


def train(max_epochs=20, patience=2, min_delta=0):
    if type(max_epochs) is not int or not 0<=max_epochs<=64:raise ValueError('epoch budget must be 0 through 64')
    monitor=EarlyStop(patience,min_delta);theta=F(0);trace=[]
    monitor.observe(0,theta,(theta-1)**2/2)
    for epoch in range(1,max_epochs+1):
        theta-=F(1,4)*(theta-2)
        train_loss=(theta-2)**2/2;val_loss=(theta-1)**2/2
        stopped=monitor.observe(epoch,theta,val_loss)
        trace.append((epoch,theta,train_loss,val_loss))
        if stopped:break
    return dict(trace=trace,last_theta=theta,restored_theta=monitor.snapshot[1],
                best_epoch=monitor.snapshot[0],best_loss=monitor.best,
                reason='patience' if monitor.stopped else 'budget')


if __name__=='__main__':
    result=train()
    for epoch,theta,loss,val in result['trace']:
        print('epoch:',epoch,'theta:',theta,'train:',loss,'validation:',val)
    for key in ('reason','last_theta','restored_theta','best_epoch','best_loss'):print(key+':',result[key])
