"""Controlled positional retrieval audit of explicit readers, not an LLM benchmark."""
import json


def records(n, target_position):
    if type(n) is not int or n < 1 or not 0 <= target_position < n:
        raise ValueError('A valid target position is required')
    rows = [('key'+str(i), 'value'+str(i)) for i in range(n-1)]
    rows.insert(target_position, ('target', 'violet'))
    return rows


def lookup(rows, key):
    hits = [value for name, value in rows if name == key]
    if len(hits) != 1:
        return None
    return hits[0]


def read(rows, key, edge=None):
    if edge is None:
        chosen = rows
    else:
        if type(edge) is not int or edge < 0:
            raise ValueError('Nonnegative edge width required')
        indices = sorted(set(range(min(edge, len(rows)))) |
                         set(range(max(0, len(rows)-edge), len(rows))))
        chosen = [rows[i] for i in indices]
    return lookup(chosen, key)


def evaluate(n, edge=2):
    outputs = []
    for p in range(n):
        rows = records(n, p)
        retrieved = [row for row in rows if row[0] == 'target']
        outputs.append(dict(position=p, full=int(read(rows, 'target') == 'violet'),
                            edges=int(read(rows, 'target', edge) == 'violet'),
                            exact_retrieval=int(read(retrieved, 'target') == 'violet')))
    return dict(length=n, cases=outputs,
                accuracy={k:sum(r[k] for r in outputs)/n
                          for k in ['full', 'edges', 'exact_retrieval']},
                worst_position=min(r['edges'] for r in outputs))


def main():
    print(json.dumps(dict(results=[evaluate(n) for n in [4, 8, 12]],
                         longest_all_positions_pass=max(n for n in [4, 8, 12]
                                                       if evaluate(n)['worst_position'] == 1),
                         claim='Edge bias is programmed, not discovered in a trained model')))


if __name__ == '__main__':
    main()
