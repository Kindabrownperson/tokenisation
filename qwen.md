# Calculator comparison

Tokenizer — tokenizer.json SHA256 aeb13307a71acd8fe81861d94ad54ab689df773318809eed3cbe794b4492dae4

Payload only. Shared key and decoder excluded. Negative savings mean more tokens.

|Version|Bytes|Tokens|Saved|Savings|
|---|---:|---:|---:|---:|
|plain |305|85|0|0.00%|
|compact 20|297|85|0|0.00%|
|literal 20|307|95|-10|-11.76%|
|base64 20|400|255|-170|-200.00%|
|compact 32|257|109|-24|-28.24%|
|literal 32|412|246|-161|-189.41%|
|base64 32|372|228|-143|-168.24%|

## Plain Python, compact 20 and compact 32

```text
def calculate(left, op, right):         def calculate(left, op, right):         5 calculate9left, op, right!:
    a = float(left)                         a = H(left)                             a 7 H9left!
    b = float(right)                        b = H(right)                            b 7 H9right!
    if op == "+":                           if op == "+":                           3 op 6 "+":
        return a + b                            return a + b                            4 a X b
    if op == "-":                           if op == "-":                           3 op 6 "-":
        return a - b                            return a - b                            4 a Y b
    if op == "*":                           if op == "*":                           3 op 6 "*":
        return a * b                            return a * b                            4 a 1 b
    if op == "/":                           if op == "/":                           3 op 6 "/":
        if b == 0:                              if b == 0:                              3 b 6 0:
            raise ZeroDivisionError                 raise ZeroDivisionError                 8 ZeroDivisionError
        return a / b                            return a / b                            4 a 2 b
    raise ValueError                        raise ValueError                        8 ValueError
```

## Shared dictionary

```text
20 entries, 299 packed bytes, symbols in ID order 'ABCFGHIJKLMNOPQRSTUW'
32 entries, 277 packed bytes, symbols in ID order 'ABCFGHIJKLMNOPQRSTUWXY123456789!'
00000 A print
00001 B len
00010 C range
00011 F int
00100 G str
00101 H float
00110 I list
00111 J dict
01000 K set
01001 L tuple
01010 M type
01011 N input
01100 O sum
01101 P max
01110 Q min
01111 R abs
10000 S sorted
10001 T enumerate
10010 U zip
10011 W round
10100 X +
10101 Y -
10110 1 *
10111 2 /
11000 3 if
11001 4 return
11010 5 def
11011 6 ==
11100 7 =
11101 8 raise
11110 9 (
11111 ! )
```

## Checks after decoding

All six round trips reproduced the original source byte for byte. Each passed all seven tests.

- 8 + 3 → 11
- 3 - 8 → -5
- -4 * 2.5 → -10
- 7 / 2 → 3.5
- 1 / 0 → ZeroDivisionError
- bad + 2 → ValueError
- 1 ? 2 → ValueError
