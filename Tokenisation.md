# From reducing Python token counts to testing source code obfuscation

**Author withheld   /   Working paper   /   17 December 2026**

## Abstract

Could a shared dictionary reduce the number of tokens needed to send Python to a language model? A 305-character calculator provided a small, reproducible test. A 32-entry dictionary reduced the count by 10.36% on a demonstration tokenizer. Three public vocabularies reversed the result. A narrower hexadecimal scheme added six tokens on OpenAI’s o200k_base, twelve on Qwen3 and six on DeepSeek-R1. Those costs prompted a second question. Would a company accept extra tokens if its own dictionary made code harder to interpret? The experiment establishes reversible substitution and measures its cost. It leaves the degree of concealment and the usefulness of the transformed code to a model unresolved.

## 1   The original proposal

Author (2026a) proposed replacing common Python functions with short identifiers and expanding them locally. The intuition was straightforward. Twenty names fit into five bits because four bits distinguish only 16 values and five distinguish 32. The remaining twelve positions could represent operators and syntax at the same identifier width.

That arithmetic applies to a binary identifier. A model receiving the five characters 00101 must still tokenise them. Byte-pair encoding learns recurring sequences, so a familiar long word can already occupy a single token (Sennrich, Haddow and Birch, 2016; OpenAI, n.d.a). Replacing it can also change how adjacent spaces and punctuation are grouped.

## 2   A testable prediction

For the same source and tokenizer, a useful compression scheme should reduce the number of input tokens and reconstruct the original programme exactly. We measured these outcomes separately. A shorter string alone would satisfy neither condition.

The account follows the dated project discussion and local Git history. The initial idea and subsequent proposal are attributed to Author. The cited literature supplies technical context. This exploratory study makes no claim of priority or peer review.
---
# How the prediction changed

## 3   Method and sequence of decisions

The fixture was a four-operation Python calculator with two float conversions, a zero-division check and invalid-input handling. All measurements include its final newline. The baseline contains 305 ASCII characters. Counts cover the source payload only. They exclude the dictionary, decoder, chat formatting, instructions and model responses (Author, 2026b).

**First test.** The 20-entry dictionary changed only float in this example. The project then added four arithmetic operators, three control or definition keywords, equality, assignment, raise and both parentheses. The compact form used printable characters absent from the fixture. This choice avoids collisions here but requires a new check for other programmes.

**Independent check.** The demonstration tokenizer learned merges from four short strings. Its apparent saving justified a comparison with three public vocabularies. The study used the Qwen3-8B and DeepSeek-R1 tokenizer files without added special tokens, plus a local ASCII implementation using OpenAI’s o200k_base ranks (Qwen Team, n.d.; DeepSeek-AI, n.d.; OpenAI, n.d.a). The OpenAI web tool independently checked five payloads (OpenAI, n.d.b).

**Hexadecimal test.** The study retained earlier ID assignments and extended the dictionary to cover 71 built-ins and eight arithmetic operators. The combined variant substituted only built-ins and arithmetic operators. The calculator exercises five distinct entries. Quoted operator strings remained data. A separate test applied hex to the original 32 entries to isolate the effect of changing the notation.

## 4   What a substitution looks like

```text
Original       a = float(left)    return a + b
Bare hex       a = 05(left)       return a 14 b
Prefixed hex   a = 0x05(left)     return a 0x14 b
```

Each transformed payload was decoded before execution. The restored source matched byte for byte and passed seven cases covering addition, subtraction, multiplication, division, division by zero, invalid numeric input and an unknown operator. These checks establish decoder fidelity. No language model executed or edited the encoded text.
---
# What the tokenizers measured

## 5   Results for one calculator

Table 1 reports input tokens per complete snippet. The last column uses DeepSeek-R1. A lower count is better. Counts come from the project logs (Author, 2026b).

| Representation | Characters | OpenAI | Qwen3 | DeepSeek |
|---|---:|---:|---:|---:|
| Plain Python | 305 | 86 | 85 | 85 |
| Compact 20 | 297 | 86 | 85 | 85 |
| Compact 32 | 257 | 110 | 109 | 98 |
| Hex functions only | 299 | 88 | 89 | 87 |
| Hex arithmetic only | 309 | 90 | 93 | 89 |
| Hex combined | 303 | 92 | 97 | 91 |
| Hex combined with 0x | 315 | 104 | 109 | 103 |
| Hex original 32 | 288 | 130 | 146 | 118 |
| Hex original 32 with 0x | 350 | 192 | 208 | 180 |

The demo fell from 222 to 199 tokens with Compact 32. On OpenAI the same change cut 48 characters but added 24 tokens. Compact 20 reduced the character count by eight and saved zero tokens on every public vocabulary. The official OpenAI tool reproduced 86, 86, 110, 92 and 104 for plain Python, both compact versions and both combined hex forms respectively.

## 6   Why the comparison matters

At first glance, moving from Compact 32 to combined hex appears to save 18 OpenAI tokens. Two things changed together. The combined hex version left keywords and punctuation intact, and it used two-character IDs. Holding the original 32 entries fixed, moving to bare hex actually raised the count from 110 to 130. The narrower substitution explains why the headline comparison cannot establish a general advantage for hexadecimal.

The packed binary experiment answered a separate storage question. With a marker byte per substitution, Compact 32 occupied 277 bytes after packing, down from 305. That result cannot be counted as a saving in text tokens.
---
# The cost of a private dictionary

## 7   How six extra tokens accumulate

On OpenAI, combined bare hex added 6 tokens to a baseline of 86. The relative increase was 6 ÷ 86 × 100 = 6.98%. Qwen3 increased by 14.12% and DeepSeek-R1 by 7.06%. Table 2 extrapolates the measured differences to independently tokenised copies of the same input.

| Extra input tokens | Per request | 1,000 calls | 1 million calls |
|---|---:|---:|---:|
| OpenAI bare hex | 6 | 6,000 | 6,000,000 |
| Qwen3 bare hex | 12 | 12,000 | 12,000,000 |
| DeepSeek-R1 bare hex | 6 | 6,000 | 6,000,000 |
| OpenAI prefixed hex | 18 | 18,000 | 18,000,000 |

One million OpenAI inputs would grow from 86 million to 92 million tokens. If a mapping or explanation costs a further D tokens on every call, the additional volume becomes one million times (6 + D). A local decoder adds no transmitted instructions by itself. These scenarios exclude replies, retries and caching effects on prices. Different programmes or dictionaries could produce different counts.

## 8   The pivot to source code protection

Author (2026a) asked whether the extra tokens might be an acceptable price for giving each company its own mapping. This changes the criterion for success. The question becomes how much information remains visible to an observer who lacks the dictionary, and whether a model can still make useful edits.

The calculator supplies a counterexample to strong secrecy. The branch checking the literal “+” is followed by the expression a 14 b. A reader can infer addition directly. The names calculate, left and right, the branch structure and the exception names also remain visible. Changing 14 to another ID leaves those clues in place.

Obfuscation aims to make a programme harder to understand (Collberg, Thomborson and Low, 1997). This experiment offers no measured confidentiality guarantee. For stored code, authenticated encryption such as AES-GCM addresses confidentiality and integrity (Dworkin, 2007). It does not by itself enable a remote model to reason over encrypted Python.
---
# What would justify the overhead

## 9   Proposed follow-up study

**Measure utility.** Select unseen Python projects and separate them by repository before choosing mappings. Compare plain code, compact substitution and several independently assigned company dictionaries on the same bug fixes. Give the model no dictionary in the main condition. Decode its proposed edits locally and score them with held-out tests.

**Measure disclosure.** Give independent reviewers the transformed samples without the mapping. Record how accurately they identify operations, sensitive names and programme purpose. Compare with plain code and conventional identifier renaming. Repeat with and without descriptive strings to quantify the clues exposed by the calculator.

**Measure the whole task.** Log input, instructions, output, failed edits and retries. Divide total tokens by successful repairs. A scheme that costs six extra input tokens may cost much more if it causes repeated attempts. Report the variation across projects and mappings before selecting a deployment threshold.

## 10   Conclusion

This calculator ruled out a simple assumption. Shorter Python text need not use fewer model tokens. The most economical combined hex variant still added six to twelve tokens per request across the three public vocabularies. The proposed company-specific dictionary now has two independent tests to pass. It must measurably reduce disclosure and preserve enough model accuracy to justify its total cost. Neither outcome has yet been demonstrated.

## Research record

The investigation used one small programme and a mapping selected for that fixture. A hex pair already present in a new source file could be mistaken for a code. The benchmark checks for such collisions and stops. No independent company mappings, confidential production files or live model responses were tested.

The project used ChatGPT to assist with implementation, measurement and preparation of this paper. The local repository contains the scripts, the side-by-side calculator representations and the recorded counts. The source discussion is private.
---
# References

Collberg, C., Thomborson, C. and Low, D. (1997) A taxonomy of obfuscating transformations. Technical Report 148. Hamilton, New Zealand: University of Waikato. Available at: https://digitalnz.org/records/278655 (Accessed: 17 December 2026).

DeepSeek-AI (n.d.) DeepSeek-R1 tokenizer.json [tokenizer data]. Hugging Face. Available at: https://huggingface.co/deepseek-ai/DeepSeek-R1/blob/main/tokenizer.json (Accessed: 17 December 2026).

Dworkin, M. (2007) Recommendation for Block Cipher Modes of Operation: Galois/Counter Mode (GCM) and GMAC. NIST Special Publication 800-38D. Gaithersburg, MD: National Institute of Standards and Technology. https://doi.org/10.6028/NIST.SP.800-38D

Author (2026a) Python function identifiers and company-specific hexadecimal dictionaries. Unpublished project discussion with ChatGPT, 17 December. Descriptive title supplied for this paper.

Author (2026b) Tokenisation lab: calculator benchmark [computer code and experimental logs]. Local Git repository, 17 December. Commits 185c60a, d5eb6ee, b44eb1e and de92804. Files include compare32.py, hexbench.py, ranks.py, comparison.md and hex.md.

OpenAI (n.d.a) tiktoken [computer software]. GitHub. Available at: https://github.com/openai/tiktoken (Accessed: 17 December 2026).

OpenAI (n.d.b) Tokenizer [interactive tool]. Available at: https://developers.openai.com/api/docs/tokenizer (Accessed: 17 December 2026).

Qwen Team (n.d.) Qwen3-8B tokenizer.json [tokenizer data]. Hugging Face. Available at: https://huggingface.co/Qwen/Qwen3-8B/blob/main/tokenizer.json (Accessed: 17 December 2026).

Sennrich, R., Haddow, B. and Birch, A. (2016) ‘Neural machine translation of rare words with subword units’, Proceedings of the 54th Annual Meeting of the Association for Computational Linguistics, Volume 1: Long Papers, pp. 1715–1725. https://doi.org/10.18653/v1/P16-1162
