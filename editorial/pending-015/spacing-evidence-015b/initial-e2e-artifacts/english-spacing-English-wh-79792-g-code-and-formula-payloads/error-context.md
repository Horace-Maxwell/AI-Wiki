# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: english-spacing.spec.ts >> English whitespace preserves relation-extraction reading, code and formula payloads
- Location: tests/e2e/english-spacing.spec.ts:10:3

# Error details

```
Error: expect(received).toContain(expected) // indexOf

Expected substring: "At zero weights and biases, all five classes have probability1/5 and each bag's loss is log5. For one bag with features [1,2] and gold class0, the bias gradient is[-4/5,1/5,1/5,1/5,1/5]. The weight gradient multiplies that row by each feature value. This hand case and every parameter of a separate25-parameter fixture are checked."
Received string:    "The right two entities can still give the wrong answer
In the invented sentence Ava works for Birch, assume Ava is a person and Birch an employer. Given e1=Ava and e2=Birch, the relation points from e1 to e2. Swap the two supplied arguments and the direction changes, even though the sentence is identical. Finding both names does not finish the task.
Relation extraction assigns relations to selected arguments using text and a declared schema. The arguments need not be named entities: SemEval-2010 Task8 supplies two marked nominals and asks for their relation and direction. Its annotation policy also excludes specified speculative and negated cases. A different task may instead retain such cases with explicit qualifiers. Task and annotation scope
This article’s invented schema has employment and location families, two directions for each, and other: five labels. These are not the benchmark’s nine relation families. Entity IDs and spans are supplied; the program learns a small lexical classifier, not a complete entity detector or knowledge-base population system.
Relation direction belongs to the label. Adding twenty correct OTHER cases raises accuracy from 1/4 to 21/24 while the two-family macro F1 remains 1/4.
Keep argument order inside the representation
Define the unit before pooling evidence
For each sentence, record whether e1 occurs first or second, the tokens between the two spans, and conjunctions of those tokens with argument order. Exclude entity surface tokens to avoid memorizing names. Sum these features over the supplied sentences for one ordered entity pair:
xpair=∑s∈bag(e1,e2)ϕ(s,e1,e2).x_{pair}=\\sum_{s\\in bag(e_1,e_2)}\\phi(s,e_1,e_2).xpair​=s∈bag(e1​,e2​)∑​ϕ(s,e1​,e2​).
This is an explicit count-pooling choice. Repeating a sentence doubles its feature contribution; it is not independent corroboration. The entity IDs group evidence but are not input features. An unordered pair key is used only to prevent the same pair, including its reversed presentation, from leaking across train/test splits.
Mintz et al.‘s2009 system aggregates features from sentences mentioning an entity pair and trains a multiclass logistic regression model with distant supervision. It motivates examining pooled evidence, but our supplied features and labels are a separate teaching setup. Architecture and lexical features, §§4–5.1
Linear logits and a normalized objective
For D features and K=5 classes, let W have shape D×K and b contain K biases. The column w_k scores class k. Softmax normalizes over the declared labels:
zk=x⊤wk+bk,pk=ezk∑j=1Kezj.z_k=x^\\top w_k+b_k,\\qquad p_k=\\frac{e^{z_k}}{\\sum_{j=1}^K e^{z_j}}.zk​=x⊤wk​+bk​,pk​=∑j=1K​ezj​ezk​​.
With one supplied gold label y_i per bag, use mean cross-entropy over N training bags. Subtract each row’s maximum logit before exponentiation; compute the loss from shifted logits without taking the logarithm of an underflowed probability.
L=−1N∑i=1Nlog⁡pi,yi.\\mathcal L=-\\frac1N\\sum_{i=1}^N\\log p_{i,y_i}.L=−N1​i=1∑N​logpi,yi​​.
If Y is the one-hot gold matrix, the complete gradients are:
∇WL=1NX⊤(P−Y),∇bL=1N∑i(Pi−Yi).\\nabla_W\\mathcal L=\\frac1N X^\\top(P-Y),\\qquad
\\nabla_b\\mathcal L=\\frac1N\\sum_i(P_i-Y_i).∇W​L=N1​X⊤(P−Y),∇b​L=N1​i∑​(Pi​−Yi​).
At zero weights and biases, all five classes have probability1/5 and each bag’s loss is log5. For one bag with features [1,2] and gold class0, the bias gradient is[-4/5,1/5,1/5,1/5,1/5]. The weight gradient multiplies that row by each feature value. This hand case and every parameter of a separate25-parameter fixture are checked.
Weak labels are a different kind of evidence
A knowledge base may say that a person works for a company, while a sentence containing both names merely says they met. Mintz et al. describe the noisy distant-supervision assumption and combine features across occurrences. A database relation does not turn every co-occurrence into a sentence-level assertion. Distant supervision, §4
Likewise, absence from an incomplete knowledge base is not proof of other. Before training, decide whether an absent relation is unknown, an explicitly annotated negative, or a closed-world assumption. The program below receives explicit synthetic labels; it does not silently manufacture negatives from missing database entries.
Fit a complete directional classifier
Use Python3.12 and NumPy1.26. Six invented training pairs provide works for, is in and met templates. The three test pairs use different entity IDs but reuse those templates. A perfect result here checks the implemented mechanics, not semantic generalization to unseen language.
\"\"\"Original directed relation classifier with entity-pair bags and family metrics.\"\"\"
from collections import Counter
import json,math
import numpy as np
LABELS=('employment:e1-e2','employment:e2-e1','location:e1-e2','location:e2-e1','other')··
def group_key(record):
    ids=[record.get(k) for k in ('e1','e2')]
    if any(not isinstance(x,str) or not x for x in ids) or ids[0]==ids[1]:raise ValueError('distinct stable entity IDs required')
    return tuple(sorted(ids))··
def features(record):
    group_key(record);rows=record.get('sentences')
    if not isinstance(rows,list) or not 1<=len(rows)<=50:raise ValueError('one to50 sentences required')
    counts=Counter()
    for row in rows:
        tokens=row['tokens'];spans=[row['span1'],row['span2']]
        if not isinstance(tokens,list) or not 1<=len(tokens)<=100 or any(not isinstance(w,str) or not w for w in tokens):
            raise ValueError('one to100 nonempty tokens required')
        for span in spans:
            if len(span)!=2 or any(type(x) is not int for x in span) or not 0<=span[0]<span[1]<=len(tokens):raise ValueError('invalid entity span')
        a,b=sorted(spans)
        if a[1]>b[0]:raise ValueError('entity spans must not overlap')
        order='first' if spans[0]==a else 'second';counts['order:'+order]+=1
        # Entity surface tokens are intentionally excluded, avoiding name memorization.
        for word in tokens[a[1]:b[0]]:
            counts['between:'+word.casefold()]+=1;counts['directed:'+order+':'+word.casefold()]+=1
    return counts··
def vocabulary(records):
    return ['<UNK>']+sorted(set().union(*(features(r).keys() for r in records)))··
def transform(records,vocab):
    if not vocab or vocab[0]!='<UNK>' or len(set(vocab))!=len(vocab):raise ValueError('unique training vocabulary with UNK required')
    index={w:i for i,w in enumerate(vocab)};x=np.zeros((len(records),len(vocab)))
    for row,record in enumerate(records):
        for term,count in features(record).items():x[row,index.get(term,0)]+=count
    return x··
def objective(x,y,w,b):
    x,y,w,b=np.asarray(x,dtype=float),np.asarray(y),np.asarray(w,dtype=float),np.asarray(b,dtype=float)
    if x.ndim!=2 or not len(x) or w.shape!=(x.shape[1],len(LABELS)) or b.shape!=(len(LABELS),):raise ValueError('feature/model shapes')
    if y.shape!=(len(x),) or y.dtype.kind not in 'iu' or np.any(y<0) or np.any(y>=len(LABELS)):raise ValueError('class indices')
    if any(not np.isfinite(a).all() or np.any(np.abs(a)>1e100) for a in (x,w,b)):raise ValueError('finite bounded arrays required')
    scores=x@w+b;shifted=scores-scores.max(axis=1,keepdims=True);z=np.exp(shifted).sum(axis=1,keepdims=True)
    probabilities=np.exp(shifted)/z;loss=float(np.mean(np.log(z[:,0])-shifted[np.arange(len(x)),y]))
    residual=probabilities.copy();residual[np.arange(len(x)),y]-=1;residual/=len(x)
    return loss,x.T@residual,residual.sum(axis=0),probabilities··
def fit(records,labels,steps=80):
    if len(labels)!=len(records) or any(y not in LABELS for y in labels):raise ValueError('one supported label per bag required')
    if type(steps) is not int or not 0<=steps<=1000:raise ValueError('steps must be0..1000')
    vocab=vocabulary(records);x=transform(records,vocab);y=np.array([LABELS.index(c) for c in labels],dtype=int)
    w=np.zeros((len(vocab),len(LABELS)));b=np.zeros(len(LABELS));trace=[]
    for step in range(steps+1):
        loss,gw,gb,_=objective(x,y,w,b);trace.append(loss)
        if step==steps:break
        rate=1.
        for _ in range(40):
            nw,nb=w-rate*gw,b-rate*gb;nl,_,_,_=objective(x,y,nw,nb)
            if nl<=loss-1e-4*rate*float(np.sum(gw*gw)+gb@gb):w,b=nw,nb;break
            rate*=.5
        else:raise ArithmeticError('line search failed')
    return {'vocabulary':vocab,'weights':w,'bias':b,'loss_trace':trace}··
def predict(model,records):
    x=transform(records,model['vocabulary'])
    if not len(x):return [],[]
    _,_,_,p=objective(x,np.zeros(len(x),dtype=int),model['weights'],model['bias'])
    return [LABELS[i] for i in np.argmax(p,axis=1)],p.tolist()··
def metrics(gold,predicted):
    if len(gold)!=len(predicted) or any(x not in LABELS for x in list(gold)+list(predicted)):raise ValueError('aligned supported labels required')
    scores={}
    for family in ('employment','location'):
        g=sum(x.startswith(family+':') for x in gold);p=sum(x.startswith(family+':') for x in predicted)
        tp=sum(a==b and a.startswith(family+':') for a,b in zip(gold,predicted))
        scores[family]={'tp':tp,'fp':p-tp,'fn':g-tp,'f1':2*tp/(g+p) if g+p else 0.}
    return {'families':scores,'macro_f1':sum(s['f1'] for s in scores.values())/len(scores),
            'accuracy':sum(a==b for a,b in zip(gold,predicted))/len(gold) if gold else 0.,
            'policy':'Two declared families, exact direction required, other excluded from the mean but its mistakes count; not the official SemEval scorer.'}··
def assert_disjoint_groups(train,test):
    overlap={group_key(r) for r in train}&{group_key(r) for r in test}
    if overlap:raise ValueError('entity-pair leakage across split')··
def example(a,b,words,reverse=False):
    row={'tokens':[a,*words,b],'span1':[0,1],'span2':[len(words)+1,len(words)+2]}
    if reverse:row['span1'],row['span2']=row['span2'],row['span1']
    return {'e1':b if reverse else a,'e2':a if reverse else b,'sentences':[row]}··
def demo():
    train=[example('Ava','Birch',['works','for']),example('Cora','Delta',['works','for'],True),
           example('Elm','Fjord',['is','in']),example('Grove','Harbor',['is','in'],True),
           example('Ivy','Juniper',['met']),example('Kite','Larch',['met'])]
    labels=list(LABELS[:4])+['other','other'];model=fit(train,labels)
    test=[example('Mora','Nova',['works','for']),example('Opal','Pine',['is','in'],True),example('Quartz','Reed',['met'])]
    assert_disjoint_groups(train,test);pred,prob=predict(model,test)
    gold=['employment:e1-e2','location:e2-e1','other']
    hand_gold=['employment:e1-e2','employment:e2-e1','location:e1-e2','other']
    hand_pred=['employment:e2-e1','employment:e2-e1','other','location:e1-e2']
    return {'training':train,'labels':labels,'test':test,'gold':gold,'predictions':pred,'probabilities':prob,
            'vocabulary':model['vocabulary'],'loss_trace':model['loss_trace'],'test_metrics':metrics(gold,pred),
            'direction_error':metrics(hand_gold,hand_pred),'other_inflation':metrics(hand_gold+['other']*20,hand_pred+['other']*20),
            'scope':'Original lexical bag classifier with supplied entity IDs/spans and labels; synthetic test changes names, not templates. No knowledge-base alignment or semantic generalization claim.'}·
if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))Copy
The training vocabulary is fitted once; unseen test features accumulate in a declaredUNK coordinate. The code does not add them to the vocabulary. Eighty deterministic line-search steps reduce mean training loss from1.609438 to0.016209. It uses no penalty and does not claim convergence, a finite maximum-likelihood optimum on separable data, or calibrated confidence.
Feature extraction rejects overlapping or invalid entity spans. Each bag has at most50 sentences of at most100 supplied tokens. A deliberate reversed-pair split is rejected. The code prints all probabilities, losses, vocabulary and metric counts, so the model’s behavior can be inspected without a pretrained encoder.
With a dense N×D feature matrix, linear scoring and a gradient pass cost O(NDK), plus feature extraction. Storing features, parameters and probabilities costs O(ND+DK+NK). Each accepted training step can require several objective evaluations; the line search caps trials at40. The fixed five-class example has no hierarchical output shortcut.
Direction and label balance change the evaluation
For a relation family f, count a true positive only if both family and direction match. Let G_f and P_f be the numbers of gold and predicted labels in that family. A reversed direction contributes bothFP andFN, even though its family is unchanged:
FPf=Pf−TPf,FNf=Gf−TPf,F1,f=2TPfGf+Pf.FP_f=P_f-TP_f,\\qquad FN_f=G_f-TP_f,\\qquad F_{1,f}=\\frac{2TP_f}{G_f+P_f}.FPf​=Pf​−TPf​,FNf​=Gf​−TPf​,F1,f​=Gf​+Pf​2TPf​​.
Average the per-family F1 values over this example’s two declared families. other has no term in the mean, but predicting it for a positive relation creates a false negative, and predicting a relation for a gold other creates a false positive.
Fmacro=1∣F∣∑f∈FF1,f.F_{macro}=\\frac1{|\\mathcal F|}\\sum_{f\\in\\mathcal F}F_{1,f}.Fmacro​=∣F∣1​f∈F∑​F1,f​.
SemEval-2010 Task8 uses a direction-aware macro score over its nine relations while excludingOTHER from the average. Our two-family function illustrates that distinction; it is not the official scorer. Averaging nineteen independent directional-label F1 scores is a different convention. Scoring specification, §3
In the printed error example, employment hasTP=1, FP=1, FN=1, so its F1 is1/2. Location has no correct prediction, so its F1 is0 and the family macro score is1/4. Adding twenty correctly classified other examples raises accuracy from1/4 to21/24 while leaving that macro score unchanged.
The schema permits only one label per pair bag. Multiple true relations, temporal changes and contradictory sentences require richer labels or a different aggregation model. Supplied entity spans also hide detection errors. Evaluate on distinct documents and entity groups with clearly stated annotation scope before making end-to-end claims.
Reverse, pool, calculate and audit·
Keep Ava works for Birch but swap e1 and e2. What must change in the features and label?·
Answer: The argument-order features and the employment direction must reverse. Entity surface words remain excluded. A representation that discards this ordering cannot express the required distinction reliably.·
A bag contains two identical sentences. What happens to the feature vector, and why is this not twice the evidence from independent sources?·
Answer: This program sums occurrences, so every feature count doubles. A copied sentence can be the same underlying observation; aggregation does not establish independence or truth. A different duplicate policy must be stated and evaluated.·
Employment hasTP1/FP1/FN1 and location hasTP0/FP1/FN1. Compute macroF1. Does adding twenty correct other rows improve it?·
Answer: The family scores are1/2 and0, so macroF1=1/4. Extra correct other rows do not change either family count. In the four-row fixture, accuracy nevertheless rises from1/4 to21/24.·
A knowledge base contains an employment relation, but the observed sentence only says that the two entities met. May it be treated as a confirmed employment assertion?·
Answer: No. It can supply a noisy distant label under an explicitly chosen training assumption, but the sentence does not itself express that relation. Keep sentence-level evidence, knowledge-base assertions and model predictions distinct; missing database entries also need an explicit negative-label policy.
A relation label only has meaning under its task definition
Mintz et al. show how an existing relation database can replace some direct annotation while introducing noisy supervision. SemEval’s task instead fixes marked arguments, a relation inventory and an evaluation protocol. These are different training and prediction units, so their reported scores cannot be substituted for one another. Distant supervision architecture Benchmark task
To extend the supplied lexical features, use contextual representations or paths from dependency parsing, retaining the same split and scoring contract. Joint entity/relation extraction must additionally measure entity boundaries and types. Information extraction then addresses how to preserve qualifiers and provenance when turning predictions into records."
```

# Page snapshot

```yaml
- generic [active] [ref=e1]:
  - link "Skip to content" [ref=e2] [cursor=pointer]:
    - /url: "#main"
  - banner [ref=e3]:
    - link "AI Wiki" [ref=e4] [cursor=pointer]:
      - /url: /en/
    - navigation "Main navigation" [ref=e5]:
      - link "Explore" [ref=e6] [cursor=pointer]:
        - /url: /en/
      - link "History" [ref=e7] [cursor=pointer]:
        - /url: /en/history/
      - link "Paths" [ref=e8] [cursor=pointer]:
        - /url: /en/paths/
      - link "Labs" [ref=e9] [cursor=pointer]:
        - /url: /en/labs/
    - button "Search encyclopedia" [ref=e10] [cursor=pointer]:
      - generic [ref=e14]: Search concepts, algorithms, papers…
      - generic [ref=e15]: ⌘ K
    - link "中文 / EN" [ref=e16] [cursor=pointer]:
      - /url: /zh/wiki/relation-extraction/
      - generic [ref=e17]: 中文
      - generic [ref=e18]: /
      - generic [ref=e19]: EN
  - complementary "Knowledge navigation" [ref=e20]:
    - link "Knowledge directory" [ref=e21] [cursor=pointer]:
      - /url: /en/catalogue/
    - navigation [ref=e26]:
      - link "Getting started" [ref=e28] [cursor=pointer]:
        - /url: /en/catalogue/?volume=computing
      - link "History & ideas" [ref=e33] [cursor=pointer]:
        - /url: /en/catalogue/?volume=history
      - link "Math & computing" [ref=e39] [cursor=pointer]:
        - /url: /en/catalogue/?volume=math
      - link "Symbolic AI" [ref=e45] [cursor=pointer]:
        - /url: /en/catalogue/?volume=symbolic
      - link "Machine learning" [ref=e51] [cursor=pointer]:
        - /url: /en/catalogue/?volume=ml
      - link "Deep learning" [ref=e57] [cursor=pointer]:
        - /url: /en/catalogue/?volume=neural
      - link "Language & multimodal" [ref=e63] [cursor=pointer]:
        - /url: /en/catalogue/?volume=nlp
      - link "Agents & robotics" [ref=e69] [cursor=pointer]:
        - /url: /en/catalogue/?volume=robotics
      - link "Engineering & applications" [ref=e74] [cursor=pointer]:
        - /url: /en/catalogue/?volume=systems
      - link "Safety & society" [ref=e79] [cursor=pointer]:
        - /url: /en/catalogue/?volume=safety
    - generic [ref=e84]:
      - link "My learning" [ref=e85] [cursor=pointer]:
        - /url: /en/learning/
      - link "Sources" [ref=e88] [cursor=pointer]:
        - /url: /en/sources/
      - link "Edition & coverage" [ref=e91] [cursor=pointer]:
        - /url: /en/edition/
  - main [ref=e92]:
    - generic [ref=e93]:
      - article [ref=e94]:
        - generic [ref=e95]:
          - link "Encyclopedia" [ref=e96] [cursor=pointer]:
            - /url: /en/catalogue/
          - generic [ref=e97]: /
          - link "Natural language processing" [ref=e98] [cursor=pointer]:
            - /url: /en/catalogue/?volume=nlp
        - 'heading "Relation extraction: the direction is part of the answer" [level=1] [ref=e99]'
        - paragraph [ref=e100]: 关系抽取
        - paragraph [ref=e101]: Build a directional lexical classifier, distinguish distant supervision from sentence evidence, and evaluate relation families.
        - generic [ref=e102]:
          - generic [ref=e104]:
            - button "▱ Prerequisites" [ref=e105] [cursor=pointer]
            - button "Bookmark" [ref=e106] [cursor=pointer]:
              - generic [aria-hidden] [ref=e107]: ☆
              - text: Bookmark
            - button "Mark as read" [ref=e108] [cursor=pointer]:
              - generic [aria-hidden] [ref=e109]: ☐
              - text: Mark as read
          - navigation "Article sections" [ref=e110]:
            - link "Intuition" [ref=e111] [cursor=pointer]:
              - /url: "#intuition"
            - link "Mathematics & method" [ref=e112] [cursor=pointer]:
              - /url: "#theory"
            - link "Implementation" [ref=e113] [cursor=pointer]:
              - /url: "#implementation"
            - link "Exercises" [ref=e114] [cursor=pointer]:
              - /url: "#exercises"
            - link "Research connections" [ref=e115] [cursor=pointer]:
              - /url: "#research"
        - generic [ref=e116]:
          - heading "The right two entities can still give the wrong answer" [level=2] [ref=e117]
          - paragraph [ref=e118]:
            - text: In the invented sentence
            - code [ref=e119]: Ava works for Birch
            - text: ", assume Ava is a person and Birch an employer. Given e1=Ava and e2=Birch, the relation points from e1 to e2. Swap the two supplied arguments and the direction changes, even though the sentence is identical. Finding both names does not finish the task."
          - paragraph [ref=e120]:
            - text: "Relation extraction assigns relations to selected arguments using text and a declared schema. The arguments need not be named entities: SemEval-2010 Task8 supplies two marked nominals and asks for their relation and direction. Its annotation policy also excludes specified speculative and negated cases. A different task may instead retain such cases with explicit qualifiers."
            - link "Task and annotation scope" [ref=e121] [cursor=pointer]:
              - /url: https://aclanthology.org/S10-1006.pdf
          - paragraph [ref=e122]:
            - text: This article’s invented schema has employment and location families, two directions for each, and
            - code [ref=e123]: other
            - text: ": five labels. These are not the benchmark’s nine relation families. Entity IDs and spans are supplied; the program learns a small lexical classifier, not a complete entity detector or knowledge-base population system."
          - figure "Relation direction belongs to the label. Adding twenty correct OTHER cases raises accuracy from 1/4 to 21/24 while the two-family macro F1 remains 1/4." [ref=e124]:
            - img "Relation direction belongs to the label. Adding twenty correct OTHER cases raises accuracy from 1/4 to 21/24 while the two-family macro F1 remains 1/4." [ref=e126]
          - heading "Keep argument order inside the representation" [level=2] [ref=e128]
          - heading "Define the unit before pooling evidence" [level=3] [ref=e129]
          - paragraph [ref=e130]: "For each sentence, record whether e1 occurs first or second, the tokens between the two spans, and conjunctions of those tokens with argument order. Exclude entity surface tokens to avoid memorizing names. Sum these features over the supplied sentences for one ordered entity pair:"
          - generic [ref=e132]:
            - math [ref=e134]:
              - generic [ref=e136]:
                - generic [ref=e137]:
                  - generic [ref=e138]: x
                  - generic [ref=e139]:
                    - generic [ref=e140]: p
                    - generic [ref=e141]: a
                    - generic [ref=e142]: i
                    - generic [ref=e143]: r
                - generic [ref=e144]: =
                - generic [ref=e145]:
                  - generic [ref=e146]: ∑
                  - generic [ref=e147]:
                    - generic [ref=e148]: s
                    - generic [ref=e149]: ∈
                    - generic [ref=e150]: b
                    - generic [ref=e151]: a
                    - generic [ref=e152]: g
                    - generic [ref=e153]: (
                    - generic [ref=e154]:
                      - generic [ref=e155]: e
                      - generic [ref=e156]: "1"
                    - generic [ref=e157]: ","
                    - generic [ref=e158]:
                      - generic [ref=e159]: e
                      - generic [ref=e160]: "2"
                    - generic [ref=e161]: )
                - generic [ref=e162]: ϕ
                - generic [ref=e163]: (
                - generic [ref=e164]: s
                - generic [ref=e165]: ","
                - generic [ref=e166]:
                  - generic [ref=e167]: e
                  - generic [ref=e168]: "1"
                - generic [ref=e169]: ","
                - generic [ref=e170]:
                  - generic [ref=e171]: e
                  - generic [ref=e172]: "2"
                - generic [ref=e173]: )
                - generic [ref=e174]: .
            - generic [aria-hidden] [ref=e175]:
              - generic [ref=e176]:
                - generic [ref=e177]:
                  - text: x
                  - generic [ref=e178]: pair
                - text: =
              - generic [ref=e187]:
                - generic [ref=e191]:
                  - generic [ref=e193]:
                    - text: s∈bag(
                    - generic [ref=e194]:
                      - text: e
                      - generic [ref=e195]: "1"
                    - text: ","
                    - generic [ref=e203]:
                      - text: e
                      - generic [ref=e204]: "2"
                    - text: )
                  - generic [ref=e212]: ∑
                - text: ϕ(s,
                - generic [ref=e216]:
                  - text: e
                  - generic [ref=e217]: "1"
                - text: ","
                - generic [ref=e225]:
                  - text: e
                  - generic [ref=e226]: "2"
                - text: ).
          - paragraph [ref=e234]: This is an explicit count-pooling choice. Repeating a sentence doubles its feature contribution; it is not independent corroboration. The entity IDs group evidence but are not input features. An unordered pair key is used only to prevent the same pair, including its reversed presentation, from leaking across train/test splits.
          - paragraph [ref=e235]:
            - text: Mintz et al.‘s2009 system aggregates features from sentences mentioning an entity pair and trains a multiclass logistic regression model with distant supervision. It motivates examining pooled evidence, but our supplied features and labels are a separate teaching setup.
            - link "Architecture and lexical features, §§4–5.1" [ref=e236] [cursor=pointer]:
              - /url: https://aclanthology.org/P09-1113.pdf
          - heading "Linear logits and a normalized objective" [level=3] [ref=e237]
          - paragraph [ref=e238]: "For D features and K=5 classes, let W have shape D×K and b contain K biases. The column w_k scores class k. Softmax normalizes over the declared labels:"
          - generic [ref=e240]:
            - math [ref=e242]:
              - generic [ref=e244]:
                - generic [ref=e245]:
                  - generic [ref=e246]: z
                  - generic [ref=e247]: k
                - generic [ref=e248]: =
                - generic [ref=e249]:
                  - generic [ref=e250]: x
                  - generic [ref=e251]: ⊤
                - generic [ref=e252]:
                  - generic [ref=e253]: w
                  - generic [ref=e254]: k
                - generic [ref=e255]: +
                - generic [ref=e256]:
                  - generic [ref=e257]: b
                  - generic [ref=e258]: k
                - generic [ref=e259]: ","
                - generic [ref=e260]:
                  - generic [ref=e261]: p
                  - generic [ref=e262]: k
                - generic [ref=e263]: =
                - generic [ref=e264]:
                  - generic [ref=e265]:
                    - generic [ref=e266]: e
                    - generic [ref=e267]:
                      - generic [ref=e268]: z
                      - generic [ref=e269]: k
                  - generic [ref=e270]:
                    - generic [ref=e271]:
                      - generic [ref=e272]: ∑
                      - generic [ref=e273]:
                        - generic [ref=e274]: j
                        - generic [ref=e275]: =
                        - generic [ref=e276]: "1"
                      - generic [ref=e277]: K
                    - generic [ref=e278]:
                      - generic [ref=e279]: e
                      - generic [ref=e280]:
                        - generic [ref=e281]: z
                        - generic [ref=e282]: j
                - generic [ref=e283]: .
            - generic [aria-hidden] [ref=e284]:
              - generic [ref=e285]:
                - generic [ref=e286]:
                  - text: z
                  - generic [ref=e287]: k
                - text: =
              - generic [ref=e295]:
                - generic [ref=e296]:
                  - text: x
                  - generic [ref=e297]: ⊤
                - generic [ref=e302]:
                  - text: w
                  - generic [ref=e303]: k
                - text: +
              - generic [ref=e311]:
                - generic [ref=e312]:
                  - text: b
                  - generic [ref=e313]: k
                - text: ","
                - generic [ref=e321]:
                  - text: p
                  - generic [ref=e322]: k
                - text: =
              - generic [ref=e330]:
                - generic [ref=e335]:
                  - generic [ref=e336]:
                    - generic [ref=e337]:
                      - text: ∑
                      - generic [ref=e341]:
                        - generic [ref=e342]: j=1
                        - generic [ref=e344]: K
                    - generic [ref=e348]:
                      - text: e
                      - generic [ref=e355]:
                        - text: z
                        - generic [ref=e356]: j
                  - generic [ref=e366]:
                    - text: e
                    - generic [ref=e373]:
                      - text: z
                      - generic [ref=e374]: k
                - text: .
          - paragraph [ref=e385]: With one supplied gold label y_i per bag, use mean cross-entropy over N training bags. Subtract each row’s maximum logit before exponentiation; compute the loss from shifted logits without taking the logarithm of an underflowed probability.
          - generic [ref=e387]:
            - math [ref=e389]:
              - generic [ref=e391]:
                - generic [ref=e392]: L
                - generic [ref=e393]: =
                - generic [ref=e394]: −
                - generic [ref=e395]:
                  - generic [ref=e396]: "1"
                  - generic [ref=e397]: "N"
                - generic [ref=e398]:
                  - generic [ref=e399]: ∑
                  - generic [ref=e400]:
                    - generic [ref=e401]: i
                    - generic [ref=e402]: =
                    - generic [ref=e403]: "1"
                  - generic [ref=e404]: "N"
                - generic [ref=e405]: log
                - generic: ⁡
                - generic [ref=e406]:
                  - generic [ref=e407]: p
                  - generic [ref=e408]:
                    - generic [ref=e409]: i
                    - generic [ref=e410]: ","
                    - generic [ref=e411]:
                      - generic [ref=e412]: "y"
                      - generic [ref=e413]: i
                - generic [ref=e414]: .
            - generic [aria-hidden] [ref=e415]:
              - generic [ref=e416]: L =
              - generic [ref=e417]:
                - text: −
                - generic [ref=e422]:
                  - generic [ref=e423]: "N"
                  - generic [ref=e425]: "1"
                - generic [ref=e432]:
                  - generic [ref=e433]: i=1
                  - generic [ref=e435]: ∑
                  - generic [ref=e436]: "N"
                - generic [ref=e440]: log
                - generic [ref=e441]:
                  - text: p
                  - generic [ref=e447]:
                    - text: i,
                    - generic [ref=e448]:
                      - text: "y"
                      - generic [ref=e449]: i
                - text: .
          - paragraph [ref=e460]: "If Y is the one-hot gold matrix, the complete gradients are:"
          - generic [ref=e462]:
            - math [ref=e464]:
              - generic [ref=e466]:
                - generic [ref=e467]:
                  - generic [ref=e468]: ∇
                  - generic [ref=e469]: W
                - generic [ref=e470]: L
                - generic [ref=e471]: =
                - generic [ref=e472]:
                  - generic [ref=e473]: "1"
                  - generic [ref=e474]: "N"
                - generic [ref=e475]:
                  - generic [ref=e476]: X
                  - generic [ref=e477]: ⊤
                - generic [ref=e478]: (
                - generic [ref=e479]: P
                - generic [ref=e480]: −
                - generic [ref=e481]: "Y"
                - generic [ref=e482]: )
                - generic [ref=e483]: ","
                - generic [ref=e484]:
                  - generic [ref=e485]: ∇
                  - generic [ref=e486]: b
                - generic [ref=e487]: L
                - generic [ref=e488]: =
                - generic [ref=e489]:
                  - generic [ref=e490]: "1"
                  - generic [ref=e491]: "N"
                - generic [ref=e492]:
                  - generic [ref=e493]: ∑
                  - generic [ref=e494]: i
                - generic [ref=e495]: (
                - generic [ref=e496]:
                  - generic [ref=e497]: P
                  - generic [ref=e498]: i
                - generic [ref=e499]: −
                - generic [ref=e500]:
                  - generic [ref=e501]: "Y"
                  - generic [ref=e502]: i
                - generic [ref=e503]: )
                - generic [ref=e504]: .
            - generic [aria-hidden] [ref=e505]:
              - generic [ref=e506]:
                - generic [ref=e507]:
                  - text: ∇
                  - generic [ref=e508]: W
                - text: L =
              - generic [ref=e516]:
                - generic [ref=e521]:
                  - generic [ref=e522]: "N"
                  - generic [ref=e524]: "1"
                - generic [ref=e528]:
                  - text: X
                  - generic [ref=e529]: ⊤
                - text: (P −
              - generic [ref=e534]:
                - text: Y),
                - generic [ref=e535]:
                  - text: ∇
                  - generic [ref=e536]: b
                - text: L =
              - generic [ref=e544]:
                - generic [ref=e549]:
                  - generic [ref=e550]: "N"
                  - generic [ref=e552]: "1"
                - generic [ref=e559]:
                  - generic [ref=e560]: i
                  - generic [ref=e561]: ∑
                - text: (
                - generic [ref=e565]:
                  - text: P
                  - generic [ref=e566]: i
                - text: −
              - generic [ref=e574]:
                - generic [ref=e575]:
                  - text: "Y"
                  - generic [ref=e576]: i
                - text: ).
          - paragraph [ref=e584]: At zero weights and biases, all five classes have probability1/5 and each bag’s loss is log5. For one bag with features [1,2] and gold class0, the bias gradient is[-4/5,1/5,1/5,1/5,1/5]. The weight gradient multiplies that row by each feature value. This hand case and every parameter of a separate25-parameter fixture are checked.
          - heading "Weak labels are a different kind of evidence" [level=3] [ref=e585]
          - paragraph [ref=e586]:
            - text: A knowledge base may say that a person works for a company, while a sentence containing both names merely says they met. Mintz et al. describe the noisy distant-supervision assumption and combine features across occurrences. A database relation does not turn every co-occurrence into a sentence-level assertion.
            - link "Distant supervision, §4" [ref=e587] [cursor=pointer]:
              - /url: https://aclanthology.org/P09-1113.pdf
          - paragraph [ref=e588]:
            - text: Likewise, absence from an incomplete knowledge base is not proof of
            - code [ref=e589]: other
            - text: . Before training, decide whether an absent relation is unknown, an explicitly annotated negative, or a closed-world assumption. The program below receives explicit synthetic labels; it does not silently manufacture negatives from missing database entries.
          - heading "Fit a complete directional classifier" [level=2] [ref=e590]
          - paragraph [ref=e591]:
            - text: Use Python3.12 and NumPy1.26. Six invented training pairs provide
            - code [ref=e592]: works for
            - text: ","
            - code [ref=e593]: is in
            - text: and
            - code [ref=e594]: met
            - text: templates. The three test pairs use different entity IDs but reuse those templates. A perfect result here checks the implemented mechanics, not semantic generalization to unseen language.
          - generic [ref=e595]:
            - code [ref=e596]:
              - generic [ref=e597]: "\"\"\"Original directed relation classifier with entity-pair bags and family metrics.\"\"\""
              - generic [ref=e598]: from collections import Counter
              - generic [ref=e599]: import json,math
              - generic [ref=e600]: import numpy as np
              - generic [ref=e601]: LABELS=('employment:e1-e2','employment:e2-e1','location:e1-e2','location:e2-e1','other')
              - generic [ref=e602]: "def group_key(record):"
              - generic [ref=e603]: ids=[record.get(k) for k in ('e1','e2')]
              - generic [ref=e604]: if any(not isinstance(x,str) or not x for x in ids) or ids[0]==ids[1]:raise ValueError('distinct stable entity IDs required')
              - generic [ref=e605]: return tuple(sorted(ids))
              - generic [ref=e606]: "def features(record):"
              - generic [ref=e607]: group_key(record);rows=record.get('sentences')
              - generic [ref=e608]: if not isinstance(rows,list) or not 1<=len(rows)<=50:raise ValueError('one to50 sentences required')
              - generic [ref=e609]: counts=Counter()
              - generic [ref=e610]: "for row in rows:"
              - generic [ref=e611]: tokens=row['tokens'];spans=[row['span1'],row['span2']]
              - generic [ref=e612]: "if not isinstance(tokens,list) or not 1<=len(tokens)<=100 or any(not isinstance(w,str) or not w for w in tokens):"
              - generic [ref=e613]: raise ValueError('one to100 nonempty tokens required')
              - generic [ref=e614]: "for span in spans:"
              - generic [ref=e615]: if len(span)!=2 or any(type(x) is not int for x in span) or not 0<=span[0]<span[1]<=len(tokens):raise ValueError('invalid entity span')
              - generic [ref=e616]: a,b=sorted(spans)
              - generic [ref=e617]: if a[1]>b[0]:raise ValueError('entity spans must not overlap')
              - generic [ref=e618]: order='first' if spans[0]==a else 'second';counts['order:'+order]+=1
              - generic [ref=e619]: "# Entity surface tokens are intentionally excluded, avoiding name memorization."
              - generic [ref=e620]: "for word in tokens[a[1]:b[0]]:"
              - generic [ref=e621]: counts['between:'+word.casefold()]+=1;counts['directed:'+order+':'+word.casefold()]+=1
              - generic [ref=e622]: return counts
              - generic [ref=e623]: "def vocabulary(records):"
              - generic [ref=e624]: return ['<UNK>']+sorted(set().union(*(features(r).keys() for r in records)))
              - generic [ref=e625]: "def transform(records,vocab):"
              - generic [ref=e626]: if not vocab or vocab[0]!='<UNK>' or len(set(vocab))!=len(vocab):raise ValueError('unique training vocabulary with UNK required')
              - generic [ref=e627]: "index={w:i for i,w in enumerate(vocab)};x=np.zeros((len(records),len(vocab)))"
              - generic [ref=e628]: "for row,record in enumerate(records):"
              - generic [ref=e629]: for term,count in features(record).items():x[row,index.get(term,0)]+=count
              - generic [ref=e630]: return x
              - generic [ref=e631]: "def objective(x,y,w,b):"
              - generic [ref=e632]: x,y,w,b=np.asarray(x,dtype=float),np.asarray(y),np.asarray(w,dtype=float),np.asarray(b,dtype=float)
              - generic [ref=e633]: if x.ndim!=2 or not len(x) or w.shape!=(x.shape[1],len(LABELS)) or b.shape!=(len(LABELS),):raise ValueError('feature/model shapes')
              - generic [ref=e634]: if y.shape!=(len(x),) or y.dtype.kind not in 'iu' or np.any(y<0) or np.any(y>=len(LABELS)):raise ValueError('class indices')
              - generic [ref=e635]: if any(not np.isfinite(a).all() or np.any(np.abs(a)>1e100) for a in (x,w,b)):raise ValueError('finite bounded arrays required')
              - generic [ref=e636]: scores=x@w+b;shifted=scores-scores.max(axis=1,keepdims=True);z=np.exp(shifted).sum(axis=1,keepdims=True)
              - generic [ref=e637]: probabilities=np.exp(shifted)/z;loss=float(np.mean(np.log(z[:,0])-shifted[np.arange(len(x)),y]))
              - generic [ref=e638]: residual=probabilities.copy();residual[np.arange(len(x)),y]-=1;residual/=len(x)
              - generic [ref=e639]: return loss,x.T@residual,residual.sum(axis=0),probabilities
              - generic [ref=e640]: "def fit(records,labels,steps=80):"
              - generic [ref=e641]: if len(labels)!=len(records) or any(y not in LABELS for y in labels):raise ValueError('one supported label per bag required')
              - generic [ref=e642]: if type(steps) is not int or not 0<=steps<=1000:raise ValueError('steps must be0..1000')
              - generic [ref=e643]: vocab=vocabulary(records);x=transform(records,vocab);y=np.array([LABELS.index(c) for c in labels],dtype=int)
              - generic [ref=e644]: w=np.zeros((len(vocab),len(LABELS)));b=np.zeros(len(LABELS));trace=[]
              - generic [ref=e645]: "for step in range(steps+1):"
              - generic [ref=e646]: loss,gw,gb,_=objective(x,y,w,b);trace.append(loss)
              - generic [ref=e647]: if step==steps:break
              - generic [ref=e648]: rate=1.
              - generic [ref=e649]: "for _ in range(40):"
              - generic [ref=e650]: nw,nb=w-rate*gw,b-rate*gb;nl,_,_,_=objective(x,y,nw,nb)
              - generic [ref=e651]: if nl<=loss-1e-4*rate*float(np.sum(gw*gw)+gb@gb):w,b=nw,nb;break
              - generic [ref=e652]: rate*=.5
              - generic [ref=e653]: else:raise ArithmeticError('line search failed')
              - generic [ref=e654]: "return {'vocabulary':vocab,'weights':w,'bias':b,'loss_trace':trace}"
              - generic [ref=e655]: "def predict(model,records):"
              - generic [ref=e656]: x=transform(records,model['vocabulary'])
              - generic [ref=e657]: if not len(x):return [],[]
              - generic [ref=e658]: _,_,_,p=objective(x,np.zeros(len(x),dtype=int),model['weights'],model['bias'])
              - generic [ref=e659]: return [LABELS[i] for i in np.argmax(p,axis=1)],p.tolist()
              - generic [ref=e660]: "def metrics(gold,predicted):"
              - generic [ref=e661]: if len(gold)!=len(predicted) or any(x not in LABELS for x in list(gold)+list(predicted)):raise ValueError('aligned supported labels required')
              - generic [ref=e662]: "scores={}"
              - generic [ref=e663]: "for family in ('employment','location'):"
              - generic [ref=e664]: g=sum(x.startswith(family+':') for x in gold);p=sum(x.startswith(family+':') for x in predicted)
              - generic [ref=e665]: tp=sum(a==b and a.startswith(family+':') for a,b in zip(gold,predicted))
              - generic [ref=e666]: "scores[family]={'tp':tp,'fp':p-tp,'fn':g-tp,'f1':2*tp/(g+p) if g+p else 0.}"
              - generic [ref=e667]: "return {'families':scores,'macro_f1':sum(s['f1'] for s in scores.values())/len(scores),"
              - generic [ref=e668]: "'accuracy':sum(a==b for a,b in zip(gold,predicted))/len(gold) if gold else 0.,"
              - generic [ref=e669]: "'policy':'Two declared families, exact direction required, other excluded from the mean but its mistakes count; not the official SemEval scorer.'}"
              - generic [ref=e670]: "def assert_disjoint_groups(train,test):"
              - generic [ref=e671]: "overlap={group_key(r) for r in train}&{group_key(r) for r in test}"
              - generic [ref=e672]: if overlap:raise ValueError('entity-pair leakage across split')
              - generic [ref=e673]: "def example(a,b,words,reverse=False):"
              - generic [ref=e674]: "row={'tokens':[a,*words,b],'span1':[0,1],'span2':[len(words)+1,len(words)+2]}"
              - generic [ref=e675]: if reverse:row['span1'],row['span2']=row['span2'],row['span1']
              - generic [ref=e676]: "return {'e1':b if reverse else a,'e2':a if reverse else b,'sentences':[row]}"
              - generic [ref=e677]: "def demo():"
              - generic [ref=e678]: train=[example('Ava','Birch',['works','for']),example('Cora','Delta',['works','for'],True),
              - generic [ref=e679]: example('Elm','Fjord',['is','in']),example('Grove','Harbor',['is','in'],True),
              - generic [ref=e680]: example('Ivy','Juniper',['met']),example('Kite','Larch',['met'])]
              - generic [ref=e681]: labels=list(LABELS[:4])+['other','other'];model=fit(train,labels)
              - generic [ref=e682]: test=[example('Mora','Nova',['works','for']),example('Opal','Pine',['is','in'],True),example('Quartz','Reed',['met'])]
              - generic [ref=e683]: assert_disjoint_groups(train,test);pred,prob=predict(model,test)
              - generic [ref=e684]: gold=['employment:e1-e2','location:e2-e1','other']
              - generic [ref=e685]: hand_gold=['employment:e1-e2','employment:e2-e1','location:e1-e2','other']
              - generic [ref=e686]: hand_pred=['employment:e2-e1','employment:e2-e1','other','location:e1-e2']
              - generic [ref=e687]: "return {'training':train,'labels':labels,'test':test,'gold':gold,'predictions':pred,'probabilities':prob,"
              - generic [ref=e688]: "'vocabulary':model['vocabulary'],'loss_trace':model['loss_trace'],'test_metrics':metrics(gold,pred),"
              - generic [ref=e689]: "'direction_error':metrics(hand_gold,hand_pred),'other_inflation':metrics(hand_gold+['other']*20,hand_pred+['other']*20),"
              - generic [ref=e690]: "'scope':'Original lexical bag classifier with supplied entity IDs/spans and labels; synthetic test changes names, not templates. No knowledge-base alignment or semantic generalization claim.'}"
              - generic [ref=e691]: if __name__=='__main__':print(json.dumps(demo(),indent=2,allow_nan=False))
            - button "Copy" [ref=e692] [cursor=pointer]
          - paragraph [ref=e693]: The training vocabulary is fitted once; unseen test features accumulate in a declaredUNK coordinate. The code does not add them to the vocabulary. Eighty deterministic line-search steps reduce mean training loss from1.609438 to0.016209. It uses no penalty and does not claim convergence, a finite maximum-likelihood optimum on separable data, or calibrated confidence.
          - paragraph [ref=e694]: Feature extraction rejects overlapping or invalid entity spans. Each bag has at most50 sentences of at most100 supplied tokens. A deliberate reversed-pair split is rejected. The code prints all probabilities, losses, vocabulary and metric counts, so the model’s behavior can be inspected without a pretrained encoder.
          - paragraph [ref=e695]: With a dense N×D feature matrix, linear scoring and a gradient pass cost O(NDK), plus feature extraction. Storing features, parameters and probabilities costs O(ND+DK+NK). Each accepted training step can require several objective evaluations; the line search caps trials at40. The fixed five-class example has no hierarchical output shortcut.
          - heading "Direction and label balance change the evaluation" [level=2] [ref=e696]
          - paragraph [ref=e697]: "For a relation family f, count a true positive only if both family and direction match. Let G_f and P_f be the numbers of gold and predicted labels in that family. A reversed direction contributes bothFP andFN, even though its family is unchanged:"
          - generic [ref=e699]:
            - math [ref=e701]:
              - generic [ref=e703]:
                - generic [ref=e704]: F
                - generic [ref=e705]:
                  - generic [ref=e706]: P
                  - generic [ref=e707]: f
                - generic [ref=e708]: =
                - generic [ref=e709]:
                  - generic [ref=e710]: P
                  - generic [ref=e711]: f
                - generic [ref=e712]: −
                - generic [ref=e713]: T
                - generic [ref=e714]:
                  - generic [ref=e715]: P
                  - generic [ref=e716]: f
                - generic [ref=e717]: ","
                - generic [ref=e718]: F
                - generic [ref=e719]:
                  - generic [ref=e720]: "N"
                  - generic [ref=e721]: f
                - generic [ref=e722]: =
                - generic [ref=e723]:
                  - generic [ref=e724]: G
                  - generic [ref=e725]: f
                - generic [ref=e726]: −
                - generic [ref=e727]: T
                - generic [ref=e728]:
                  - generic [ref=e729]: P
                  - generic [ref=e730]: f
                - generic [ref=e731]: ","
                - generic [ref=e732]:
                  - generic [ref=e733]: F
                  - generic [ref=e734]:
                    - generic [ref=e735]: "1"
                    - generic [ref=e736]: ","
                    - generic [ref=e737]: f
                - generic [ref=e738]: =
                - generic [ref=e739]:
                  - generic [ref=e740]:
                    - generic [ref=e741]: "2"
                    - generic [ref=e742]: T
                    - generic [ref=e743]:
                      - generic [ref=e744]: P
                      - generic [ref=e745]: f
                  - generic [ref=e746]:
                    - generic [ref=e747]:
                      - generic [ref=e748]: G
                      - generic [ref=e749]: f
                    - generic [ref=e750]: +
                    - generic [ref=e751]:
                      - generic [ref=e752]: P
                      - generic [ref=e753]: f
                - generic [ref=e754]: .
            - generic [aria-hidden] [ref=e755]:
              - generic [ref=e756]:
                - text: F
                - generic [ref=e757]:
                  - text: P
                  - generic [ref=e758]: f
                - text: =
              - generic [ref=e766]:
                - generic [ref=e767]:
                  - text: P
                  - generic [ref=e768]: f
                - text: −
              - generic [ref=e776]:
                - text: T
                - generic [ref=e777]:
                  - text: P
                  - generic [ref=e778]: f
                - text: ", F"
                - generic [ref=e786]:
                  - text: "N"
                  - generic [ref=e787]: f
                - text: =
              - generic [ref=e795]:
                - generic [ref=e796]:
                  - text: G
                  - generic [ref=e797]: f
                - text: −
              - generic [ref=e805]:
                - text: T
                - generic [ref=e806]:
                  - text: P
                  - generic [ref=e807]: f
                - text: ","
                - generic [ref=e815]:
                  - text: F
                  - generic [ref=e816]: 1,f
                - text: =
              - generic [ref=e825]:
                - generic [ref=e830]:
                  - generic [ref=e831]:
                    - generic [ref=e832]:
                      - text: G
                      - generic [ref=e833]: f
                    - text: +
                    - generic [ref=e841]:
                      - text: P
                      - generic [ref=e842]: f
                  - generic [ref=e851]:
                    - text: 2T
                    - generic [ref=e852]:
                      - text: P
                      - generic [ref=e853]: f
                - text: .
          - paragraph [ref=e864]:
            - text: Average the per-family F1 values over this example’s two declared families.
            - code [ref=e865]: other
            - text: has no term in the mean, but predicting it for a positive relation creates a false negative, and predicting a relation for a gold
            - code [ref=e866]: other
            - text: creates a false positive.
          - generic [ref=e868]:
            - math [ref=e870]:
              - generic [ref=e872]:
                - generic [ref=e873]:
                  - generic [ref=e874]: F
                  - generic [ref=e875]:
                    - generic [ref=e876]: m
                    - generic [ref=e877]: a
                    - generic [ref=e878]: c
                    - generic [ref=e879]: r
                    - generic [ref=e880]: o
                - generic [ref=e881]: =
                - generic [ref=e882]:
                  - generic [ref=e883]: "1"
                  - generic [ref=e884]:
                    - generic [ref=e885]: ∣
                    - generic [ref=e886]: F
                    - generic [ref=e887]: ∣
                - generic [ref=e888]:
                  - generic [ref=e889]: ∑
                  - generic [ref=e890]:
                    - generic [ref=e891]: f
                    - generic [ref=e892]: ∈
                    - generic [ref=e893]: F
                - generic [ref=e894]:
                  - generic [ref=e895]: F
                  - generic [ref=e896]:
                    - generic [ref=e897]: "1"
                    - generic [ref=e898]: ","
                    - generic [ref=e899]: f
                - generic [ref=e900]: .
            - generic [aria-hidden] [ref=e901]:
              - generic [ref=e902]:
                - generic [ref=e903]:
                  - text: F
                  - generic [ref=e904]: macro
                - text: =
              - generic [ref=e913]:
                - generic [ref=e918]:
                  - generic [ref=e919]: ∣F∣
                  - generic [ref=e921]: "1"
                - generic [ref=e928]:
                  - generic [ref=e929]: f∈F
                  - generic [ref=e931]: ∑
                - generic [ref=e935]:
                  - text: F
                  - generic [ref=e936]: 1,f
                - text: .
          - paragraph [ref=e945]:
            - text: SemEval-2010 Task8 uses a direction-aware macro score over its nine relations while excludingOTHER from the average. Our two-family function illustrates that distinction; it is not the official scorer. Averaging nineteen independent directional-label F1 scores is a different convention.
            - link "Scoring specification, §3" [ref=e946] [cursor=pointer]:
              - /url: https://aclanthology.org/S10-1006.pdf
          - paragraph [ref=e947]:
            - text: In the printed error example, employment hasTP=1, FP=1, FN=1, so its F1 is1/2. Location has no correct prediction, so its F1 is0 and the family macro score is1/4. Adding twenty correctly classified
            - code [ref=e948]: other
            - text: examples raises accuracy from1/4 to21/24 while leaving that macro score unchanged.
          - paragraph [ref=e949]: The schema permits only one label per pair bag. Multiple true relations, temporal changes and contradictory sentences require richer labels or a different aggregation model. Supplied entity spans also hide detection errors. Evaluate on distinct documents and entity groups with clearly stated annotation scope before making end-to-end claims.
          - heading "Reverse, pool, calculate and audit" [level=2] [ref=e950]
          - list [ref=e951]:
            - listitem [ref=e952]:
              - text: Keep
              - code [ref=e953]: Ava works for Birch
              - text: but swap e1 and e2. What must change in the features and label?
          - paragraph [ref=e954]:
            - strong [ref=e955]: "Answer:"
            - text: The argument-order features and the employment direction must reverse. Entity surface words remain excluded. A representation that discards this ordering cannot express the required distinction reliably.
          - list [ref=e956]:
            - listitem [ref=e957]: A bag contains two identical sentences. What happens to the feature vector, and why is this not twice the evidence from independent sources?
          - paragraph [ref=e958]:
            - strong [ref=e959]: "Answer:"
            - text: This program sums occurrences, so every feature count doubles. A copied sentence can be the same underlying observation; aggregation does not establish independence or truth. A different duplicate policy must be stated and evaluated.
          - list [ref=e960]:
            - listitem [ref=e961]:
              - text: Employment hasTP1/FP1/FN1 and location hasTP0/FP1/FN1. Compute macroF1. Does adding twenty correct
              - code [ref=e962]: other
              - text: rows improve it?
          - paragraph [ref=e963]:
            - strong [ref=e964]: "Answer:"
            - text: The family scores are1/2 and0, so macroF1=1/4. Extra correct
            - code [ref=e965]: other
            - text: rows do not change either family count. In the four-row fixture, accuracy nevertheless rises from1/4 to21/24.
          - list [ref=e966]:
            - listitem [ref=e967]: A knowledge base contains an employment relation, but the observed sentence only says that the two entities met. May it be treated as a confirmed employment assertion?
          - paragraph [ref=e968]:
            - strong [ref=e969]: "Answer:"
            - text: No. It can supply a noisy distant label under an explicitly chosen training assumption, but the sentence does not itself express that relation. Keep sentence-level evidence, knowledge-base assertions and model predictions distinct; missing database entries also need an explicit negative-label policy.
          - heading "A relation label only has meaning under its task definition" [level=2] [ref=e970]
          - paragraph [ref=e971]:
            - text: Mintz et al. show how an existing relation database can replace some direct annotation while introducing noisy supervision. SemEval’s task instead fixes marked arguments, a relation inventory and an evaluation protocol. These are different training and prediction units, so their reported scores cannot be substituted for one another.
            - link "Distant supervision architecture" [ref=e972] [cursor=pointer]:
              - /url: https://aclanthology.org/P09-1113.pdf
            - link "Benchmark task" [ref=e973] [cursor=pointer]:
              - /url: https://aclanthology.org/S10-1006.pdf
          - paragraph [ref=e974]:
            - text: To extend the supplied lexical features, use
            - link "contextual representations" [ref=e975] [cursor=pointer]:
              - /url: /en/wiki/contextual-embeddings/
            - text: or paths from
            - link "dependency parsing" [ref=e976] [cursor=pointer]:
              - /url: /en/wiki/dependency-parsing/
            - text: ", retaining the same split and scoring contract. Joint entity/relation extraction must additionally measure entity boundaries and types."
            - link "Information extraction" [ref=e977] [cursor=pointer]:
              - /url: /en/catalogue/?q=information-extraction
            - text: then addresses how to preserve qualifiers and provenance when turning predictions into records.
        - region "Knowledge check" [ref=e980]:
          - heading "Make a prediction, then check" [level=2] [ref=e981]
          - paragraph [ref=e982]: A predicted employment relation has the correct family but reversed direction. How does this example score it?
          - group "Choose one answer" [ref=e983]:
            - generic [ref=e985]:
              - radio "One false positive and one false negative within employment." [ref=e986]
              - text: One false positive and one false negative within employment.
            - generic [ref=e987]:
              - radio "A true positive because the family is correct." [ref=e988]
              - text: A true positive because the family is correct.
            - generic [ref=e989]:
              - radio "Ignore the example as OTHER." [ref=e990]
              - text: Ignore the example as OTHER.
          - button "Check answer" [disabled] [ref=e991]
        - generic [ref=e992]:
          - heading "Learning objectives" [level=2] [ref=e993]
          - list [ref=e994]:
            - listitem [ref=e995]: Define relation direction, label scope and supplied-argument assumptions.
            - listitem [ref=e996]: Train a linear softmax classifier on direction-aware entity-pair features.
            - listitem [ref=e997]: Distinguish a sentence claim from knowledge-base distant supervision.
            - listitem [ref=e998]: Evaluate relation families with exact direction and group-safe splits.
          - heading "Prerequisites & connections" [level=2] [ref=e999]
          - list [ref=e1000]:
            - listitem [ref=e1001]:
              - link "Named entity recognition" [ref=e1002] [cursor=pointer]:
                - /url: /en/wiki/named-entity-recognition/
            - listitem [ref=e1003]:
              - link "Softmax" [ref=e1004] [cursor=pointer]:
                - /url: /en/wiki/softmax/
            - listitem [ref=e1005]:
              - link "Gradient checking" [ref=e1006] [cursor=pointer]:
                - /url: /en/wiki/gradient-checking/
            - listitem [ref=e1007]:
              - link "Bag-of-words models" [ref=e1008] [cursor=pointer]:
                - /url: /en/wiki/bag-of-words/
          - link "Explore related knowledge →" [ref=e1009] [cursor=pointer]:
            - /url: /en/graph/?topic=relation-extraction
        - generic [ref=e1010]:
          - heading "References" [level=2] [ref=e1011]
          - list [ref=e1012]:
            - listitem [ref=e1013]:
              - link "Distant supervision for relation extraction without labeled data" [ref=e1014] [cursor=pointer]:
                - /url: https://aclanthology.org/P09-1113.pdf
              - text: Mike Mintz, Steven Bills, Rion Snow and Daniel Jurafsky · 2009
            - listitem [ref=e1015]:
              - 'link "SemEval-2010 Task8: Multi-Way Classification of Semantic Relations between Pairs of Nominals" [ref=e1016] [cursor=pointer]':
                - /url: https://aclanthology.org/S10-1006.pdf
              - text: Iris Hendrickx, Su Nam Kim, Zornitsa Kozareva, Preslav Nakov, Diarmuid Ó Séaghdha, Sebastian Padó, Marco Pennacchiotti, Lorenza Romano and Stan Szpakowicz · 2010
          - paragraph [ref=e1017]: "Version1 · Editorial status: Recorded technical checks completed"
          - group [ref=e1018]:
            - generic "View technical check record (AI)" [ref=e1019]
        - generic [ref=e1020]:
          - paragraph [ref=e1021]: Related topics
          - navigation "Related topics" [ref=e1022]:
            - link "Information extraction →" [ref=e1023] [cursor=pointer]:
              - /url: /en/wiki/information-extraction/
            - link "Knowledge graphs →" [ref=e1024] [cursor=pointer]:
              - /url: /en/wiki/knowledge-graphs/
      - complementary [ref=e1025]:
        - heading "On this page" [level=2] [ref=e1026]
        - link "Intuition" [ref=e1027] [cursor=pointer]:
          - /url: "#intuition"
        - link "Mathematics & method" [ref=e1028] [cursor=pointer]:
          - /url: "#theory"
        - link "Implementation" [ref=e1029] [cursor=pointer]:
          - /url: "#implementation"
        - link "Limitations" [ref=e1030] [cursor=pointer]:
          - /url: "#limitations"
        - link "Exercises" [ref=e1031] [cursor=pointer]:
          - /url: "#exercises"
        - link "Research connections" [ref=e1032] [cursor=pointer]:
          - /url: "#research"
        - link "Prerequisites" [ref=e1033] [cursor=pointer]:
          - /url: "#prerequisites"
        - link "References" [ref=e1034] [cursor=pointer]:
          - /url: "#references"
        - generic [ref=e1035]:
          - paragraph [ref=e1036]: Source material
          - link "Distant supervision for relation extraction without labeled data ↗" [ref=e1037] [cursor=pointer]:
            - /url: https://aclanthology.org/P09-1113.pdf
    - generic [ref=e1038]:
      - generic [ref=e1039]: Work in progress · 710 readable articles · Edition cutoff 2026-09-04
      - link "View coverage & editorial status →" [ref=e1040] [cursor=pointer]:
        - /url: /en/edition/
```

# Test source

```ts
  1  | import { test, expect } from '@playwright/test';
  2  | import { readFileSync } from 'node:fs';
  3  | 
  4  | const audit = JSON.parse(readFileSync('editorial/pending-015/spacing-evidence-015b/ast-audit.json', 'utf8')) as {
  5  |   changes: { path: string; before: string; after: string }[];
  6  | };
  7  | const topics = [...new Set(audit.changes.map(row => row.path.split('/').at(-1)!.replace('.mdx', '')))];
  8  | 
  9  | for (const slug of topics) {
  10 |   test(`English whitespace preserves ${slug} reading, code and formula payloads`, async ({ page }) => {
  11 |     const errors: string[] = [];
  12 |     page.on('pageerror', e => errors.push(e.message));
  13 |     page.on('console', m => { if (['error', 'warning'].includes(m.type())) errors.push(m.text()); });
  14 |     const response = await page.goto(`/en/wiki/${slug}/`);
  15 |     expect(response?.status()).toBe(200);
  16 |     await expect(page.locator('h1')).not.toHaveText('');
  17 |     expect(await page.title()).toContain(await page.locator('h1').innerText());
  18 |     await expect(page.locator('astro-error-overlay, .katex-error')).toHaveCount(0);
  19 |     const prose = await page.locator('.article-prose').textContent();
  20 |     for (const change of audit.changes.filter(row => row.path.endsWith(`/${slug}.mdx`))) {
> 21 |       expect(prose).toContain(change.after);
     |                     ^ Error: expect(received).toContain(expected) // indexOf
  22 |     }
  23 |     const source = readFileSync(`src/content/articles/en/${slug}.mdx`, 'utf8');
  24 |     const programs = [...source.matchAll(/```python\n([\s\S]*?)\n```/g)].map(m => m[1]);
  25 |     const renderedPrograms = await page.locator('.article-prose pre[data-language="python"] code').allTextContents();
  26 |     expect(renderedPrograms.map(p => p.trimEnd())).toEqual(programs.map(p => p.trimEnd()));
  27 |     const annotations = await page.locator('.article-prose annotation[encoding="application/x-tex"]').allTextContents();
  28 |     for (const tex of annotations) expect(source).toContain(tex.trim());
  29 |     for (const width of [390, 1536]) {
  30 |       await page.setViewportSize({ width, height: 1050 });
  31 |       expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true);
  32 |       if (['policy-gradients', 'trpo'].includes(slug)) {
  33 |         await page.screenshot({ path: `/tmp/aiwiki-015b-spacing-${slug}-${width}.png` });
  34 |       }
  35 |     }
  36 |     await page.locator('[data-language-switch]').click();
  37 |     await expect(page).toHaveURL(new RegExp(`/zh/wiki/${slug}/$`));
  38 |     await expect(page.locator('h1')).not.toHaveText('');
  39 |     await page.locator('[data-language-switch]').click();
  40 |     await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/$`));
  41 |     await page.locator('.article-tabs a[href="#theory"]').focus();
  42 |     await page.keyboard.press('Enter');
  43 |     await expect(page).toHaveURL(new RegExp(`/en/wiki/${slug}/#theory$`));
  44 |     expect(errors).toEqual([]);
  45 |   });
  46 | }
  47 | 
```