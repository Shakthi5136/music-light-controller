import soundcard as sc
import numpy as np
import socket
import time

ESP_IP = "192.168.137.138"
ESP_PORT = 4210

SAMPLE_RATE = 44100
BLOCK_SIZE = 4096

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

speaker = sc.default_speaker()
print("Using speaker:", speaker.name)

bass_peak = 0.0001
mid_peak = 0.0001
treble_peak = 0.0001

def band_power(fft, freqs, low, high):
    idx = np.where((freqs >= low) & (freqs <= high))[0]
    return np.mean(fft[idx]) if len(idx) else 0

def to_255(value, peak):
    return int(np.clip((value / peak) * 255, 0, 255))

with sc.get_microphone(id=str(speaker.name), include_loopback=True).recorder(
    samplerate=SAMPLE_RATE
) as mic:
    print("Sending music data to ESP...")
    print("Play music now.")

    while True:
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

        bass_value = to_255(bass, bass_peak)
        mid_value = to_255(mid, mid_peak)
        treble_value = to_255(treble, treble_peak)

        message = f"{bass_value},{mid_value},{treble_value}"
        sock.sendto(message.encode(), (ESP_IP, ESP_PORT))

        print(
            f"\rBass:{bass_value:3d} Mid:{mid_value:3d} Treble:{treble_value:3d}   ",
            end=""
        )

        time.sleep(0.02)