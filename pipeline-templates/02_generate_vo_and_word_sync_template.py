"""02_generate_vo_and_word_sync_template.py
Config-Driven 10-Beat V3 Affiliate Indonesian Voiceover + Exact Audio Word-Level Alignment Pipeline.
Reads `<episode-dir>/episode_config.json` (clone from `episode_config.example.json`).

LOCKED V3 VOICE LAWS:
1. ZERO Edge-TTS / 24kHz flat robot voices! Uses Gemini TTS with per-beat acting direction -> 48kHz PCM WAV.
2. ZERO spoken "POV" in Indonesian narration (auto-rejected!).
3. 1.00x NATURAL human pacing (NEVER speed up with ffmpeg atempo!).
4. Exact word-by-word timestamps extracted directly from real audio via Gemini Flash multimodal alignment.
5. HARD DURATION CAP ENFORCEMENT: 60.0s <= total_s <= 99.0s (strictly <= 1m40s!).

Usage:
  python pipeline-templates/02_generate_vo_and_word_sync_template.py --episode-dir episodes/EP01_produk
"""
import argparse
import base64
import json
import os
import re
import subprocess
import time
import urllib.request
import wave
from pathlib import Path
import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
SR = 48000
HARD_MAX_SECONDS = 99.0  # Strictly <= 1 menit 40 detik (100s)!

TTS_MODELS = [
    "gemini-3.1-flash-tts-preview",
    "gemini-3.8-flash-tts",
    "gemini-3.8-flash-lite-tts",
    "gemini-2.5-flash-preview-tts",
]
SYNC_MODELS = [
    "gemini-3.1-flash-lite-preview",
    "gemini-flash-latest",
    "gemini-2.5-flash",
]


def load_keys(extra_env: Path | None = None) -> list[str]:
    """Load Gemini API keys from environment variables or local .env/.env.local files (never printed)."""
    keys: list[str] = []
    for env_name in ("GEMINI_API_KEY", "GOOGLE_API_KEY", "GEMINI_API_KEY_1", "GEMINI_API_KEY_2", "GEMINI_API_KEY_3"):
        val = os.environ.get(env_name, "").strip()
        if val and "PASTE_" not in val and val not in keys:
            keys.append(val)

    candidates = [REPO_ROOT / ".env.local", REPO_ROOT / ".env", Path.cwd() / ".env.local", Path.cwd() / ".env"]
    if extra_env:
        candidates.insert(0, extra_env)
    for p in candidates:
        if p and p.exists():
            txt = p.read_text(encoding="utf-8", errors="ignore")
            for m in re.findall(r"AQ\.[0-9A-Za-z_\-]{25,}|AIza[0-9A-Za-z_\-]{30,}", txt):
                if m not in keys:
                    keys.append(m)
    if not keys:
        raise RuntimeError("No GEMINI_API_KEY found! Copy .env.example to .env.local or export GEMINI_API_KEY.")
    return keys


def write_pcm_wav(pcm_bytes: bytes, out_wav: Path, rate: int = 24000):
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(rate)
        wf.writeframes(pcm_bytes)


def synth_clip(spec: dict, persona: str, voice_name: str, vo_dir: Path, keys: list[str], idx: int) -> Path:
    raw_wav = vo_dir / f"{spec['id']}_raw.wav"
    if raw_wav.exists() and raw_wav.stat().st_size > 20_000:
        print(f"[SKIP VO] {raw_wav.name}", flush=True)
        return raw_wav
    full_style = f"{persona} {spec.get('style', '')}".strip()
    prompt = f"ACTING DIRECTION: {full_style}\nSpeak ONLY this exact Indonesian text:\n\n{spec['text']}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice_name}}},
        },
    }
    data = json.dumps(payload).encode("utf-8")
    for mdl in TTS_MODELS:
        for off in range(len(keys)):
            ki = (idx * 2 + off) % len(keys)
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{mdl}:generateContent?key={keys[ki]}"
            req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"}, method="POST")
            try:
                with urllib.request.urlopen(req, timeout=110) as resp:
                    obj = json.loads(resp.read().decode("utf-8"))
                for part in obj.get("candidates", [{}])[0].get("content", {}).get("parts", []):
                    inline = part.get("inlineData") or part.get("inline_data")
                    if inline and inline.get("data"):
                        raw = base64.b64decode(inline["data"])
                        if raw[:4] == b"RIFF":
                            raw_wav.write_bytes(raw)
                        else:
                            write_pcm_wav(raw, raw_wav, 24000)
                        print(f"[OK VO 1.00x] {spec['id']} ({voice_name} / {mdl})", flush=True)
                        return raw_wav
            except Exception as e:
                print(f"[TTS retry] {spec['id']} {mdl}: {str(e)[:80]}", flush=True)
                time.sleep(0.6)
    raise RuntimeError(f"TTS generation failed for {spec['id']}")


def clean_1x_48k(src: Path, dst: Path) -> float:
    """Keep 100% NATURAL 1.00x speed (NEVER use atempo!), apply clean vocal polish & tight edge trim."""
    tmp = dst.with_suffix(".tmp.wav")
    subprocess.run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-threads", "4",
        "-i", str(src),
        "-af", "highpass=f=70,acompressor=threshold=-17dB:ratio=2.2:attack=6:release=70",
        "-ac", "1", "-ar", str(SR), "-sample_fmt", "s16", str(tmp),
    ], check=True)
    with wave.open(str(tmp), "rb") as wf:
        arr = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    tmp.unlink(missing_ok=True)
    hop = int(SR * 0.005)
    nf = max(1, len(arr) // hop)
    rms = np.array([np.sqrt(np.mean(arr[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(nf)])
    db = 20.0 * np.log10(rms + 1e-12)
    act = np.where(db > -38.0)[0]
    if len(act):
        i0 = max(0, int(act[0] * hop - 0.020 * SR))
        i1 = min(len(arr), int((act[-1] + 1) * hop + 0.035 * SR))
        arr = arr[i0:i1].copy()
    cur_rms = float(np.sqrt(np.mean(arr ** 2) + 1e-12))
    arr = np.clip(arr * (10 ** (-15.0 / 20.0) / cur_rms), -0.92, 0.92)
    fade = min(int(0.008 * SR), len(arr) // 4)
    if fade > 0:
        arr[:fade] *= np.linspace(0, 1, fade)
        arr[-fade:] *= np.linspace(1, 0, fade)
    pcm = np.clip(arr * 32767.0, -32768, 32767).astype(np.int16).tobytes()
    write_pcm_wav(pcm, dst, SR)
    return round(len(arr) / float(SR), 3)


def align_words_gemini(wav_p: Path, expected_text: str, dur: float, keys: list[str], idx: int) -> list[dict]:
    """Extract REAL spoken word-by-word timestamps via Gemini multimodal audio (zero subtitle drift!)."""
    b64 = base64.b64encode(wav_p.read_bytes()).decode("ascii")
    prompt = (
        f"Listen carefully to this {dur:.2f}-second Indonesian voiceover clip.\n"
        f"Spoken text: \"{expected_text}\"\n\n"
        "Return JSON with key `words`: array of EVERY spoken word in chronological order with:\n"
        "- `w`: clean Indonesian display spelling (e.g. '3D' for 'tiga D', 'HP' for 'hape', '100%' for 'seratus persen', "
        "'30' and 'ribuan' as two separate words, NEVER '30000-an')\n"
        "- `s`: exact start seconds (float)\n"
        "- `e`: exact end seconds (float)\n"
        "Be ultra-accurate to natural pauses! Return ONLY valid JSON."
    )
    payload = {
        "contents": [{"parts": [{"inlineData": {"mimeType": "audio/wav", "data": b64}}, {"text": prompt}]}],
        "generationConfig": {"temperature": 0.0, "responseMimeType": "application/json"},
    }
    data = json.dumps(payload).encode("utf-8")
    for att in range(16):
        mdl = SYNC_MODELS[(idx + att) % len(SYNC_MODELS)]
        key = keys[(idx + att * 2) % len(keys)]
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{mdl}:generateContent?key={key}"
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=55) as resp:
                obj = json.loads(resp.read().decode("utf-8"))
            parsed = json.loads(obj["candidates"][0]["content"]["parts"][0]["text"].strip())
            words = parsed.get("words", [])
            if isinstance(words, list) and len(words) >= 2:
                clean, prev_e = [], 0.0
                for item in words:
                    w = str(item.get("w", "")).strip()
                    if not w:
                        continue
                    s = max(prev_e, min(dur - 0.05, float(item.get("s", prev_e))))
                    e = max(s + 0.08, min(dur, float(item.get("e", s + 0.25))))
                    clean.append({"w": w, "s": round(s, 3), "e": round(e, 3)})
                    prev_e = e
                print(f"[SYNC OK] {wav_p.stem} ({mdl}): {len(clean)}w across {dur:.2f}s", flush=True)
                return clean
        except Exception as e:
            print(f"[SYNC retry] {wav_p.stem} {mdl}: {str(e)[:80]}", flush=True)
            time.sleep(0.8)
    raise RuntimeError(f"Word alignment failed for {wav_p.name}")


def find_word_t(beat: dict, keywords: list[str], fallback_frac: float = 0.5) -> float:
    for w in beat.get("words", []):
        wl = w["w"].lower()
        if any(k.lower() in wl for k in keywords):
            return float(w["s"])
    return round(beat["start"] + beat["dur"] * fallback_frac, 3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode-dir", type=Path, required=True)
    ap.add_argument("--env-file", type=Path, default=None)
    args = ap.parse_args()

    cfg_path = args.episode_dir / "episode_config.json"
    if not cfg_path.exists():
        raise FileNotFoundError(f"Missing {cfg_path}! Copy episode_config.example.json and fill in your product script.")
    ep_cfg = json.loads(cfg_path.read_text(encoding="utf-8"))

    voice_name = ep_cfg.get("voice_name", "Fenrir")
    persona = ep_cfg.get("voice_persona", "")
    beats_spec = ep_cfg["beats"]
    req_ids = [
        "B01_HOOK", "B02_SWAGGER", "B03A_BUILD", "B03B_SNAP",
        "B04_SHOCK", "B05_REALIZE", "B06A_DEMO", "B06B_MIDCTA", "B07_ANTIZONK", "B08_CLOSING",
    ]
    got_ids = [b["id"] for b in beats_spec]
    if got_ids != req_ids:
        raise RuntimeError(f"LAW VIOLATION: beats must match exact 10-beat V3 order {req_ids}, got {got_ids}")

    # Anti-POV Hard Check!
    for spec in beats_spec:
        if re.search(r"\bpov\b", spec["text"], flags=re.IGNORECASE):
            raise RuntimeError(f"LAW VIOLATION: Beat {spec['id']} speaks 'POV' aloud! Remove 'POV' immediately.")
    snap_spec = next(b for b in beats_spec if b["id"] == "B03B_SNAP")
    if float(snap_spec.get("pre_gap", 0.0)) < 0.65:
        raise RuntimeError("LAW VIOLATION: B03B_SNAP pre_gap must be >= 0.65s for True Dead Silence Drop!")

    keys = load_keys(args.env_file)
    audio_dir = args.episode_dir / "audio"
    vo_dir = audio_dir / "vo_1x"
    vo_dir.mkdir(parents=True, exist_ok=True)

    beats = []
    cur = 0.0
    for idx, spec in enumerate(beats_spec):
        raw_wav = synth_clip(spec, persona, voice_name, vo_dir, keys, idx)
        clean_wav = vo_dir / f"{spec['id']}.wav"
        dur = clean_1x_48k(raw_wav, clean_wav)
        words = align_words_gemini(clean_wav, spec["text"], dur, keys, idx)
        cur += float(spec["pre_gap"])
        start = round(cur, 3)
        end = round(start + dur, 3)
        abs_words = [{"w": x["w"], "s": round(start + x["s"], 3), "e": round(start + x["e"], 3)} for x in words]
        beats.append({
            "id": spec["id"],
            "wav": f"audio/vo_1x/{spec['id']}.wav",
            "start": start,
            "end": end,
            "dur": dur,
            "pre_gap": float(spec["pre_gap"]),
            "text": spec["text"],
            "words": abs_words,
        })
        cur = end

    total_s = round(cur + 0.85, 3)
    if total_s > HARD_MAX_SECONDS:
        raise RuntimeError(f"HARD CAP VIOLATION: total_s={total_s:.2f}s exceeds 1m40s ({HARD_MAX_SECONDS}s)! Trim script.")
    if total_s < 60.0:
        print(f"[WARNING] total_s={total_s:.2f}s is shorter than ideal 70-92s V3 pacing!", flush=True)

    tmap = {b["id"]: b for b in beats}
    drop_s = round(tmap["B03A_BUILD"]["end"], 3)
    drop_e = round(tmap["B03B_SNAP"]["start"], 3)
    demo_s = round(tmap["B06A_DEMO"]["start"] - 0.14, 3)
    antizonk_s = round(tmap["B07_ANTIZONK"]["start"] - 0.12, 3)
    closing_s = round(tmap["B08_CLOSING"]["start"] - 0.14, 3)

    triggers = {}
    for tkey, tspec in ep_cfg["triggers"].items():
        triggers[tkey] = round(find_word_t(tmap[tspec["beat"]], tspec["keywords"], float(tspec.get("fallback", 0.5))), 3)

    meta = {
        "episode_slug": ep_cfg.get("episode_slug", args.episode_dir.name),
        "total_s": total_s,
        "fps": 30,
        "total_frames": int(round(total_s * 30)),
        "drop_start": drop_s,
        "drop_end": drop_e,
        "demo_start": demo_s,
        "antizonk_start": antizonk_s,
        "closing_start": closing_s,
        "triggers": triggers,
        "beats": beats,
    }
    out_json = audio_dir / "word_sync_v3.json"
    out_json.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\n[VO + WORD SYNC OK] {out_json} | total={total_s:.2f}s (<= 100s PASS!)", flush=True)
    for b in beats:
        print(f"  {b['id']:14s} {b['start']:5.2f}s->{b['end']:5.2f}s ({b['dur']:.2f}s) | {len(b['words'])}w", flush=True)


if __name__ == "__main__":
    main()
