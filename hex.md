# Hexadecimal calculator benchmark

IDs 00 to 1F retain the earlier ordering. Bare IDs and 0x-prefixed IDs are text. Counts omit the shared dictionary and decoder. Each hex variant restored the source exactly and passed seven calculator cases.

|Variant|Characters|OpenAI o200k_base|Qwen3|DeepSeek R1|
|---|---:|---:|---:|---:|
|Plain|305|86|85|85|
|Compact 20|297|86|85|85|
|Compact 32|257|110|109|98|
|Functions hex|299|88|89|87|
|Functions prefixed|303|92|93|91|
|Arithmetic hex|309|90|93|89|
|Arithmetic prefixed|317|98|101|97|
|Both hex|303|92|97|91|
|Both prefixed|315|104|109|103|
|Original 32 entries hex|288|130|146|118|
|Original 32 entries prefixed|350|192|208|180|

Only float and four arithmetic operators occur here. Quoted symbols remain string data. The custom function name stays unchanged. Bare IDs require collision checks on new inputs.

## Plain

```text
def calculate(left, op, right):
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
```

## Compact 20

```text
def calculate(left, op, right):
    a = H(left)
    b = H(right)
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
```

## Compact 32

```text
5 calculate9left, op, right!:
    a 7 H9left!
    b 7 H9right!
    3 op 6 "+":
        4 a X b
    3 op 6 "-":
        4 a Y b
    3 op 6 "*":
        4 a 1 b
    3 op 6 "/":
        3 b 6 0:
            8 ZeroDivisionError
        4 a 2 b
    8 ValueError
```

## Functions hex

```text
def calculate(left, op, right):
    a = 05(left)
    b = 05(right)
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
```

## Functions prefixed

```text
def calculate(left, op, right):
    a = 0x05(left)
    b = 0x05(right)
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
```

## Arithmetic hex

```text
def calculate(left, op, right):
    a = float(left)
    b = float(right)
    if op == "+":
        return a 14 b
    if op == "-":
        return a 15 b
    if op == "*":
        return a 16 b
    if op == "/":
        if b == 0:
            raise ZeroDivisionError
        return a 17 b
    raise ValueError
```

## Arithmetic prefixed

```text
def calculate(left, op, right):
    a = float(left)
    b = float(right)
    if op == "+":
        return a 0x14 b
    if op == "-":
        return a 0x15 b
    if op == "*":
        return a 0x16 b
    if op == "/":
        if b == 0:
            raise ZeroDivisionError
        return a 0x17 b
    raise ValueError
```

## Both hex

```text
def calculate(left, op, right):
    a = 05(left)
    b = 05(right)
    if op == "+":
        return a 14 b
    if op == "-":
        return a 15 b
    if op == "*":
        return a 16 b
    if op == "/":
        if b == 0:
            raise ZeroDivisionError
        return a 17 b
    raise ValueError
```

## Both prefixed

```text
def calculate(left, op, right):
    a = 0x05(left)
    b = 0x05(right)
    if op == "+":
        return a 0x14 b
    if op == "-":
        return a 0x15 b
    if op == "*":
        return a 0x16 b
    if op == "/":
        if b == 0:
            raise ZeroDivisionError
        return a 0x17 b
    raise ValueError
```

## Original 32 entries hex

```text
1A calculate1Eleft, op, right1F:
    a 1C 051Eleft1F
    b 1C 051Eright1F
    18 op 1B "+":
        19 a 14 b
    18 op 1B "-":
        19 a 15 b
    18 op 1B "*":
        19 a 16 b
    18 op 1B "/":
        18 b 1B 0:
            1D ZeroDivisionError
        19 a 17 b
    1D ValueError
```

## Original 32 entries prefixed

```text
0x1A calculate0x1Eleft, op, right0x1F:
    a 0x1C 0x050x1Eleft0x1F
    b 0x1C 0x050x1Eright0x1F
    0x18 op 0x1B "+":
        0x19 a 0x14 b
    0x18 op 0x1B "-":
        0x19 a 0x15 b
    0x18 op 0x1B "*":
        0x19 a 0x16 b
    0x18 op 0x1B "/":
        0x18 b 0x1B 0:
            0x1D ZeroDivisionError
        0x19 a 0x17 b
    0x1D ValueError
```

## Dictionary

```text
00 print
01 len
02 range
03 int
04 str
05 float
06 list
07 dict
08 set
09 tuple
0A type
0B input
0C sum
0D max
0E min
0F abs
10 sorted
11 enumerate
12 zip
13 round
14 +
15 -
16 *
17 /
18 if
19 return
1A def
1B ==
1C =
1D raise
1E (
1F )
20 %
21 **
22 //
23 @
24 __import__
25 aiter
26 all
27 anext
28 any
29 ascii
2A bin
2B bool
2C breakpoint
2D bytearray
2E bytes
2F callable
30 chr
31 classmethod
32 compile
33 complex
34 delattr
35 dir
36 divmod
37 eval
38 exec
39 filter
3A format
3B frozenset
3C getattr
3D globals
3E hasattr
3F hash
40 help
41 hex
42 id
43 isinstance
44 issubclass
45 iter
46 locals
47 map
48 memoryview
49 next
4A object
4B oct
4C open
4D ord
4E pow
4F property
50 repr
51 reversed
52 setattr
53 slice
54 staticmethod
55 super
56 vars
```
