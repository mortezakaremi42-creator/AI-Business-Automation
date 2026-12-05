#!/usr/bin/env python3
"""Build: Zombie Escape 2 - English, VERTICAL 9:16, optimized for CapCut"""

import subprocess
import os
import re

FFMPEG = "/home/user/AI-Business-Automation/shorts/node_modules/@ffmpeg-installer/linux-x64/ffmpeg"
OUTPUT_DIR = "/home/user/AI-Business-Automation/shorts/zombie-escape-2"

narration_dur = 20.61
scene_dur = 8  # 8 scenes × 8s = 64s ≈ 1 minute
total_duration = scene_dur * 8
print(f"Per scene: {scene_dur}s | Total: {total_duration}s ({total_duration//60}m {total_duration%60}s)\n")

scenes_config = [
    ("scene01-wakeup.jpg",     "zoom_in"),
    ("scene02-zombies.jpg",    "zoom_out"),
    ("scene03-running.jpg",    "pan_right"),
    ("scene04-jump.jpg",       "zoom_in"),
    ("scene05-hiding.jpg",     "pan_left"),
    ("scene06-discovery.jpg",  "zoom_in"),
    ("scene07-driving.jpg",    "pan_right"),
    ("scene08-cliffhanger.jpg","zoom_out"),
]

os.makedirs(f"{OUTPUT_DIR}/temp", exist_ok=True)

motion_effects = {
    "zoom_in": {"z": "min(zoom+0.002,1.35)", "x": "iw/2-(iw/zoom/2)", "y": "ih/2-(ih/zoom/2)"},
    "zoom_out": {"z": "1.35-(0.35*on/{frames})", "x": "iw/2-(iw/zoom/2)", "y": "ih/2-(ih/zoom/2)"},
    "pan_right": {"z": "1.25", "x": "(iw/zoom/2)*0.3*on/{frames}", "y": "ih/2-(ih/zoom/2)"},
    "pan_left": {"z": "1.25", "x": "iw/zoom-(iw/zoom/2)*0.3*on/{frames}", "y": "ih/2-(ih/zoom/2)"}
}

for i, (img, effect) in enumerate(scenes_config, 1):
    print(f"Scene {i}: {scene_dur}s - {img} ({effect})")
    frames = scene_dur * 24
    motion = motion_effects[effect]
    z_expr = motion["z"].format(frames=frames)
    x_expr = motion["x"].format(frames=frames)
    y_expr = motion["y"].format(frames=frames)

    vf = (
        f"scale=1080:1920:force_original_aspect_ratio=decrease,"
        f"pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=black,"
        f"zoompan=z='{z_expr}':x='{x_expr}':y='{y_expr}':d={frames}:s=540x960:fps=24,"
        f"fade=in:0:6,fade=out:st={scene_dur-0.5}:d=0.5,"
        f"format=yuv420p"
    )

    subprocess.run([
        FFMPEG, "-y", "-loop", "1", "-i", f"{OUTPUT_DIR}/{img}",
        "-vf", vf, "-t", str(scene_dur),
        "-c:v", "libx264", "-r", "24", "-pix_fmt", "yuv420p",
        "-profile:v", "baseline", "-level", "3.0",
        f"{OUTPUT_DIR}/temp/scene{i:02d}.mp4"
    ], capture_output=True)

print("\n✅ All scenes created")

with open(f"{OUTPUT_DIR}/temp/video_concat.txt", 'w') as f:
    for i in range(1, 9):
        f.write(f"file 'scene{i:02d}.mp4'\n")

subprocess.run([
    FFMPEG, "-y", "-f", "concat", "-safe", "0",
    "-i", f"{OUTPUT_DIR}/temp/video_concat.txt",
    "-c:v", "libx264", "-preset", "medium", "-crf", "20",
    f"{OUTPUT_DIR}/temp/video-only.mp4"
], capture_output=True, text=True)

print("🎵 Mixing audio...")
result = subprocess.run([
    FFMPEG, "-y",
    "-i", f"{OUTPUT_DIR}/temp/video-only.mp4",
    "-i", f"{OUTPUT_DIR}/audio/narration.mp3",
    "-stream_loop", "-1", "-i", f"{OUTPUT_DIR}/audio/music.mp3",
    "-stream_loop", "-1", "-i", f"{OUTPUT_DIR}/audio/sfx.mp3",
    "-filter_complex",
    f"[1:a]volume=1.4[narration];"
    f"[2:a]atrim=0:{total_duration},volume=0.20,afade=in:st=0:d=2,afade=out:st={total_duration-3}:d=3[music];"
    f"[3:a]atrim=0:{total_duration},volume=0.15[sfx];"
    f"[narration][music][sfx]amix=inputs=3:duration=longest:dropout_transition=2[audio]",
    "-map", "0:v", "-map", "[audio]",
    "-c:v", "libx264", "-preset", "medium", "-crf", "20",
    "-c:a", "aac", "-b:a", "192k",
    "-t", str(total_duration),
    "-movflags", "+faststart",
    f"{OUTPUT_DIR}/zombie-escape-2-final.mp4"
], capture_output=True, text=True)

# Also create combined audio only
subprocess.run([
    FFMPEG, "-y",
    "-i", f"{OUTPUT_DIR}/audio/narration.mp3",
    "-stream_loop", "-1", "-i", f"{OUTPUT_DIR}/audio/music.mp3",
    "-stream_loop", "-1", "-i", f"{OUTPUT_DIR}/audio/sfx.mp3",
    "-filter_complex",
    f"[0:a]volume=1.4[narration];"
    f"[1:a]atrim=0:{total_duration},volume=0.20,afade=in:st=0:d=2,afade=out:st={total_duration-3}:d=3[music];"
    f"[2:a]atrim=0:{total_duration},volume=0.15[sfx];"
    f"[narration][music][sfx]amix=inputs=3:duration=longest:dropout_transition=2[out]",
    "-map", "[out]", "-c:a", "libmp3lame", "-b:a", "192k", "-t", str(total_duration),
    f"{OUTPUT_DIR}/audio/zombie-escape-2-full-audio.mp3"
], capture_output=True, text=True)

if result.returncode == 0:
    print("✅ Video + Audio ready!\n")
    info = subprocess.run([FFMPEG, "-i", f"{OUTPUT_DIR}/zombie-escape-2-final.mp4"], capture_output=True, text=True)
    for line in info.stderr.split('\n'):
        if 'Duration' in line or 'Stream' in line:
            print(line.strip())
    size = os.path.getsize(f"{OUTPUT_DIR}/zombie-escape-2-final.mp4")
    print(f"\n💾 Video: {size / (1024*1024):.2f} MB")
    audio_size = os.path.getsize(f"{OUTPUT_DIR}/audio/zombie-escape-2-full-audio.mp3")
    print(f"💾 Audio: {audio_size / (1024*1024):.2f} MB")
else:
    print(f"❌ Error:\n{result.stderr[-2000:]}")

subprocess.run(["rm", "-rf", f"{OUTPUT_DIR}/temp"])
print("\n✅ Done!")
