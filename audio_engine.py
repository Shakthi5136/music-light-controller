import time
import soundcard as sc
import numpy as np

from config import SAMPLE_RATE, BLOCK_SIZE
from state import current
from moods import mood_color
from network import send_rgb


def band_power(fft, freqs, low, high):
    idx = np.where((freqs >= low) & (freqs <= high))[0]
    return np.mean(fft[idx]) if len(idx) else 0


def to_255(value, peak):
    sensitivity = current["sensitivity"] / 100
    return int(np.clip((value / peak) * 255 * sensitivity, 0, 255))


def audio_loop():
    bass_peak = 0.0001
    mid_peak = 0.0001
    treble_peak = 0.0001

    speaker = sc.default_speaker()
    print("Using speaker:", speaker.name)

    with sc.get_microphone(id=str(speaker.name), include_loopback=True).recorder(
        samplerate=SAMPLE_RATE
    ) as mic:
        print("Audio engine started.")
        print("Open UI: http://127.0.0.1:5000")

        while True:
            if current["system_mode"] != "music":
                time.sleep(0.1)
                continue
            data = mic.record(numframes=BLOCK_SIZE)

            mono = data.mean(axis=1)
            mono = mono - np.mean(mono)

            fft = np.abs(np.fft.rfft(mono * np.hanning(len(mono))))
            freqs = np.fft.rfftfreq(len(mono), 1 / SAMPLE_RATE)

            bass = band_power(fft, freqs, 80, 300)
            mid = band_power(fft, freqs, 300, 2000)
            treble = band_power(fft, freqs, 2000, 10000)

            bass_peak = max(bass_peak * 0.995, bass)
            mid_peak = max(mid_peak * 0.995, mid)
            treble_peak = max(treble_peak * 0.995, treble)

            bass_v = to_255(bass, bass_peak)
            mid_v = to_255(mid, mid_peak)
            treble_v = to_255(treble, treble_peak)

            r, g, b = mood_color(current["mood"], bass_v, mid_v, treble_v)

            brightness = current["brightness"] / 100
            r = int(r * brightness)
            g = int(g * brightness)
            b = int(b * brightness)

            current["bass"] = bass_v
            current["mid"] = mid_v
            current["treble"] = treble_v
            current["r"] = r
            current["g"] = g
            current["b"] = b

            send_rgb(r, g, b)

            print(
                f"\rMood:{current['mood']:<10} "
                f"B:{bass_v:3d} M:{mid_v:3d} T:{treble_v:3d} "
                f"RGB:{r:3d},{g:3d},{b:3d}   ",
                end=""
            )

            time.sleep(0.02)