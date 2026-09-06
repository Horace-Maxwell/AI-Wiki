from fractions import Fraction as F


def observations(times, events):
    times,events=list(times),list(events)
    if not 1<=len(times)<=64 or len(times)!=len(events):
        raise ValueError('one to64 paired observations required')
    if any(type(t) not in (int,F) or not 0<=t<=1000000 for t in times):
        raise ValueError('nonnegative rational times at most1000000 required')
    if any(type(d) is not int or d not in (0,1) for d in events):
        raise ValueError('integer event indicators zero or one required')
    return list(map(F,times)),events


def kaplan_meier(times, events):
    times,events=observations(times,events);groups={}
    for t,d in zip(times,events):
        if t not in groups:groups[t]=[0,0]
        groups[t][0 if d else 1]+=1
    risk=len(times);survival=F(1);rows=[]
    for t,(deaths,censored) in sorted(groups.items()):
        survival*=1-F(deaths,risk)
        rows.append((t,risk,deaths,censored,survival))
        risk-=deaths+censored
    median=next((t for t,_,_,_,s in rows if s<=F(1,2)),None)
    return rows,median


def restricted_mean(times, events, tau):
    times,events=observations(times,events)
    if type(tau) not in (int,F) or not 0<=tau<=max(times):
        raise ValueError('rational horizon within observed follow-up required')
    rows,_=kaplan_meier(times,events);area=F(0);previous=F(0);survival=F(1)
    for t,_,_,_,new_survival in rows:
        if t>tau:break
        area+=(t-previous)*survival;previous=t;survival=new_survival
    return area+(F(tau)-previous)*survival


if __name__=='__main__':
    times=[2,2,3,4,4,5];events=[1,0,1,1,0,0]
    rows,median=kaplan_meier(times,events)
    print('time; at risk; events; censored; survival after time')
    for row in rows:print(*map(str,row),sep='; ')
    print('estimated median:',median)
    print('restricted mean through5:',restricted_mean(times,events,5))
    wrong,_=kaplan_meier(times,[1]*len(times))
    print('incorrectly treating all censoring as events:',*[str(row[-1]) for row in wrong])
