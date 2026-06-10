# Auto-Shorts

프로토타입: 입력 텍스트를 바탕으로 한국어 TTS, 한글 자막, 자동 이미지 검색(Pexels), 편집(moviepy)으로 9:16 유튜브 쇼츠 영상을 생성하고(옵션) 업로드합니다.

주의: API 키 및 자격 증명 파일은 절대 저장소에 올리지 마세요. 아래 `.gitignore`를 참고하세요.

설치 및 실행 요약:
1. Python 3.10+, ffmpeg 필요
2. 가상환경 생성 및 패키지 설치: `pip install -r requirements.txt`
3. Google TTS 사용 시 `GOOGLE_APPLICATION_CREDENTIALS` 환경변수에 서비스계정 JSON 경로 설정
4. Pexels API 키를 `PEXELS_API_KEY` 환경변수로 설정(선택)
5. 한글 폰트 경로를 `KOREAN_FONT_PATH` 환경변수로 설정하거나 `--font` 인자로 전달
6. 예제 실행:
   python main.py --text "여기에 한국어 텍스트" --intro assets/intro.jpg --outro assets/outro.jpg --bgm assets/music.mp3

파일 목록:
- tts.py: Google Cloud TTS(gcloud) 우선, gTTS 폴백
- pexels.py: Pexels API 검색 및 다운로드
- editor.py: moviepy 기반 편집 및 한글 자막 렌더링
- main.py: 오케스트레이션
- youtube_upload.py: YouTube Data API 업로드 유틸
- requirements.txt

라이선스/주의:
- Pexels의 리소스 이용 약관을 확인하세요.
- Google Cloud 사용은 과금될 수 있습니다.
