"""Run with python3 calculator.py, or python3 calculator.py 8 / 3."""
import builtins
import re
import sys
from lab import DemoBPE, measure

KEY = 'print len range int str float list dict set tuple type input sum max min abs sorted enumerate zip round'.split()
SOURCE = '''def calculate(left, op, right):
    a = float(left)
    b = float(right)
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "*":
        return a * b
    if op == "/":
        if b == 0:
            raise ZeroDivisionError
        return a / b
    raise ValueError
'''
# Only rewrite known calls in this fixed source. Never execute user input.
def encode(match):
    return 'K' + format(KEY.index(match.group()), '05b')

coded = re.sub(r'\b(' + '|'.join(KEY) + r')(?=\()', encode, SOURCE)
aliases = {'K' + format(i, '05b'): getattr(builtins, name)
           for i, name in enumerate(KEY)}

def build(source):
    scope = dict(aliases)
    exec(source, scope)
    return scope['calculate']

plain, keyed = map(build, (SOURCE, coded))

def run(fn, args):
    try:
        return fn(*args)
    except (ZeroDivisionError, ValueError) as error:
        return type(error).__name__

if __name__ == '__main__':
    cases = [(8,'+',3,11), (3,'-',8,-5), (-4,'*',2.5,-10),
             (7,'/',2,3.5), (1,'/',0,'ZeroDivisionError'),
             ('bad','+',2,'ValueError'), (1,'?',2,'ValueError')]
    for a, op, b, expected in cases:
        args = (a, op, b)
        x, y = run(plain, args), run(keyed, args)
        print(*args, '=>', x, y)
        assert x == y == expected
    codec = DemoBPE()
    for source in (SOURCE, coded):
        print(len(source.encode()), 'bytes', len(measure(codec, source)), 'demo tokens')
    if len(sys.argv) == 4:
        for fn in (plain, keyed):
            print(run(fn, sys.argv[1:]))

    # Binary format for this ASCII source. NUL marks a five-bit function ID.
    bits = ''.join('00000000' + part[1:] if part in aliases else
                   ''.join(format(ord(c), '08b') for c in part)
                   for part in re.split(r'(K[01]{5})', coded))
    payload = int(bits.ljust((len(bits)+7)//8*8, '0'), 2).to_bytes((len(bits)+7)//8, 'big')
    stream = ''.join(format(byte, '08b') for byte in payload)
    decoded = ''
    while len(stream) >= 8:
        byte, stream = int(stream[:8], 2), stream[8:]
        if byte == 0:
            decoded += KEY[int(stream[:5], 2)]
            stream = stream[5:]
        else:
            decoded += chr(byte)
    assert decoded == SOURCE
    print(len(payload), 'packed bytes, exact round trip')
