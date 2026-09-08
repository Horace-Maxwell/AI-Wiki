"""Original token boundary and weighted dictionary segmentation experiment.

No normalization, pretrained tokenizer or universal linguistic-boundary claim.
All offsets name their unit; removed whitespace is retained as reconstruction
gaps. The dictionary model is a supplied finite weighted DAG, not a trained LM.
"""
import json
import math
import re


def scalar_text(text):
    if not isinstance(text,str) or any(0xD800<=ord(c)<=0xDFFF for c in text):
        raise ValueError('A Unicode string without surrogate code points is required')
    return text


def trace_spans(text,spans):
    text=scalar_text(text);spans=list(spans);prefix=[0]
    for character in text:prefix.append(prefix[-1]+len(character.encode('utf-8')))
    rows=[];previous=0
    for pair in spans:
        if not isinstance(pair,(tuple,list)) or len(pair)!=2:raise ValueError('Pairs of code-point offsets required')
        start,end=pair
        if type(start) is not int or type(end) is not int or not previous<=start<end<=len(text):
            raise ValueError('Sorted, nonoverlapping, nonempty in-range spans required')
        rows.append({'text':text[start:end],'codepoint_span':[start,end],
                     'utf8_span':[prefix[start],prefix[end]],'gap':text[previous:start]})
        previous=end
    return {'raw':text,'tokens':rows,'tail':text[previous:],'units':'half-open code-point and UTF-8 byte spans'}


def reconstruct(trace):
    return ''.join(row['gap']+row['text'] for row in trace['tokens'])+trace['tail']


def tokenize(text,policy):
    text=scalar_text(text)
    if policy=='codepoint':spans=[(i,i+1) for i in range(len(text))]
    elif policy=='whitespace':spans=[match.span() for match in re.finditer(r'\S+',text)]
    elif policy=='regex':
        # This chosen pattern groups word characters and internal apostrophes.
        # It does not implement grapheme clusters or language-specific words.
        spans=[match.span() for match in re.finditer(r"\w+(?:['’]\w+)*|[^\w\s]",text)]
    else:raise ValueError('Choose codepoint, whitespace or regex')
    return trace_spans(text,spans)


def checked_dictionary(text,lexicon,unknown_cost):
    scalar_text(text)
    if len(text)>256 or any(c.isspace() for c in text):raise ValueError('Dictionary example accepts at most256 code points without whitespace')
    if not isinstance(lexicon,dict) or not lexicon or len(lexicon)>256:raise ValueError('A nonempty dictionary of at most256 entries is required')
    for word,cost in lexicon.items():
        scalar_text(word)
        if not 1<=len(word)<=64 or any(c.isspace() for c in word):raise ValueError('Dictionary words must contain1–64 nonspace code points')
        if isinstance(cost,bool) or not isinstance(cost,(int,float)) or not math.isfinite(cost) or cost<0:raise ValueError('Finite nonnegative word costs required')
    if isinstance(unknown_cost,bool) or not isinstance(unknown_cost,(int,float)) or not math.isfinite(unknown_cost) or unknown_cost<=0:
        raise ValueError('A positive finite single-code-point fallback cost is required')
    return max(map(len,lexicon))


def edges(text,start,lexicon,unknown_cost,max_length):
    result=[]
    for end in range(min(len(text),start+max_length),start,-1):
        word=text[start:end]
        if word in lexicon:result.append((end,float(lexicon[word]),False))
    if text[start:start+1] not in lexicon:result.append((start+1,float(unknown_cost),True))
    return result


def segment(text,lexicon,unknown_cost=10.,method='optimal'):
    maximum=checked_dictionary(text,lexicon,unknown_cost)
    if method not in ['optimal','longest']:raise ValueError('Choose optimal or longest')
    n=len(text);costs=[math.inf]*(n+1);costs[0]=0.;parents=[None]*(n+1);examined=0
    if method=='optimal':
        for start in range(n):
            if not math.isfinite(costs[start]):continue
            for end,cost,unknown in edges(text,start,lexicon,unknown_cost,maximum):
                examined+=1;candidate=costs[start]+cost
                if not math.isfinite(candidate):raise ValueError('Path cost overflow')
                # Equal totals retain the first path reached by this traversal.
                if candidate<costs[end]:costs[end]=candidate;parents[end]=(start,unknown)
    else:
        start=0
        while start<n:
            candidates=edges(text,start,lexicon,unknown_cost,maximum);examined+=len(candidates)
            end,cost,unknown=candidates[0]
            total=costs[start]+cost
            if not math.isfinite(total):raise ValueError('Path cost overflow')
            costs[end]=total;parents[end]=(start,unknown);start=end
    spans=[];unknown_flags=[];end=n
    while end:
        start,unknown=parents[end];spans.append((start,end));unknown_flags.append(unknown);end=start
    spans.reverse();unknown_flags.reverse();trace=trace_spans(text,spans)
    for row,flag in zip(trace['tokens'],unknown_flags):row['fallback']=flag
    trace.update(method=method,total_cost=costs[n],candidate_edges_examined=examined,
                 fallback_count=sum(unknown_flags),cost_scope='Supplied additive costs, not estimated probabilities or human correctness.')
    return trace


def token_span_score(predicted,gold):
    # Both traces must name exactly the same surface string and coordinate unit.
    if predicted['raw']!=gold['raw']:raise ValueError('Cannot score spans on different strings')
    p={tuple(row['codepoint_span']) for row in predicted['tokens']};g={tuple(row['codepoint_span']) for row in gold['tokens']}
    correct=len(p&g);precision=correct/len(p) if p else 0.;recall=correct/len(g) if g else 0.
    f1=2*correct/(len(p)+len(g)) if p or g else 0.
    return {'predicted':len(p),'gold':len(g),'exact_spans':correct,'precision':precision,'recall':recall,'f1':f1,
            'empty_convention':'Zero denominators yield zero; this is a declared token-span score, not semantic quality.'}


def demo():
    text="Mina's café—AI costs 3.50.\t研究生命 👩\u200d💻"
    policies={name:tokenize(text,name) for name in ['codepoint','whitespace','regex']}
    lexicon={'研究':1.,'研究生':.5,'生命':1.,'命':4.}
    candidates={name:segment('研究生命',lexicon,method=name) for name in ['longest','optimal']}
    gold=trace_spans('研究生命',[(0,2),(2,4)])
    byte_text='Café';raw_bytes=byte_text.encode('utf-8');valid=[]
    for value in raw_bytes:
        try:bytes([value]).decode('utf-8');valid.append(True)
        except UnicodeDecodeError:valid.append(False)
    return {'text':text,'policy_traces':policies,'roundtrips':{k:reconstruct(v)==text for k,v in policies.items()},
            'dictionary':lexicon,'segmentations':candidates,
            'declared_gold_scores':{k:token_span_score(v,gold) for k,v in candidates.items()},
            'byte_units':{'text':byte_text,'bytes':list(raw_bytes),'codepoints':len(byte_text),'individually_valid_utf8':valid,
                          'joined_decodes':bytes(raw_bytes).decode('utf-8')==byte_text},
            'scope':'Original policies and finite weighted dictionary example. Gold is explicitly supplied. No grapheme/UAX29 conformance, universal tokenizer, learned probabilities or real-corpus benchmark.'}


if __name__=='__main__':print(json.dumps(demo(),ensure_ascii=False,indent=2))
