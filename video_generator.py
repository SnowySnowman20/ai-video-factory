
import asyncio
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import edge_tts

# AI VIDEO FACTORY - FIRST PROTOTYPE

WIDTH = 1080
HEIGHT = 1920
OUTPUT = Path("output")
OUTPUT.mkdir(exist_ok=True)

VOICE = "en-US-GuyNeural"

TITLE = "WHAT IF HUMANS NEVER NEEDED SLEEP?"

NARRATION = """
What if humans never needed sleep?
Imagine gaining eight extra hours every single day.
You could learn new skills, explore the world,
and spend more time doing what you love.
But there is a catch.
Our world would change completely.
Would life really become better?
"""

SCENES = [
    "WHAT IF...",
    "NO MORE SLEEP?",
    "8 EXTRA HOURS",
    "A WORLD THAT NEVER RESTS",
    "WOULD LIFE BE BETTER?"
]

def get_font(size):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"
    ]

    for path in paths:
        if Path(path).exists():
            return ImageFont.truetype(path, size)

    return ImageFont.load_default()

def create_scene(text, number):
    image = Image.new("RGB", (WIDTH, HEIGHT))
    draw = ImageDraw.Draw(image)

    # Original abstract cinematic background
    for y in range(HEIGHT):
        factor = y / HEIGHT
        color = (
            int(8 + factor * 12),
            int(15 + factor * 12),
            int(38 + factor * 38)
        )
        draw.line((0, y, WIDTH, y), fill=color)

    # Decorative light circles
    draw.ellipse(
        (150, 350, 930, 1130),
        outline=(55, 100, 170),
        width=8
    )

    draw.ellipse(
        (260, 460, 820, 1020),
        outline=(35, 65, 120),
        width=5
    )

    font = get_font(100 if len(text) < 20 else 76)

    box = draw.textbbox(
        (0, 0), text, font=font, align="center"
    )

    text_width = box[2] - box[0]
    text_height = box[3] - box[1]

    x = (WIDTH - text_width) // 2
    y = (HEIGHT - text_height) // 2

    draw.text(
        (x + 4, y + 4),
        text,
        font=font,
        fill=(0, 0, 0)
    )

    draw.text(
        (x, y),
        text,
        font=font,
        fill=(255, 255, 255)
    )

    draw.text(
        (70, 100),
        f"AI STORY  /  {number:02d}",
        font=get_font(34),
        fill=(130, 180, 240)
    )

    image.save(OUTPUT / f"scene_{number:02d}.png")

async def create_voice():
    communicate = edge_tts.Communicate(
        NARRATION,
        VOICE
    )

    await communicate.save(
        str(OUTPUT / "narration.mp3")
    )

def get_audio_duration():
    result = subprocess.run(
        [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(OUTPUT / "narration.mp3")
        ],
        capture_output=True,
        text=True,
        check=True
    )

    return float(result.stdout.strip())

def create_video():
    audio_duration = get_audio_duration()
    scene_duration = audio_duration / len(SCENES)

    concat_file = OUTPUT / "scenes.txt"

    with concat_file.open("w", encoding="utf-8") as file:
        for i in range(1, len(SCENES) + 1):
            file.write(
                f"file 'scene_{i:02d}.png'\n"
            )
            file.write(
                f"duration {scene_duration:.3f}\n"
            )

        file.write(
            f"file 'scene_{len(SCENES):02d}.png'\n"
        )

    subprocess.run(
        [
            "ffmpeg", "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", str(concat_file),
            "-i", str(OUTPUT / "narration.mp3"),
            "-vf", "fps=30,format=yuv420p",
            "-c:v", "libx264",
            "-preset", "ultrafast",
            "-c:a", "aac",
            "-b:a", "128k",
            "-shortest",
            "-movflags", "+faststart",
            str(OUTPUT / "first_video.mp4")
        ],
        check=True
    )

def main():
    print("Creating scenes...")

    for index, text in enumerate(SCENES, start=1):
        create_scene(text, index)

    print("Creating English voice...")
    asyncio.run(create_voice())

    print("Rendering video...")
    create_video()

    print("SUCCESS!")
    print("Video saved to output/first_video.mp4")

if __name__ == "__main__":
    main()
