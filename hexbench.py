"""Reversible hexadecimal substitution for the calculator fixture."""
import io
import re
import tokenize
from pathlib import Path
from tokenizers import Tokenizer
from compare32 import SOURCE, KEY, extended, compare, cases, build, run
from ranks import counter

functions = """abs aiter all any anext ascii bin bool breakpoint bytearray bytes callable
chr classmethod compile complex delattr dict dir divmod enumerate eval exec filter
float format frozenset getattr globals hasattr hash help hex id input int isinstance
issubclass iter len list locals map max memoryview min next object oct open ord pow
print property range repr reversed round set setattr slice sorted staticmethod str
sum super tuple type vars zip __import__""".split()
ops = '+ - * / // % ** @'.split()
keys = extended + sorted(set(functions + ops) - set(extended))
targets = set(functions + ops)
assert len(functions) == len(set(functions)) == 71
assert set(KEY) <= targets and len(keys) <= 256

def encode(source, selected, prefix):
    # Only for this fixture, where upper-case hex pairs do not occur naturally.
    pattern = re.escape(prefix) + r'([0-9A-F]{2})'
    assert not re.search(pattern, source)
    lines = source.splitlines(True)
    edits = []
    for t in tokenize.generate_tokens(io.StringIO(source).readline):
        if t.string in selected and t.type in (tokenize.NAME, tokenize.OP):
            edits.append((t.start[0]-1, t.start[1], t.end[1], keys.index(t.string)))
    for row, start, end, idx in reversed(edits):
        line = lines[row]
        lines[row] = line[:start] + prefix + format(idx,'02X') + line[end:]
    text = ''.join(lines)
    restored = re.sub(pattern, lambda m: keys[int(m[1],16)], text)
    assert restored == source
    fn = build(restored)
    for a,op,b,expected in cases:
        assert run(fn,(a,op,b)) == expected
    return text

if __name__ == '__main__':
    home = Path.home()
    counters = [counter(home/'Downloads/o200k_base.tiktoken')]
    for path in (home/'Downloads/tokenizer.json',home/'Documents/tokenizer.txt'):
        tok = Tokenizer.from_file(str(path))
        counters.append(lambda s,t=tok:len(t.encode(s,add_special_tokens=False).ids))
    samples = {'Plain':SOURCE, 'Compact 20':compare(KEY)[0]['compact'],
               'Compact 32':compare(extended)[0]['compact']}
    for name,selected in [('Functions',functions),('Arithmetic',ops),
                          ('Both',targets),('Original 32 entries',extended)]:
        for prefix in ('','0x'):
            samples[name + (' prefixed' if prefix else ' hex')] = encode(SOURCE,selected,prefix)
    print('# Hexadecimal calculator benchmark\n')
    print('IDs 00 to 1F retain the earlier ordering. Bare IDs and 0x-prefixed IDs are text. Counts omit the shared dictionary and decoder. Each hex variant restored the source exactly and passed seven calculator cases.\n')
    print('|Variant|Characters|OpenAI o200k_base|Qwen3|DeepSeek R1|\n|---|---:|---:|---:|---:|')
    for name,s in samples.items():
        print('|'+name+'|'+str(len(s))+'|'+'|'.join(str(c(s)) for c in counters)+'|')
    print('\nOnly float and four arithmetic operators occur here. Quoted symbols remain string data. The custom function name stays unchanged. Bare IDs require collision checks on new inputs.\n')
    for name,s in samples.items():
        print('## '+name+'\n\n```text\n'+s+'```\n')
    print('## Dictionary\n\n```text')
    for i,k in enumerate(keys):
        print(f'{i:02X} {k}')
    print('```')
