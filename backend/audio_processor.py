import sys
import numpy as np
import librosa
import platform

AUDIO_BUF_SIZE = 4096

SR = 44100
HOP_LENGTH = 1024

FMIN = librosa.note_to_hz("C1")
N_BINS = 88 * 4       # 4 bins per semitone

NOTE_NAMES = [
    "C", "C#", "D", "D#", "E", "F",
    "F#", "G", "G#", "A", "A#", "B"
]


class AudioProcessor:
    def __init__(self):
        self.cqt = None
        self.pitch_weights = None
        self.chroma = None
        self.audio_buffer = np.zeros(AUDIO_BUF_SIZE, dtype=np.float32)


    ### ENDPOINT FUNCTIONS ###

    def update_buffer(self, audio):

        self.audio_buffer = np.concatenate([
            self.audio_buffer[len(audio):],
            audio
        ])

        self.process_audio()

    def get_chroma(self):
        return self.chroma


    ### PROCESSING ###

    def process_audio(self):
        self.process_cqt()
        self.cqt_to_pitch_weights()
        self.pitches_to_chroma()
    

    def process_cqt(self):
        self.cqt = librosa.cqt(
            y=self.audio_buffer,
            sr=SR,
            hop_length=HOP_LENGTH,
            fmin=FMIN,
            n_bins=N_BINS,
            bins_per_octave=48
        )

        magnitude = np.abs(self.cqt)

        return magnitude

    def cqt_to_pitch_weights(self):

        # 48 bins/octave
        bins_per_semitone = 4

        n_pitches = self.cqt.shape[0] // bins_per_semitone

        self.pitch_weights = np.zeros(
            (n_pitches, self.cqt.shape[1])
        )

        for pitch in range(n_pitches):

            start = pitch * bins_per_semitone
            end = start + bins_per_semitone

            # Combine the fractional-pitch bins
            self.pitch_weights[pitch] = np.mean(
                self.cqt[start:end],
                axis=0
            )

    def pitches_to_chroma(self):
        """
        Convert individual pitch strengths into
        12 pitch-class strengths.

        Input:
            pitches x time

        Output:
            12 x time
        """

        n_pitches, n_frames = self.pitch_weights.shape

        self.chroma = np.zeros(
            (12, n_frames),
            dtype=np.float32
        )

        for pitch in range(n_pitches):

            pitch_class = pitch % 12
            self.chroma[pitch_class] += self.pitch_weights[pitch]


    
    

        