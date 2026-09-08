"""Original auditable text-normalization pipeline built on Python unicodedata.

Reports its actual Unicode database. Preserves raw text; does not implement the
Unicode algorithm from scratch, align arbitrary spans or solve confusables.
"""
import json
import unicodedata as ud

FORMS=('NFC','NFD','NFKC','NFKD')


def scalar_text(text):
    if not isinstance(text,str):raise ValueError('A Unicode string is required')
    if any(0xD800<=ord(c)<=0xDFFF for c in text):raise ValueError('Unpaired surrogate code points are not accepted')
    return text


def options(form,fold,collapse):
    if form is not None and form not in FORMS:raise ValueError('Choose None, NFC, NFD, NFKC or NFKD')
    if type(fold) is not bool or type(collapse) is not bool:raise ValueError('Policy switches must be booleans')


def unicode_form(text,form='NFC'):
    scalar_text(text)
    if form not in FORMS:raise ValueError('Unknown Unicode normalization form')
    return ud.normalize(form,text)


def pipeline(text,form='NFC',fold=False,collapse=False):
    scalar_text(text);options(form,fold,collapse);stages=[]
    def record(name,value):
        stages.append({'operation':name,'text':value,'code_points':len(value),'utf8_bytes':len(value.encode('utf-8'))})
        return value
    value=record('input',text)
    if form is not None:value=record(form,unicode_form(value,form))
    if fold:
        value=record('casefold',value.casefold())
        if form is not None:value=record(form+' after casefold',unicode_form(value,form))
    if collapse:
        value=record('collapse whitespace',' '.join(value.split()))
        if form is not None:value=record(form+' after whitespace',unicode_form(value,form))
    return {'raw':text,'normalized':value,'changed':text!=value,'stages':stages,
            'policy':{'form':form,'casefold':fold,'collapse_whitespace':collapse},'unicode_database':ud.unidata_version}


def key(text,form='NFC',fold=False,collapse=False):
    return pipeline(text,form,fold,collapse)['normalized']


def audit(texts,form='NFC',fold=False,collapse=False):
    texts=list(texts);options(form,fold,collapse);groups={};repeated=0
    for text in texts:
        normalized=key(text,form,fold,collapse);originals=groups.setdefault(normalized,[])
        if text in originals:repeated+=1
        else:originals.append(text)
    distinct_raw=sum(len(values) for values in groups.values());distinct_keys=len(groups)
    return {'input_rows':len(texts),'distinct_raw':distinct_raw,'distinct_keys':distinct_keys,'duplicate_raw_rows':repeated,
            'collapsed_distinct_fraction':(distinct_raw-distinct_keys)/distinct_raw if distinct_raw else 0.,
            'collisions':[{'key':k,'originals':v} for k,v in groups.items() if len(v)>1],
            'idempotent_on_these_inputs':all(key(k,form,fold,collapse)==k for k in groups),
            'scope':'Collision groups identify lost string distinctions, not whether the task permits losing them.'}


def character_report(text):
    return [{'character':c,'code_point':f'U+{ord(c):04X}','name':ud.name(c,'<unnamed>'),'combining_class':ud.combining(c)} for c in scalar_text(text)]


def offset_example():
    raw='Straße Café';normalized=key(raw,'NFC',True);target='Café'
    a=raw.index(target);b=a+len(target);c=normalized.index(target.casefold());d=c+len(target.casefold())
    return {'raw':raw,'normalized':normalized,'raw_codepoint_span':[a,b],'normalized_codepoint_span':[c,d],
            'wrong_slice_if_reused':normalized[a:b],'correct_slice':normalized[c:d],
            'scope':'This known target is relocated explicitly. Not a general character-offset aligner.'}


def demo():
    samples=['Café','Cafe\u0301','①','1','ℝ','R','ＡＩ','AI','Straße','STRASSE','A\u00a0B','A B','  A\t B  ','汉','漢','a','а','👩\u200d💻']
    policies={'canonical':('NFC',False,False),'compatibility':('NFKC',False,False),'search_policy':('NFKC',True,True)}
    left='e';right='\u0301';joined=unicode_form(left)+unicode_form(right)
    split=''.join(unicode_form(c) for c in left+right)
    forms={form:{'canonical_pair_equal':unicode_form('Café',form)==unicode_form('Cafe\u0301',form),
                 'circled_one':unicode_form('①',form),'compatibility_pair_equal':unicode_form('①',form)==unicode_form('1',form)} for form in FORMS}
    fold_example='\u01f0';folded=unicode_form(fold_example).casefold()
    return {'unicode_database':ud.unidata_version,'forms':forms,
            'audits':{name:audit(samples,*config) for name,config in policies.items()},
            'whole_string_counterexample':{'input':left+right,'characterwise':split,'whole':unicode_form(left+right),'equal':split==unicode_form(left+right)},
            'concatenation':{'left_normalized':ud.is_normalized('NFC',left),'right_normalized':ud.is_normalized('NFC',right),'joined_normalized':ud.is_normalized('NFC',joined),'renormalized':unicode_form(joined)},
            'casefold_requires_renormalization':{'before':fold_example,'folded':folded,'folded_is_nfc':ud.is_normalized('NFC',folded),'pipeline':key(fold_example,'NFC',True)},
            'offset_example':offset_example(),'trace':pipeline('  Straße\tCafe\u0301  ','NFKC',True,True),
            'unresolved_distinctions':{'latin_cyrillic_a_remain_different':key('a','NFKC')!=key('а','NFKC'),'simplified_traditional_remain_different':key('汉','NFKC')!=key('漢','NFKC')},
            'characters':character_report('e\u0301👩\u200d💻'),
            'scope':'Python standard-library implementation and original old-character examples. Not Unicode17 implementation conformance, locale-aware collation, tokenization, transliteration or automatic span repair.'}


if __name__=='__main__':print(json.dumps(demo(),ensure_ascii=False,indent=2))
