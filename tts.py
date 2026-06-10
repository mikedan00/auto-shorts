# tts.py
# Google Cloud TTS (한국어) 우선, 실패 시 gTTS(ko) 폴백
from pathlib import Path
import os

def save_tts_gcloud(text: str, out_path: str, voice_name="ko-KR-Wavenet-A", speaking_rate=1.0):
    try:
        from google.cloud import texttospeech
    except Exception as e:
        raise RuntimeError("google-cloud-texttospeech 패키지 및 GOOGLE_APPLICATION_CREDENTIALS 환경변수가 필요합니다.") from e

    client = texttospeech.TextToSpeechClient()
    synthesis_input = texttospeech.SynthesisInput(text=text)
    voice = texttospeech.VoiceSelectionParams(language_code="ko-KR", name=voice_name)
    audio_config = texttospeech.AudioConfig(audio_encoding=texttospeech.AudioEncoding.MP3, speaking_rate=speaking_rate)

    response = client.synthesize_speech(input=synthesis_input, voice=voice, audio_config=audio_config)
    Path(out_path).write_bytes(response.audio_content)
    return out_path

def save_tts_gtts(text: str, out_path: str, lang="ko"):
    try:
        from gtts import gTTS
    except Exception as e:
        raise RuntimeError("gTTS 패키지 필요") from e
    tts = gTTS(text=text, lang=lang)
    tts.save(out_path)
    return out_path

def text_to_speech(text: str, out_path: str):
    # 우선 구글 TTS 시도, 실패 시 gTTS 폴백
    try:
        return save_tts_gcloud(text, out_path)
    except Exception:
        return save_tts_gtts(text, out_path)
