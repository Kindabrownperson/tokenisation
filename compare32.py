"""Benchmark the fixed calculator with shared dictionaries."""
import base64
import io
import re
import tokenize
from calculator import SOURCE, KEY, build, run
from lab import DemoBPE, measure

extended = KEY + '+ - * / if return def == = raise ( )'.split()
alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ012345'
cases = [(8,'+',3,11), (3,'-',8,-5), (-4,'*',2.5,-10),
         (7,'/',2,3.5), (1,'/',0,'ZeroDivisionError'),
         ('bad','+',2,'ValueError'), (1,'?',2,'ValueError')]

def compare(key):
    lines = SOURCE.splitlines(True)
    offsets = [sum(map(len, lines[:i])) for i in range(len(lines))]
    parts = []
    cursor = 0
    for token in tokenize.generate_tokens(io.StringIO(SOURCE).readline):
        if token.string in key:
            row, col = token.start
            start = offsets[row-1] + col
            parts.extend(SOURCE[cursor:start])
            parts.append(key.index(token.string))
            cursor = start + len(token.string)
    parts.extend(SOURCE[cursor:])
    # Reserve unused printable characters for this sample to avoid collisions.
    symbols = ''.join(c for c in alphabet + '6789!#$%&?@~' if c not in SOURCE)[:len(key)]
    assert len(symbols) == len(key)
    compact = ''.join(symbols[p] if isinstance(p,int) else p for p in parts)
    restored = compact.translate(str.maketrans(dict(zip(symbols,key))))
    literal = ''.join(f'K{p:05b}' if isinstance(p,int) else p for p in parts)
    expanded = re.sub('K([01]{5})', lambda m:key[int(m[1],2)], literal)
    bits = ''.join(f'00000000{p:05b}' if isinstance(p,int) else f'{ord(p):08b}' for p in parts)
    size = (len(bits)+7)//8
    payload = int(bits.ljust(size*8,'0'),2).to_bytes(size,'big')
    stream = ''.join(f'{b:08b}' for b in payload)
    decoded = ''
    while len(stream)>=8:
        byte, stream = int(stream[:8],2), stream[8:]
        if byte:
            decoded += chr(byte)
        else:
            decoded += key[int(stream[:5],2)]
            stream = stream[5:]
    for source in (restored, expanded, decoded):
        assert source == SOURCE
        fn = build(source)
        for a,op,b,expected in cases:
            assert run(fn,(a,op,b)) == expected
    return dict(plain=SOURCE, compact=compact, literal=literal, base64=base64.b64encode(payload).decode()), symbols, len(payload)

if __name__ == '__main__':
    import argparse
    import hashlib
    from pathlib import Path
    parser = argparse.ArgumentParser()
    parser.add_argument('--json', type=Path, help='Local Hugging Face tokenizer.json')
    parser.add_argument('--encoding', help='tiktoken encoding name')
    parser.add_argument("--ranks", type=Path)
    args = parser.parse_args()
    if args.ranks:
        from ranks import counter
        count = counter(args.ranks)
        label = "o200k_base (local ASCII BPE implementation)"
    elif args.json:
        from tokenizers import Tokenizer
        tok = Tokenizer.from_file(str(args.json))
        label = args.json.name + ' SHA256 ' + hashlib.sha256(args.json.read_bytes()).hexdigest()
        count = lambda s: len(tok.encode(s, add_special_tokens=False).ids)
    elif args.encoding:
        import tiktoken
        label = args.encoding
        count = lambda s: len(tiktoken.get_encoding(label).encode_ordinary(s))
    else:
        label = 'DemoBPE'
        codec = DemoBPE()
        count = lambda s: len(measure(codec,s))
    print('# Calculator comparison\n\nTokenizer —',label)
    print('\nPayload only. Shared key and decoder excluded. Negative savings mean more tokens.')
    print('\n|Version|Bytes|Tokens|Saved|Savings|\n|---|---:|---:|---:|---:|')
    base = count(SOURCE)
    columns = [SOURCE]
    notes = []
    for key in (KEY,extended):
        texts, symbols, size = compare(key)
        columns.append(texts['compact'])
        notes.append(f'{len(key)} entries, {size} packed bytes, symbols in ID order {symbols!r}')
        for name,s in texts.items():
            if name == 'plain' and len(key)>20:
                continue
            n = count(s)
            print(f'|{name} {len(key) if name!="plain" else ""}|{len(s.encode())}|{n}|{base-n}|{(base-n)/base:.2%}|')
    print('\n## Plain Python, compact 20 and compact 32\n\n```text')
    for row in zip(*(s.splitlines() for s in columns)):
        print('    '.join(s.ljust(36) for s in row).rstrip())
    print('```\n\n## Shared dictionary\n\n```text')
    print(*notes,sep='\n')
    for i,word in enumerate(extended):
        print(f'{i:05b} {symbols[i]} {word}')
    print('```\n\n## Checks after decoding\n')
    print('All six round trips reproduced the original source byte for byte. Each passed all seven tests.\n')
    for a,op,b,expected in cases:
        print(f'- {a} {op} {b} → {expected}')
