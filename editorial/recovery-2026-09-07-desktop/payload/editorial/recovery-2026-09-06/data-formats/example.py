import csv
from dataclasses import dataclass
from decimal import Decimal
import io
import json
import re


@dataclass(frozen=True)
class Record:
    identity: str
    reading: Decimal | None
    note: str


HEADER = ['id', 'reading_present', 'reading', 'note']


def _text(value, nonempty=False, max_chars=None):
    if type(value) is not str or (nonempty and not value):
        raise ValueError('text field has the wrong type or is empty')
    if max_chars is not None and len(value) > max_chars:
        raise ValueError('text field exceeds the protocol character limit')
    try:
        value.encode('utf-8')
    except UnicodeEncodeError as exc:
        raise ValueError('text must encode as UTF-8') from exc
    return value


def _decimal_text(value):
    if type(value) is not Decimal or not value.is_finite():
        raise ValueError('reading must be finite Decimal or None')
    parts = value.as_tuple()
    if abs(parts.exponent) > 20 or len(parts.digits) > 80:
        raise ValueError('decimal representation exceeds the teaching limit')
    text = format(value, 'f')
    if len(text) > 80:
        raise ValueError('fixed decimal text exceeds 80 characters')
    return text


def _read_decimal(text):
    if type(text) is not str or len(text) > 80 or re.fullmatch(r'-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?', text) is None:
        raise ValueError('expected fixed-point decimal text')
    value = Decimal(text)
    _decimal_text(value)
    return value


def _records(records):
    if type(records) not in (list, tuple):
        raise ValueError('records must be a list or tuple')
    seen = set()
    result = []
    for row in records:
        if type(row) is not Record:
            raise ValueError('expected Record objects')
        _text(row.identity, nonempty=True, max_chars=4096)
        _text(row.note, max_chars=4096)
        if row.identity in seen:
            raise ValueError('record IDs must be unique')
        seen.add(row.identity)
        if row.reading is not None:
            _decimal_text(row.reading)
        result.append(row)
    return tuple(result)


def encode_csv(records):
    if csv.field_size_limit() < 4096:
        raise ValueError('CSV parser field limit must be at least 4096')
    records = _records(records)
    out = io.StringIO(newline='')
    writer = csv.writer(out, lineterminator='\r\n')
    writer.writerow(HEADER)
    for row in records:
        present = row.reading is not None
        writer.writerow([row.identity, '1' if present else '0',
                         _decimal_text(row.reading) if present else '', row.note])
    return out.getvalue()


def decode_csv(text):
    if csv.field_size_limit() < 4096:
        raise ValueError('CSV parser field limit must be at least 4096')
    _text(text)
    reader = csv.reader(io.StringIO(text, newline=''), strict=True)
    result = []
    try:
        if next(reader, None) != HEADER:
            raise ValueError('unexpected CSV header')
        for fields in reader:
            if len(fields) != 4:
                raise ValueError('expected four CSV fields')
            identity, present, reading, note = fields
            if present not in ('0', '1') or (present == '0' and reading != ''):
                raise ValueError('invalid CSV presence marker or missing-value payload')
            value = _read_decimal(reading) if present == '1' else None
            result.append(Record(identity, value, note))
    except csv.Error as exc:
        raise ValueError('malformed CSV') from exc
    return _records(result)


def encode_json(records):
    records = _records(records)
    payload = {'schema': 1, 'records': [
        {'id': row.identity, 'reading': None if row.reading is None else _decimal_text(row.reading),
         'note': row.note} for row in records]}
    return json.dumps(payload, ensure_ascii=False, allow_nan=False,
                      sort_keys=True, separators=(',', ':'))


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate JSON member')
        result[key] = value
    return result


def _no_constant(value):
    raise ValueError('nonstandard JSON numeric constant')


def decode_json(text):
    _text(text)
    payload = json.loads(text, object_pairs_hook=_unique_object, parse_constant=_no_constant)
    if type(payload) is not dict or set(payload) != {'schema', 'records'}:
        raise ValueError('unexpected JSON envelope')
    if type(payload['schema']) is not int or payload['schema'] != 1 or type(payload['records']) is not list:
        raise ValueError('unsupported schema or records type')
    result = []
    for row in payload['records']:
        if type(row) is not dict or set(row) != {'id', 'reading', 'note'}:
            raise ValueError('unexpected JSON record fields')
        value = None if row['reading'] is None else _read_decimal(row['reading'])
        result.append(Record(row['id'], value, row['note']))
    return _records(result)


if __name__ == '__main__':
    rows = (Record('0007', Decimal('9007199254740993.01'), 'sensor, east'),
            Record('0008', None, ''), Record('0009', Decimal('-0.00'), 'line 1\nline "2"'))
    csv_text, json_text = encode_csv(rows), encode_json(rows)
    print('CSV wire', repr(csv_text))
    print('JSON wire', json_text)
    print('CSV round trip', decode_csv(csv_text) == rows)
    print('JSON round trip', decode_json(json_text) == rows)
    print('missing / zero', decode_json(json_text)[1].reading is None, decode_json(json_text)[2].reading == 0)
    print('float round trip exact', Decimal(float(rows[0].reading)) == rows[0].reading)
    try:
        decode_json('{"schema":1,"schema":2,"records":[]}')
    except ValueError:
        print('duplicate JSON member rejected', True)
