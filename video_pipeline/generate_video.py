"""
WattMath Automated Faceless YouTube Video Factory
Generates 1080p MP4 comparison videos, 720p thumbnails, and SEO YouTube descriptions
from verified JSON specs + scenario files using Matplotlib, Pillow, FFmpeg, and TTS.

Usage:
  python generate_video.py scenarios/01_1000wh_showdown.json --tts edge
  python generate_video.py scenarios/01_1000wh_showdown.json --tts elevenlabs
"""

import argparse
import asyncio
import json
import os
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
STATIONS_PATH = ROOT.parent / "site" / "data" / "stations.json"
OUT_DIR = ROOT / "output"

BG_COLOR = "#0d1117"
CARD_COLOR = "#161b22"
ACCENT = "#f59e0b"
GREEN = "#22c55e"
TEXT_COLOR = "#e6edf3"
MUTED = "#8b949e"


def load_font(size: int, bold: bool = False):
    candidates = [
        "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def wrap_text(draw, text: str, font, max_width: int):
    words = text.split()
    lines, cur = [], []
    for w in words:
        test = " ".join(cur + [w])
        bbox = draw.textbbox((0, 0), test, font=font)
        if bbox[2] - bbox[0] <= max_width or not cur:
            cur.append(w)
        else:
            lines.append(" ".join(cur))
            cur = [w]
    if cur:
        lines.append(" ".join(cur))
    return lines


def render_title_slide(heading: str, subheading: str, out_png: Path):
    img = Image.new("RGB", (1920, 1080), BG_COLOR)
    draw = ImageDraw.Draw(img)
    draw.rectangle([90, 90, 1830, 990], fill=CARD_COLOR, outline="#30363d", width=3)
    draw.rectangle([90, 90, 1830, 106], fill=ACCENT)

    f_tag = load_font(34, bold=True)
    f_h1 = load_font(84, bold=True)
    f_sub = load_font(44, bold=False)

    draw.text((160, 180), "WATTMATH  |  OFFICIAL SPEC & MATH BREAKDOWN", fill=ACCENT, font=f_tag)

    y = 300
    for line in wrap_text(draw, heading, f_h1, 1560):
        draw.text((160, y), line, fill=TEXT_COLOR, font=f_h1)
        y += 104

    y += 30
    for line in wrap_text(draw, subheading, f_sub, 1560):
        draw.text((160, y), line, fill=MUTED, font=f_sub)
        y += 62

    img.save(out_png)


def render_verdict_slide(heading: str, bullets: list[str], out_png: Path):
    img = Image.new("RGB", (1920, 1080), BG_COLOR)
    draw = ImageDraw.Draw(img)
    draw.rectangle([80, 80, 1840, 1000], fill=CARD_COLOR, outline="#30363d", width=3)

    f_h = load_font(62, bold=True)
    f_b = load_font(38, bold=False)
    f_foot = load_font(28, bold=True)

    draw.text((140, 140), heading, fill=ACCENT, font=f_h)
    y = 265
    for b in bullets:
        draw.rounded_rectangle([140, y - 12, 1780, y + 110], radius=16, fill="#1f2630", outline="#30363d", width=2)
        lines = wrap_text(draw, f"•  {b}", f_b, 1580)
        ly = y + 10
        for line in lines[:2]:
            draw.text((175, ly), line, fill=TEXT_COLOR, font=f_b)
            ly += 48
        y += 145

    draw.text((140, 925), "Free Interactive Calculator Linked in Description  •  WattMath", fill=MUTED, font=f_foot)
    img.save(out_png)


def render_bar_slide(heading: str, stations: list[dict], metric: str, unit: str, highlight_max: bool, out_png: Path):
    labels = [f"{s['brand']}\n{s['model']}" for s in stations]
    vals = [float(s[metric]) for s in stations]
    best_val = max(vals) if highlight_max else min(vals)
    colors = [GREEN if v == best_val else ACCENT for v in vals]

    fig, ax = plt.subplots(figsize=(19.2, 10.8), dpi=100)
    fig.patch.set_facecolor(BG_COLOR)
    ax.set_facecolor(CARD_COLOR)

    y_pos = list(range(len(labels)))[::-1]
    bars = ax.barh(y_pos, vals, color=colors, height=0.55, edgecolor="#30363d", linewidth=1.5)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=22, color=TEXT_COLOR, fontweight="bold")
    ax.tick_params(axis="x", colors=MUTED, labelsize=18)
    ax.set_xlim(0, max(vals) * 1.24)
    ax.grid(axis="x", color="#30363d", linestyle="--", alpha=0.5)
    ax.set_axisbelow(True)

    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    for spine in ["left", "bottom"]:
        ax.spines[spine].set_color("#30363d")

    for bar, v in zip(bars, vals):
        val_txt = f"{int(v):,} {unit}" if v.is_integer() else f"{v:.1f} {unit}"
        tag = "  ★ BEST" if v == best_val else ""
        ax.text(
            bar.get_width() + max(vals) * 0.02,
            bar.get_y() + bar.get_height() / 2,
            val_txt + tag,
            va="center",
            ha="left",
            fontsize=22,
            fontweight="bold",
            color=GREEN if v == best_val else TEXT_COLOR,
        )

    fig.suptitle(heading, fontsize=36, fontweight="bold", color=TEXT_COLOR, x=0.06, y=0.93, ha="left")
    fig.text(0.06, 0.04, "Source: Official Manufacturer Datasheets (Verified Dec 2026)  •  WattMath", fontsize=16, color=MUTED)
    plt.subplots_adjust(left=0.22, right=0.94, top=0.84, bottom=0.12)
    fig.savefig(out_png, facecolor=BG_COLOR)
    plt.close(fig)


def render_thumbnail(headline: str, sub: str, out_png: Path):
    img = Image.new("RGB", (1280, 720), BG_COLOR)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, 1280, 22], fill=ACCENT)
    draw.rectangle([0, 698, 1280, 720], fill=ACCENT)

    f_big = load_font(108, bold=True)
    f_sub = load_font(56, bold=True)
    f_badge = load_font(36, bold=True)

    draw.rounded_rectangle([70, 70, 440, 140], radius=12, fill=ACCENT)
    draw.text((100, 82), "EXACT MATH 2026", fill="#111111", font=f_badge)

    y = 210
    for line in wrap_text(draw, headline, f_big, 1140):
        draw.text((70, y), line, fill=TEXT_COLOR, font=f_big)
        y += 120

    draw.text((70, y + 35), sub, fill=ACCENT, font=f_sub)
    img.save(out_png)


async def synth_edge_tts(text: str, out_mp3: Path, voice: str = "en-AU-WilliamNeural"):
    import edge_tts
    communicate = edge_tts.Communicate(text, voice, rate="+2%")
    await communicate.save(str(out_mp3))


def synth_elevenlabs(text: str, out_mp3: Path, voice_id: str = "pNInz6obpgDQGcFmaJgB"):
    import requests
    api_key = os.environ.get("ELEVENLABS_API_KEY")
    if not api_key:
        raise RuntimeError("ELEVENLABS_API_KEY environment variable is not set.")
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    resp = requests.post(
        url,
        headers={"xi-api-key": api_key, "Content-Type": "application/json"},
        json={"text": text, "model_id": "eleven_multilingual_v2"},
        timeout=60,
    )
    resp.raise_for_status()
    out_mp3.write_bytes(resp.content)


def build_segment(ffmpeg_exe: str, png_path: Path, audio_path: Path, seg_mp4: Path):
    cmd = [
        ffmpeg_exe, "-y",
        "-loop", "1", "-i", str(png_path),
        "-i", str(audio_path),
        "-c:v", "libx264", "-tune", "stillimage", "-pix_fmt", "yuv420p",
        "-r", "30",
        "-c:a", "aac", "-b:a", "192k",
        "-shortest",
        str(seg_mp4),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def concat_segments(ffmpeg_exe: str, segs: list[Path], final_mp4: Path):
    list_file = final_mp4.with_suffix(".txt")
    list_file.write_text("\n".join(f"file '{s.as_posix()}'" for s in segs), encoding="utf-8")
    cmd = [
        ffmpeg_exe, "-y",
        "-f", "concat", "-safe", "0", "-i", str(list_file),
        "-c", "copy",
        str(final_mp4),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    list_file.unlink(missing_ok=True)


def write_youtube_metadata(scenario: dict, stations: list[dict], out_txt: Path):
    lines = [
        f"TITLE:\n{scenario['title']}\n",
        "DESCRIPTION:",
        f"Run your own exact appliance runtime, solar recharge, and cost-per-Wh math here:\n{scenario['calculator_url']}\n",
        "Models compared in this breakdown (official manufacturer specs):",
    ]
    for s in stations:
        lines.append(
            f"- {s['brand']} {s['model']}: {s['capacity_wh']}Wh | {s['ac_output_w']}W AC | {s['max_solar_w']}W Max Solar | {s['weight_kg']}kg"
        )
    lines.extend([
        "",
        "Affiliate Disclosure: Links on our calculator site may earn a commission at no extra cost to you. As an Amazon Associate, we earn from qualifying purchases.",
    ])
    out_txt.write_text("\n".join(lines), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("scenario", help="Path to scenario JSON file")
    parser.add_argument("--tts", choices=["edge", "elevenlabs"], default="edge")
    parser.add_argument("--voice", default="en-AU-WilliamNeural")
    args = parser.parse_args()

    scenario = json.loads(Path(args.scenario).read_text(encoding="utf-8"))
    all_stations = {s["id"]: s for s in json.loads(STATIONS_PATH.read_text(encoding="utf-8"))["stations"]}
    stations = [all_stations[sid] for sid in scenario["station_ids"]]

    work_dir = OUT_DIR / scenario["slug"]
    work_dir.mkdir(parents=True, exist_ok=True)
    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

    segs = []
    for idx, slide in enumerate(scenario["slides"], start=1):
        png_path = work_dir / f"slide_{idx:02d}.png"
        mp3_path = work_dir / f"slide_{idx:02d}.mp3"
        seg_mp4 = work_dir / f"seg_{idx:02d}.mp4"

        if slide["type"] == "title":
            render_title_slide(slide["heading"], slide["subheading"], png_path)
        elif slide["type"] == "bar_metric":
            render_bar_slide(
                slide["heading"], stations, slide["metric"], slide["unit"], slide.get("highlight_max", True), png_path
            )
        elif slide["type"] == "verdict":
            render_verdict_slide(slide["heading"], slide["bullets"], png_path)

        if args.tts == "edge":
            asyncio.run(synth_edge_tts(slide["narration"], mp3_path, voice=args.voice))
        else:
            synth_elevenlabs(slide["narration"], mp3_path)

        build_segment(ffmpeg_exe, png_path, mp3_path, seg_mp4)
        segs.append(seg_mp4)
        print(f"Rendered slide {idx}/{len(scenario['slides'])}")

    final_mp4 = work_dir / f"{scenario['slug']}.mp4"
    concat_segments(ffmpeg_exe, segs, final_mp4)

    thumb_png = work_dir / f"{scenario['slug']}_thumbnail.png"
    render_thumbnail(scenario["thumbnail_headline"], scenario["thumbnail_sub"], thumb_png)

    meta_txt = work_dir / f"{scenario['slug']}_youtube.txt"
    write_youtube_metadata(scenario, stations, meta_txt)

    print(f"\nDONE:\n- Video: {final_mp4}\n- Thumbnail: {thumb_png}\n- YouTube metadata: {meta_txt}")


if __name__ == "__main__":
    main()
