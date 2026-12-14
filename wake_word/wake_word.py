from threading import Event
from pathlib import Path
from openwakeword.utils import download_models
from openwakeword.model import Model
from sounddevice import InputStream
from numpy import float32



wake_event = Event()
WAKE_WORD_NAME = "hey_jarvis_v0.1.onnx"

SAMPLE_RATE = 16000
BLOCK_SIZE = 1280


model = Model(
    wakeword_models=[WAKE_WORD_NAME],
    inference_framework="onnx"
)


def callback(indata, frames, time, status):


    audio = indata.flatten()
    prediction = model.predict(audio)
    score = prediction[WAKE_WORD_NAME]
    if score > 0.5:
        wake_event.set()


def wait_for_wake_word():

    wake_event.clear()

    try:
        with InputStream(
            samplerate=SAMPLE_RATE,
            channels=1,
            dtype="int16",
            blocksize=BLOCK_SIZE,
            callback=callback
        ):
            wake_event.wait()

    finally:
        model.reset()
