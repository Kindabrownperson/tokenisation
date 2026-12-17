"""Offline o200k_base BPE for ordinary ASCII calculator inputs only."""
import base64
import hashlib
import regex

def counter(path):
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == '446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d'
    ranks = {base64.b64decode(k):int(v) for k,v in map(bytes.split,data.splitlines())}
    pattern = regex.compile(r"""[^\r\na-zA-Z0-9]?[A-Z]*[a-z]+|[^\r\na-zA-Z0-9]?[A-Z]+[a-z]*|[0-9]{1,3}| ?[^\sa-zA-Z0-9]+[\r\n/]*|\s*[\r\n]+|\s+(?!\S)|\s+""")
    def count(text):
        assert text.isascii() and "'" not in text
        chunks = pattern.findall(text)
        assert ''.join(chunks) == text
        total = 0
        for chunk in chunks:
            units = [c.encode() for c in chunk]
            while len(units)>1:
                rank,i = min((ranks.get(a+b,999999),i) for i,(a,b) in enumerate(zip(units,units[1:])))
                if rank == 999999:
                    break
                units[i:i+2] = [units[i]+units[i+1]]
            total += len(units)
        return total
    return count
