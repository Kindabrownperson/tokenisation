"""Fixture-specific check. Does not run the simulation or the recovery algorithm."""
import ast
import sys
from pathlib import Path

source = Path(sys.argv[1]).read_text(encoding="utf-8")
compile(source, "simulate.py", "exec")
assert source.count("**vars(args)") == 1
try:
    compile(source.replace("**vars(args)", "0x0D0x40(args)"), "partial.py", "exec")
except SyntaxError as exc:
    print("Partial recovery fails on line", exc.lineno)
else:
    raise AssertionError("Expected a syntax error")

mapping = {"parser": "v_16", "args": "v_2E", "report": "v_40"}

def rename(text, table):
    lines = text.splitlines(keepends=True)
    edits = sorted((n.lineno - 1, n.col_offset, n.end_col_offset, n.id)
                   for n in ast.walk(ast.parse(text))
                   if isinstance(n, ast.Name) and n.id in table)
    for row, start, end, name in reversed(edits):
        line = lines[row]
        assert line.isascii() and line[start:end] == name
        lines[row] = line[:start] + table[name] + line[end:]
    return "".join(lines), len(edits)

masked, count = rename(source, mapping)
compile(masked, "masked.py", "exec")
assert not set(mapping).intersection(n.id for n in ast.walk(ast.parse(masked))
                                     if isinstance(n, ast.Name))
assert rename(masked, {v:k for k,v in mapping.items()})[0] == source
print(count, "name occurrences renamed. Compilation and exact restoration passed.")
