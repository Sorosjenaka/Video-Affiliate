"""03_render_tone_bgm_and_earshot_sfx.py
Mario Joos Gate-5 Dynamic Stem Evolution + earshot Film Kit & Causal Foley Builder.

Renders REAL studio-grade Tone.js 48kHz stereo BGM stems via Playwright headless Chromium
(STRICTLY ZERO Tone.Freeverb! Uses chained Tone.FeedbackDelay!):
  - Full mixes (for compatibility & preview): groove_lofi.wav, neuro_tension.wav, sunrise_warm.wav
  - Isolated sub-stems for Moment-to-Moment Stem Addition/Removal inside 04_mix_master_audio_template.py:
      * groove_lofi_base.wav     (FM Rhodes + soft pluck)
      * groove_lofi_rhythm.wav   (Triangle bass + kick + rim + crisp hat)
      * neuro_tension_base.wav   (Sub drone + glass harmonics)
      * neuro_tension_drive.wav  (16th arp pulse + heartbeat kick + clock tick)
      * sunrise_warm_base.wav    (Major9 Rhodes + warm sine pad)
      * sunrise_warm_lift.wav    (Warm bass + bell melody + soft resolving kick)
PLUS generates full `earshot --set film` (17 cinema SFX) + custom diegetic foley kit!

Usage:
  python pipeline-templates/03_render_tone_bgm_and_earshot_sfx.py --episode-dir episodes/EP01_produk
"""
import argparse
import base64
import json
import shutil
import subprocess
import wave
from pathlib import Path
import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
TONE_JS = REPO_ROOT / "vendor" / "js" / "Tone.js"
SR = 48000

STEM_JOBS = [
    ("groove_lofi",   "base"),
    ("groove_lofi",   "rhythm"),
    ("neuro_tension", "base"),
    ("neuro_tension", "drive"),
    ("sunrise_warm",  "base"),
    ("sunrise_warm",  "lift"),
]

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><script src="TONE_JS_URI"></script></head>
<body><script>
function encodeWavStereo(buffer) {
  const numCh = Math.min(2, buffer.numberOfChannels);
  const len = buffer.length;
  const sr = buffer.sampleRate;
  const ab = new ArrayBuffer(44 + len * numCh * 2);
  const v = new DataView(ab);
  const ws = (o, s) => { for (let i = 0; i < s.length; i++) v.setUint8(o + i, s.charCodeAt(i)); };
  ws(0, 'RIFF'); v.setUint32(4, 36 + len * numCh * 2, true); ws(8, 'WAVE');
  ws(12, 'fmt '); v.setUint32(16, 16, true); v.setUint16(20, 1, true);
  v.setUint16(22, numCh, true); v.setUint32(24, sr, true);
  v.setUint32(28, sr * numCh * 2, true); v.setUint16(32, numCh * 2, true); v.setUint16(34, 16, true);
  ws(36, 'data'); v.setUint32(40, len * numCh * 2, true);
  const ch0 = buffer.getChannelData(0);
  const ch1 = numCh > 1 ? buffer.getChannelData(1) : ch0;
  let off = 44;
  for (let i = 0; i < len; i++) {
    let s0 = Math.max(-1, Math.min(1, ch0[i]));
    let s1 = Math.max(-1, Math.min(1, ch1[i]));
    v.setInt16(off, s0 < 0 ? s0 * 0x8000 : s0 * 0x7FFF, true); off += 2;
    if (numCh > 1) { v.setInt16(off, s1 < 0 ? s1 * 0x8000 : s1 * 0x7FFF, true); off += 2; }
  }
  let bin = '';
  const bytes = new Uint8Array(ab);
  for (let i = 0; i < bytes.length; i += 8192) {
    bin += String.fromCharCode.apply(null, bytes.subarray(i, i + 8192));
  }
  return btoa(bin);
}

async function renderStemLayer(name, part) {
  let bpm = 94, bars = 4;
  if (name === 'groove_lofi')    { bpm = 94;  bars = 4; }
  if (name === 'neuro_tension')  { bpm = 104; bars = 4; }
  if (name === 'sunrise_warm')   { bpm = 90;  bars = 4; }

  const beat = 60 / bpm;
  const cycleDur = bars * 4 * beat;
  const totalDur = cycleDur * 2 + 0.4;

  const buf = await Tone.Offline(({ transport }) => {
    transport.bpm.value = bpm;
    const lim = new Tone.Limiter(-2.5).toDestination();
    const lpMaster = new Tone.Filter(3400, 'lowpass').connect(lim);
    // Stereo-spread FeedbackDelay chain (STRICTLY ZERO Tone.Freeverb!)
    const dly1 = new Tone.FeedbackDelay({ delayTime: beat * 0.5, feedback: 0.34, wet: 0.28 }).connect(lpMaster);
    const dly2 = new Tone.FeedbackDelay({ delayTime: beat * 0.75, feedback: 0.25, wet: 0.22 }).connect(dly1);

    if (name === 'groove_lofi') {
      const chords = [
        [0,  ['D3','F3','A3','C4'],  'D2'],
        [4,  ['Bb2','D3','F3','A3'], 'Bb1'],
        [8,  ['G2','Bb2','D3','F3'], 'G1'],
        [12, ['A2','C3','E3','G3'],  'A1'],
      ];
      const plucks = [[1.5,'A4'], [3.0,'F4'], [5.5,'A4'], [7.5,'G4'], [9.5,'F4'], [11.0,'D4'], [13.5,'E4'], [15.0,'C4']];
      if (part === 'base') {
        const rhodes = new Tone.PolySynth(Tone.FMSynth, {
          harmonicity: 2, modulationIndex: 1.2,
          envelope: { attack: 0.02, decay: 0.85, sustain: 0.28, release: 1.1 }, volume: -11
        }).connect(dly2);
        const pluck = new Tone.PolySynth(Tone.Synth, {
          oscillator: { type: 'sine' },
          envelope: { attack: 0.008, decay: 0.45, sustain: 0.04, release: 0.5 }, volume: -15
        }).connect(dly2);
        for (let cyc = 0; cyc < 2; cyc++) {
          const t0 = cyc * cycleDur;
          chords.forEach(([b, ch]) => rhodes.triggerAttackRelease(ch, '2n.', t0 + b * beat));
          plucks.forEach(([b, n]) => pluck.triggerAttackRelease(n, '8n', t0 + b * beat));
        }
      } else {
        const bass = new Tone.MonoSynth({
          oscillator: { type: 'triangle' }, filter: { Q: 1.2, type: 'lowpass', frequency: 280 },
          envelope: { attack: 0.015, decay: 0.35, sustain: 0.35, release: 0.3 }, volume: -9
        }).connect(lpMaster);
        const kick = new Tone.MembraneSynth({
          pitchDecay: 0.05, octaves: 4, envelope: { attack: 0.002, decay: 0.22, sustain: 0.01, release: 0.15 }, volume: -10
        }).connect(lim);
        const rim = new Tone.MembraneSynth({
          pitchDecay: 0.008, octaves: 1.8, envelope: { attack: 0.001, decay: 0.035, sustain: 0, release: 0.03 }, volume: -17
        }).connect(dly1);
        const hat = new Tone.NoiseSynth({
          noise: { type: 'white' }, envelope: { attack: 0.001, decay: 0.035, sustain: 0, release: 0.01 }, volume: -24
        }).connect(new Tone.Filter(6500, 'highpass')).connect(lim);
        for (let cyc = 0; cyc < 2; cyc++) {
          const t0 = cyc * cycleDur;
          chords.forEach(([b, , bn]) => {
            bass.triggerAttackRelease(bn, '2n', t0 + b * beat);
            bass.triggerAttackRelease(bn, '8n', t0 + (b + 2.5) * beat);
          });
          for (let b = 0; b < 16; b++) {
            if (b % 4 === 0 || b % 4 === 2.5) kick.triggerAttackRelease('D1', '8n', t0 + b * beat);
            if (b % 4 === 2) kick.triggerAttackRelease('D1', '8n', t0 + (b + 0.5) * beat);
            if (b % 2 === 1) rim.triggerAttackRelease('A4', '32n', t0 + b * beat);
            hat.triggerAttackRelease('32n', t0 + b * beat);
            hat.triggerAttackRelease('32n', t0 + (b + 0.5) * beat);
          }
        }
      }
    } else if (name === 'neuro_tension') {
      const arp = ['C2','G2','Eb2','C2', 'C2','G2','F2','Eb2', 'Ab1','Eb2','C2','Ab1', 'G1','D2','B1','G1'];
      const drones = [[0,'C1'], [8,'Ab0'], [12,'G0']];
      const pings = [[2,'G4'], [6,'Eb4'], [10,'C5'], [14,'B4']];
      if (part === 'base') {
        const subDrone = new Tone.MonoSynth({
          oscillator: { type: 'sawtooth' }, filter: { Q: 2.2, type: 'lowpass', frequency: 240 },
          envelope: { attack: 0.12, decay: 0.4, sustain: 0.65, release: 0.5 }, volume: -10
        }).connect(lpMaster);
        const glass = new Tone.PolySynth(Tone.FMSynth, {
          harmonicity: 3, modulationIndex: 1.8,
          envelope: { attack: 0.01, decay: 0.65, sustain: 0.04, release: 0.8 }, volume: -16
        }).connect(dly2);
        for (let cyc = 0; cyc < 2; cyc++) {
          const t0 = cyc * cycleDur;
          drones.forEach(([b, n]) => subDrone.triggerAttackRelease(n, '2m', t0 + b * beat));
          pings.forEach(([b, n]) => glass.triggerAttackRelease(n, '4n', t0 + b * beat));
        }
      } else {
        const arpPulse = new Tone.MonoSynth({
          oscillator: { type: 'triangle' }, filter: { Q: 1.5, type: 'lowpass', frequency: 520 },
          envelope: { attack: 0.005, decay: 0.14, sustain: 0.04, release: 0.10 }, volume: -10
        }).connect(dly2);
        const heartKick = new Tone.MembraneSynth({
          pitchDecay: 0.07, octaves: 3.5, envelope: { attack: 0.003, decay: 0.25, sustain: 0, release: 0.18 }, volume: -9
        }).connect(lim);
        const tick = new Tone.NoiseSynth({
          noise: { type: 'pink' }, envelope: { attack: 0.001, decay: 0.02, sustain: 0, release: 0.01 }, volume: -20
        }).connect(new Tone.Filter(3800, 'bandpass')).connect(dly1);
        for (let cyc = 0; cyc < 2; cyc++) {
          const t0 = cyc * cycleDur;
          arp.forEach((n, i) => {
            arpPulse.triggerAttackRelease(n, '16n', t0 + i * beat);
            arpPulse.triggerAttackRelease(n, '16n', t0 + (i + 0.5) * beat);
            tick.triggerAttackRelease('32n', t0 + (i + 0.25) * beat);
          });
          for (let b = 0; b < 16; b += 2) {
            heartKick.triggerAttackRelease('C1', '8n', t0 + b * beat);
            heartKick.triggerAttackRelease('C1', '16n', t0 + (b + 0.35) * beat);
          }
        }
      }
    } else if (name === 'sunrise_warm') {
      const chords = [
        [0,  ['A3','C#4','E4','G#4'], 'A1'],
        [4,  ['F#3','A3','C#4','E4'], 'F#1'],
        [8,  ['D3','F#3','A3','C#4'], 'D1'],
        [12, ['E3','G#3','B3','D4'],  'E1'],
      ];
      const melody = [[0,'E5'], [1.5,'C#5'], [3,'B4'], [4,'A4'], [6,'C#5'], [8,'F#5'], [10,'E5'], [12,'B4'], [14,'C#5']];
      if (part === 'base') {
        const rhodes = new Tone.PolySynth(Tone.FMSynth, {
          harmonicity: 1.5, modulationIndex: 0.85,
          envelope: { attack: 0.03, decay: 1.1, sustain: 0.45, release: 1.4 }, volume: -11
        }).connect(dly2);
        const pad = new Tone.PolySynth(Tone.Synth, {
          oscillator: { type: 'sine' }, envelope: { attack: 0.45, decay: 0.6, sustain: 0.55, release: 1.2 }, volume: -15
        }).connect(dly1);
        for (let cyc = 0; cyc < 2; cyc++) {
          const t0 = cyc * cycleDur;
          chords.forEach(([b, ch]) => {
            rhodes.triggerAttackRelease(ch, '1m', t0 + b * beat);
            pad.triggerAttackRelease(ch, '1m', t0 + b * beat);
          });
        }
      } else {
        const bass = new Tone.MonoSynth({
          oscillator: { type: 'sine' }, envelope: { attack: 0.03, decay: 0.4, sustain: 0.4, release: 0.4 }, volume: -10
        }).connect(lpMaster);
        const bells = new Tone.PolySynth(Tone.Synth, {
          oscillator: { type: 'triangle' }, envelope: { attack: 0.01, decay: 0.6, sustain: 0.05, release: 0.8 }, volume: -14
        }).connect(dly2);
        const softKick = new Tone.MembraneSynth({
          pitchDecay: 0.04, octaves: 3, envelope: { attack: 0.004, decay: 0.2, sustain: 0, release: 0.14 }, volume: -13
        }).connect(lim);
        for (let cyc = 0; cyc < 2; cyc++) {
          const t0 = cyc * cycleDur;
          chords.forEach(([b, , bn]) => bass.triggerAttackRelease(bn, '1m', t0 + b * beat));
          melody.forEach(([b, n]) => bells.triggerAttackRelease(n, '4n', t0 + b * beat));
          for (let b = 0; b < 16; b += 2) softKick.triggerAttackRelease('A1', '8n', t0 + b * beat);
        }
      }
    }
  }, totalDur, 2, 48000);

  return { b64: encodeWavStereo(buf), cycleDur, sr: buf.sampleRate };
}
window.renderStemLayer = renderStemLayer;
</script></body></html>
"""


def write_stereo_wav(arr: np.ndarray, out_wav: Path, sr: int = SR):
    pcm = np.clip(arr * 32767.0, -32768, 32767).astype(np.int16).tobytes()
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm)


def render_tone_stems(audio_dir: Path):
    from playwright.sync_api import sync_playwright
    stem_dir = audio_dir / "tone_stems"
    stem_dir.mkdir(parents=True, exist_ok=True)
    html_p = audio_dir / "_render_tone.html"
    html_p.write_text(HTML_TEMPLATE.replace("TONE_JS_URI", TONE_JS.as_uri()), encoding="utf-8")

    layers: dict[tuple[str, str], np.ndarray] = {}
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=["--autoplay-policy=no-user-gesture-required"])
        page = browser.new_page()
        page.goto(html_p.as_uri())
        for name, part in STEM_JOBS:
            print(f"[Tone.js] Rendering 48kHz stereo sub-stem: {name}_{part}...", flush=True)
            res = page.evaluate(f"window.renderStemLayer('{name}', '{part}')")
            raw = base64.b64decode(res["b64"])
            tmp = stem_dir / f"_{name}_{part}_2cyc.wav"
            tmp.write_bytes(raw)
            with wave.open(str(tmp), "rb") as wf:
                sr, nch = wf.getframerate(), wf.getnchannels()
                arr = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).reshape(-1, nch).astype(np.float32) / 32768.0
            cyc_n = int(round(res["cycleDur"] * sr))
            seg = arr[cyc_n:cyc_n * 2].copy()
            xf = int(0.018 * sr)
            if xf > 0 and len(seg) > xf * 2:
                w = np.linspace(0.0, 1.0, xf)[:, None]
                seg[:xf] = seg[:xf] * w + arr[cyc_n - xf:cyc_n] * (1.0 - w)
            tmp.unlink(missing_ok=True)
            layers[(name, part)] = seg
            write_stereo_wav(seg, stem_dir / f"{name}_{part}.wav", sr)
        browser.close()
    html_p.unlink(missing_ok=True)

    # Also write full combined loops (groove_lofi.wav, neuro_tension.wav, sunrise_warm.wav)
    for name, p1, p2 in [("groove_lofi", "base", "rhythm"), ("neuro_tension", "base", "drive"), ("sunrise_warm", "base", "lift")]:
        a1, a2 = layers[(name, p1)], layers[(name, p2)]
        n = min(len(a1), len(a2))
        comb = np.clip(a1[:n] + a2[:n], -0.96, 0.96)
        write_stereo_wav(comb, stem_dir / f"{name}.wav", SR)
        print(f"  -> {name}.wav + {name}_{p1}.wav + {name}_{p2}.wav ({n/SR:.2f}s stereo)", flush=True)


def build_earshot_sfx(audio_dir: Path):
    sfx_dir = audio_dir / "sfx"
    film_dir = sfx_dir / "film_kit"
    film_dir.mkdir(parents=True, exist_ok=True)

    earshot_bin = shutil.which("earshot.cmd") or shutil.which("earshot")
    if not earshot_bin:
        raise RuntimeError("earshot CLI not found in PATH! Install earshot before generating SFX.")

    spec_path = sfx_dir / "sfx_spec.json"
    spec = {
        "sounds": [
            {"name": "bed_office_room",  "sound": "room_tone/quiet",  "dur": 12.0, "loop": True},
            {"name": "bed_clock_tick",   "sound": "clock/ticktock",   "dur": 8.0,  "loop": True},
            {"name": "bed_morning_air",  "sound": "forest/morning",   "dur": 14.0, "loop": True},
            {"name": "riser_tension",    "sound": "rise/tension",     "dur": 3.8},
            {"name": "sub_swell",        "sound": "sub/swell",        "dur": 2.6},
            {"name": "heart_beat",       "sound": "heart/beat",       "dur": 3.5},
            {"name": "boom_deep",        "sound": "boom/deep"},
            {"name": "cut_hit_sub",      "sound": "cut_hit/sub"},
            {"name": "whoosh_airy",      "sound": "whoosh/airy",      "dur": 0.9},
            {"name": "whoosh_fast",      "sound": "whoosh/fast"},
            {"name": "ice_clink",        "sound": "ice/cubes",        "dur": 1.3},
            {"name": "ui_pop",           "sound": "pop/soft"},
            {"name": "ui_click",         "sound": "click/cursor"},
            {"name": "phone_notify",     "sound": "notify/knock"},
            {"name": "stamp_slam",       "sound": "stamp/press"},
            {"name": "shutter_snap",     "sound": "camera/shutter"},
            {"name": "morning_chime",    "sound": "heal/chime"},
            {"name": "type_keys",        "sound": "type/mechanical",  "dur": 1.4, "events": 6},
        ]
    }
    spec_path.write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
    subprocess.run([earshot_bin, "make", "--spec", str(spec_path), "-o", str(sfx_dir), "--format", "wav"], check=True, timeout=180)
    subprocess.run([earshot_bin, "make", "--set", "film", "-o", str(film_dir), "--format", "wav"], check=True, timeout=180)
    print(f"[EARSHOT OK] Film Kit + Causal Foley generated in {sfx_dir}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode-dir", type=Path, default=REPO_ROOT / "episodes" / "EP01_sample")
    args = ap.parse_args()
    audio_dir = args.episode_dir / "audio"
    render_tone_stems(audio_dir)
    build_earshot_sfx(audio_dir)
    print("[TONE.JS EVOLVING STEMS + EARSHOT DONE]", flush=True)


if __name__ == "__main__":
    main()
