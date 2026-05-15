import sys
import numpy as np
import sounddevice as sd
import librosa
import platform

from PyQt6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QComboBox, QLabel
from PyQt6.QtCore import QTimer

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

SR = 44100 # double human hearing range for signal processing
BUF_SIZE = 4096

NOTE_NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F',
              'F#', 'G', 'G#', 'A', 'A#', 'B']

# Shared chroma buffer
latest_chroma = np.zeros(12)
stream = None;

# 🎤 Get available input devices
def get_input_devices():
    system = platform.system()
    devices = sd.query_devices()
    hostapis = sd.query_hostapis()

    devices = sd.query_devices()
    input_devices = []

    for i, dev in enumerate(devices):
        if dev['max_input_channels'] <= 0:
            continue

        api_name = hostapis[dev['hostapi']]['name']

        if system == "Windows":
            if "WASAPI" not in api_name:
                continue

        if system == "Darwin":
            if "Core Audio" not in api_name:
                continue

        input_devices.append((i, dev['name'], dev['default_samplerate']))

    return input_devices


# audio callback
def audio_callback(indata, frames, time, status):
    global latest_chroma

    if indata.ndim > 1:
        audio = np.mean(indata, axis=1)
    else:
        audio = indata[:, 0]

    rms = np.sqrt(np.mean(audio**2))

    # detect audio input
    if rms < 0.01:
        chroma = np.zeros(12)
    else:
        # Compute chroma
        chroma = librosa.feature.chroma_stft(y=audio, sr=SR)

        # Average over time axis
        chroma = np.mean(chroma, axis=1)

    # Normalize 
    if np.max(chroma) > 0:
        chroma = chroma / np.max(chroma)

    # smoothing
    alpha = 0.8
    latest_chroma = alpha * latest_chroma + (1 - alpha) * chroma

# 🪟 PyQt6 window
class ChromaViewer(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Real-Time Chroma Viewer")

        # Layout
        layout = QVBoxLayout()

        # 🎤 Mic selector
        self.device_label = QLabel("Select Microphone:")
        self.device_dropdown = QComboBox()

        self.devices = get_input_devices()
        for idx, name, sr in self.devices:
            label = f"{name} ({sr} Hz sample rate)"
            self.device_dropdown.addItem(label, idx)

        self.device_dropdown.currentIndexChanged.connect(self.change_device)

        layout.addWidget(self.device_label)
        layout.addWidget(self.device_dropdown)

        # Matplotlib figure
        self.figure = Figure()
        self.canvas = FigureCanvas(self.figure)

        self.ax = self.figure.add_subplot(111)
        self.bars = self.ax.bar(NOTE_NAMES, np.zeros(12))

        self.ax.set_ylim(0, 1)
        self.ax.set_ylabel("Intensity")
        self.ax.set_title("Chroma (Pitch Class Energy)")

        layout.addWidget(self.canvas)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

        # Timer to update plot
        self.timer = QTimer()
        self.timer.setInterval(50)  # ~20 FPS
        self.timer.timeout.connect(self.update_plot)
        self.timer.start()

        # Start default stream
        self.start_stream(self.devices[0][0])

    def start_stream(self, device_index):
        global stream
        global SR
        
        device_info = sd.query_devices(device_index)
        SR = int(device_info['default_samplerate'])
        num_channels = device_info['max_input_channels']

        if stream is not None:
            stream.stop()
            stream.close()

        stream = sd.InputStream(
            callback=audio_callback,
            channels=num_channels,
            samplerate=SR,
            blocksize=BUF_SIZE,
            device=device_index
        )

        stream.start()

    def change_device(self):
        device_index = self.device_dropdown.currentData()
        self.start_stream(device_index)

    def update_plot(self):
        global latest_chroma

        for i, bar in enumerate(self.bars):
            bar.set_height(latest_chroma[i])

        self.canvas.draw()

# Main
def main():
    app = QApplication(sys.argv)

    window = ChromaViewer()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()