from tts.piper_engine import PiperTTS

class TTSManager:
    def __init__(self):
        self.exam_engine = PiperTTS("models/en_US-lessac-medium.onnx")

    def synthesize(self, text, mode="exam", speed=1.0):
        if mode == "exam":
            return self.exam_engine.synthesize(text, speed=speed)
        else:
            raise ValueError("Unsupported mode")