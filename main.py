# main.py
# 간단한 파이프라인 실행 예시
import argparse
from pathlib import Path
from tts import text_to_speech
from editor import create_shorts_from_sentences, DEFAULT_FONT_PATH
from pexels import search_photo_and_download, search_video_and_download
import re
import os

def split_text_to_sentences(text: str, max_sentences=6):
    # 한국어 문장 단위 분할 (간단한 규칙)
    text = text.strip()
    # 우선 줄바꿈 분리
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    if lines:
        return lines[:max_sentences]
    # 마침표, 물음표, 느낌표 기준
    parts = re.split(r'(?<=[\.\?\!]|[.?!])\s+', text)
    # 한글에서는 마침표가 적은 경우가 많으니 문장 길이 기준으로 자르기
    if len(parts) <= 1:
        # 단어 수로 나누기
        words = text.split()
        chunk_size = max(10, len(words)//max_sentences)
        chunks = [" ".join(words[i:i+chunk_size]) for i in range(0, len(words), chunk_size)]
        return chunks[:max_sentences]
    return parts[:max_sentences]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--text', required=True, help='입력 텍스트 (큰 문장 가능)')
    parser.add_argument('--intro', help='인트로 이미지/비디오 경로(옵션)', default=None)
    parser.add_argument('--outro', help='아웃트로 이미지/비디오 경로(옵션)', default=None)
    parser.add_argument('--bgm', help='배경음악 경로(mp3) (옵션)', default=None)
    parser.add_argument('--title', help='유튜브 제목', default='Auto Shorts')
    parser.add_argument('--upload', action='store_true', help='업로드 수행 (기본: off)')
    parser.add_argument('--font', help='한글 폰트 경로 (옵션)', default=os.environ.get("KOREAN_FONT_PATH", DEFAULT_FONT_PATH))
    args = parser.parse_args()

    text = args.text
    sentences = split_text_to_sentences(text)
    print("문장 분할:", sentences)

    # 1) TTS 생성 (전체 텍스트로)
    tts_path = "tmp_tts.mp3"
    print("TTS 생성 중...")
    text_to_speech(text, tts_path)

    # 2) 각 문장에 맞는 이미지 자동 검색 (Pexels)
    image_paths = []
    for s in sentences:
        print("이미지 검색:", s)
        img = search_photo_and_download(s)
        if not img:
            # 키워드 축약해서 재시도: 첫 3단어
            kw = " ".join(s.split()[:3])
            img = search_photo_and_download(kw)
        image_paths.append(img)
    print("이미지 목록:", image_paths)

    # 3) 편집 (인트로/아웃트로/자막 한글 폰트 포함)
    out_video = "shorts_output.mp4"
    print("편집 시작...")
    create_shorts_from_sentences(sentences, tts_path, image_paths=image_paths, intro=args.intro, outro=args.outro, bg_music=args.bgm, output_path=out_video, font_path=args.font)

    print("완료: 생성된 비디오 파일 ->", out_video)
    if args.upload:
        print("업로드 옵션을 선택하셨습니다. YouTube 업로드를 진행하려면 client_secrets.json이 필요합니다.")
        # 업로드 흐름은 이전에 제공한 youtube_upload.py를 사용하세요.
    else:
        print("업로드 미실행. --upload 플래그로 업로드 가능.")

if __name__ == "__main__":
    main()
