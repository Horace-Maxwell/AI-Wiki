"""Original token-budget planner; whitespace tokens are a teaching convention."""
import json


def tokens(text):
    return text.split()


def pack(documents, limit, output_reserve, overhead=0):
    if any(type(x) is not int or x < 0 for x in [limit, output_reserve, overhead]):
        raise ValueError('Budgets must be nonnegative integers')
    budget = limit - output_reserve - overhead
    if budget < 0:
        raise ValueError('Required overhead and output do not fit')
    selected, skipped, used = [], [], 0
    for name, text in documents:
        cost = len(tokens(text))
        if used + cost <= budget:
            selected.append(name)
            used += cost
        else:
            skipped.append(name)
    return dict(selected=selected, skipped=skipped, used=used,
                remaining=budget-used, total_reserved=used+output_reserve+overhead)


def visibility(sequence_length, width):
    if type(sequence_length) is not int or type(width) is not int or sequence_length < 1 or width < 1:
        raise ValueError('Positive integer length and width required')
    return [[int(max(0, i-width+1) <= j <= i) for j in range(sequence_length)]
            for i in range(sequence_length)]


def main():
    docs = [('intro', 'project notes for the review'),
            ('answer', 'door code is seven'), ('noise', 'unrelated text')]
    original = pack(docs, 14, 4, 2)
    ranked = pack([docs[1], docs[0], docs[2]], 14, 4, 2)
    print(json.dumps(dict(original=original, ranked=ranked,
                         mask=visibility(6, 3),
                         answer_visible=[('answer' in x['selected']) for x in [original, ranked]],
                         units='whitespace tokens, including authored overhead convention')))


if __name__ == '__main__':
    main()
