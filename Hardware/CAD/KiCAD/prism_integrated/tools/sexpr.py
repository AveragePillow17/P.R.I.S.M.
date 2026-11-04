"""Small KiCad s-expression reader/writer used by the integration audit."""
import json
import re
from pathlib import Path

class Atom(str):
    pass

def parse(text):
    tokens = re.finditer(r'\(|\)|"(?:\\.|[^"\\])*"|[^\s()]+', text)
    stack, root = [], None
    for match in tokens:
        token = match.group()
        if token == '(':
            node = []
            if stack:
                stack[-1].append(node)
            else:
                root = node
            stack.append(node)
        elif token == ')':
            stack.pop()
        else:
            stack[-1].append(json.loads(token) if token.startswith('"') else Atom(token))
    if stack:
        raise ValueError('Unclosed expression')
    return root

def read(path):
    return parse(Path(path).read_text(encoding='utf-8-sig'))

def children(node, key):
    return [c for c in node if isinstance(c, list) and c and c[0] == key]

def child(node, key, default=None):
    return next(iter(children(node, key)), default)

def prop(node, key, default=''):
    return next((p[2] for p in children(node, 'property') if p[1] == key), default)

def walk(node):
    yield node
    for item in node:
        if isinstance(item, list):
            yield from walk(item)

def dumps(node, depth=0):
    def scalar(x):
        return str(x) if isinstance(x, Atom) else json.dumps(x, ensure_ascii=False)
    flat = all(not isinstance(x, list) for x in node)
    if flat:
        return '(' + ' '.join(scalar(x) for x in node) + ')'
    out = '(' + scalar(node[0])
    for item in node[1:]:
        out += ('\n' + '\t'*(depth+1) + dumps(item, depth+1)) if isinstance(item, list) else ' ' + scalar(item)
    return out + '\n' + '\t'*depth + ')'

def write(path, node):
    Path(path).write_text(dumps(node)+'\n', encoding='utf-8')

def a(*args):
    return [Atom(str(x)) for x in args]
