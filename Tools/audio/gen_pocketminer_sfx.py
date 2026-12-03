"""Synthesize clean custom SFX & industrial loop WAVs for PocketMiner v2.0 (PCVR only).

Run with:
  python -I Tools/audio/gen_pocketminer_sfx.py
"""
import math
import wave
from pathlib import Path
import numpy as np

SR = 44100
REPO_ROOT = Path(__file__).resolve().parent.parent.parent
AUDIO_DIR = REPO_ROOT / "Assets" / "PocketMiner" / "Audio"


def fade_edges(sig: np.ndarray, ms_in: float = 4.0, ms_out: float = 12.0) -> np.ndarray:
    out = sig.copy()
    n_in = min(len(out) // 3, int(SR * ms_in / 1000.0))
    n_out = min(len(out) // 2, int(SR * ms_out / 1000.0))
    if n_in > 0:
        t = np.linspace(0.0, math.pi * 0.5, n_in)
        out[:n_in] *= np.sin(t) ** 2
    if n_out > 0:
        t = np.linspace(math.pi * 0.5, 0.0, n_out)
        out[-n_out:] *= np.sin(t) ** 2
    return out


def normalize(sig: np.ndarray, target_rms_db: float = -16.0, max_peak_db: float = -2.0) -> np.ndarray:
    rms = float(np.sqrt(np.mean(sig * sig)) + 1e-12)
    target_rms = 10.0 ** (target_rms_db / 20.0)
    scaled = sig * (target_rms / rms)
    peak = float(np.max(np.abs(scaled)) + 1e-12)
    max_peak = 10.0 ** (max_peak_db / 20.0)
    if peak > max_peak:
        scaled *= max_peak / peak
    return np.clip(scaled, -0.99, 0.99)


def write_wav(name: str, sig: np.ndarray) -> None:
    path = AUDIO_DIR / name
    pcm = np.int16(np.round(sig * 32767.0))
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    rms_db = 20.0 * math.log10(float(np.sqrt(np.mean(sig * sig)) + 1e-12))
    peak_db = 20.0 * math.log10(float(np.max(np.abs(sig)) + 1e-12))
    print(f"  {name:24s} dur={len(sig)/SR:5.2f}s  rms={rms_db:6.2f} dBFS  peak={peak_db:6.2f} dBFS")


def gen_click() -> np.ndarray:
    t = np.linspace(0.0, 0.12, int(SR * 0.12), endpoint=False)
    body = np.sin(2.0 * math.pi * 980.0 * t) * np.exp(-t * 58.0)
    tick = np.sin(2.0 * math.pi * 2450.0 * t) * np.exp(-t * 140.0) * 0.55
    return normalize(fade_edges(body + tick, 2.0, 10.0), -16.0, -3.0)


def gen_buy() -> np.ndarray:
    dur = 0.36
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False)
    sig = np.zeros_like(t)
    notes = [(0.0, 1046.50), (0.09, 1567.98)]  # C6 -> G6
    for start, freq in notes:
        m = t >= start
        dt = t[m] - start
        env = np.exp(-dt * 14.0) * (1.0 - np.exp(-dt * 260.0))
        sig[m] += (np.sin(2.0 * math.pi * freq * dt) + 0.35 * np.sin(2.0 * math.pi * freq * 2.0 * dt)) * env
    return normalize(fade_edges(sig, 3.0, 18.0), -15.5, -2.5)


def gen_coin() -> np.ndarray:
    dur = 0.28
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False)
    sig = np.zeros_like(t)
    notes = [(0.0, 1318.51), (0.065, 1975.53)]  # E6 -> B6
    for start, freq in notes:
        m = t >= start
        dt = t[m] - start
        env = np.exp(-dt * 18.0)
        sig[m] += (
            np.sin(2.0 * math.pi * freq * dt)
            + 0.45 * np.sin(2.0 * math.pi * freq * 2.0 * dt)
            + 0.18 * np.sin(2.0 * math.pi * freq * 3.0 * dt)
        ) * env
    return normalize(fade_edges(sig, 2.0, 14.0), -15.5, -2.5)


def gen_prestige() -> np.ndarray:
    dur = 1.60
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False)
    # Smooth rising sweep up to 0.55s then shimmering major-9 chord
    sweep_mask = t < 0.62
    f_sweep = 160.0 + 740.0 * (t[sweep_mask] / 0.62) ** 2
    phase = 2.0 * math.pi * np.cumsum(f_sweep) / SR
    sig = np.zeros_like(t)
    sig[sweep_mask] += np.sin(phase) * np.sin(math.pi * t[sweep_mask] / 0.62) * 0.55

    chord_freqs = [523.25, 659.25, 783.99, 987.77, 1174.66]  # Cmaj9
    for idx, cf in enumerate(chord_freqs):
        st = 0.38 + idx * 0.055
        m = t >= st
        dt = t[m] - st
        env = np.exp(-dt * 2.4) * (1.0 - np.exp(-dt * 45.0))
        sig[m] += (np.sin(2.0 * math.pi * cf * dt) + 0.25 * np.sin(2.0 * math.pi * cf * 2.0 * dt)) * env * 0.45
    return normalize(fade_edges(sig, 6.0, 45.0), -15.0, -2.0)


def gen_fever() -> np.ndarray:
    dur = 1.20
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False)
    sig = np.zeros_like(t)
    arp = [523.25, 659.25, 783.99, 1046.50, 1318.51, 1567.98]
    for i, f in enumerate(arp):
        st = i * 0.075
        m = t >= st
        dt = t[m] - st
        env = np.exp(-dt * 5.2) * (1.0 - np.exp(-dt * 120.0))
        sig[m] += (np.sin(2.0 * math.pi * f * dt) + 0.3 * np.sin(2.0 * math.pi * f * 2.0 * dt)) * env
    return normalize(fade_edges(sig, 4.0, 35.0), -14.5, -2.0)


def gen_tap_react() -> np.ndarray:
    dur = 0.55
    t = np.linspace(0.0, dur, int(SR * dur), endpoint=False)
    sig = np.zeros_like(t)
    chirps = [(0.0, 740.0, 1180.0), (0.14, 980.0, 1480.0)]
    for st, f0, f1 in chirps:
        m = (t >= st) & (t < st + 0.16)
        dt = t[m] - st
        freq = f0 + (f1 - f0) * (dt / 0.16)
        ph = 2.0 * math.pi * np.cumsum(freq) / SR
        env = np.sin(math.pi * dt / 0.16) ** 0.8 * np.exp(-dt * 5.0)
        sig[m] += np.sin(ph) * env
    return normalize(fade_edges(sig, 3.0, 20.0), -16.0, -2.5)


def gen_hum_loop() -> np.ndarray:
    # Exact 2.00s integer-cycle loop (60, 120, 180 Hz -> 120, 240, 360 cycles)
    dur = 2.00
    n = int(SR * dur)
    t = np.arange(n, dtype=np.float64) / SR
    sig = (
        0.55 * np.sin(2.0 * math.pi * 60.0 * t)
        + 0.30 * np.sin(2.0 * math.pi * 120.0 * t + 0.4)
        + 0.15 * np.sin(2.0 * math.pi * 180.0 * t + 1.1)
        + 0.08 * np.sin(2.0 * math.pi * 240.0 * t) * (0.85 + 0.15 * np.sin(2.0 * math.pi * 2.0 * t))
    )
    # Intentionally quiet industrial hum (-26 dBFS RMS) so voice chat is never overpowered
    return normalize(sig, -26.0, -10.0)


def main():
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    print("Generating PocketMiner v2.0 custom SFX:")
    write_wav("pm_sfx_click.wav", gen_click())
    write_wav("pm_sfx_buy.wav", gen_buy())
    write_wav("pm_sfx_coin.wav", gen_coin())
    write_wav("pm_sfx_prestige.wav", gen_prestige())
    write_wav("pm_sfx_fever.wav", gen_fever())
    write_wav("pm_sfx_tap_react.wav", gen_tap_react())
    hum = gen_hum_loop()
    assert abs(float(hum[0] - hum[-1])) < 0.015, "Hum loop boundary click!"
    write_wav("pm_sfx_hum_loop.wav", hum)
    print("Audio generation complete (7 WAV files).")


if __name__ == "__main__":
    main()
