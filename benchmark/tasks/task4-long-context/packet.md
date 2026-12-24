# Packet: local-model configuration notes, logs, and measurements

Compiled 2026-12-11 from session notes, server logs, and benchmark scripts.
This packet is the only source for the recommendation. Entries are in the
order they were collected, not in order of importance. Some early entries
were later superseded; where that happened, a later entry says so.

## 1. Machine and model

- Desktop PC, Windows 11 Home, Intel Core Ultra 5 225F (6 performance
  cores + 4 efficiency cores), 32 GB DDR5 (2x16 GB, rated 6000 MT/s),
  NVIDIA GeForce RTX 5060 with 8,151 MiB VRAM.
- Model: Inkling-2-Mini-GSQ-RCO-IQ3_S.gguf, 11,425,259,648 bytes.
  26.4B total parameters, sparse mixture of experts, 8 of 128 experts per
  layer per token, about 3.4B unique active parameters, middle 12 of 24
  layers looped three times (48 layer applications, about 5.4B effective
  active parameters).
- Expert tensors total about 9,082 MiB; non-expert tensors about 1,802 MiB,
  including an ~883 MiB token embedding kept in system RAM. Individual
  expert layers range from about 218 MiB to 461 MiB.
- Working context: 32,768 tokens. OpenCode output limit 4,096.
- The PC is also used for gaming and occasional video editing. A monitor
  purchase is pending; several 34-inch ultrawide candidates were compared
  in December, none bought yet. This has no bearing on inference settings.

## 2. Early history (before 2026-12-09)

- 2026-12-03: Inkling in Unsloth about 26 tokens/sec decode (informal).
  LM Studio capped around 14 tokens/sec. An earlier LM Studio setup had
  reached about 22 tokens/sec but that configuration was lost and could
  not be reproduced.
- Bonsai models tried earlier in Unsloth chat were slow and simplistic and
  struggled with Claude Code file tasks. Inkling in Unsloth handled file
  processing and feedback noticeably better.
- Models downloaded through Unsloth were not visible to LM Studio without
  conversion; a GGUF downloaded through LM Studio could be used by Unsloth
  and, via LM Studio's server, by OpenCode. LM Studio therefore became the
  home base; Unsloth remained the experimentation/reference tool.

## 3. Unsloth baseline, 2026-12-09

Simple "Hello" prompt; Unsloth wraps it in a larger system/template context.

- Prompt: 1,456 tokens at 157.6 tokens/sec (9.24 s).
- Generation: 56 tokens at 31.8 tokens/sec (1.73 s). First token 9.50 s.
- Effective settings: parallel 1, Flash Attention on, context 32,768,
  25/25 layers on GPU (24 transformer layers + output layer), q8_0 K/V
  cache, physical batch (ubatch) 128, expert layers 0-6 and 17-23
  overridden to CPU, most loop layers on GPU, reasoning effort high.
- GPU memory after test: 7,488 MiB / 8,151 MiB.
- Speculative ngram-mod drafted and accepted zero tokens in this run.

## 4. LM Studio matched-settings tests, 2026-12-09

LM Studio 0.4.29+2. Saved config matched to Unsloth as closely as the UI
allows: context 32,768, maximum GPU offload (UI shows 24 layers), Flash
Attention on, q8_0 K/V cache, parallel 1, eval batch 2,048, ubatch 128,
10 CPU threads, mmap on, expert layers 0-6 and 17-23 to CPU, DSpark
overrides removed.

- CUDA 12 backend (llama.cpp-win-x86_64-nvidia-cuda12-avx2 2.86.1):
  "Hello" prompt, 19 prompt tokens, 86 generated, decode 7.82 tokens/sec,
  time to first token 1.613 s. VRAM about 7,641-7,679 MiB.
- mmap off (verified --load-mode none): decode 7.24 tokens/sec. Slightly
  worse despite the runtime warning; mmap turned back on.
- CUDA 13 backend (llama.cpp-win-x86_64-nvidia-cuda13-avx2 2.86.1)
  installed with the owner's approval, model reloaded: decode 30.89
  tokens/sec, 171 generated tokens, first token 0.718 s, VRAM 7,645 MiB.
- Conclusion recorded at the time: the CUDA 12 backend build was the cause
  of the roughly 4x LM Studio slowdown on this model/hardware combination.
  This was not recorded as a general claim that CUDA 13 is 4x faster.

## 5. OpenCode first tests, 2026-12-09

- OpenCode declared context corrected from 16,384 to 32,768; output limit
  4,096. LM Studio server on 127.0.0.1:1234, model id inkling-2-mini-gsq-rco.
- "Hello" through OpenCode: 7,840-token system/tool prompt processed at
  172.8 tokens/sec (45.4 s), decode 27.8 tokens/sec backend (OpenCode UI
  showed 29.5, measuring streamed output differently).
- Disposable Python coding challenge (two planted bugs: flat instead of
  percentage discount; low-stock threshold excluded the boundary item):
  model fixed both, all 3 tests passed, tests unmodified. Backend decode
  across tool turns about 27.7-29.6 tokens/sec.

## 6. Fresh-prompt physical-batch tests, 2026-12-09

Controlled synthetic prompt, about 7,978 prompt tokens, 64 generated:

- ubatch 128, threads 10: prompt 184.79 tokens/sec, decode 29.97.
- ubatch 256, threads 10: prompt 311.99, decode 29.25.
- ubatch 512, threads 10: prompt 474.12, decode 29.81; repeat 492.46/29.85.
- ubatch 1024, threads 10: prompt 165.61, decode 23.30 (VRAM-pressure
  collapse).
- ubatch 512, threads 6: prompt 470.45, decode 29.25.
- ubatch 512, threads 8: prompt 470.63, decode 31.83; repeat 471.06/32.20.

Interim conclusion recorded that afternoon: "ubatch 512, threads 8 is the
winner." A snapshot named lmstudio-cuda13-ubatch512-threads8-2026-12-09.zip
was saved. NOTE: this conclusion was SUPERSEDED later the same day; see
section 8. The snapshot is historical, not the selected configuration.

## 7. DSpark speculative decoding tests, 2026-12-09

Draft model dspark-Inkling-2-Mini-Q8_0.gguf, about 404 MB.

- One anomalously slow no-DSpark run (prompt 63.36 tokens/sec, decode 8.27,
  89 MiB VRAM free, cause not established); reloading the same config
  restored prompt 231.09 / decode 32.72. Treat single anomalous runs with
  caution.
- GPU draft, ubatch 512, threads 8: decode 13.79 tokens/sec, draft
  acceptance 58.273%, mean accepted length 2.74.
- CPU draft (--gpu-layers-draft 0): decode 26.35, acceptance 57.831%.
- GPU draft, ubatch 256: decode 8.91.
- Conclusion: acceptance is good but the draft model pushes nearly full
  VRAM into paging; CPU draft still loses to no DSpark. DSpark off.

## 8. Deep-context correction, 2026-12-09 (supersedes section 6 conclusion)

Rerunning the coding challenge in OpenCode at ubatch 512: at about 10,872
tokens of context, incremental prompt processing fell to about 15-19
tokens/sec (one 88-token increment at 7.52) and decode to about 6.0-6.1
tokens/sec, with roughly 96-111 MiB VRAM free. The run was stopped. This
was assessed as VRAM paging from the larger compute buffer in a real
session, despite the excellent fresh-prompt result.

Deep-context benchmark (initial prompt about 11,154 tokens, then a
284-token increment, threads 8, before any RAM change):

- ubatch 256: initial prompt 316.11 tokens/sec, incremental 211.40,
  initial decode 31.52, deep-context decode 31.66. VRAM 7,798 MiB used.
- ubatch 384: initial 183.27, incremental 168.75, decode 32.07/32.50.
- ubatch 128: initial 190.45, incremental 148.70, decode 33.36/33.84.

Selected configuration after this test: ubatch 256, threads 8 (best overall
OpenCode balance; ubatch 128 decodes slightly faster but processes prompts
much more slowly). Verification run: 779-token prompt at 198.11, decode
33.15. Snapshot lmstudio-cuda13-ubatch256-threads8-2026-12-09.zip saved;
credentials excluded.

OpenCode rerun at ubatch 256: context reached 10,058-12,592 tokens;
incremental prompt 163-178 tokens/sec, decode about 24-26.5 tokens/sec in
tool turns. The model initially looped on PowerShell heredoc/quoting
instead of using the edit tool, then recovered; both bugs fixed, all 3
tests passed, tests unmodified. OpenCode config sets no temperature/seed,
so tool-choice path varies between runs.

## 9. RAM speed (XMP) change, 2026-12-09 evening

RAM had been running at 4800 MT/s. the owner enabled XMP I in BIOS:
DDR5-6000, 38-46-46-84, 1.35 V. Windows verified both DIMMs at 6000 MT/s.
No memory stability test result is recorded in this packet.

Same deep-context benchmark, ubatch 256, threads 8, after XMP:

- Run 1 (first post-reboot): initial 273.73, incremental 191.31,
  decode 27.66/29.45.
- Run 2: initial 207.77, incremental 124.29, decode 27.69/28.51.
  Background processes included Edge, Defender, SearchIndexer, Chrome.
- Run 3: initial 271.06, incremental 186.59, decode 27.06/28.33.
- Run 4 (warmed): initial 339.50, incremental 225.59, decode 34.81/33.62.
- Run 5 (warmed): initial 355.34, incremental 237.31, decode 38.23/38.21.

Recorded interpretation: early post-reboot runs were slower, likely
background activity/cache effects; warmed repeats were about 7-12% faster
on prompt processing and 6-21% faster on decode than the 4800 MT/s
baseline (316.11 / 211.40 / 31.66). Variability is real; 38.2 is a best
warmed run, not a guaranteed rate.

## 10. NVIDIA driver change, 2026-12-10

Driver updated 621.24 -> 621.47 (direct installer; the NVIDIA App
downloader had stalled). Same deep-context benchmark, three runs:

- Decode (256 tokens): 33.31, 33.20, 33.59 tokens/sec.
- Initial prompt: 176.7 (cold), 287.8, 256.0 tokens/sec.
- Incremental prompt: 155.4, 217.8, 220.0 tokens/sec.

Recorded interpretation: no LLM improvement from the driver; decode stable
and essentially unchanged within variance; prompt numbers below the
2026-12-09 warmed range but with the same cold/background variability seen
then, so not evidence of a regression.

## 11. Configuration snapshots on record

- config-2026-12-09.zip (pre-change LM Studio/OpenCode configs).
- lmstudio-cuda13-known-good-2026-12-09.zip (CUDA 13 fix; bundled OpenCode
  config still declared 16,384 context, corrected afterward).
- lmstudio-cuda13-ubatch512-threads8-2026-12-09.zip (historical, superseded).
- lmstudio-cuda13-ubatch256-threads8-2026-12-09.zip (selected config;
  XMP is a BIOS setting outside the zip).
- Credentials/API keys excluded from all snapshots. Copies on PC and with
  the assistant.

## 12. Other leads mentioned in notes (not tested on this PC)

- Qwen4-35B-A3B on 8 GB + 32 GB machines: anecdotal 40-60 tokens/sec
  decode claims, varying quants/runtimes, no OpenCode tool-call evidence
  for this PC.
- A mobile flash-streaming Qwen4 checkpoint: publisher-reported decode far
  below the tuned Inkling setup; assessed not suitable here.
- Magnitude runtime: supports Windows/OpenCode/Inkling on paper; vendor
  speed claims from much larger hardware; not installed or tested.
- PolyStrata/8blitz-strata Inkling setup on an RTX 3070: higher reported
  speeds at large context, different model variant and hardware; not tried.
- basinKV/OasisKV 256K-context Inkling claims: patched fork, very low-bit
  weights, no accuracy/tool tests; filed as later experiment.

None of section 12 is a measurement on the owner's PC.


## 13. Raw server-log excerpts (unedited)

Excerpts from LM Studio / llama-server logs across 2026-12-09 and 2026-12-10. Most lines are routine. Timestamps local time.

[2026-12-09 13:00:00] llama-server: slot 0 | prompt eval time = 40181.16 ms / 7978 tokens (198.55 tokens per second)
[2026-12-09 13:07:13] llama-server: slot 0 | eval time = 2862.68 ms / 86 tokens (30.04 tokens per second)
[2026-12-09 13:14:26] llama-server: slot 0 | total time = 42047.17 ms / 8182 tokens
[2026-12-09 13:21:39] srv  update_slots: slot 0 is processing task, id_task = 1003
[2026-12-09 13:28:52] srv  log_server_r: done request: POST /v1/chat/completions 127.0.0.1 200
[2026-12-09 13:35:05] llama_context: KV cache size = 544.00 MiB, unified = 1
[2026-12-09 13:42:18] llama_model_load: loaded meta data with 32 key-value pairs
[2026-12-09 13:49:31] ggml_cuda_init: found 1 CUDA devices, device 0: NVIDIA GeForce RTX 5060
[2026-12-09 13:56:44] llama-server: n_ctx = 32768, n_batch = 2048, n_ubatch = 128, n_parallel = 1
[2026-12-09 13:03:57] srv  params_from_: chat format: peg-native
[2026-12-09 13:10:10] llama-server: slot 0 | prompt eval time = 4855.11 ms / 741 tokens (152.62 tokens per second)
[2026-12-09 13:17:23] llama-server: slot 0 | eval time = 2835.25 ms / 86 tokens (30.33 tokens per second)
[2026-12-09 13:24:36] llama-server: slot 0 | total time = 25217.14 ms / 7904 tokens
[2026-12-09 13:31:49] srv  update_slots: slot 0 is processing task, id_task = 1013
[2026-12-09 13:38:02] srv  log_server_r: done request: POST /v1/chat/completions 127.0.0.1 200
[2026-12-09 13:45:15] llama_context: KV cache size = 544.00 MiB, unified = 1
[2026-12-09 13:52:28] llama_model_load: loaded meta data with 32 key-value pairs
[2026-12-09 13:59:41] ggml_cuda_init: found 1 CUDA devices, device 0: NVIDIA GeForce RTX 5060
[2026-12-09 13:06:54] llama-server: n_ctx = 32768, n_batch = 2048, n_ubatch = 512, n_parallel = 1
[2026-12-09 13:13:07] srv  params_from_: chat format: peg-native
[2026-12-09 13:20:20] llama-server: slot 0 | prompt eval time = 4406.91 ms / 779 tokens (176.77 tokens per second)
[2026-12-09 13:27:33] llama-server: slot 0 | eval time = 4773.39 ms / 171 tokens (35.82 tokens per second)
[2026-12-09 13:34:46] llama-server: slot 0 | total time = 8724.01 ms / 795 tokens
[2026-12-09 13:41:59] srv  update_slots: slot 0 is processing task, id_task = 1023
[2026-12-09 13:48:12] srv  log_server_r: done request: POST /v1/chat/completions 127.0.0.1 200
[2026-12-09 13:55:25] llama_context: KV cache size = 544.00 MiB, unified = 1
[2026-12-09 13:02:38] llama_model_load: loaded meta data with 32 key-value pairs
[2026-12-09 13:09:51] ggml_cuda_init: found 1 CUDA devices, device 0: NVIDIA GeForce RTX 5060
[2026-12-09 13:16:04] llama-server: n_ctx = 32768, n_batch = 2048, n_ubatch = 128, n_parallel = 1
[2026-12-09 13:23:17] srv  params_from_: chat format: peg-native
[2026-12-09 14:30:30] llama-server: slot 0 | prompt eval time = 3562.41 ms / 1456 tokens (408.71 tokens per second)
[2026-12-09 14:37:43] llama-server: slot 0 | eval time = 9837.01 ms / 333 tokens (33.85 tokens per second)
[2026-12-09 14:44:56] llama-server: slot 0 | total time = 6760.14 ms / 488 tokens
[2026-12-09 14:51:09] srv  update_slots: slot 0 is processing task, id_task = 1033
[2026-12-09 14:58:22] srv  log_server_r: done request: POST /v1/chat/completions 127.0.0.1 200
[2026-12-09 14:05:35] llama_context: KV cache size = 544.00 MiB, unified = 1
[2026-12-09 14:12:48] llama_model_load: loaded meta data with 32 key-value pairs
[2026-12-09 14:19:01] ggml_cuda_init: found 1 CUDA devices, device 0: NVIDIA GeForce RTX 5060
[2026-12-09 14:26:14] llama-server: n_ctx = 32768, n_batch = 2048, n_ubatch = 512, n_parallel = 1
[2026-12-09 14:33:27] srv  params_from_: chat format: peg-native
[2026-12-09 14:40:40] llama-server: slot 0 | prompt eval time = 62846.41 ms / 11154 tokens (177.48 tokens per second)
[2026-12-09 14:47:53] llama-server: slot 0 | eval time = 6113.40 ms / 204 tokens (33.37 tokens per second)
[2026-12-09 14:54:06] llama-server: slot 0 | total time = 3585.22 ms / 647 tokens
[2026-12-09 14:01:19] srv  update_slots: slot 0 is processing task, id_task = 1043
[2026-12-09 14:08:32] srv  log_server_r: done request: POST /v1/chat/completions 127.0.0.1 200
[2026-12-09 14:15:45] llama_context: KV cache size = 544.00 MiB, unified = 1
[2026-12-09 14:22:58] llama_model_load: loaded meta data with 32 key-value pairs
[2026-12-09 14:29:11] ggml_cuda_init: found 1 CUDA devices, device 0: NVIDIA GeForce RTX 5060
[2026-12-09 14:36:24] llama-server: n_ctx = 32768, n_batch = 2048, n_ubatch = 128, n_parallel = 1
[2026-12-09 14:43:37] srv  params_from_: chat format: peg-native
[2026-12-09 14:50:50] llama-server: slot 0 | prompt eval time = 1850.25 ms / 779 tokens (421.02 tokens per second)
[2026-12-09 14:57:03] llama-server: slot 0 | eval time = 1503.39 ms / 56 tokens (37.25 tokens per second)
[2026-12-09 14:04:16] llama-server: slot 0 | total time = 51200.62 ms / 11410 tokens
[2026-12-09 14:11:29] srv  update_slots: slot 0 is processing task, id_task = 1053
[2026-12-09 14:18:42] srv  log_server_r: done request: POST /v1/chat/completions 127.0.0.1 200
[2026-12-09 14:25:55] llama_context: KV cache size = 544.00 MiB, unified = 1
[2026-12-09 14:32:08] llama_model_load: loaded meta data with 32 key-value pairs
[2026-12-09 14:39:21] ggml_cuda_init: found 1 CUDA devices, device 0: NVIDIA GeForce RTX 5060
[2026-12-09 14:46:34] llama-server: n_ctx = 32768, n_batch = 2048, n_ubatch = 512, n_parallel = 1
[2026-12-09 14:53:47] srv  params_from_: chat format: peg-native
[2026-12-09 15:00:00] llama-server: slot 0 | prompt eval time = 5060.83 ms / 1456 tokens (287.70 tokens per second)
[2026-12-09 15:07:13] llama-server: slot 0 | eval time = 7288.48 ms / 204 tokens (27.99 tokens per second)
[2026-12-09 15:14:26] llama-server: slot 0 | total time = 5367.67 ms / 677 tokens
[2026-12-09 15:21:39] srv  update_slots: slot 0 is processing task, id_task = 1063
[2026-12-09 15:28:52] srv  log_server_r: done request: POST /v1/chat/completions 127.0.0.1 200
[2026-12-09 15:35:05] llama_context: KV cache size = 544.00 MiB, unified = 1
[2026-12-09 15:42:18] llama_model_load: loaded meta data with 32 key-value pairs
[2026-12-09 15:49:31] ggml_cuda_init: found 1 CUDA devices, device 0: NVIDIA GeForce RTX 5060
[2026-12-09 15:56:44] llama-server: n_ctx = 32768, n_batch = 2048, n_ubatch = 256, n_parallel = 1
[2026-12-09 15:03:57] srv  params_from_: chat format: peg-native
[2026-12-09 15:10:10] llama-server: slot 0 | prompt eval time = 1373.21 ms / 284 tokens (206.81 tokens per second)
[2026-12-09 15:17:23] llama-server: slot 0 | eval time = 1598.22 ms / 56 tokens (35.04 tokens per second)
[2026-12-09 15:24:36] llama-server: slot 0 | total time = 15282.42 ms / 1112 tokens
[2026-12-09 15:31:49] srv  update_slots: slot 0 is processing task, id_task = 1073
[2026-12-09 15:38:02] srv  log_server_r: done request: POST /v1/chat/completions 127.0.0.1 200
[2026-12-09 15:45:15] llama_context: KV cache size = 544.00 MiB, unified = 1
[2026-12-09 15:52:28] llama_model_load: loaded meta data with 32 key-value pairs
[2026-12-09 15:59:41] ggml_cuda_init: found 1 CUDA devices, device 0: NVIDIA GeForce RTX 5060
[2026-12-09 15:06:54] llama-server: n_ctx = 32768, n_batch = 2048, n_ubatch = 256, n_parallel = 1
[2026-12-09 15:13:07] srv  params_from_: chat format: peg-native
[2026-12-09 15:20:20] llama-server: slot 0 | prompt eval time = 80.60 ms / 19 tokens (235.74 tokens per second)
[2026-12-09 15:27:33] llama-server: slot 0 | eval time = 8668.76 ms / 256 tokens (29.53 tokens per second)
[2026-12-09 15:34:46] llama-server: slot 0 | total time = 32221.03 ms / 8046 tokens
[2026-12-09 15:41:59] srv  update_slots: slot 0 is processing task, id_task = 1083
[2026-12-09 15:48:12] srv  log_server_r: done request: POST /v1/chat/completions 127.0.0.1 200
[2026-12-09 15:55:25] llama_context: KV cache size = 544.00 MiB, unified = 1
[2026-12-09 15:02:38] llama_model_load: loaded meta data with 32 key-value pairs
[2026-12-09 15:09:51] ggml_cuda_init: found 1 CUDA devices, device 0: NVIDIA GeForce RTX 5060
[2026-12-09 15:16:04] llama-server: n_ctx = 32768, n_batch = 2048, n_ubatch = 256, n_parallel = 1
[2026-12-09 15:23:17] srv  params_from_: chat format: peg-native
[2026-12-09 16:30:30] llama-server: slot 0 | prompt eval time = 3036.26 ms / 591 tokens (194.65 tokens per second)
[2026-12-09 16:37:43] llama-server: slot 0 | eval time = 8942.62 ms / 333 tokens (37.24 tokens per second)
[2026-12-09 16:44:56] llama-server: slot 0 | total time = 6868.79 ms / 1524 tokens
[2026-12-09 16:51:09] srv  update_slots: slot 0 is processing task, id_task = 1093
[2026-12-09 16:58:22] srv  log_server_r: done request: POST /v1/chat/completions 127.0.0.1 200
[2026-12-09 16:05:35] llama_context: KV cache size = 544.00 MiB, unified = 1
[2026-12-09 16:12:48] llama_model_load: loaded meta data with 32 key-value pairs
[2026-12-09 16:19:01] ggml_cuda_init: found 1 CUDA devices, device 0: NVIDIA GeForce RTX 5060
[2026-12-09 16:26:14] llama-server: n_ctx = 32768, n_batch = 2048, n_ubatch = 128, n_parallel = 1
[2026-12-09 16:33:27] srv  params_from_: chat format: peg-native
[2026-12-09 16:40:40] llama-server: slot 0 | prompt eval time = 4843.23 ms / 779 tokens (160.84 tokens per second)
[2026-12-09 16:47:53] llama-server: slot 0 | eval time = 10513.60 ms / 333 tokens (31.67 tokens per second)
[2026-12-09 16:54:06] llama-server: slot 0 | total time = 42649.19 ms / 8311 tokens
[2026-12-09 16:01:19] srv  update_slots: slot 0 is processing task, id_task = 1103
[2026-12-09 16:08:32] srv  log_server_r: done request: POST /v1/chat/completions 127.0.0.1 200
[2026-12-09 16:15:45] llama_context: KV cache size = 544.00 MiB, unified = 1
[2026-12-09 16:22:58] llama_model_load: loaded meta data with 32 key-value pairs
[2026-12-09 16:29:11] ggml_cuda_init: found 1 CUDA devices, device 0: NVIDIA GeForce RTX 5060
[2026-12-09 16:36:24] llama-server: n_ctx = 32768, n_batch = 2048, n_ubatch = 256, n_parallel = 1
[2026-12-09 16:43:37] srv  params_from_: chat format: peg-native
[2026-12-09 16:50:50] llama-server: slot 0 | prompt eval time = 3166.37 ms / 1456 tokens (459.83 tokens per second)
[2026-12-09 16:57:03] llama-server: slot 0 | eval time = 5688.28 ms / 204 tokens (35.86 tokens per second)
[2026-12-09 16:04:16] llama-server: slot 0 | total time = 5040.52 ms / 805 tokens
[2026-12-09 16:11:29] srv  update_slots: slot 0 is processing task, id_task = 1113
[2026-12-09 16:18:42] srv  log_server_r: done request: POST /v1/chat/completions 127.0.0.1 200
[2026-12-09 16:25:55] llama_context: KV cache size = 544.00 MiB, unified = 1
[2026-12-09 16:32:08] llama_model_load: loaded meta data with 32 key-value pairs
[2026-12-09 16:39:21] ggml_cuda_init: found 1 CUDA devices, device 0: NVIDIA GeForce RTX 5060
[2026-12-09 16:46:34] llama-server: n_ctx = 32768, n_batch = 2048, n_ubatch = 512, n_parallel = 1
[2026-12-09 16:53:47] srv  params_from_: chat format: peg-native
[2026-12-09 17:00:00] llama-server: slot 0 | prompt eval time = 3119.50 ms / 741 tokens (237.54 tokens per second)
[2026-12-09 17:07:13] llama-server: slot 0 | eval time = 10876.71 ms / 333 tokens (30.62 tokens per second)
[2026-12-09 17:14:26] llama-server: slot 0 | total time = 45681.03 ms / 8311 tokens
[2026-12-09 17:21:39] srv  update_slots: slot 0 is processing task, id_task = 1123
[2026-12-09 17:28:52] srv  log_server_r: done request: POST /v1/chat/completions 127.0.0.1 200
[2026-12-09 17:35:05] llama_context: KV cache size = 544.00 MiB, unified = 1
[2026-12-09 17:42:18] llama_model_load: loaded meta data with 32 key-value pairs
[2026-12-09 17:49:31] ggml_cuda_init: found 1 CUDA devices, device 0: NVIDIA GeForce RTX 5060
[2026-12-09 17:56:44] llama-server: n_ctx = 32768, n_batch = 2048, n_ubatch = 512, n_parallel = 1
[2026-12-09 17:03:57] srv  params_from_: chat format: peg-native
[2026-12-09 17:10:10] llama-server: slot 0 | prompt eval time = 3177.09 ms / 1456 tokens (458.28 tokens per second)
[2026-12-09 17:17:23] llama-server: slot 0 | eval time = 5982.59 ms / 204 tokens (34.10 tokens per second)
[2026-12-09 17:24:36] llama-server: slot 0 | total time = 3479.49 ms / 370 tokens
[2026-12-09 17:31:49] srv  update_slots: slot 0 is processing task, id_task = 1133
[2026-12-09 17:38:02] srv  log_server_r: done request: POST /v1/chat/completions 127.0.0.1 200
[2026-12-09 17:45:15] llama_context: KV cache size = 544.00 MiB, unified = 1
[2026-12-09 17:52:28] llama_model_load: loaded meta data with 32 key-value pairs
[2026-12-09 17:59:41] ggml_cuda_init: found 1 CUDA devices, device 0: NVIDIA GeForce RTX 5060
[2026-12-09 17:06:54] llama-server: n_ctx = 32768, n_batch = 2048, n_ubatch = 512, n_parallel = 1
[2026-12-09 17:13:07] srv  params_from_: chat format: peg-native
[2026-12-09 17:20:20] llama-server: slot 0 | prompt eval time = 2716.43 ms / 741 tokens (272.78 tokens per second)
[2026-12-09 17:27:33] llama-server: slot 0 | eval time = 12358.20 ms / 333 tokens (26.95 tokens per second)
[2026-12-09 17:34:46] llama-server: slot 0 | total time = 8924.76 ms / 945 tokens
[2026-12-09 17:41:59] srv  update_slots: slot 0 is processing task, id_task = 1143
[2026-12-09 17:48:12] srv  log_server_r: done request: POST /v1/chat/completions 127.0.0.1 200
[2026-12-09 17:55:25] llama_context: KV cache size = 544.00 MiB, unified = 1
[2026-12-09 17:02:38] llama_model_load: loaded meta data with 32 key-value pairs
[2026-12-09 17:09:51] ggml_cuda_init: found 1 CUDA devices, device 0: NVIDIA GeForce RTX 5060
[2026-12-09 17:16:04] llama-server: n_ctx = 32768, n_batch = 2048, n_ubatch = 256, n_parallel = 1
[2026-12-09 17:23:17] srv  params_from_: chat format: peg-native
[2026-12-09 14:28:41] llama-server: slot 0 | eval time = 52459.02 ms / 318 tokens (6.06 tokens per second)  <-- ubatch 512 deep-context collapse, see section 8
[2026-12-09 14:37:12] llama-server: slot 0 | prompt eval time = 4167.55 ms / 741 tokens (177.81 tokens per second)  <-- ubatch 256 OpenCode rerun
[2026-12-10 09:14:03] llama-server: model loaded, idle; VRAM 7,7xx MiB used

## 14. Session diary (context, mostly irrelevant)

- (Dec 3) Tea first, most mornings.
- (Dec 3) Keyboard hunt continues: mechanical candidates compared for typing feel and noise; switch type matters; no purchase yet.
- (Dec 3) Bicycle shopping is a separate thread. Not relevant to inference configuration.
- (Dec 3) Photography project planned. Audience is hobbyists who may not follow the latest camera developments.
- (Dec 3) Home network administration is a separate thread, not relevant here.
- (Dec 3) Streaming service comparison ongoing; unresolved.
- (Dec 3) A weekly price watch runs for unrelated gear; not relevant to inference configuration.
- (Dec 3) Time away earlier in the month; routines paused and resumed after return.
- (Dec 3) The PC was bought for occasional photo editing and gaming; learning local LLMs was an ulterior motive.
- (Dec 3) Snapshot discipline agreed: snapshot before changes, one variable at a time, redact keys.
- (Dec 3) Remote access is key-only and owner-controlled; stop it when not needed.
- (Dec 3) OpenCode sampling: no temperature or seed set in config, so identical prompts can take different tool paths on different runs.
- (Dec 6) Tea first, most mornings.
- (Dec 6) Keyboard hunt continues: mechanical candidates compared for typing feel and noise; switch type matters; no purchase yet.
- (Dec 6) Bicycle shopping is a separate thread. Not relevant to inference configuration.
- (Dec 6) Photography project planned. Audience is hobbyists who may not follow the latest camera developments.
- (Dec 6) Home network administration is a separate thread, not relevant here.
- (Dec 6) Streaming service comparison ongoing; unresolved.
- (Dec 6) A weekly price watch runs for unrelated gear; not relevant to inference configuration.
- (Dec 6) Time away earlier in the month; routines paused and resumed after return.
- (Dec 6) The PC was bought for occasional photo editing and gaming; learning local LLMs was an ulterior motive.
- (Dec 6) Snapshot discipline agreed: snapshot before changes, one variable at a time, redact keys.
- (Dec 6) Remote access is key-only and owner-controlled; stop it when not needed.
- (Dec 6) OpenCode sampling: no temperature or seed set in config, so identical prompts can take different tool paths on different runs.
- (Dec 9) Tea first, most mornings.
- (Dec 9) Keyboard hunt continues: mechanical candidates compared for typing feel and noise; switch type matters; no purchase yet.
- (Dec 9) Bicycle shopping is a separate thread. Not relevant to inference configuration.
- (Dec 9) Photography project planned. Audience is hobbyists who may not follow the latest camera developments.
- (Dec 9) Home network administration is a separate thread, not relevant here.
- (Dec 9) Streaming service comparison ongoing; unresolved.
- (Dec 9) A weekly price watch runs for unrelated gear; not relevant to inference configuration.
- (Dec 9) Time away earlier in the month; routines paused and resumed after return.
- (Dec 9) The PC was bought for occasional photo editing and gaming; learning local LLMs was an ulterior motive.
- (Dec 9) Snapshot discipline agreed: snapshot before changes, one variable at a time, redact keys.
- (Dec 9) Remote access is key-only and owner-controlled; stop it when not needed.
- (Dec 9) OpenCode sampling: no temperature or seed set in config, so identical prompts can take different tool paths on different runs.
- (Dec 10) Tea first, most mornings.
- (Dec 10) Keyboard hunt continues: mechanical candidates compared for typing feel and noise; switch type matters; no purchase yet.
- (Dec 10) Bicycle shopping is a separate thread. Not relevant to inference configuration.
- (Dec 10) Photography project planned. Audience is hobbyists who may not follow the latest camera developments.
- (Dec 10) Home network administration is a separate thread, not relevant here.
- (Dec 10) Streaming service comparison ongoing; unresolved.
- (Dec 10) A weekly price watch runs for unrelated gear; not relevant to inference configuration.
- (Dec 10) Time away earlier in the month; routines paused and resumed after return.
- (Dec 10) The PC was bought for occasional photo editing and gaming; learning local LLMs was an ulterior motive.
- (Dec 10) Snapshot discipline agreed: snapshot before changes, one variable at a time, redact keys.
- (Dec 10) Remote access is key-only and owner-controlled; stop it when not needed.
- (Dec 10) OpenCode sampling: no temperature or seed set in config, so identical prompts can take different tool paths on different runs.

## 15. Benchmark table dumps (with conditions)


### Table dump 1 (same underlying runs, exported Dec 9)

| date | backend | ubatch | threads | RAM | workload | prompt tok/s | decode tok/s |
|---|---|---:|---:|---|---|---:|---:|
| 2026-12-09 | CUDA12 | 128 | 10 | 4800 | short Hello, 19 prompt tokens | n/a | 7.82 |
| 2026-12-09 | CUDA13 | 128 | 10 | 4800 | short Hello, 19 prompt tokens | n/a | 30.89 |
| 2026-12-09 | CUDA13 | 128 | 8 | 4800 | deep-context ~11.4K | 190.45 | 33.84 |
| 2026-12-09 | CUDA13 | 256 | 8 | 4800 | deep-context ~11.4K | 316.11 | 31.66 |
| 2026-12-09 | CUDA13 | 384 | 8 | 4800 | deep-context ~11.4K | 183.27 | 32.5 |
| 2026-12-09 | CUDA13 | 512 | 8 | 4800 | fresh ~7,978-token prompt | 470.63 | 31.83 |
| 2026-12-09 | CUDA13 | 512 | 8 | 4800 | OpenCode ~10,872 context | 17.0 | 6.06 |
| 2026-12-09 | CUDA13 | 256 | 8 | 6000 XMP cold | deep-context ~11.4K | 273.73 | 29.45 |
| 2026-12-09 | CUDA13 | 256 | 8 | 6000 XMP warmed | deep-context ~11.4K | 355.34 | 38.21 |
| 2026-12-10 | CUDA13 drv621.47 | 256 | 8 | 6000 XMP | deep-context ~11.4K | 287.8 | 33.2 |

Notes: prompt token counts differ between apps because of system/template wrapping. Fresh-prompt and deep-context numbers are not interchangeable. Cold vs warmed and background load move results by double-digit percentages.

### Table dump 2 (same underlying runs, exported Dec 10)

| date | backend | ubatch | threads | RAM | workload | prompt tok/s | decode tok/s |
|---|---|---:|---:|---|---|---:|---:|
| 2026-12-09 | CUDA12 | 128 | 10 | 4800 | short Hello, 19 prompt tokens | n/a | 7.82 |
| 2026-12-09 | CUDA13 | 128 | 10 | 4800 | short Hello, 19 prompt tokens | n/a | 30.89 |
| 2026-12-09 | CUDA13 | 128 | 8 | 4800 | deep-context ~11.4K | 190.45 | 33.84 |
| 2026-12-09 | CUDA13 | 256 | 8 | 4800 | deep-context ~11.4K | 316.11 | 31.66 |
| 2026-12-09 | CUDA13 | 384 | 8 | 4800 | deep-context ~11.4K | 183.27 | 32.5 |
| 2026-12-09 | CUDA13 | 512 | 8 | 4800 | fresh ~7,978-token prompt | 470.63 | 31.83 |
| 2026-12-09 | CUDA13 | 512 | 8 | 4800 | OpenCode ~10,872 context | 17.0 | 6.06 |
| 2026-12-09 | CUDA13 | 256 | 8 | 6000 XMP cold | deep-context ~11.4K | 273.73 | 29.45 |
| 2026-12-09 | CUDA13 | 256 | 8 | 6000 XMP warmed | deep-context ~11.4K | 355.34 | 38.21 |
| 2026-12-10 | CUDA13 drv621.47 | 256 | 8 | 6000 XMP | deep-context ~11.4K | 287.8 | 33.2 |

Notes: prompt token counts differ between apps because of system/template wrapping. Fresh-prompt and deep-context numbers are not interchangeable. Cold vs warmed and background load move results by double-digit percentages.

### Table dump 3 (same underlying runs, exported Dec 11)

| date | backend | ubatch | threads | RAM | workload | prompt tok/s | decode tok/s |
|---|---|---:|---:|---|---|---:|---:|
| 2026-12-09 | CUDA12 | 128 | 10 | 4800 | short Hello, 19 prompt tokens | n/a | 7.82 |
| 2026-12-09 | CUDA13 | 128 | 10 | 4800 | short Hello, 19 prompt tokens | n/a | 30.89 |
| 2026-12-09 | CUDA13 | 128 | 8 | 4800 | deep-context ~11.4K | 190.45 | 33.84 |
| 2026-12-09 | CUDA13 | 256 | 8 | 4800 | deep-context ~11.4K | 316.11 | 31.66 |
| 2026-12-09 | CUDA13 | 384 | 8 | 4800 | deep-context ~11.4K | 183.27 | 32.5 |
| 2026-12-09 | CUDA13 | 512 | 8 | 4800 | fresh ~7,978-token prompt | 470.63 | 31.83 |
| 2026-12-09 | CUDA13 | 512 | 8 | 4800 | OpenCode ~10,872 context | 17.0 | 6.06 |
| 2026-12-09 | CUDA13 | 256 | 8 | 6000 XMP cold | deep-context ~11.4K | 273.73 | 29.45 |
| 2026-12-09 | CUDA13 | 256 | 8 | 6000 XMP warmed | deep-context ~11.4K | 355.34 | 38.21 |
| 2026-12-10 | CUDA13 drv621.47 | 256 | 8 | 6000 XMP | deep-context ~11.4K | 287.8 | 33.2 |

Notes: prompt token counts differ between apps because of system/template wrapping. Fresh-prompt and deep-context numbers are not interchangeable. Cold vs warmed and background load move results by double-digit percentages.

## 16. Open questions recorded in the notes

- No memory stability test after XMP is recorded.
- Whether LM Studio applies high reasoning effort for these tests is unverified;
  Unsloth passed it explicitly, LM Studio's saved load config does not record it.
- Flash Attention was enabled in the LM Studio UI; it is not recorded in the
  saved per-model JSON.
- No other model has been benchmarked for coding/document quality on this PC.
- Context beyond ~12,600 tokens in a real session is untested; 32,768 is the
  configured limit, not a measured working depth.
- Whether a different runtime (direct llama-server, Magnitude, PolyStrata)
  beats LM Studio here is untested.


## 17. Additional raw log excerpts (2026-12-10 driver benchmark session)

[2026-12-10 11:15:45] llama-server: slot 0 | prompt eval time = 44920.13 ms / 11153 tokens (248.29 tokens per second); eval time = 8766.18 ms / 256 tokens (29.20 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:26:02] llama-server: slot 0 | prompt eval time = 789.10 ms / 284 tokens (359.90 tokens per second); eval time = 9198.28 ms / 256 tokens (27.83 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:37:19] llama-server: slot 0 | prompt eval time = 807.19 ms / 284 tokens (351.84 tokens per second); eval time = 8449.70 ms / 256 tokens (30.30 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:48:36] llama-server: slot 0 | prompt eval time = 39624.37 ms / 11156 tokens (281.54 tokens per second); eval time = 8786.97 ms / 256 tokens (29.13 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:59:53] llama-server: slot 0 | prompt eval time = 792.67 ms / 284 tokens (358.28 tokens per second); eval time = 8157.31 ms / 256 tokens (31.38 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:10:10] llama-server: slot 0 | prompt eval time = 3788.76 ms / 779 tokens (205.61 tokens per second); eval time = 9009.91 ms / 256 tokens (28.41 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:21:27] llama-server: slot 0 | prompt eval time = 2295.42 ms / 779 tokens (339.37 tokens per second); eval time = 8101.32 ms / 256 tokens (31.60 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:32:44] llama-server: slot 0 | prompt eval time = 3453.53 ms / 779 tokens (225.57 tokens per second); eval time = 2132.67 ms / 64 tokens (30.01 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:43:01] llama-server: slot 0 | prompt eval time = 34083.62 ms / 11156 tokens (327.31 tokens per second); eval time = 8821.41 ms / 256 tokens (29.02 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:54:18] llama-server: slot 0 | prompt eval time = 41263.47 ms / 11153 tokens (270.29 tokens per second); eval time = 7460.27 ms / 256 tokens (34.32 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:05:35] llama-server: slot 0 | prompt eval time = 1085.42 ms / 284 tokens (261.65 tokens per second); eval time = 7815.62 ms / 256 tokens (32.75 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:16:52] llama-server: slot 0 | prompt eval time = 1295.34 ms / 284 tokens (219.25 tokens per second); eval time = 9210.76 ms / 256 tokens (27.79 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:27:09] llama-server: slot 0 | prompt eval time = 1053.34 ms / 284 tokens (269.62 tokens per second); eval time = 7536.38 ms / 256 tokens (33.97 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:38:26] llama-server: slot 0 | prompt eval time = 51408.26 ms / 11156 tokens (217.01 tokens per second); eval time = 8880.92 ms / 256 tokens (28.83 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:49:43] llama-server: slot 0 | prompt eval time = 32505.94 ms / 11156 tokens (343.20 tokens per second); eval time = 9343.90 ms / 256 tokens (27.40 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:00:00] llama-server: slot 0 | prompt eval time = 43321.06 ms / 11150 tokens (257.38 tokens per second); eval time = 8906.30 ms / 256 tokens (28.74 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:11:17] llama-server: slot 0 | prompt eval time = 68813.23 ms / 11153 tokens (162.08 tokens per second); eval time = 8670.44 ms / 256 tokens (29.53 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:22:34] llama-server: slot 0 | prompt eval time = 4461.50 ms / 779 tokens (174.61 tokens per second); eval time = 2133.28 ms / 64 tokens (30.00 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:33:51] llama-server: slot 0 | prompt eval time = 67643.18 ms / 11150 tokens (164.84 tokens per second); eval time = 1801.22 ms / 64 tokens (35.53 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:44:08] llama-server: slot 0 | prompt eval time = 2619.53 ms / 779 tokens (297.38 tokens per second); eval time = 1819.34 ms / 64 tokens (35.18 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:55:25] llama-server: slot 0 | prompt eval time = 939.78 ms / 284 tokens (302.20 tokens per second); eval time = 2233.69 ms / 64 tokens (28.65 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:06:42] llama-server: slot 0 | prompt eval time = 1809.52 ms / 284 tokens (156.95 tokens per second); eval time = 8878.96 ms / 256 tokens (28.83 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:17:59] llama-server: slot 0 | prompt eval time = 2790.65 ms / 779 tokens (279.15 tokens per second); eval time = 2081.91 ms / 64 tokens (30.74 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:28:16] llama-server: slot 0 | prompt eval time = 841.36 ms / 284 tokens (337.55 tokens per second); eval time = 8806.97 ms / 256 tokens (29.07 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:39:33] llama-server: slot 0 | prompt eval time = 2552.77 ms / 779 tokens (305.16 tokens per second); eval time = 1971.53 ms / 64 tokens (32.46 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:50:50] llama-server: slot 0 | prompt eval time = 36764.45 ms / 11156 tokens (303.45 tokens per second); eval time = 2166.40 ms / 64 tokens (29.54 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:01:07] llama-server: slot 0 | prompt eval time = 903.36 ms / 284 tokens (314.38 tokens per second); eval time = 1925.73 ms / 64 tokens (33.23 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:12:24] llama-server: slot 0 | prompt eval time = 33443.13 ms / 11156 tokens (333.58 tokens per second); eval time = 1746.69 ms / 64 tokens (36.64 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:23:41] llama-server: slot 0 | prompt eval time = 2333.45 ms / 779 tokens (333.84 tokens per second); eval time = 1802.08 ms / 64 tokens (35.51 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:34:58] llama-server: slot 0 | prompt eval time = 54890.83 ms / 11150 tokens (203.13 tokens per second); eval time = 1914.58 ms / 64 tokens (33.43 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:45:15] llama-server: slot 0 | prompt eval time = 1332.50 ms / 284 tokens (213.13 tokens per second); eval time = 2248.75 ms / 64 tokens (28.46 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:56:32] llama-server: slot 0 | prompt eval time = 847.76 ms / 284 tokens (335.00 tokens per second); eval time = 8479.31 ms / 256 tokens (30.19 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:07:49] llama-server: slot 0 | prompt eval time = 46514.59 ms / 11153 tokens (239.77 tokens per second); eval time = 2332.09 ms / 64 tokens (27.44 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:18:06] llama-server: slot 0 | prompt eval time = 2808.62 ms / 779 tokens (277.36 tokens per second); eval time = 7049.94 ms / 256 tokens (36.31 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 11:29:23] llama-server: slot 0 | prompt eval time = 34936.27 ms / 11150 tokens (319.15 tokens per second); eval time = 2055.02 ms / 64 tokens (31.14 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 12:40:40] llama-server: slot 0 | prompt eval time = 40085.24 ms / 11150 tokens (278.16 tokens per second); eval time = 1848.11 ms / 64 tokens (34.63 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 12:51:57] llama-server: slot 0 | prompt eval time = 915.02 ms / 284 tokens (310.38 tokens per second); eval time = 7287.54 ms / 256 tokens (35.13 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 12:02:14] llama-server: slot 0 | prompt eval time = 43299.64 ms / 11153 tokens (257.58 tokens per second); eval time = 2213.33 ms / 64 tokens (28.92 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 12:13:31] llama-server: slot 0 | prompt eval time = 31132.36 ms / 11153 tokens (358.24 tokens per second); eval time = 2157.83 ms / 64 tokens (29.66 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 12:24:48] llama-server: slot 0 | prompt eval time = 60464.59 ms / 11150 tokens (184.41 tokens per second); eval time = 2013.73 ms / 64 tokens (31.78 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 12:35:05] llama-server: slot 0 | prompt eval time = 32043.01 ms / 11156 tokens (348.16 tokens per second); eval time = 2249.62 ms / 64 tokens (28.45 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 12:46:22] llama-server: slot 0 | prompt eval time = 2760.99 ms / 779 tokens (282.14 tokens per second); eval time = 1689.49 ms / 64 tokens (37.88 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 12:57:39] llama-server: slot 0 | prompt eval time = 59157.60 ms / 11150 tokens (188.48 tokens per second); eval time = 8939.39 ms / 256 tokens (28.64 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 12:08:56] llama-server: slot 0 | prompt eval time = 1111.00 ms / 284 tokens (255.63 tokens per second); eval time = 9203.92 ms / 256 tokens (27.81 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 12:19:13] llama-server: slot 0 | prompt eval time = 56061.30 ms / 11156 tokens (199.00 tokens per second); eval time = 8997.30 ms / 256 tokens (28.45 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 12:30:30] llama-server: slot 0 | prompt eval time = 65969.39 ms / 11156 tokens (169.11 tokens per second); eval time = 2165.17 ms / 64 tokens (29.56 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 12:41:47] llama-server: slot 0 | prompt eval time = 44309.51 ms / 11156 tokens (251.77 tokens per second); eval time = 2012.60 ms / 64 tokens (31.80 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 12:52:04] llama-server: slot 0 | prompt eval time = 2289.10 ms / 779 tokens (340.31 tokens per second); eval time = 2247.13 ms / 64 tokens (28.48 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 12:03:21] llama-server: slot 0 | prompt eval time = 4183.68 ms / 779 tokens (186.20 tokens per second); eval time = 8874.63 ms / 256 tokens (28.85 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 12:14:38] llama-server: slot 0 | prompt eval time = 38314.00 ms / 11156 tokens (291.17 tokens per second); eval time = 2163.47 ms / 64 tokens (29.58 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 12:25:55] llama-server: slot 0 | prompt eval time = 56450.98 ms / 11156 tokens (197.62 tokens per second); eval time = 8165.94 ms / 256 tokens (31.35 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 12:36:12] llama-server: slot 0 | prompt eval time = 67521.57 ms / 11156 tokens (165.22 tokens per second); eval time = 8375.76 ms / 256 tokens (30.56 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 12:47:29] llama-server: slot 0 | prompt eval time = 50667.70 ms / 11156 tokens (220.18 tokens per second); eval time = 2280.22 ms / 64 tokens (28.07 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 12:58:46] llama-server: slot 0 | prompt eval time = 815.87 ms / 284 tokens (348.09 tokens per second); eval time = 9247.32 ms / 256 tokens (27.68 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 12:09:03] llama-server: slot 0 | prompt eval time = 2262.60 ms / 779 tokens (344.29 tokens per second); eval time = 8816.55 ms / 256 tokens (29.04 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 12:20:20] llama-server: slot 0 | prompt eval time = 73293.23 ms / 11150 tokens (152.13 tokens per second); eval time = 8779.56 ms / 256 tokens (29.16 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 12:31:37] llama-server: slot 0 | prompt eval time = 64096.67 ms / 11150 tokens (173.96 tokens per second); eval time = 8183.72 ms / 256 tokens (31.28 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 12:42:54] llama-server: slot 0 | prompt eval time = 42641.92 ms / 11150 tokens (261.48 tokens per second); eval time = 2001.48 ms / 64 tokens (31.98 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 12:53:11] llama-server: slot 0 | prompt eval time = 1264.81 ms / 284 tokens (224.54 tokens per second); eval time = 1899.62 ms / 64 tokens (33.69 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 12:04:28] llama-server: slot 0 | prompt eval time = 72519.80 ms / 11153 tokens (153.79 tokens per second); eval time = 6958.73 ms / 256 tokens (36.79 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 12:15:45] llama-server: slot 0 | prompt eval time = 2961.46 ms / 779 tokens (263.05 tokens per second); eval time = 2349.75 ms / 64 tokens (27.24 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 12:26:02] llama-server: slot 0 | prompt eval time = 4005.26 ms / 779 tokens (194.49 tokens per second); eval time = 7567.69 ms / 256 tokens (33.83 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 12:37:19] llama-server: slot 0 | prompt eval time = 994.91 ms / 284 tokens (285.45 tokens per second); eval time = 9060.79 ms / 256 tokens (28.25 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 12:48:36] llama-server: slot 0 | prompt eval time = 66783.39 ms / 11153 tokens (167.00 tokens per second); eval time = 7884.48 ms / 256 tokens (32.47 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8
[2026-12-10 12:59:53] llama-server: slot 0 | prompt eval time = 33403.50 ms / 11156 tokens (333.98 tokens per second); eval time = 8366.59 ms / 256 tokens (30.60 tokens per second); n_ctx = 32768, n_ubatch = 256, threads = 8

## 18. Verbatim session notes (unedited, mixed relevance)

- Reminder: benchmark candidates with the same OpenCode prompts/tasks where possible; record prompt-processing speed, decode speed, time to first token, actual context depth, VRAM/RAM, tool-call success, first-attempt correctness, repair from test failures, cold vs warm behavior.
- Headline tokens/sec from other machines are not expected performance here. Configured context is not measured working context. Vendor claims are claims.
- Fresh-prompt benchmarks are insufficient for OpenCode tuning; deep-context incremental prompt processing and decode must also be tested. This lesson was learned the hard way at ubatch 512.
- Expert placement is central for Inkling: most repeatedly executed loop-layer experts on GPU, selected other expert layers (0-6 and 17-23) in system RAM. The generic first-N-layers slider is a poor fit unless explicit tensor overrides are used.
- Moving another full expert layer to GPU is not safely possible without freeing VRAM: smallest CPU-resident expert layers are about 218 MiB each and free VRAM in the selected config is roughly 100-200 MiB depending on desktop load.
- Desktop applications (browser, window manager, Defender, search indexer) share VRAM and CPU; measurements taken with a busy desktop are not comparable to idle-desktop measurements.
- The model file hash and exact effective llama-server configuration were snapshotted. Dynamic ports and API-key files were intentionally omitted from snapshots.
- the owner's stated uses: reviews of presentations and documents, generating and debugging code, building small applications, other local tasks without sending material to a cloud service.
- Quality evidence so far is one disposable coding challenge, passed multiple times, with one run that looped on shell quoting before recovering. That is encouraging, not comprehensive.
- No fine-tuning dataset or desired trained behavior has been specified; all work so far is inference configuration and runtime comparison.
- Reminder: benchmark candidates with the same OpenCode prompts/tasks where possible; record prompt-processing speed, decode speed, time to first token, actual context depth, VRAM/RAM, tool-call success, first-attempt correctness, repair from test failures, cold vs warm behavior.
- Headline tokens/sec from other machines are not expected performance here. Configured context is not measured working context. Vendor claims are claims.
- Fresh-prompt benchmarks are insufficient for OpenCode tuning; deep-context incremental prompt processing and decode must also be tested. This lesson was learned the hard way at ubatch 512.
- Expert placement is central for Inkling: most repeatedly executed loop-layer experts on GPU, selected other expert layers (0-6 and 17-23) in system RAM. The generic first-N-layers slider is a poor fit unless explicit tensor overrides are used.
- Moving another full expert layer to GPU is not safely possible without freeing VRAM: smallest CPU-resident expert layers are about 218 MiB each and free VRAM in the selected config is roughly 100-200 MiB depending on desktop load.
- Desktop applications (browser, window manager, Defender, search indexer) share VRAM and CPU; measurements taken with a busy desktop are not comparable to idle-desktop measurements.
- The model file hash and exact effective llama-server configuration were snapshotted. Dynamic ports and API-key files were intentionally omitted from snapshots.
- the owner's stated uses: reviews of presentations and documents, generating and debugging code, building small applications, other local tasks without sending material to a cloud service.
- Quality evidence so far is one disposable coding challenge, passed multiple times, with one run that looped on shell quoting before recovering. That is encouraging, not comprehensive.
- No fine-tuning dataset or desired trained behavior has been specified; all work so far is inference configuration and runtime comparison.
