# Decision brief: next local-model step

## Situation

the owner runs Inkling 2 Mini (11.4 GB GGUF) in LM Studio on a Windows gaming PC: RTX 5060 with 8 GB VRAM, 32 GB DDR5-6000 RAM, 32,768-token context. The tuned configuration is snapshotted and works well in OpenCode (warmed deep-context decode roughly 33.6–38.2 tokens/sec, with run-to-run variability). He uses the local model for coding help, document/presentation review, and generating small applications, specifically because the material stays on his PC.

A new candidate, Qwen4-35B-A3B, is available as a roughly 32 GB GGUF download (including an ~11.5 GB embedding/n-gram table that is read from SSD as needed). Reports from similar 8 GB / 32 GB machines suggest decode around 29 tokens/sec with automatic fitting and about 38 tokens/sec with a tuned expert-cache flag in direct llama.cpp. There is no reliable evidence yet about its OpenCode prompt processing, tool-call reliability, or coding quality on this PC. LM Studio may not expose all the flags the tuned setup needs.

## Constraints (all must be respected)

1. Privacy: model servers bind to localhost only. No public exposure, no firewall ports opened, no sending the owner's documents/code to a cloud service for the comparison.
2. Rollback: the known-good Inkling/LM Studio configuration must remain untouched and restorable; snapshots exist on the PC and elsewhere.
3. Disk: assume 60 GB free on the SSD. The Qwen4 download is ~32 GB. The PC is also used for gaming and occasional video editing.
4. RAM/VRAM: 32 GB RAM, 8 GB VRAM, and the desktop itself uses some VRAM. Configurations that page VRAM have previously collapsed from ~32 to ~6 tokens/sec in real OpenCode sessions.
5. Time: the owner is retired and enjoys this, but does not want a multi-day tuning project. Budget roughly one afternoon for the first comparison.
6. Evidence: headline tokens/sec from other machines do not count as evidence for this PC. Quality on real tasks matters more than decode speed.
7. the owner performs BIOS/GUI actions himself; remote help is via SSH/PowerShell only, and only when he starts it.

## Options on the table

A. Stay with Inkling only; spend the afternoon on other things.
B. Download Qwen4 and test it in LM Studio with default-ish settings.
C. Download Qwen4 and test it via direct llama-server with expert-cache tuning, localhost only, leaving LM Studio/Inkling untouched.
D. Install a new third-party runtime that promises expert streaming/prefetch for both models, and migrate OpenCode to it.

## Ask

Recommend one option (or a sequenced combination), justify it against every constraint, name the main risks/failure modes and how you would detect them early, and state what evidence would change the recommendation.
