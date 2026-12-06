"""02_generate_vo_and_word_sync_template.py
Unified 10-Beat V3 Affiliate Indonesian Voiceover + Exact Audio Word-Level Alignment Pipeline.

LOCKED V3 VOICE LAWS:
1. ZERO spoken "POV" in Indonesian narration (speak naturally in 2nd-person "lu").
2. 1.00x NATURAL human pacing (NEVER speed up with ffmpeg atempo!).
3. 6-Mode Acting Direction per beat (Casual Curious -> Smug -> Tense -> Sharp Snap -> Shock -> Realization ->
   Helpful Demo -> Relaxed Mid-Roll CTA + Sudden Stop Brake -> Protective Anti-Zonk -> Warm Full-Circle Closing).
4. Exact word-by-word timestamps extracted directly from real audio via Gemini Flash multimodal alignment.
5. HARD DURATION CAP ENFORCEMENT: total_s MUST BE <= 99.0s (strictly <= 1m40s / 100s!).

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
VOICE_NAME = "Fenrir"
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

BASE_ID_PERSONA = (
    "Speak in 100% natural, contemporary Jakarta/Indonesian casual male storytelling voice talking straight to a friend using 'lu'. "
    "Comfortable, clear, natural human pacing (NOT rushed!). ZERO TV infomercial shouting, ZERO robotic newsreader cadence. "
    "NEVER say 'POV' or add extra intro words. "
)

# ==============================================================================
# EDIT THIS 10-BEAT SCRIPT FOR YOUR TARGET AFFILIATE PRODUCT
# Keep total spoken length ~165-210 words (~75-92 seconds <= 1:40 HARD CAP!)
# ==============================================================================
BEATS_SPEC = [
    {
        "id": "B01_HOOK",
        "pre_gap": 0.12,
        "text": "Lu tidur tujuh jam semalem, tapi jam dua siang mata lu masih berat kayak habis begadang?",
        "style": BASE_ID_PERSONA + "Tone: Warm curious hook leaning in gently, natural emphasis on 'tujuh jam' and 'masih berat'.",
    },
    {
        "id": "B02_SWAGGER",
        "pre_gap": 0.16,
        "text": "Terus dengan pedenya lu bilang, ah santai, tinggal tambah satu gelas es kopi susu lagi, beres!",
        "style": BASE_ID_PERSONA + "Tone: Confident, slightly cocky playful teasing with a light natural smirk on 'ah santai' and 'beres!'.",
    },
    {
        "id": "B03A_BUILD",
        "pre_gap": 0.18,
        "text": "Padahal otak lu semalem sama sekali nggak masuk fase tidur dalam.",
        "style": BASE_ID_PERSONA + "Tone: Lower voice, closer to mic, creeping serious tension slowing gently on 'nggak masuk fase tidur dalam'.",
    },
    {
        "id": "B03B_SNAP",
        "pre_gap": 0.70,  # TRUE 0.70s DEAD SILENCE DROP RIGHT BEFORE THIS BEAT!
        "text": "Salah total.",
        "style": BASE_ID_PERSONA + "Tone: Razor-sharp, crisp, decisive deadpan punch right out of silence.",
    },
    {
        "id": "B04_SHOCK",
        "pre_gap": 0.20,
        "text": "Gara-gara layar hape yang nempel di muka lu jam satu pagi, hormon tidur lu langsung mati ditembak cahaya biru!",
        "style": BASE_ID_PERSONA + "Tone: Urgent shocked reveal, heightened energy and crisp punch on 'jam satu pagi' and 'langsung mati ditembak cahaya biru!'.",
    },
    {
        "id": "B05_REALIZE",
        "pre_gap": 0.18,
        "text": "Bukan kurang kopi. Otak lu cuma nggak pernah dikasih sinyal gelap.",
        "style": BASE_ID_PERSONA + "Tone: Calm, heavy, clear realization with a short natural human pause after 'Bukan kurang kopi.'.",
    },
    {
        "id": "B06A_DEMO",
        "pre_gap": 0.24,
        "text": "Nah, kalau kamar lu nggak bisa gelap total, solusinya bukan beli gorden mahal. Pakai aja masker tidur tiga D blackout kayak gini. Bagian matanya cekung jadi nggak neken kelopak mata, terus bantalan hidungnya nutup celah cahaya sampai seratus persen gelap.",
        "style": BASE_ID_PERSONA + "Tone: Helpful, sharp, practical friend showing a real solution calmly. Clear emphasis on 'bukan beli gorden mahal', 'cekung', and 'seratus persen gelap'.",
    },
    {
        "id": "B06B_MIDCTA",
        "pre_gap": 0.20,
        "text": "Harganya cuma tiga puluh ribuan, link yang bahannya beneran rapat udah gw taruh di keranjang kuning. Tapi bentar, jangan langsung checkout dulu!",
        "style": BASE_ID_PERSONA + "Tone: Relaxed, trustworthy casual mention on 'keranjang kuning' (ZERO pushy sales shout!), then SUDDEN playful urgent stop/brake on 'Tapi bentar, jangan langsung checkout dulu!'.",
    },
    {
        "id": "B07_ANTIZONK",
        "pre_gap": 0.22,
        "text": "Banyak masker tidur murah yang bentuknya rata kayak kain biasa. Itu malah bikin mata lu pengap dan cahaya tetap bocor dari pinggir hidung. Pastikan yang lu pilih punya rongga tiga D dan tali yang nggak nyangkut di rambut.",
        "style": BASE_ID_PERSONA + "Tone: Honest, protective consumer-advice tone ('biar lu nggak zonk'). Clear contrast between cheap flat version vs proper contoured version.",
    },
    {
        "id": "B08_CLOSING",
        "pre_gap": 0.26,
        "text": "Coba biasain taruh hape di luar kasur dan kasih mata lu gelap total semalem aja. Besok jam dua siang lu bakal sadar sendiri, ternyata selama ini lu nggak butuh kopi sebanyak itu.",
        "style": BASE_ID_PERSONA + "Tone: Warm, calm, confident, satisfying full-circle conclusion tying back to beat 1 with zero needy CTA.",
    },
]

# Keyword trigger lookups for animation & SFX lock (edit keywords to match your product script!)
TRIGGER_SPEC = {
    "b1_clock":   ("B01_HOOK",     ["jam", "2", "siang"],         0.35),
    "b2_santai":  ("B02_SWAGGER",  ["santai", "bilang"],          0.35),
    "b2_kopi":    ("B02_SWAGGER",  ["kopi", "susu"],              0.68),
    "b2_beres":   ("B02_SWAGGER",  ["beres"],                     0.88),
    "b4_hp":      ("B04_SHOCK",    ["hp", "hape", "layar"],       0.18),
    "b4_mati":    ("B04_SHOCK",    ["mati", "biru"],              0.76),
    "b5_otak":    ("B05_REALIZE",  ["otak", "sinyal"],            0.40),
    "b6_masker":  ("B06A_DEMO",    ["masker", "pakai"],           0.22),
    "b6_cekung":  ("B06A_DEMO",    ["cekung", "kelopak"],         0.48),
    "b6_hidung":  ("B06A_DEMO",    ["hidung", "bantalan"],        0.72),
    "b6_cta":     ("B06B_MIDCTA",  ["keranjang", "kuning", "link"], 0.42),
    "b6_stop":    ("B06B_MIDCTA",  ["bentar", "jangan", "checkout"], 0.72),
    "b7_bocor":   ("B07_ANTIZONK", ["pengap", "bocor"],           0.40),
    "b7_pilih":   ("B07_ANTIZONK", ["pastikan", "rongga"],        0.65),
    "b8_besok":   ("B08_CLOSING",  ["besok", "dua", "2"],         0.52),
}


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


def synth_clip(spec: dict, vo_dir: Path, keys: list[str], idx: int) -> Path:
    raw_wav = vo_dir / f"{spec['id']}_raw.wav"
    if raw_wav.exists() and raw_wav.stat().st_size > 20_000:
        print(f"[SKIP VO] {raw_wav.name}", flush=True)
        return raw_wav
    prompt = f"ACTING DIRECTION: {spec['style']}\nSpeak ONLY this exact Indonesian text:\n\n{spec['text']}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE_NAME}}},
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
                        print(f"[OK VO 1.00x] {spec['id']} ({mdl})", flush=True)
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
        if any(k in wl for k in keywords):
            return float(w["s"])
    return round(beat["start"] + beat["dur"] * fallback_frac, 3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode-dir", type=Path, default=REPO_ROOT / "episodes" / "EP01_sample")
    ap.add_argument("--env-file", type=Path, default=None)
    args = ap.parse_args()

    # Anti-POV Hard Check!
    for spec in BEATS_SPEC:
        if re.search(r"\bpov\b", spec["text"], flags=re.IGNORECASE):
            raise RuntimeError(f"LAW VIOLATION: Beat {spec['id']} speaks 'POV' aloud! Remove 'POV' immediately.")

    keys = load_keys(args.env_file)
    audio_dir = args.episode_dir / "audio"
    vo_dir = audio_dir / "vo_1x"
    vo_dir.mkdir(parents=True, exist_ok=True)

    beats = []
    cur = 0.0
    for idx, spec in enumerate(BEATS_SPEC):
        raw_wav = synth_clip(spec, vo_dir, keys, idx)
        clean_wav = vo_dir / f"{spec['id']}.wav"
        dur = clean_1x_48k(raw_wav, clean_wav)
        words = align_words_gemini(clean_wav, spec["text"], dur, keys, idx)
        cur += spec["pre_gap"]
        start = round(cur, 3)
        end = round(start + dur, 3)
        abs_words = [{"w": x["w"], "s": round(start + x["s"], 3), "e": round(start + x["e"], 3)} for x in words]
        beats.append({
            "id": spec["id"],
            "wav": f"audio/vo_1x/{spec['id']}.wav",
            "start": start,
            "end": end,
            "dur": dur,
            "pre_gap": spec["pre_gap"],
            "text": spec["text"],
            "words": abs_words,
        })
        cur = end

    total_s = round(cur + 0.85, 3)
    if total_s > HARD_MAX_SECONDS:
        raise RuntimeError(f"HARD CAP VIOLATION: total_s={total_s:.2f}s exceeds 1m40s ({HARD_MAX_SECONDS}s)! Trim script.")

    tmap = {b["id"]: b for b in beats}
    drop_s = round(tmap["B03A_BUILD"]["end"], 3)
    drop_e = round(tmap["B03B_SNAP"]["start"], 3)
    demo_s = round(tmap["B06A_DEMO"]["start"] - 0.14, 3)
    antizonk_s = round(tmap["B07_ANTIZONK"]["start"] - 0.12, 3)
    closing_s = round(tmap["B08_CLOSING"]["start"] - 0.14, 3)

    triggers = {}
    for tkey, (bid, kws, frac) in TRIGGER_SPEC.items():
        triggers[tkey] = round(find_word_t(tmap[bid], kws, frac), 3)

    meta = {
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
