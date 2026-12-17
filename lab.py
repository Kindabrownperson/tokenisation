"""Compare text representations under the same frozen byte-pair vocabulary."""
import argparse
import base64
from collections import Counter
import zlib

# Separate training examples from the evaluation text.
TRAIN = ["if score >= 10:\n    print(score)\n", "if x < 5:\n    print(x)\n",
         "def double(value):\n    return value * 2\n", "y = x + 7 ** x\n"]


def merge(ids, pair, new):
    result = []
    i = 0
    while i < len(ids):
        if tuple(ids[i:i+2]) == pair:
            result.append(new)
            i += 2
        else:
            result.append(ids[i])
            i += 1
    return result


class DemoBPE:
    def __init__(self):
        self.vocab = [bytes([i]) for i in range(256)]
        self.rules = []
        rows = [list(s.encode()) for s in TRAIN]
        while True:
            counts = Counter(p for row in rows for p in zip(row, row[1:]))
            if not counts or max(counts.values()) < 2:
                break
            pair = counts.most_common(1)[0][0]
            new = len(self.vocab)
            self.rules.append((pair, new))
            self.vocab.append(b''.join(self.vocab[i] for i in pair))
            rows = [merge(row, pair, new) for row in rows]

    def encode_ordinary(self, text):
        ids = list(text.encode())
        for pair, new in self.rules:
            ids = merge(ids, pair, new)
        return ids

    def decode_single_token_bytes(self, index):
        return self.vocab[index]


def pack(text):
    return base64.b64encode(zlib.compress(text.encode())).decode('ascii')


def unpack(payload):
    return zlib.decompress(base64.b64decode(payload, validate=True)).decode()


def measure(codec, text):
    ids = codec.encode_ordinary(text)
    pieces = [(i, codec.decode_single_token_bytes(i)) for i in ids]
    if b''.join(piece for _, piece in pieces) != text.encode():
        raise ValueError('Token round trip failed')
    return pieces


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('text', nargs='?', default='if x > 0:\n    print(x)\n')
    parser.add_argument('--encoding', default='demo')
    args = parser.parse_args()
    if args.encoding == 'demo':
        codec = DemoBPE()
    else:
        import tiktoken
        codec = tiktoken.get_encoding(args.encoding)
    print('Encoding:', args.encoding)
    for i, piece in measure(codec, args.text):
        print(f'{i:6}  {piece!r}')
    print('copies  plain tokens  packed tokens  saved')
    for copies in (1, 2, 5, 10, 50, 100):
        source = args.text * copies
        payload = pack(source)
        if unpack(payload) != source:
            raise ValueError('Compression round trip failed')
        a, b = (len(measure(codec, s)) for s in (source, payload))
        print(f'{copies:6}  {a:12}  {b:13}  {a-b:5}')
