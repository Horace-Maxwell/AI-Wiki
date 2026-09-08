"""Original implementation of the stated 1980 Porter suffix rules.

Accepts lowercase ASCII letters, including an empty string. No extra short-word
guard, BLI/LOGI extensions or exception list. This is not a default NLTK or Porter2
stemmer. The separate finite lemma table retains ambiguity and unknown words.
"""
import json
import re


def word_input(word):
    if not isinstance(word,str) or re.fullmatch(r'[a-z]*',word) is None:
        raise ValueError('A lowercase ASCII word without punctuation is required')
    return word


def consonants(word):
    word_input(word);flags=[]
    for letter in word:
        if letter in 'aeiou':flags.append(False)
        elif letter=='y':flags.append(not flags or not flags[-1])
        else:flags.append(True)
    return flags


def measure(word):
    flags=consonants(word)
    return sum(not flags[i-1] and flags[i] for i in range(1,len(flags)))


def vowel_present(word):return any(not v for v in consonants(word))


def double_consonant(word):
    return len(word)>=2 and word[-1]==word[-2] and consonants(word)[-1]


def cvc(word):
    return len(word)>=3 and consonants(word)[-3:]==[True,False,True] and word[-1] not in 'wxy'


def replace_longest(word,rules,condition):
    # One longest matching suffix is selected even if its condition then fails.
    for suffix,replacement in sorted(rules.items(),key=lambda pair:(-len(pair[0]),pair[0])):
        if word.endswith(suffix):
            root=word[:-len(suffix)]
            return root+replacement if condition(root,suffix) else word
    return word


def step1a(word):
    return replace_longest(word,{'sses':'ss','ies':'i','ss':'ss','s':''},lambda root,suffix:True)


def step1b(word):
    if word.endswith('eed'):
        return word[:-1] if measure(word[:-3])>0 else word
    for suffix in ['ing','ed']:
        if not word.endswith(suffix):continue
        root=word[:-len(suffix)]
        if not vowel_present(root):return word
        if root.endswith(('at','bl','iz')):return root+'e'
        if double_consonant(root) and root[-1] not in 'lsz':return root[:-1]
        if measure(root)==1 and cvc(root):return root+'e'
        return root
    return word


def step1c(word):return word[:-1]+'i' if word.endswith('y') and vowel_present(word[:-1]) else word


STEP2={'ational':'ate','tional':'tion','enci':'ence','anci':'ance','izer':'ize','abli':'able',
       'alli':'al','entli':'ent','eli':'e','ousli':'ous','ization':'ize','ation':'ate','ator':'ate',
       'alism':'al','iveness':'ive','fulness':'ful','ousness':'ous','aliti':'al','iviti':'ive','biliti':'ble'}
STEP3={'icate':'ic','ative':'','alize':'al','iciti':'ic','ical':'ic','ful':'','ness':''}
STEP4={suffix:'' for suffix in ['al','ance','ence','er','ic','able','ible','ant','ement','ment','ent',
                               'ion','ou','ism','ate','iti','ous','ive','ize']}


def step2(word):return replace_longest(word,STEP2,lambda root,suffix:measure(root)>0)
def step3(word):return replace_longest(word,STEP3,lambda root,suffix:measure(root)>0)
def step4(word):return replace_longest(word,STEP4,lambda root,suffix:measure(root)>1 and (suffix!='ion' or root.endswith(('s','t'))))


def step5a(word):
    if word.endswith('e'):
        root=word[:-1];m=measure(root)
        if m>1 or (m==1 and not cvc(root)):return root
    return word


def step5b(word):
    return word[:-1] if word.endswith('ll') and double_consonant(word) and measure(word)>1 else word


def stem_trace(word):
    raw=word_input(word);stages=[]
    for name,operation in [('1a',step1a),('1b',step1b),('1c',step1c),('2',step2),('3',step3),('4',step4),('5a',step5a),('5b',step5b)]:
        before=word;word=operation(word)
        stages.append({'step':name,'before':before,'after':word,'changed':before!=word,'measure_after':measure(word)})
    return {'raw':raw,'stem':word,'variant':'1980 rules on lowercase ASCII; no later extensions','stages':stages}


def stem(word):return stem_trace(word)['stem']


# An explicitly supplied, non-exhaustive lexicon, independent of the stemmer.
LEMMA_TABLE={('cats','NOUN'):['cat'],('mice','NOUN'):['mouse'],('went','VERB'):['go'],
             ('running','VERB'):['run'],('saw','NOUN'):['saw'],('saw','VERB'):['saw','see'],
             ('saws','NOUN'):['saw'],('sawing','VERB'):['saw'],('axes','NOUN'):['ax','axis'],
             ('studies','NOUN'):['study'],('studies','VERB'):['study'],('better','ADJ'):['good']}


def lemma_candidates(word,pos=None):
    word_input(word)
    if pos not in [None,'NOUN','VERB','ADJ']:raise ValueError('Choose NOUN, VERB, ADJ or unspecified POS')
    return [{'pos':tag,'lemma':lemma} for (surface,tag),lemmas in sorted(LEMMA_TABLE.items())
            if surface==word and (pos is None or tag==pos) for lemma in sorted(lemmas)]


def demo():
    words=['cats','mice','went','running','saw','sawing','studies','university','universe','news','lying','s','is']
    table=[{'word':word,'stem':stem(word),'lemmas':lemma_candidates(word)} for word in words]
    collisions={}
    for row in table:collisions.setdefault(row['stem'],[]).append(row['word'])
    return {'variant':'1980 Porter rules, not NLTK default or Porter2','table':table,
            'trace':stem_trace('replacements'),
            'ambiguous_even_with_pos':lemma_candidates('saw','VERB'),
            'unknown_lemma':lemma_candidates('unlistedword','NOUN'),
            'collisions':{key:value for key,value in collisions.items() if len(value)>1},
            'short_words':{word:stem(word) for word in ['','a','s','is','by','y']},
            'scope':'Retrieval stems need not be dictionary words. Lemmas come only from the declared finite table; POS does not always resolve ambiguity. No learned disambiguation, full English lexicon or retrieval-quality benchmark.'}


if __name__=='__main__':print(json.dumps(demo(),ensure_ascii=False,indent=2))
