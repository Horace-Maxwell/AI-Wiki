"""Apply explicit English spacing edits, retaining both original authoring forms.

Edits only reviewed prose fragments, not mathematics, programs or Chinese text.
"""
from pathlib import Path
import hashlib
import json

R = Path(__file__).resolve().parents[1]
P = R/'editorial/pending-014'


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def main():
    report = P/'draft-spacing-014e.json'
    assert not report.exists()
    common = [('Python3.12', 'Python 3.12'), ('NumPy1.26.4', 'NumPy 1.26.4')]
    changes = {
        'entity-linking': common,
        'rdf-sparql': common,
        'knowledge-graph-completion': common + [('assigns rank2.', 'assigns rank 2.'), ('filtered rank to1,', 'filtered rank to 1,'), ('ranks1,6 and3.5.', 'ranks 1, 6 and 3.5.'), ('are1.2 and1.1.', 'are 1.2 and 1.1.'), ('raw ranks2,1 and filtered ranks1,1.', 'raw ranks 2, 1 and filtered ranks 1, 1.'), ('from0.75 to1.0', 'from 0.75 to 1.0'), ('ranks2 and1.', 'ranks 2 and 1.'), ('both ranks to1, MRR is1', 'both ranks to 1, MRR is 1')],
        'transe': common + [('energy5, not25.', 'energy 5, not 25.'), ('within2ε.', 'within 2ε.'), ('Seed41, dimension8, margin0.5, learning rate0.2 and600 steps', 'Seed 41, dimension 8, margin 0.5, learning rate 0.2 and 600 steps'), ('are30 positive', 'are 30 positive'), ('from0.5978610453 to0,', 'from 0.5978610453 to 0,'), ('have rank1.', 'have rank 1.'), ('norms are1;', 'norms are 1;'), ('about1.069982.', 'about 1.069982.'), ('separation2 and total translation error2,', 'separation 2 and total translation error 2,'), ('positive distance0.2 and negative distance0.4', 'positive distance 0.2 and negative distance 0.4'), ('most0.1.', 'most 0.1.'), ('be distance1 apart', 'be distance 1 apart'), ('to0.2.', 'to 0.2.')],
        'knowledge-graph-embeddings': common + [('head1,', 'head 1,'), ('real score1;', 'real score 1;'), ('below ln2.', 'below ln 2.'), ('Seed43, dimension2, learning rate0.4 and1200 steps', 'Seed 43, dimension 2, learning rate 0.4 and 1200 steps'), ('has8 real parameters', 'has 8 real parameters'), ('has16 because', 'has 16 because'), ('is ln2≈', 'is ln 2≈'), ('of0.5 is', 'of 0.5 is'), ('about0.00861696885, regularized loss0.0697456491 and training sign accuracy1.', 'about 0.00861696885, regularized loss 0.0697456491 and training sign accuracy 1.'), ('Answer:</strong> ln2.', 'Answer:</strong> ln 2.')],
    }
    records = {}
    for topic, edits in changes.items():
        for name in ['en.body', 'en.mdx']:
            path = P/'drafts-014e'/topic/name
            before = path.read_text(); after = before
            for a, b in edits:
                # Common runtime fragments need not both occur in every article.
                if a not in after:
                    assert (a, b) in common, (topic, name, a)
                after = after.replace(a, b)
            if after == before:
                continue
            saved = P/'draft-revisions-014e/spacing'/topic/name
            assert not saved.exists()
            saved.parent.mkdir(parents=True, exist_ok=True)
            with saved.open('x') as f:
                f.write(before)
            path.write_text(after)
            records[str(path.relative_to(R))] = dict(before=sha(before), after=sha(after), preserved=str(saved.relative_to(R)))
    with report.open('x') as f:
        json.dump(dict(reason='Explicit English prose spacing; no formula, executable code or meaning edits.', files=records), f, indent=2); f.write('\n')
    print(f'{len(records)} authoring files edited with originals retained.')


if __name__ == '__main__':
    main()
