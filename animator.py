import os, sys, json, asyncio, subprocess, math
import edge_tts
from PIL import Image, ImageDraw

VOICES = {
    "Bunny-Deer": "ur-PK-UzmaNeural",
    "Monkey": "ur-PK-AsadNeural"
}

def make_frame(name, frame, total, folder):
    img = Image.new("RGB", (640, 360), "#87CEEB")
    d = ImageDraw.Draw(img)

    d.rectangle((0, 250, 640, 360), fill="#399447")
    d.ellipse((500, 25, 580, 105), fill="#FFD700")

    x = 90 + int(400 * frame / max(total, 1))
    y = 145 + int(8 * math.sin(frame * 0.3))

    if name == "Bunny-Deer":
        d.ellipse((x, y, x+110, y+115), fill="#55AADD")
        d.ellipse((x+12, y-75, x+38, y+35), fill="white")
        d.ellipse((x+65, y-75, x+91, y+35), fill="white")
        d.line((x+30,y+5,x+15,y-40), fill="#663300", width=6)
        d.line((x+80,y+5,x+95,y-40), fill="#663300", width=6)
        d.ellipse((x+30,y+35,x+42,y+47), fill="black")
        d.ellipse((x+70,y+35,x+82,y+47), fill="black")
        d.rectangle((x+20,y+75,x+90,y+87), fill="red")
        d.ellipse((x+47,y+62,x+65,y+78), fill="black")
    else:
        d.ellipse((x,y,x+110,y+115), fill="#AA6633")
        d.ellipse((x-15,y+25,x+20,y+65), fill="#CC8855")
        d.ellipse((x+90,y+25,x+125,y+65), fill="#CC8855")
        d.ellipse((x+30,y+35,x+43,y+48), fill="white")
        d.ellipse((x+70,y+35,x+83,y+48), fill="white")
        d.arc((x+35,y+55,x+80,y+90), 0, 180, fill="black", width=4)
        d.arc((x+85,y+65,x+170,y+150), 180, 360, fill="#AA6633", width=8)

    return img

async def make_voice(text, voice, filename):
    await edge_tts.Communicate(
        text=text,
        voice=VOICES[voice]
    ).save(filename)

async def main():
    with open("story_scenes.json", encoding="utf-8") as f:
        scenes = json.load(f)

    os.makedirs("static", exist_ok=True)
    os.makedirs("audio", exist_ok=True)
    os.makedirs("frames", exist_ok=True)

    clips = []

    for i, scene in enumerate(scenes):
        name = scene["name"]
        text = scene["text"]

        print("آواز بن رہی ہے:", name)

        audio = f"audio/scene{i}.mp3"
        await make_voice(text, name, audio)

        duration = float(subprocess.check_output([
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            audio
        ]).decode().strip())

        folder = f"frames/scene{i}"
        os.makedirs(folder, exist_ok=True)

        total = max(24, math.ceil(duration * 12))

        for frame in range(total):
            img = make_frame(name, frame, total, folder)
            img.save(f"{folder}/frame{frame:04d}.png")

        output = f"scene{i}.mp4"

        subprocess.run([
            "ffmpeg", "-y",
            "-framerate", "12",
            "-i", f"{folder}/frame%04d.png",
            "-i", audio,
            "-c:v", "libx264",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-shortest", output
        ], check=True, stdout=subprocess.DEVNULL,
           stderr=subprocess.DEVNULL)

        clips.append(output)

    with open("list.txt", "w") as f:
        for clip in clips:
            f.write(f"file '{os.path.abspath(clip)}'\n")

    subprocess.run([
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0",
        "-i", "list.txt",
        "-c:v", "libx264",
        "-c:a", "aac",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        "static/cartoon.mp4"
    ], check=True, stdout=subprocess.DEVNULL)

    print("ویڈیو تیار ہے: static/cartoon.mp4")

asyncio.run(main())
