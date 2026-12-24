# Example configuration

Scrubbed examples. Adjust paths to your machine. One model at a time; both
engines serve `127.0.0.1:1234`.

## Basalt Qwen4 (primary, 64K)

Key settings on Basalt v0.8.0 with the Basalt-project Qwen4 NVFP4 pack:

- Context 65,536, int8 KV cache
- DFlash2 drafter enabled
- `--ple-io direct` (n-gram table streamed from SSD)
- Vision off, reasoning effort low, 960-token reasoning budget
- Bind localhost only; model alias `qwen4-basalt`

## llama.cpp Inkling (light option, 32K)

Inkling-2-Mini GSQ-RCO IQ3_S, context 32,768:

- Maximum GPU offload with expert layers 0–6 and 17–23 on CPU
- q8_0 K/V cache, Flash Attention
- Batch 2048, ubatch 256, 8 threads
- Temperature 0.6, top-p 1.0, reasoning low, 960-token reasoning budget

## OpenCode

Point the provider at `http://127.0.0.1:1234/v1`. For the 64K Basalt profile,
input limit 57,344 and output limit 8,192 with compaction keeping 8,192 tokens
worked well in long coding sessions; capping tool output (600 lines / 16KB)
and reading files surgically mattered more than any single flag.
