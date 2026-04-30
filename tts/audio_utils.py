from pydub import AudioSegment

def load_audio(path):
    return AudioSegment.from_wav(path)

def silence(ms):
    return AudioSegment.silent(duration=ms)

def concat(audio_list):
    result = AudioSegment.empty()
    for a in audio_list:
        result += a
    return result

def export(audio, path):
    audio.export(path, format="wav")