# Can reversible aliases hide Python variable names?

**Shaan Jhanji · Research note 3 · 17 December 2026**

## Abstract

A scrambled hexadecimal dictionary left two substitutions unresolved in a reported recovery trial on Market Orbit. That trial raised a narrower question. Can a developer remove meaningful local names while keeping Python syntactically valid? A follow-up test replaced three names across 13 occurrences in `simulate.py`. The transformed file compiled and the inverse mapping restored the original text exactly. This establishes feasibility for reversible name masking on one file. Whether masking makes a variable’s purpose harder to infer remains open.

## 1. What the recovery trial showed

According to the experimenter’s record, the recovery procedure had 20 other Python files from Market Orbit as reference material. It received neither the original target nor the scrambled dictionary. Both trials used 87 dictionary entries.

|Reported outcome|Calculator|Market Orbit|
|---|---:|---:|
|Distinct mappings recovered|100%|3/5 (60%)|
|Substituted occurrences recovered|100%|8/10 (80%)|
|Exact recovery without the key|Yes|No|
|Recovered source compiled|Yes|No|
|Exact restoration with the key|Yes|Yes|

The procedure recovered `type` four times, `int` three times and `print` once. It missed two adjacent substitutions on line 18, each occurring only once.

~~~python
report = scipy_monte_carlo(0x0D0x40(args))  # partial recovery
report = scipy_monte_carlo(**vars(args))   # original
~~~

An independent compilation check reproduced the syntax error. The recovery algorithm itself was not rerun. Adjacency and rarity coincide here, so this observation cannot distinguish their effects. The visible names and call structure still give a Python reader clues about the missing expression.

## 2. A direct test of variable hiding

The first trial changed a keyword argument label, built-in names and an operator. It left local variables visible. The [follow-up test](check.py) used Python’s syntax tree to locate assignments and references to three selected locals. It replaced them consistently with valid identifiers, leaving strings and attribute names alone.

|Original|Alias|
|---|---|
|`parser`|`v_16`|
|`args`|`v_2E`|
|`report`|`v_40`|

The same line became

~~~python
v_40 = scipy_monte_carlo(**vars(v_2E))
~~~

All 13 selected occurrences changed. No original name remained as a standalone variable in the syntax tree. The transformed file compiled, and reversing the aliases restored the exact source text. The simulation was not executed. Compilation alone cannot establish equivalent behaviour.

## 3. Conclusion

Reversible aliases can remove descriptive names from a working copy while retaining Python syntax. Their value is limited by context. For example, a reader seeing `v_2E = v_16.parse_args()` can infer what `v_2E` holds without knowing its original spelling. The experiment provides preliminary evidence for basic source obfuscation. It establishes no cryptographic confidentiality.

A useful next trial would compare masked and original versions of `control_panel.py` with separate groups of readers. Score exact name recovery and correct descriptions of variable roles separately, then compare frequently repeated names with rare ones.

## Reproduction and sources

Run the following from this folder with Python 3.9+ and the [Market Orbit fixture](https://github.com/Kindabrownperson/orbit/blob/main/simulate.py). The script checks line 18 and the alias experiment only. It assumes this file’s scope structure.

~~~sh
python3 check.py /path/to/orbit/simulate.py
~~~

Fixture SHA-256: `05e5cace3ae2734db0ed965b19c89843b3fc50530f1a90b518a70e5576bb52a1`

Jhanji, S. (2026a) *Scrambled-key recovery on the calculator and Market Orbit*. Experimenter-supplied results, summarised in section 1.

Jhanji, S. (2026b) [*From reducing Python token counts to testing source code obfuscation*](../Tokenisation.md). Working paper.
