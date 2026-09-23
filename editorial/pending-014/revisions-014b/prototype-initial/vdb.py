"""Original exact-search SQLite teaching store; no ANN or distributed guarantees."""
import json
import math
import sqlite3
import tempfile
from pathlib import Path


class Store:
    def __init__(self, path, dimension=2, encoder='museum-v1'):
        if not isinstance(dimension, int) or dimension < 1 or not encoder:
            raise ValueError('positive dimension and named encoder required')
        self.db = sqlite3.connect(path)
        self.dimension, self.encoder = dimension, encoder
        self.db.execute('CREATE TABLE IF NOT EXISTS config (id INTEGER PRIMARY KEY, dimension INTEGER, encoder TEXT)')
        self.db.execute('CREATE TABLE IF NOT EXISTS items (id TEXT PRIMARY KEY, tenant TEXT, vector TEXT, text TEXT)')
        old = self.db.execute('SELECT dimension, encoder FROM config WHERE id=1').fetchone()
        if old and old != (dimension, encoder):
            self.db.close()
            raise ValueError('incompatible embedding space')
        self.db.execute('INSERT OR IGNORE INTO config VALUES (1, ?, ?)', (dimension, encoder))
        self.db.commit()

    def vector(self, vector):
        v = list(map(float, vector))
        if len(v) != self.dimension or not all(math.isfinite(x) for x in v):
            raise ValueError('invalid vector')
        return v

    def put(self, identity, tenant, vector, text):
        v = self.vector(vector)
        if not identity or not tenant:
            raise ValueError('identity and tenant required')
        with self.db:
            self.db.execute('INSERT INTO items VALUES (?, ?, ?, ?) ON CONFLICT(id) DO UPDATE SET tenant=excluded.tenant, vector=excluded.vector, text=excluded.text', (identity, tenant, json.dumps(v), text))

    def delete(self, identity):
        with self.db:
            self.db.execute('DELETE FROM items WHERE id=?', (identity,))

    def search(self, query, tenant, k=2):
        q = self.vector(query)
        if not isinstance(k, int) or k < 0 or not tenant:
            raise ValueError('nonnegative k and tenant required')
        # One SELECT materializes one read result before distance calculation.
        rows = self.db.execute('SELECT id, vector FROM items WHERE tenant=?', (tenant,)).fetchall()
        scores = [(sum((a-b)**2 for a, b in zip(q, json.loads(v))), identity) for identity, v in rows]
        return sorted(scores)[:k]

    def snapshot(self, target):
        # SQLite backup, not an emulation of a distributed snapshot protocol.
        with sqlite3.connect(target) as other:
            self.db.backup(other)

    def close(self):
        self.db.close()


def demo():
    with tempfile.TemporaryDirectory() as folder:
        path = str(Path(folder)/'live.db'); snap = str(Path(folder)/'snapshot.db')
        s = Store(path)
        s.put('private', 'staff', [0, 0], 'Staff inventory')
        s.put('orion', 'public', [1, 0], 'Orion exhibit')
        s.put('lyra', 'public', [2, 0], 'Lyra exhibit')
        before = s.search([0, 0], 'public')
        s.snapshot(snap)
        s.put('lyra', 'public', [.5, 0], 'Revised Lyra exhibit')
        updated = s.search([0, 0], 'public')
        s.delete('orion'); s.close()
        s = Store(path); after = s.search([0, 0], 'public'); s.close()
        s = Store(snap); frozen = s.search([0, 0], 'public'); s.close()
        return dict(before=before, updated=updated, restarted=after, snapshot=frozen,
                    public_counts=[len(before), len(updated), len(after), len(frozen)])


if __name__ == '__main__':
    print(json.dumps(demo(), allow_nan=False))
