import sys
import numpy as np
import sounddevice as sd
import librosa
import platform

class AudioEngine:
    def __init__(self):
        self.latest_audio = None
        self.latest_fft = None
        self.latest_chroma = None

    def start(self):
        # start microphone stream
        pass

    def process_audio(self, samples):
        self.latest_audio = samples
        self.latest_fft = compute_fft(samples)
        self.latest_chroma = compute_chroma(samples)

    def compute_chroma():
        