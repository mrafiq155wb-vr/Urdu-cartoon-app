import os
import shutil
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display

TEXT = "السلام علیکم دوستو!\nآج کی کہانی بہت مزے کی ہے"

WIDTH, HEIGHT = 1280, 720
BG_COLOR = (255, 255, 240)
TEXT_COLOR = (20, 20, 20)
FONT_SIZE = 90
DURATION = 4
HOLD = 2
FPS = 24
OUTPUT = "handwriting.mp4"

def fix_urdu(line):
    return get_display(arabic_reshaper.reshape(line))

def get_font():
    paths = [
        "NotoNastaliqUrdu.ttf",
        "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    ]
    for path in paths:
        if os.path.exists(path):
            return ImageFont.truetype(path, FONT_SIZE)
    raise FileNotFoundError("Urdu font not found")

def make_text_image():
    img = Image.new("RGB", (WIDTH, HEIGHT), BG_COLOR)
    draw = ImageDraw.Draw(img)
    font = get_font()

    lines = [fix_urdu(x) for x in TEXT.split("\n")]
    line_h = FONT_SIZE * 2
    total_h = line_h * len(lines)
    y = (HEIGHT - total_h) // 2

    for line in lines:
        w = draw.textlength(line, font=font)
        x = (WIDTH - w) // 2
        draw.text((x, y), line, font=font, fill=TEXT_COLOR)
        y += line_h

    return img

def main():
    if not shutil.which("ffmpeg"):
        raise RuntimeError("FFmpeg installed nahi hai")

    os.makedirs("frames", exist_ok=True)

    full = np.array(make_text_image())
    bg = np.array(
        Image.new("RGB", (WIDTH, HEIGHT), BG_COLOR)
    )

    diff = np.any(full != bg, axis=2)
    cols = np.where(diff.any(axis=0))[0]

    if len(cols) == 0:
        raise ValueError("No text found")

    left = cols.min()
    right = cols.max()
    span = right - left + 1

    write_frames = DURATION * FPS
    hold_frames = HOLD * FPS

    for i in range(write_frames + hold_frames):
        frame = bg.copy()
        progress = min(i / write_frames, 1.0)
        reveal = int(span * progress)

        start = max(left, right - reveal + 1)

        if reveal > 0:
            frame[:, start:right + 1] = (
                full[:, start:right + 1]
            )

        Image.fromarray(frame).save(
            f"frames/f_{i:04d}.png"
        )

    subprocess.run([
        "ffmpeg", "-y",
        "-framerate", str(FPS),
        "-i", "frames/f_%04d.png",
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        OUTPUT
    ], check=True)

    shutil.rmtree("frames")
    print("ویڈیو تیار ہوگئی:", OUTPUT)

if __name__ == "__main__":
    main()
