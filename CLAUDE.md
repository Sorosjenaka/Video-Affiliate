# CLAUDE.md

Read and strictly obey [`AGENTS.md`](AGENTS.md) and [`00_CUKI_MASTER_PRODUCTION_PROMPT.md`](00_CUKI_MASTER_PRODUCTION_PROMPT.md) before doing any work in this repository.

Summary of non-negotiable rules:
- NEVER write custom `ffmpeg zoompan / drawbox / drawtext` slideshow scripts or use `edge-tts` / `24kHz` voices.
- ALWAYS watch `golden-reference/03_SAMPLE_SHORT_9x16_V3_AFFILIATE_MIDROLL_MASTER.mp4` first.
- ALWAYS use the config-driven V3 engine (`episode_config.json` + 4 distinct `2K` Google Flow `S-POV2` Stickman plates + transparent RGBA real product cutouts + `python pipeline-templates/run_v3_pipeline.py --episode-dir <dir>`).
- ALWAYS pass `python pipeline-templates/07_qa_hardgate_audit.py <video.mp4> --episode-dir <dir>` with exit code 0 before reporting completion.
