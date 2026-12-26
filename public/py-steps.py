"""Run a short program and write down what every line did.

Used in the browser (public/py-worker.js) and while building (scripts/lesson-steps.mjs).
steps(code) returns {"steps": [...], "text": printed text, "more": bool, "error": str}.
Each step: line, kind, frames (name and boxes, outermost first), out (how much text was
printed so far) and, when they help, code (the line with its values filled in), used
(list positions the line read) and value (what came back, or the answer of a question).
"""
import ast
import io
import re
import sys
import traceback
import zlib

LIMIT = 300
ITEMS = 12


class Enough(BaseException):
    pass


def number(v):
    text = repr(v)
    if text.startswith('np.'):
        text = str(v)
    whole = text.lstrip('-').isdigit()
    return text if len(text) <= (16 if whole else 10) else '≈ ' + format(v, '.5g')


def mark(v):
    """Tells two values apart when their drawings look the same."""
    data = v.tobytes() if type(v).__name__ == 'ndarray' and v.dtype != object else re.sub(r' at 0x\w+', '', repr(v)).encode()
    return zlib.crc32(data)


def box(v, deep=True):
    """A value as something that can be drawn."""
    kind = type(v).__name__
    if v is None or isinstance(v, bool) or kind in ('bool', 'bool_'):
        return {'k': 'word', 'v': str(v)}
    if isinstance(v, (int, float)) or (type(v).__module__ == 'numpy' and getattr(v, 'ndim', 1) == 0):
        text = number(v)
        return {'k': 'number', 'v': text, 'h': repr(v)} if text[0] == '≈' else {'k': 'number', 'v': text}
    if isinstance(v, str):
        return {'k': 'text', 'v': repr(v if len(v) <= 60 else v[:60] + '…')}
    if deep and kind == 'ndarray':
        size = list(v.shape)
        if v.ndim == 1:
            return {'k': 'row', 'v': [box(x, False) for x in v[:ITEMS]], 'n': size[0], 'size': size}
        if v.ndim == 2:
            return {
                'k': 'table',
                'v': [[box(x, False) for x in r[:ITEMS]] for r in v[:ITEMS]],
                'n': size[0],
                'size': size,
            }
        return {'k': 'other', 'v': 'array', 'size': size}
    if deep and isinstance(v, (list, tuple, set, range)):
        some = list(v)[:ITEMS]
        if some and all(isinstance(x, (list, tuple)) and x for x in some):
            return {'k': 'table', 'v': [[box(y, False) for y in x[:ITEMS]] for x in some], 'n': len(v)}
        return {'k': 'row', 'v': [box(x, False) for x in some], 'n': len(v)}
    if deep and isinstance(v, dict):
        return {'k': 'pairs', 'v': [[box(a, False), box(b, False)] for a, b in list(v.items())[:ITEMS]], 'n': len(v)}
    if isinstance(v, (list, tuple, dict, set)):
        text = repr(v)
        return {'k': 'other', 'v': text if len(text) <= 30 else text[:30] + '…'}
    return {'k': 'other', 'v': kind}


def whole(v):
    """The drawing of a value, with a mark when some of it is left out."""
    made = box(v)
    if made['k'] in ('row', 'table', 'pairs', 'other') or (made['k'] == 'text' and len(v) > 60):
        try:
            if made['k'] != 'row' or made['n'] > ITEMS:
                made['h'] = mark(v)
        except Exception:
            pass
    return made


def drawn(scope):
    skip = ('module', 'function', 'builtin_function_or_method', 'type', 'ufunc', '_ArrayFunctionDispatcher')
    return [
        [name, whole(v)]
        for name, v in scope.items()
        if not name.startswith('_') and '.' not in name and type(v).__name__ not in skip
    ]


def written(v):
    """A value as it would be typed; a long decimal in the same short form as its box."""
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        if number(v)[0] == '≈':
            return ast.Name(number(v).replace(' ', ''))
        if v < 0:
            return ast.UnaryOp(ast.USub(), ast.Constant(abs(v)))
    return ast.Constant(v)


class Fill(ast.NodeTransformer):
    """Puts the current values in place of names, without running anything that could change them."""

    def __init__(self, scope):
        self.scope, self.used, self.changed = dict(scope), [], False

    def put(self, v, node):
        if type(v).__module__ == 'numpy' and getattr(v, 'ndim', 1) == 0:
            v = v.item()
        if isinstance(v, (bool, int, float, str)) and len(repr(v)) <= 24:
            self.changed = True
            return written(v)
        return None

    def visit_Name(self, node):
        if isinstance(node.ctx, ast.Load) and node.id in self.scope:
            return self.put(self.scope[node.id], node) or node
        return node

    def inner(self, node, names):
        # Names that belong to a comprehension or a lambda are not the boxes outside it.
        kept = {name: self.scope.pop(name) for name in names if name in self.scope}
        node = self.generic_visit(node)
        self.scope.update(kept)
        return node

    def visit_ListComp(self, node):
        return self.inner(node, {n.id for g in node.generators for n in ast.walk(g.target) if isinstance(n, ast.Name)})

    visit_SetComp = visit_DictComp = visit_GeneratorExp = visit_ListComp

    def visit_Lambda(self, node):
        return self.inner(node, {a.arg for a in node.args.args})

    def visit_Attribute(self, node):
        return node  # xs.append and np.abs read better as they are

    def visit_Call(self, node):
        node.args = [self.visit(a) for a in node.args]
        return node

    def visit_Subscript(self, node):
        at = self.visit(node.slice)
        if isinstance(at, ast.UnaryOp) and isinstance(at.op, ast.USub) and isinstance(at.operand, ast.Constant):
            at = ast.copy_location(ast.Constant(-at.operand.value), at)
        if isinstance(at, ast.BinOp) and all(
            isinstance(s, ast.Constant) and type(s.value) is int for s in (at.left, at.right)
        ) and isinstance(at.op, (ast.Add, ast.Sub)):
            a, b = at.left.value, at.right.value
            at = ast.copy_location(ast.Constant(a + b if isinstance(at.op, ast.Add) else a - b), at)
        if isinstance(node.value, ast.Name) and isinstance(at, ast.Constant):
            held = self.scope.get(node.value.id)
            if type(held) in (list, tuple, dict):
                try:
                    v = held[at.value]
                except Exception:
                    return node
                place = at.value
                if type(held) is dict:
                    place = list(held).index(place)
                elif place < 0:
                    place += len(held)
                self.used.append([node.value.id, place])
                return self.put(v, node) or node
        return node


def filled(node, scope):
    """The line with its values filled in, and the list positions it reads."""
    part = getattr(node, 'test', None) if isinstance(node, (ast.If, ast.While)) else getattr(node, 'value', None)
    if part is None or isinstance(node, ast.For):
        return None, []
    fill = Fill(scope)
    new = fill.visit(ast.parse(ast.unparse(part), mode='eval').body)
    start = ''
    if isinstance(node, ast.Assign):
        start = ' = '.join(ast.unparse(t) for t in node.targets) + ' = '
    elif isinstance(node, ast.AugAssign):
        held = scope.get(node.target.id) if isinstance(node.target, ast.Name) else None
        if not isinstance(held, (int, float)):
            return None, fill.used
        fill.changed, start = True, f'{node.target.id} = '
        new = ast.BinOp(written(held), node.op, new)
    elif isinstance(node, ast.Return):
        start = 'return '
    elif isinstance(node, (ast.If, ast.While)):
        start = 'if ' if isinstance(node, ast.If) else 'while '
    new = start + ast.unparse(new)
    if "'" not in new:
        new = re.sub(r'(?<![\w)\]])--([\d.]+)', r'-(-\1)', new)
    return (new if fill.changed and len(new) <= 90 else None), fill.used


def names(target):
    return [n.id for n in ast.walk(target) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)]


def steps(code, scope=None):
    shown, kept, out = [], sys.stdout, io.StringIO()
    result = {'steps': shown, 'text': '', 'more': False, 'error': ''}
    tree = ast.parse(code, 'lesson.py')
    nodes = {n.lineno: n for n in reversed(list(ast.walk(tree))) if isinstance(n, ast.stmt)}
    # A statement spread over several lines counts as its first line, and so does one
    # with its whole body on the same line.
    first, short = {}, set()
    for n in nodes.values():
        body = getattr(n, 'body', None)
        end = n.end_lineno if not body else body[0].lineno - 1
        if body and body[0].lineno == n.lineno:
            short.add(n.lineno)
            end = n.lineno
        for line in range(n.lineno, end + 1):
            if line == n.lineno or line not in nodes:
                first[line] = n.lineno
    bodies = {
        line: {m.lineno for b in n.body for m in ast.walk(b) if isinstance(m, ast.stmt)}
        for line, n in nodes.items()
        if isinstance(n, (ast.If, ast.While, ast.For))
    }
    handlers = {h.lineno for n in ast.walk(tree) if isinstance(n, ast.Try) for h in n.handlers}
    stack = []  # one entry per running piece of our code
    crash = {}

    def at(top):
        """The statement on this line; inside a one-line function that is its body."""
        node = nodes.get(top['line'])
        if isinstance(node, ast.FunctionDef) and len(stack) > 1 and top['frame'].f_code.co_firstlineno == node.lineno:
            return node.body[0]
        return node

    def frames():
        return [
            {
                'name': '' if t['frame'].f_code.co_name == '<module>' else t['frame'].f_code.co_name,
                'vars': drawn(t['frame'].f_locals),
            }
            for t in stack
        ]

    def note(line, kind, **more):
        shown.append(
            {
                'line': line,
                'kind': kind,
                'frames': more.pop('frames', None) or frames(),
                'out': len(out.getvalue()),
                **{k: v for k, v in more.items() if v or k == 'value'},
            }
        )
        if len(shown) >= LIMIT:
            result['more'], result['text'] = True, out.getvalue()
            raise Enough

    def finish(top, coming=None):
        """Write down the line that has now run."""
        line, node = top['line'], at(top)
        if node is None:
            return
        more, kind = {'code': top['code'], 'used': top['used']}, 'line'
        target = node.targets[0] if isinstance(node, ast.Assign) else getattr(node, 'target', None)
        if isinstance(node, ast.FunctionDef):
            kind, more = 'def', {'name': node.name}
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            kind = 'import'
        elif isinstance(node, (ast.Break, ast.Continue, ast.Pass)):
            kind = type(node).__name__.lower()
        elif line in short:
            more = {}
        elif isinstance(node, (ast.If, ast.While)):
            kind, more['value'] = 'ask', coming in bodies[line]
            other = node.orelse
            if isinstance(node, ast.While):
                more['other'] = 'while'
            elif other:
                again = isinstance(other[0], ast.If) and other[0].col_offset == node.col_offset
                more['other'] = 'elif' if again else 'else'
        elif isinstance(node, ast.For):
            kind = 'turn' if coming in bodies[line] else 'end'
            more['to'] = names(target)
        elif isinstance(target, ast.Subscript):
            more['place'] = ast.unparse(target)
        elif target is not None:
            more['to'] = names(target)
        note(line, kind, **more)

    def watch(frame, event, arg):
        name = frame.f_code.co_name
        if frame.f_code.co_filename != 'lesson.py' or (name.startswith('<') and name != '<module>'):
            return None
        if event == 'call':
            stack.append({'frame': frame, 'line': None, 'code': None, 'used': [], 'bad': False})
            if len(stack) > 1:
                top = stack[-2]
                note(top['line'], 'call', name=name, code=top['code'], used=top['used'])
            return watch
        if not stack or stack[-1]['frame'] is not frame:
            return watch
        top = stack[-1]
        if event == 'line':
            line = first.get(frame.f_lineno, frame.f_lineno)
            if top['bad']:
                top['bad'] = False
                if line in handlers:
                    note(top['line'], 'caught')
            elif line == top['line']:
                return watch  # still the same statement
            elif top['line'] is not None:
                finish(top, line)
            top['line'] = line
            node = at(top)
            try:
                top['code'], top['used'] = filled(node, {**frame.f_globals, **frame.f_locals}) if node else (None, [])
            except Exception:
                top['code'], top['used'] = None, []
        elif event == 'exception':
            top['bad'] = True
            if crash.get('of') is not arg[1]:
                crash.update(of=arg[1], line=top['line'], frames=frames(), code=top['code'], used=top['used'])
        elif event == 'return':
            if not top['bad'] and top['line'] is not None:
                node = at(top)
                if len(stack) > 1:
                    back = isinstance(node, ast.Return)
                    if not back:
                        finish(top)
                    note(
                        top['line'],
                        'return',
                        value=box(arg),
                        name=name,
                        bare=not back,
                        code=top['code'] if back else None,
                        used=top['used'],
                    )
                else:
                    finish(top)
            stack.pop()
        return watch

    old = sys.gettrace()
    sys.stdout = out
    try:
        program = compile(tree, 'lesson.py', 'exec')
        sys.settrace(watch)
        exec(program, {'__name__': '__main__'} if scope is None else scope)
    except Enough:
        pass
    except Exception as e:
        sys.settrace(old)
        result['error'] = traceback.format_exception(e)[-1].strip()
        if crash.get('line'):
            try:
                note(crash['line'], 'error', frames=crash['frames'], code=crash['code'], used=crash['used'])
            except Enough:
                pass
    finally:
        sys.settrace(old)
        sys.stdout = kept
    result['text'] = (result['text'] if result['more'] else out.getvalue())[:20000]
    return result
