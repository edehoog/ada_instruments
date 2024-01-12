import sounddevice as sd
import scipy.io.wavfile as wav


class BionicEar:
    def __init__(self, sample_rate=44100, channels=1):
        self.sample_rate = sample_rate
        self.channels = channels

    def record_sound(self, duration, file_path=None, return_wav=False):
        recording = sd.rec(int(duration * self.sample_rate), samplerate=self.sample_rate, channels=self.channels)

        sd.wait()

        if file_path is not None:
            wav.write(file_path, self.sample_rate, recording)

        if return_wav:
            return recording
        else:
            return None
