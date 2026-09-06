import sqlite3
from contextlib import closing


FEATURE_SQL = '''
WITH cohort AS (
  SELECT prediction_id, entity, prediction_at FROM predictions
  WHERE (? IS NULL OR entity = ?)
), sensor_summary AS (
  SELECT p.prediction_id, COUNT(s.sensor_id) AS n,
         SUM(s.value) AS total, AVG(s.value) AS mean
  FROM cohort AS p LEFT JOIN sensors AS s
    ON s.entity = p.entity AND s.occurred_at < p.prediction_at
       AND s.available_at < p.prediction_at
  GROUP BY p.prediction_id
), ticket_summary AS (
  SELECT p.prediction_id, COUNT(t.ticket_id) AS n
  FROM cohort AS p LEFT JOIN tickets AS t
    ON t.entity = p.entity AND t.occurred_at < p.prediction_at
       AND t.available_at < p.prediction_at
  GROUP BY p.prediction_id
)
SELECT p.prediction_id, p.entity, p.prediction_at,
       s.n, s.total, s.mean, t.n
FROM cohort AS p
JOIN sensor_summary AS s ON s.prediction_id = p.prediction_id
JOIN ticket_summary AS t ON t.prediction_id = p.prediction_id
ORDER BY p.prediction_id
'''


def text(value):
    if type(value) is not str or not 1 <= len(value) <= 40:
        raise ValueError('IDs must be nonempty strings of at most 40 characters')
    return value


def integer(value, low=0, high=1000000):
    if type(value) is not int or not low <= value <= high:
        raise ValueError('integer outside the declared range')
    return value


def records(rows, validators):
    if type(rows) not in (tuple, list) or len(rows) > 1000:
        raise ValueError('each table needs a list/tuple of at most 1000 rows')
    out = []
    for row in rows:
        if type(row) not in (tuple, list) or len(row) != len(validators):
            raise ValueError('row width differs from schema')
        out.append(tuple(check(value) for check, value in zip(validators, row)))
    return out


def database(predictions, sensors, tickets, targets=()):
    p = records(predictions, (text, text, integer))
    s = records(sensors, (text, text, integer, integer,
                         lambda v: integer(v, -1000, 1000)))
    t = records(tickets, (text, text, integer, integer))
    y = records(targets, (text, lambda v: integer(v, 0, 1), integer))
    times = {pid: at for pid, entity, at in p}
    if any(pid in times and known <= times[pid] for pid, label, known in y):
        raise ValueError('this example requires labels known after prediction')
    con = sqlite3.connect(':memory:', isolation_level='DEFERRED',
                          autocommit=sqlite3.LEGACY_TRANSACTION_CONTROL)
    try:
        con.execute('PRAGMA foreign_keys = ON')
        if con.execute('PRAGMA foreign_keys').fetchone() != (1,):
            raise RuntimeError('foreign-key enforcement unavailable')
        con.executescript('''
          CREATE TABLE predictions(
            prediction_id TEXT PRIMARY KEY NOT NULL,
            entity TEXT NOT NULL, prediction_at INTEGER NOT NULL);
          CREATE TABLE sensors(
            sensor_id TEXT PRIMARY KEY NOT NULL, entity TEXT NOT NULL,
            occurred_at INTEGER NOT NULL, available_at INTEGER NOT NULL,
            value INTEGER NOT NULL);
          CREATE TABLE tickets(
            ticket_id TEXT PRIMARY KEY NOT NULL, entity TEXT NOT NULL,
            occurred_at INTEGER NOT NULL, available_at INTEGER NOT NULL);
          CREATE TABLE targets(
            prediction_id TEXT PRIMARY KEY NOT NULL REFERENCES predictions,
            label INTEGER NOT NULL CHECK(label IN (0,1)),
            known_at INTEGER NOT NULL);
        ''')
        with con:
            con.executemany('INSERT INTO predictions VALUES(?,?,?)', p)
            con.executemany('INSERT INTO sensors VALUES(?,?,?,?,?)', s)
            con.executemany('INSERT INTO tickets VALUES(?,?,?,?)', t)
            con.executemany('INSERT INTO targets VALUES(?,?,?)', y)
        return con
    except BaseException:
        con.close()
        raise


def features(con, entity=None):
    # con must be the unmodified database returned above.
    if entity is not None:
        text(entity)
    return con.execute(FEATURE_SQL, (entity, entity)).fetchall()


def fixture():
    predictions = [('p1', 'press', 10), ('p2', 'press', 20),
                   ('p3', 'lamp', 10), ('p4', 'press', 0)]
    sensors = [('s1', 'press', 2, 3, 4), ('s2', 'press', 5, 5, 8),
               ('s3', 'press', 4, 15, 100), ('s4', 'press', 10, 10, 12)]
    tickets = [('t1', 'press', 1, 1), ('t2', 'press', 6, 7),
               ('t3', 'press', 8, 9)]
    targets = [('p1', 1, 12), ('p2', 0, 22), ('p3', 0, 12)]
    return predictions, sensors, tickets, targets


def main():
    with closing(database(*fixture())) as con:
        for row in features(con):
            print(row)
        naive = con.execute('''
          SELECT COUNT(s.sensor_id), SUM(s.value), COUNT(t.ticket_id)
          FROM predictions AS p JOIN sensors AS s
            ON s.entity=p.entity AND s.occurred_at<p.prediction_at
               AND s.available_at<p.prediction_at
          JOIN tickets AS t
            ON t.entity=p.entity AND t.occurred_at<p.prediction_at
               AND t.available_at<p.prediction_at
          WHERE p.prediction_id=?
        ''', ('p1',)).fetchone()
        print('raw join:', naive)
        print('labels:', con.execute('''SELECT prediction_id, label
              FROM targets ORDER BY prediction_id''').fetchall())


if __name__ == '__main__':
    main()
