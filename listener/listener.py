
from vosk import Model, KaldiRecognizer
from sounddevice import InputStream
from threading import Event
from json import loads
from numpy import ndarray
from utils.paths import MODELS_LISTENER

class Listener:
    def __init__(self):

        self.model = Model(str(MODELS_LISTENER / "vosk-model-small-fa-0.42"))
        self.recognizer = KaldiRecognizer(self.model, 16000)

        self.event = Event()
        self.result = None

    def callback(self, indata: ndarray, frames, time, status):

        audio = indata.tobytes()

        if self.recognizer.AcceptWaveform(audio):
            self.result = self.recognizer.Result()
            self.event.set()

    def listen(self):

        self.event.clear()
        self.result = None

        with InputStream(
            samplerate=16000,
            channels=1,
            dtype="int16",
            blocksize=1280,
            callback=self.callback
        ):
            if not self.event.wait(timeout=10):
                self.recognizer.Reset()
                return None

        if self.result:
            return loads(self.result)["text"]

        return None

        
test = Listener()
print(test.listen())