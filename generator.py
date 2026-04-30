from tts.audio_utils import load_audio, silence, concat, export

def generate_audio(parsed_script, voice_manager):
    segments = []

    for item in parsed_script:
        wav_path = voice_manager.synthesize(item["speaker"], item["text"])
        audio = load_audio(wav_path)

        segments.append(audio)
        segments.append(silence(600))  # 默认句间停顿

    return concat(segments)