# Source notes (the only factual basis for corrections)

- Test machine: Windows desktop, RTX 5060 with 8 GB VRAM, 32 GB DDR5 RAM.
- Model tested: Inkling 2 Mini, 26.4B total parameters, sparse mixture-of-experts; about 3.4B unique parameters active per token, about 5.4B effective active parameters counting its looped layers. The quantized GGUF file used was about 11.4 GB.
- Context length used in all tests: 32,768 tokens.
- LM Studio with its CUDA 12 backend: 7.82 tokens/sec decode on a short "Hello" prompt (19 prompt tokens).
- Same settings with the CUDA 13 backend: 30.89 tokens/sec decode on the same short prompt.
- Unsloth baseline: 31.8 tokens/sec decode; prompt processing 157.6 tokens/sec on a 1,456-token prompt (Unsloth wraps the prompt in a larger system/template context, so prompt token counts differ between apps).
- First OpenCode test: 7,840-token prompt processed at 172.8 tokens/sec; decode 27.8 tokens/sec.
- Physical batch (ubatch) 512 looked best on a fresh ~7,978-token synthetic prompt (474.1 tokens/sec prompt processing) but collapsed in a real OpenCode session at ~10,900 tokens of context to about 6 tokens/sec decode.
- Ubatch 256 deep-context test (~11,400 tokens): initial prompt 316.1 tokens/sec, incremental prompt 211.4 tokens/sec, decode 31.7 tokens/sec, measured before the RAM speed change.
- RAM: modules rated DDR5-6000 were initially running at 4800 MT/s. After enabling XMP I (6000 MT/s), warmed deep-context repeats measured decode 33.6–38.2 tokens/sec; early post-reboot runs were slower, and run-to-run variability was noticeable. The best single run was 38.2 tokens/sec; it was not the typical value.
- DSpark speculative decoding: draft acceptance about 58%, but decode was slower than without it (13.79 tokens/sec with GPU draft, 26.35 with CPU draft, vs about 32.7 without) because VRAM was nearly full.
- The coding challenge used for real-world checks: a disposable Python project with two planted bugs; the model fixed both and all 3 tests passed. On one rerun it initially looped on shell-quoting mistakes before recovering and finishing correctly.
- No test compared Inkling against any other model on coding quality. No test measured document-review or presentation-review quality. No long-context accuracy test beyond ~12,600 tokens was performed.
- Cloud models were not benchmarked in this project.
