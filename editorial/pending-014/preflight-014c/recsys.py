"""Original recommendation pipeline: time boundary, eligibility, candidates, ranking."""
import json
from collections import Counter

ITEMS = [dict(id=i, category=c, released=12 if i==6 else 0, available=i!=4)
         for i,c in enumerate(['space','space','music','music','garden','space','space'])]


def before(events, cutoff):
    if any(len(e)!=3 or not isinstance(e[2],int) for e in events):
        raise ValueError('events must be (user, item, integer time)')
    return [e for e in events if e[2]<=cutoff]


def eligible(items, history, cutoff):
    if len({i['id'] for i in items})!=len(items):raise ValueError('unique item IDs required')
    return [i for i in items if i['available'] and i['released']<=cutoff and i['id'] not in history]


def recommend(events, user, cutoff, pool=4, size=2, items=ITEMS, personalize=True):
    if not isinstance(pool,int) or pool<0 or not isinstance(size,int) or size<0:raise ValueError('nonnegative budgets required')
    train=before(events,cutoff);pop=Counter(i for u,i,t in train);catalog={i['id']:i for i in items}
    if any(i not in catalog for u,i,t in train):raise ValueError('unknown catalog item')
    history={i for u,i,t in train if u==user};liked=Counter(catalog[i]['category'] for i in history)
    allowed=eligible(items,history,cutoff)
    candidates=sorted(allowed,key=lambda i:(-pop[i['id']],i['id']))[:pool]
    def score(item):return (10*liked[item['category']] if personalize else 0)+pop[item['id']]
    ranked=sorted(candidates,key=lambda i:(-score(i),i['id']))[:size]
    return dict(eligible=[i['id'] for i in allowed],candidates=[i['id'] for i in candidates],
                recommendations=[i['id'] for i in ranked],training_events=len(train),
                popularity={str(i['id']):pop[i['id']] for i in items})


def recall(result, relevant):
    return len(set(result)&set(relevant))/len(set(relevant)) if relevant else None


def fixture():
    events=[('Ada',0,1)]
    for item,count in [(1,2),(2,5),(3,4),(4,7),(5,1)]:
        events.extend((f'reader-{j}',item,2+j) for j in range(count))
    events.extend(('Ada',1,11+j) for j in range(12))
    return events


def demo():
    events=fixture();relevant={1,5};rows=[]
    for label,pool,personalize in [('popular',4,False),('narrow',2,True),('wider',4,True)]:
        r=recommend(events,'Ada',10,pool=pool,personalize=personalize)
        r.update(name=label,candidate_recall=recall(r['candidates'],relevant),recall_at_2=recall(r['recommendations'],relevant));rows.append(r)
    return dict(rows=rows,relevant=sorted(relevant),past_events=len(before(events,10)),future_events=len(events)-len(before(events,10)),
                future_leaky_count=Counter(i for u,i,t in events)[1],honest_count=Counter(i for u,i,t in before(events,10))[1])


if __name__=='__main__':print(json.dumps(demo(),allow_nan=False))
