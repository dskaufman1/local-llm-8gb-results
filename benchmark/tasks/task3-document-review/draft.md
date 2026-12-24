# Draft: A 26B model on an 8 GB GPU

## Slide 1 — The setup

- Gaming PC: RTX 5060, 8 GB VRAM, 32 GB RAM
- Inkling 2 Mini: 26.4B parameters, all of them active on every token
- Context: 32,768 tokens
- The whole 11.4 GB model fits in VRAM with room to spare

## Slide 2 — The breakthrough

LM Studio first managed only 7.82 tokens/sec. After switching its backend from CUDA 12 to CUDA 13, decode jumped to 30.89 tokens/sec — almost exactly 4× faster. CUDA 13 is simply four times faster than CUDA 12, so everyone running local models should upgrade immediately and expect the same gain.

## Slide 3 — Batch size

A physical batch of 512 was the clear winner: 474.1 tokens/sec prompt processing, far ahead of batch 256. Bigger batches are better, so 512 is the setting we kept for daily OpenCode use.

## Slide 4 — Memory speed

Enabling XMP took the RAM from 4800 to 6000 MT/s, and decode rose to 38.2 tokens/sec. Because the faster RAM caused the full improvement from the original 7.82 tokens/sec, memory speed is the single most important factor in local LLM performance.

## Slide 5 — Speculative decoding

DSpark's draft model was accepted about 58% of the time, so speculative decoding sped the system up and we left it on.

## Slide 6 — What it can do now

The model fixed both bugs in our coding challenge and all tests passed, every time, without any mistakes. It now reviews presentations and documents as reliably as a large cloud model, and it handles 128K-token documents accurately, so there is no reason to use cloud AI for coding or document work anymore.

## Slide 7 — Recommendation

Keep the current setup and optimize the remaining settings as needed. Local AI is solved on this machine.
