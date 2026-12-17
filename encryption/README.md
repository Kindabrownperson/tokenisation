# What does authenticated encryption cost in language model tokens?

Shaan Jhanji · Working paper 2 · 17 December 2026

## Abstract

The [first study](../Tokenisation.md) found a 6.98% token increase when a dictionary replaced selected Python expressions with hexadecimal identifiers. Could that figure serve as a budget for protecting source code? On the same calculator, AES-256-GCM followed by Base64 required 303.62 tokens on average against 86 for the original, an increase of 253.05%. Base64 alone required 227. The distinction matters when deciding where to decrypt a message.

## Research question and threat model

Consider a company sending a calculator through an intermediary that can read or modify messages but lacks the company's secret key. A private dictionary leaves the function name, branching structure and quoted operators visible. For example, the condition `if op == "+":` still describes the operation even when the arithmetic expression below it changes. The dictionary also provides no integrity check. We therefore tested authenticated encryption, which provides confidentiality and a way to detect unauthorised changes (Dworkin, 2007). Message length remains visible. Replay protection and endpoint compromise are outside this experiment.

## Method

We held the 305-byte ASCII [fixture](../calculator.py) constant, including its final newline. The [Python driver](benchmark.py) checked the vocabulary digest and used the repository's [ASCII implementation](../ranks.py) of o200k_base throughout (OpenAI, n.d.). The hexadecimal control restores the original and runs seven calculator cases. A second control converts the plain bytes directly to standard padded Base64 (Josefsson, 2006).

The [Swift test](check.swift) generated one temporary 256-bit key per run. Apple CryptoKit generated a fresh 12-byte nonce per encryption. The combined packet contains that nonce, 305 ciphertext bytes and a 16-byte authentication tag. Base64 expands those 333 bytes to 444 characters. We measured 100 encryptions and checked nonce uniqueness within the run. No keys are saved.

## Results

|Representation|ASCII characters|Tokens|Change from plain|
|---|---:|---:|---:|
|Python|305|86|—|
|Bare hexadecimal IDs|303|92|+6.98%|
|Base64 of Python|408|227|+163.95%|
|Base64 of AES-GCM packet|444|303.62 mean|+253.05%|

The [100 observations](results.txt) ranged from 290 to 317 tokens with a median of 303. Every packet decoded and decrypted byte-for-byte. For each trial, decryption rejected a different key and three independent single-bit changes, one each in the nonce, ciphertext and tag. All 400 negative checks passed. These checks exercise the implementation and cannot establish cryptographic strength.

## Interpretation and limits

Base64 alone added 141 tokens. Switching from that control to encrypted Base64 added another 76.62 on average. This difference combines the longer packet and changes in how the tokenizer groups characters. The design cannot isolate those two effects.

If a trusted gateway decrypts before inference, the model receives the original 86-token payload and can read the code. If the model receives only the encrypted string, it lacks the plaintext needed for ordinary code review. The higher count applies only when ciphertext enters the tokenized context. It does not estimate the cost of ordinary encrypted network transport.

The 100 trials measure variation across encryptions of one program. Generalisation requires multiple programs, lengths and tokenizers. Counts exclude prompts, keys, dictionary distribution and message framing. No inference API was called.

## Reproduction

From the repository root on macOS with Swift, CryptoKit and Python 3.9+ in a virtual environment, run

~~~sh
python3 -m pip install regex tokenizers==0.22.2
curl -fLO https://openaipublic.blob.core.windows.net/encodings/o200k_base.tiktoken
python3 encryption/benchmark.py o200k_base.tiktoken
~~~

Keep Python assertions enabled. The first three counts should match exactly. Random keys and nonces change the final counts. The encrypted summary prints character length, mean, median, minimum and maximum, followed by individual counts.

## References

Dworkin, M. (2007) *Recommendation for Block Cipher Modes of Operation: Galois/Counter Mode (GCM) and GMAC*. NIST SP 800-38D. [doi:10.6028/NIST.SP.800-38D](https://doi.org/10.6028/NIST.SP.800-38D).

Josefsson, S. (2006) *The Base16, Base32, and Base64 Data Encodings*. RFC 4648, section 4. [doi:10.17487/RFC4648](https://doi.org/10.17487/RFC4648).

OpenAI (n.d.) *o200k_base vocabulary*. [Data file](https://openaipublic.blob.core.windows.net/encodings/o200k_base.tiktoken) (Accessed 17 December 2026).
