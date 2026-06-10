# editor.py
from moviepy.editor import (
    AudioFileClip, ImageClip, VideoFileClip, CompositeVideoClip, concatenate_videoclips
)
from pathlib import Path
from typing import List, Optional
from PIL import Image, ImageDraw, ImageFont
import textwrap
import os

W, H = 1080, 1920  # 9:16

# 폰트 설정: 시스템에 한글 폰트(예: NotoSansKR)를 설치한 뒤 경로를 지정하세요.
DEFAULT_FONT_PATH = os.environ.get("KOREAN_FONT_PATH", "/usr/share/fonts/truetype/noto/NotoSansKR-Bold.otf")
DEFAULT_FONT_SIZE = 72
LINE_SPACING = 10

def render_text_image(text: str, width: int = int(W * 0.9), font_path: str = DEFAULT_FONT_PATH, font_size: int = DEFAULT_FONT_SIZE, fill=(255,255,255)):
    # PIL로 자막 이미지를 만들어 ImageClip으로 사용
    font = ImageFont.truetype(font_path, font_size)
    # 텍스트 래핑: 폭에 맞게 여러 줄로 나눔
    lines = []
    for paragraph in text.split("\n"):
        wrapped = textwrap.wrap(paragraph, width=30)  # 30은 경험적 값, 필요시 조정
        if not wrapped:
            lines.append("")
        else:
            lines.extend(wrapped)
    # 높이 계산
    line_height = font.getsize("가")[1] + LINE_SPACING
    img_h = line_height * len(lines) + 40
    img = Image.new("RGBA", (width, img_h), (0,0,0,0))
    draw = ImageDraw.Draw(img)
    y = 20
    for line in lines:
        w, h = draw.textsize(line, font=font)
        x = (width - w) // 2
        draw.text((x, y), line, font=font, fill=fill)
        y += line_height
    return img

def image_to_clip(img_path_or_pil, duration: float):
    if isinstance(img_path_or_pil, str):
        clip = ImageClip(img_path_or_pil).set_duration(duration)
    else:
        # PIL Image -> save to temp then load
        tmp = Path("tmp_text.png")
        img_path_or_pil.save(tmp)
        clip = ImageClip(str(tmp)).set_duration(duration)
    # resize and center crop to W x H
    clip = clip.resize(width=W)
    if clip.h < H:
        # pad
        clip = clip.margin(top=int((H-clip.h)/2), bottom=int((H-clip.h)/2), color=(0,0,0))
    clip = clip.crop(x_center=clip.w/2, y_center=clip.h/2, width=W, height=H)
    return clip

def create_shorts_from_sentences(sentences: List[str], tts_audio_path: str, image_paths: List[Optional[str]] = None, intro: Optional[str] = None, outro: Optional[str] = None, bg_music: Optional[str] = None, output_path: str = "shorts_output.mp4", font_path: str = DEFAULT_FONT_PATH):
    audio = AudioFileClip(tts_audio_path)
    total_duration = audio.duration
    n = max(1, len(sentences))
    durations = [total_duration / n] * n

    clips = []
    current_t = 0.0
    for i, (sent, dur) in enumerate(zip(sentences, durations)):
        img_path = image_paths[i] if image_paths and i < len(image_paths) and image_paths[i] else None
        if img_path and Path(img_path).exists():
            bg_clip = image_to_clip(img_path, dur)
        else:
            # 검정배경
            from moviepy.video.VideoClip import ColorClip
            bg_clip = ColorClip(size=(W,H), color=(10,10,10)).set_duration(dur)

        # 자막 이미지 생성
        text_img = render_text_image(sent, width=int(W*0.9), font_path=font_path, font_size=64)
        text_tmp = Path(f"tmp_sub_{i}.png")
        text_img.save(text_tmp)
        text_clip = ImageClip(str(text_tmp)).set_duration(dur).set_position(("center", int(H*0.72)))
        comp = CompositeVideoClip([bg_clip, text_clip]).set_duration(dur)
        clips.append(comp)
        current_t += dur

    # intro/outro (이미지 또는 비디오 파일)
    assembled = []
    if intro and Path(intro).exists():
        if intro.lower().endswith(('.mp4', '.mov', '.webm')):
            try:
                iv = VideoFileClip(intro).resize(width=W).subclip(0, min(3, VideoFileClip(intro).duration)).crop(x_center=W/2, y_center=H/2, width=W, height=H)
                assembled.append(iv)
            except Exception:
                pass
        else:
            assembled.append(image_to_clip(intro, 2.0))
    assembled.extend(clips)
    if outro and Path(outro).exists():
        if outro.lower().endswith(('.mp4', '.mov', '.webm')):
            try:
                ov = VideoFileClip(outro).resize(width=W).subclip(0, min(3, VideoFileClip(outro).duration)).crop(x_center=W/2, y_center=H/2, width=W, height=H)
                assembled.append(ov)
            except Exception:
                pass
        else:
            assembled.append(image_to_clip(outro, 2.0))

    final = concatenate_videoclips(assembled, method="compose")
    final = final.set_audio(audio)

    # 배경음악 믹스
    if bg_music and Path(bg_music).exists():
        try:
            music = AudioFileClip(bg_music).subclip(0, final.duration).volumex(0.12)
            from moviepy.audio.AudioClip import CompositeAudioClip
            final_audio = CompositeAudioClip([final.audio, music])
            final = final.set_audio(final_audio)
        except Exception:
            pass

    final.write_videofile(output_path, fps=30, codec="libx264", audio_codec="aac", threads=4, preset='medium')
    return output_path
