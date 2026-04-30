import subprocess
import os
import uuid

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

PIPER_PATH = os.path.join(BASE_DIR, "..", "piper", "piper.exe")
MODEL_PATH = os.path.join(BASE_DIR, "..", "models", "en_US-lessac-medium.onnx")

class PiperTTS:
    def __init__(self, model_path=None):
        self.model_path = model_path or MODEL_PATH

    def synthesize(self, text, output_path=None, speed=1.0):
        output_dir = os.path.join(BASE_DIR, "..", "output")
        os.makedirs(output_dir, exist_ok=True)

        if output_path is None:
            output_path = os.path.join(output_dir, f"{uuid.uuid4()}.wav")

        cmd = [
            PIPER_PATH,
            "--model", self.model_path,
            "--output_file", output_path,
            "--length_scale", str(speed)
        ]

        result = subprocess.run(
            cmd,
            input=text.encode("utf-8"),
            capture_output=True
        )

        if result.returncode != 0:
            raise RuntimeError(
                result.stderr.decode("utf-8", errors="ignore")
            )

        return output_path