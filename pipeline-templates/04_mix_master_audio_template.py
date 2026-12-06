"""04_mix_master_audio_template.py
Mario Joos Gate-5 Dynamic Stem Evolution Audio Mixer:
Mixes 100% Real 48kHz Stereo Tone.js multi-layer stems (evolving moment-to-moment via stem addition/removal!)
+ 1.00x Natural VO + Sidechain VO Ducking + True 0.70s Dead Silence Drop (-inf)
+ 35+ Layered earshot Film Kit & Causal Diegetic Foley SFX
-> Broadcast Master Audio (-14.0 LUFS, True Peak <= -1.5 dBTP).

Usage:
  python pipeline-templates/04_mix_master_audio_template.py --episode-dir episodes/EP01_produk
"""
import argparse
import json
import subprocess
import wave
from pathlib import Path
import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
SR = 48000


def load_stereo_48k(path: Path, tmp_dir: Path) -> np.ndarray:
    tmp = tmp_dir / f"_tmp_{path.stem}.wav"
    subprocess.run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-threads", "4",
        "-i", str(path), "-ac", "2", "-ar", str(SR), "-sample_fmt", "s16", str(tmp),
    ], check=True)
    with wave.open(str(tmp), "rb") as wf:
        arr = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).reshape(-1, 2).astype(np.float32) / 32768.0
    tmp.unlink(missing_ok=True)
    return arr


def overlay_stereo(buf: np.ndarray, clip: np.ndarray, t_sec: float, gain: float = 1.0, fi: float = 0.0, fo: float = 0.0):
    i0 = max(0, int(round(t_sec * SR)))
    c = clip.copy() * gain
    if fi > 0:
        n = min(len(c), int(fi * SR))
        c[:n] *= np.linspace(0.0, 1.0, n)[:, None]
    if fo > 0:
        n = min(len(c), int(fo * SR))
        c[-n:] *= np.linspace(1.0, 0.0, n)[:, None]
    i1 = min(len(buf), i0 + len(c))
    if i1 > i0:
        buf[i0:i1] += c[: i1 - i0]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode-dir", type=Path, default=REPO_ROOT / "episodes" / "EP01_sample")
    args = ap.parse_args()

    ep_dir = args.episode_dir
    audio_dir = ep_dir / "audio"
    stem_dir = audio_dir / "tone_stems"
    sfx_dir = audio_dir / "sfx"
    film_dir = sfx_dir / "film_kit"

    meta = json.loads((audio_dir / "word_sync_v3.json").read_text(encoding="utf-8"))
    total_s = float(meta["total_s"])
    if total_s > 99.5:
        raise RuntimeError(f"HARD CAP VIOLATION: total_s={total_s:.2f}s > 1m40s!")

    beats = meta["beats"]
    tmap = {b["id"]: b for b in beats}
    trig = meta["triggers"]
    drop_s = float(meta["drop_start"])
    drop_e = float(meta["drop_end"])
    demo_s = float(meta["demo_start"])
    antizonk_s = float(meta["antizonk_start"])
    closing_s = float(meta["closing_start"])

    tot_n = int(round(total_s * SR))
    vo_bus = np.zeros((tot_n, 2), dtype=np.float32)
    vo_active = np.zeros(tot_n, dtype=np.float32)

    for b in beats:
        wav_p = ep_dir / b["wav"]
        arr = load_stereo_48k(wav_p, audio_dir)
        overlay_stereo(vo_bus, arr, b["start"], gain=1.0)
        i0 = max(0, int(round(b["start"] * SR)))
        i1 = min(tot_n, i0 + len(arr))
        vo_active[i0:i1] = 1.0

    # Smooth sidechain ducking envelope whenever narrator speaks
    step = 480
    act_sub = vo_active[::step]
    w_k = max(3, int(round(0.18 * SR / step)))
    kern = np.hanning(w_k * 2 + 1).astype(np.float32)
    kern /= kern.sum()
    sm_sub = np.convolve(np.pad(act_sub, w_k, mode="edge"), kern, mode="valid")[:len(act_sub)]
    duck = np.interp(np.arange(tot_n), np.arange(len(sm_sub)) * step, 1.0 - 0.56 * sm_sub).astype(np.float32)

    # Mario Joos Gate-5 Dynamic Stem Evolution: add/remove layers per beat instead of 1 static loop!
    sub_names = [
        "groove_lofi_base", "groove_lofi_rhythm",
        "neuro_tension_base", "neuro_tension_drive",
        "sunrise_warm_base", "sunrise_warm_lift",
    ]
    has_sub_stems = all((stem_dir / f"{n}.wav").exists() for n in sub_names)

    def idx_t(sec: float) -> int:
        return max(0, min(tot_n, int(round(sec * SR))))

    bgm_bus = np.zeros((tot_n, 2), dtype=np.float32)
    xf_k = max(3, int(round(0.28 * SR / step)))
    xf_kern = np.hanning(xf_k * 2 + 1).astype(np.float32)
    xf_kern /= xf_kern.sum()

    if has_sub_stems:
        stems = {}
        for name in sub_names:
            loop = load_stereo_48k(stem_dir / f"{name}.wav", audio_dir)
            stems[name] = np.tile(loop, ((tot_n // len(loop)) + 2, 1))[:tot_n]
        env = {k: np.zeros(tot_n, dtype=np.float32) for k in stems}

        i_b2 = idx_t(tmap["B02_SWAGGER"]["start"] - 0.08)
        i_b3a = idx_t(tmap["B03A_BUILD"]["start"] - 0.10)
        i_b3_mid = idx_t(tmap["B03A_BUILD"]["start"] + tmap["B03A_BUILD"]["dur"] * 0.35)
        i_b5 = idx_t(tmap["B05_REALIZE"]["start"] - 0.08)
        i_demo = idx_t(demo_s)
        i_feat1 = idx_t(trig["b6_cekung"] - 0.12)
        i_stop = idx_t(trig["b6_stop"] - 0.08)
        i_anti = idx_t(antizonk_s)
        i_close = idx_t(closing_s)
        i_cb = idx_t(trig["b8_besok"] - 0.15)

        # Act 1: Intimate Rhodes base on Hook -> drop rhythm/bass in on Swagger!
        env["groove_lofi_base"][:i_b3a] = 0.44
        env["groove_lofi_rhythm"][i_b2:i_b3a] = 0.44
        # Act 2: Dark drone base -> drive pulse builds into Drop -> Full on Shock -> strip drive on Realize!
        env["neuro_tension_base"][i_b3a:i_demo] = 0.46
        env["neuro_tension_drive"][i_b3_mid:i_b5] = 0.46
        # Act 3: Clean product base -> add rhythm on Feature #1 & CTA -> strip rhythm on Open-Loop Stop Brake!
        env["groove_lofi_base"][i_demo:i_anti] = 0.42
        env["groove_lofi_rhythm"][i_feat1:i_stop] = 0.40
        # Act 4: Anti-Zonk alert tension
        env["neuro_tension_base"][i_anti:i_close] = 0.38
        env["neuro_tension_drive"][i_anti:i_close] = 0.32
        # Act 5: Warm sunrise base -> swell bass+bells+kick on Full-Circle Callback (Peak-End Rule!)
        env["sunrise_warm_base"][i_close:] = 0.48
        env["sunrise_warm_lift"][i_cb:] = 0.48
        print("[AUDIO] Mario Joos Dynamic Multi-Layer Stem Evolution ACTIVE (6 isolated sub-stems)", flush=True)
    else:
        stems = {}
        for name in ["groove_lofi", "neuro_tension", "sunrise_warm"]:
            loop = load_stereo_48k(stem_dir / f"{name}.wav", audio_dir)
            stems[name] = np.tile(loop, ((tot_n // len(loop)) + 2, 1))[:tot_n]
        env = {k: np.zeros(tot_n, dtype=np.float32) for k in stems}
        i_b3a, i_demo, i_anti, i_close = idx_t(tmap["B03A_BUILD"]["start"] - 0.10), idx_t(demo_s), idx_t(antizonk_s), idx_t(closing_s)
        env["groove_lofi"][:i_b3a] = 0.44
        env["neuro_tension"][i_b3a:i_demo] = 0.46
        env["groove_lofi"][i_demo:i_anti] = 0.42
        env["neuro_tension"][i_anti:i_close] = 0.38
        env["sunrise_warm"][i_close:] = 0.50

    for k in stems:
        es = env[k][::step]
        esm = np.convolve(np.pad(es, xf_k, mode="edge"), xf_kern, mode="valid")[:len(es)]
        ef = np.interp(np.arange(tot_n), np.arange(len(esm)) * step, esm).astype(np.float32)
        bgm_bus += stems[k] * ef[:, None]

    bgm_bus *= duck[:, None]
    bgm_bus[:int(0.20 * SR)] *= np.linspace(0.0, 1.0, int(0.20 * SR))[:, None]
    bgm_bus[-int(0.75 * SR):] *= np.linspace(1.0, 0.0, int(0.75 * SR))[:, None]

    # Enforce TRUE 0.70s Dead Silence Drop (-inf) right before Snap reveal
    d0, d1 = idx_t(drop_s), idx_t(drop_e)
    ramp = int(0.015 * SR)
    bgm_bus[max(0, d0 - ramp):d0] *= np.linspace(1.0, 0.0, min(ramp, d0))[:, None]
    bgm_bus[d0:d1] = 0.0
    if d1 + ramp < tot_n:
        bgm_bus[d1:d1 + ramp] *= np.linspace(0.0, 1.0, ramp)[:, None]

    sfx_bus = np.zeros((tot_n, 2), dtype=np.float32)

    def get_sfx(name: str):
        for folder in (sfx_dir, film_dir):
            p = folder / f"{name}.wav"
            if p.exists():
                return load_stereo_48k(p, audio_dir)
        return None

    def place(name: str, t_sec: float, gain: float, fi: float = 0.0, fo: float = 0.05, max_s: float | None = None):
        clip = get_sfx(name)
        if clip is None:
            return
        if max_s is not None:
            clip = clip[: int(max_s * SR)]
        overlay_stereo(sfx_bus, clip, t_sec, gain=gain, fi=fi, fo=fo)

    # Diegetic Shot-by-Shot Foley + Build -> Drop -> Hit Architecture
    place("bed_office_room", 0.0, 0.14, fi=0.2, fo=0.3, max_s=tmap["B02_SWAGGER"]["start"])
    place("bed_clock_tick", 0.15, 0.24, fi=0.1, fo=0.35, max_s=tmap["B01_HOOK"]["dur"])
    place("ui_pop", 0.25, 0.36, fo=0.04)
    place("whoosh_soft", trig["b1_clock"] - 0.12, 0.26)
    place("whoosh_fast", tmap["B02_SWAGGER"]["start"] - 0.10, 0.56)
    place("slide", trig["b2_santai"] - 0.08, 0.38)
    place("ui_pop", trig["b2_santai"] - 0.02, 0.44)
    place("ice_clink", trig["b2_kopi"] - 0.08, 0.58, fo=0.18)
    place("ui_pop", trig["b2_kopi"] + 0.12, 0.40)
    place("shutter_snap", trig["b2_beres"] - 0.02, 0.48)
    place("glint", trig["b2_beres"] + 0.02, 0.28)

    # Build -> Dead Silence Drop -> Hit
    place("whoosh_airy", tmap["B03A_BUILD"]["start"] - 0.12, 0.50, max_s=0.65)
    b3_dur = drop_s - tmap["B03A_BUILD"]["start"]
    place("heart_beat", tmap["B03A_BUILD"]["start"] + 0.10, 0.52, fi=0.20, fo=0.05, max_s=max(0.5, b3_dur - 0.15))
    place("riser_tension", max(tmap["B03A_BUILD"]["start"], drop_s - 3.6), 0.44, fi=0.35, fo=0.02, max_s=min(3.6, b3_dur))
    place("sub_swell", max(tmap["B03A_BUILD"]["start"], drop_s - 2.4), 0.48, fi=0.30, fo=0.02, max_s=min(2.4, b3_dur))
    place("riser", max(tmap["B03A_BUILD"]["start"], drop_s - 1.50), 0.34, fi=0.15, fo=0.02, max_s=1.48)
    place("boom_deep", drop_e - 0.02, 0.85, fo=0.22)
    place("cut_hit_sub", drop_e - 0.01, 0.78, fo=0.10)
    place("sting", drop_e + 0.02, 0.32, fo=0.15)

    # Shock + Realize
    place("whoosh_fast", tmap["B04_SHOCK"]["start"] - 0.08, 0.55)
    place("phone_notify", trig["b4_hp"], 0.50, fo=0.08)
    place("type_keys", trig["b4_hp"] + 0.45, 0.20, fo=0.15, max_s=0.9)
    place("cut_hit_sub", trig["b4_mati"] - 0.03, 0.62)
    place("hit", trig["b4_mati"] - 0.02, 0.44)
    place("shutter_snap", tmap["B05_REALIZE"]["start"] - 0.03, 0.52)
    place("stamp_slam", tmap["B05_REALIZE"]["start"] + 0.68, 0.66)
    place("whoosh_airy", trig["b5_otak"] - 0.12, 0.50, max_s=0.65)
    place("glint", trig["b5_otak"] + 0.25, 0.30)

    # Mid-Roll Real Product Demo -> Soft CTA -> Sudden Open-Loop Stop Brake
    place("whoosh_soft", demo_s, 0.48)
    place("glint", demo_s + 0.35, 0.34)
    place("ui_pop", trig["b6_cekung"] - 0.05, 0.46)
    place("ui_pop", trig["b6_hidung"] - 0.05, 0.46)
    place("slide", trig["b6_cta"] - 0.08, 0.42)
    place("success", trig["b6_cta"], 0.42)
    place("cut_hit_sub", trig["b6_stop"] - 0.04, 0.62)
    place("shutter_snap", trig["b6_stop"] - 0.02, 0.48)

    # Anti-Zonk Comparison
    place("whoosh_fast", antizonk_s, 0.50)
    place("stamp_slam", trig["b7_bocor"] - 0.04, 0.56)
    place("ui_click", trig["b7_pilih"] - 0.04, 0.44)
    place("glint", trig["b7_pilih"] + 0.15, 0.32)

    # Full-Circle Morning Ending
    place("morning_chime", closing_s, 0.46, fi=0.05, fo=0.35)
    place("bed_morning_air", closing_s, 0.20, fi=0.50, fo=0.70, max_s=total_s - closing_s)
    place("whoosh_soft", trig["b8_besok"] - 0.10, 0.28)

    # Hard-zero 100% silence window during Drop #1
    ds0, ds1 = idx_t(drop_s + 0.015), idx_t(drop_e - 0.025)
    bgm_bus[ds0:ds1] = 0.0
    sfx_bus[ds0:ds1] = 0.0

    raw_wav = audio_dir / "master_v3_raw.wav"
    pcm = np.clip((vo_bus + bgm_bus + sfx_bus) * 32767.0, -32768, 32767).astype(np.int16).tobytes()
    with wave.open(str(raw_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm)

    master_wav = audio_dir / "master_v3.wav"
    subprocess.run([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-threads", "4",
        "-i", str(raw_wav),
        "-af", "loudnorm=I=-14.0:TP=-1.5:LRA=7:linear=true,highpass=f=36,lowpass=f=16000,alimiter=limit=0.78:attack=0.5:release=35:level=false",
        "-ac", "2", "-ar", str(SR), "-sample_fmt", "s16", str(master_wav),
    ], check=True)
    raw_wav.unlink(missing_ok=True)
    print(f"[MASTER AUDIO V3 OK] {master_wav} ({total_s:.2f}s | 48kHz stereo | -14 LUFS target)", flush=True)


if __name__ == "__main__":
    main()
