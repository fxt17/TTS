from tts.piper_engine import PiperTTS

class VoiceManager:
    def __init__(self):
        self.male = PiperTTS("models/en_US-ryan-medium.onnx")      # 男声
        self.female = PiperTTS("models/en_US-lessac-medium.onnx")  # 女声

    def synthesize(self, speaker, text):
        if speaker == "M":
            return self.male.synthesize(text)
        else:
            return self.female.synthesize(text)