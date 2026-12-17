# Tokenisation lab

## The token cost of protecting Python source code

**Shaan Jhanji · Working paper · 17 December 2026**

[Read the paper (PDF)](paper/Python_Code_Protection.pdf) · [Download the data and replication scripts (ZIP)](paper/Python_Code_Protection_Supplement.zip) · [Zenodo DOI](https://doi.org/10.5281/zenodo.25317479)

On a 305-byte Python calculator, replacing built-ins and arithmetic operators with bare hexadecimal IDs increased input tokens by 6.98% to 14.12% across three vocabularies. A separate Market Orbit trial reported recovery of eight out of ten substitutions without the dictionary.

The [AES-GCM benchmark](encryption/) measures the cost of putting encrypted Base64 text into a model prompt. Decrypting at an authorised endpoint before tokenisation preserves the original input count. The [variable masking study](variable-hiding/) examines what readers can infer from renamed code.

### Suggested citation

Jhanji, S. (2026) *The token cost of protecting Python source code*. Working paper. Zenodo. https://doi.org/10.5281/zenodo.25317479

### Earlier experiments

[Initial paper (PDF)](Tokenisation.pdf) · [Initial paper (Markdown)](Tokenisation.md) · [Hexadecimal results](hex.md)

## Offline demo

Does sending zlib-compressed Python as Base64 save tokens? Run with Python 3.9+.

    python3 lab.py
    python3 lab.py 'x=y+7^x'
    python3 -m unittest

The offline demo starts with 256 bytes and repeatedly merges the most frequent adjacent pair seen at least twice across four fixed training strings. It freezes those rules before measuring input. Each printed ID maps to raw bytes, so a Unicode character may span rows.

For an OpenAI encoding, install tiktoken and run the following in the same environment. The first run may download vocabulary data.

    python3 -m pip install tiktoken
    python3 lab.py --encoding o200k_base

Saved = plain tokens minus packed tokens. Negative values mean compression costs more. Each row compresses the entire repeated string once. Repetition favours compression. Counts exclude prompts, message framing and decoder instructions, assuming a local decoder already exists. This tests payload size only. It does not test a model's ability to generate valid compressed output or measure ChatGPT billing.

## Calculator benchmark

[Side-by-side results](comparison.md) include the mapping and checks. Run with Python 3.9+.

    python3 compare32.py > comparison.md
    python3 -m unittest

Optional measurements with public tokenizers, using a local tokenizer JSON or a named OpenAI encoding

    python3 -m pip install tokenizers tiktoken
    python3 compare32.py --json Qwen3-tokenizer.json > qwen.md
    python3 compare32.py --json DeepSeek-R1-tokenizer.json > deepseek.md
    python3 compare32.py --encoding o200k_base > openai.md

Download the tokenizer.json file from Qwen/Qwen3-8B or deepseek-ai/DeepSeek-R1 on Hugging Face and rename it as above. Only the tokenizer is needed.

Compact text uses one printable character per ID selected from characters absent in this calculator. Literal text uses K plus five digits. Binary uses an eight-bit marker and five ID bits. Base64 represents those packed bytes in text. The compact mapping depends on this sample. The small offline demo vocabulary and one example cannot establish savings for other tokenizers or programmes. Decoding occurs before execution.

### Calculator results, 17 December 2026

|Tokenizer|Plain|Compact 20|Compact 32|Increase vs plain for 32|
|---|---:|---:|---:|---:|
|[OpenAI o200k_base](openai.md)|86|86|110|27.91%|
|[Qwen3-8B](qwen.md)|85|85|109|28.24%|
|[DeepSeek-R1](deepseek.md)|85|85|98|15.29%|

The 32-entry text shrank from 305 to 257 bytes but increased token counts for all three. The 20-entry version broke even. Results cover only this calculator.

The Qwen and DeepSeek runs used tokenizers 0.22.2 without special tokens. The OpenAI run used the official vocabulary and a local ASCII implementation with Python regex because tiktoken was unavailable. Reproduce with

    python3 compare32.py --ranks o200k_base.tiktoken

Sources [OpenAI](https://openaipublic.blob.core.windows.net/encodings/o200k_base.tiktoken), [Qwen](https://huggingface.co/Qwen/Qwen3-8B/blob/main/tokenizer.json), [DeepSeek](https://huggingface.co/deepseek-ai/DeepSeek-R1/blob/56d4cbbb4d29f4355bab4b9a39ccb717a14ad5ad/tokenizer.json).

### OpenAI web verification, 17 December 2026

The [official tokenizer](https://developers.openai.com/api/docs/tokenizer) was set to GPT-5.x, o1, and o3. Each snippet included its final newline. Counts exclude the shared dictionary and decoder.

|Calculator|Characters|Web tokens|Local o200k_base tokens|
|---|---:|---:|---:|
|Original|305|86|86|
|Compact 20|297|86|86|
|Compact 32|257|110|110|

### [Hexadecimal benchmark](hex.md)

Run python3 hexbench.py with the same local vocabulary files listed in the script. The official OpenAI web tokenizer (GPT-5.x, o1, and o3) confirmed both combined variants on 17 December 2026. Bare IDs used 92 tokens for 303 characters and prefixed IDs used 104 for 315.
