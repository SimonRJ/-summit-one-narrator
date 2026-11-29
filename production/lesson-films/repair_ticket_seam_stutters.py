"""Replace two repeated end words without redrawing the accepted workshop films."""
import argparse
import copy
from difflib import SequenceMatcher
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
from zipfile import ZipFile

import numpy as np
import soundfile as sf

import sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "production/t01-studio"))
from prepare_audio import RATE, align, caption_cues, load_recording, stamp, transcribe
from synth import MODEL_REVISION, VOICE_SHA

SCENES = {"S095": 3, "S097": 5}
SOURCE_MOVIES = {
    "S095": "eaaafed62aa45ab1f1b75cf187fca2937759f439b3e3ff315749360af35288c5",
    "S097": "4bb988fc19240fbb0cb3903305431b35d73658effd2e9bb25198a728241c03a2",
}


def run(*args):
    subprocess.run([str(x) for x in args], check=True)


def capture(*args):
    return subprocess.check_output([str(x) for x in args], text=True).strip()


def waveform(path):
    raw = subprocess.check_output([
        "ffmpeg", "-nostdin", "-v", "error", "-i", str(path), "-vn",
        "-ac", "1", "-ar", str(RATE), "-f", "f32le", "pipe:1",
    ])
    return np.frombuffer(raw, dtype="<f4")


def normalized_terms(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def visual_stream_digest(path):
    value = capture(
        "ffmpeg", "-nostdin", "-v", "error", "-i", path, "-map", "0:v:0",
        "-c", "copy", "-f", "hash", "-hash", "sha256", "pipe:1",
    )
    assert value.startswith("SHA256=")
    return value.split("=", 1)[1].lower()


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def make(lesson, source, output):
    from faster_whisper import WhisperModel

    nth = SCENES[lesson]
    output.mkdir(parents=True, exist_ok=True)
    movie = source / f"{lesson}.mp4"
    archive = source / f"{lesson}-recording.zip"
    guide_path = source / f"{lesson}-guide.json"
    poster = source / f"{lesson}-poster.jpg"
    assert sha256(movie.read_bytes()).hexdigest() == SOURCE_MOVIES[lesson]

    with ZipFile(archive) as z:
        script = json.loads(z.read("script.json"))
        timeline = json.loads(z.read("timeline.json"))
        original_audio_path = output.parent / f"{lesson}-source.flac"
        original_audio_path.write_bytes(z.read("narration.flac"))
    assert timeline["narration_reference"] == VOICE_SHA
    assert timeline["model_revision"] == MODEL_REVISION
    scene = timeline["scenes"][nth - 1]
    line = script["scenes"][nth - 1]["narration"]

    fresh = load_recording(lesson, nth, line)
    raw_fresh = output.parent / f"{lesson}-fresh.wav"
    sf.write(raw_fresh, fresh, RATE, subtype="PCM_24")
    levelled = output.parent / f"{lesson}-fresh-levelled.wav"
    run(
        "ffmpeg", "-nostdin", "-v", "error", "-y", "-i", raw_fresh,
        "-af", "loudnorm=I=-18:TP=-2:LRA=9", "-ar", RATE, levelled,
    )
    fresh = waveform(levelled)
    room = round((scene["end"] - scene["start"] - 0.55) * RATE)
    assert len(fresh) <= room, (lesson, len(fresh) / RATE, room / RATE)

    model = WhisperModel("base.en", device="cpu", compute_type="int8", cpu_threads=2)
    heard = transcribe(model, fresh)
    recognized = " ".join(word.word.strip() for word in heard)
    words, match = align(line, heard, scene["start"], scene["start"] + len(fresh) / RATE)
    assert match >= 90, (lesson, match, recognized)
    terms = normalized_terms(recognized)
    final = "first" if lesson == "S095" else "cross"
    assert terms[-1] == final and terms[-2:] != [final, final], (lesson, recognized)
    expected = normalized_terms(line)
    ratio = round(100 * SequenceMatcher(None, expected, terms, autojunk=False).ratio(), 2)

    original = waveform(original_audio_path)
    assert len(original) >= round(timeline["duration"] * RATE) - 2
    start = round(scene["start"] * RATE)
    stop = round(scene["end"] * RATE)
    patched = original.copy()
    patched[start:stop] = 0
    patched[start:start + len(fresh)] = fresh
    master = output.parent / f"{lesson}-narration.flac"
    sf.write(master, patched, RATE, subtype="PCM_24")

    replacement = copy.deepcopy(scene)
    replacement.update(
        speech_end=scene["start"] + len(fresh) / RATE,
        words=words,
        recognized_speech=recognized,
        match_percent=match,
    )
    scenes = copy.deepcopy(timeline["scenes"])
    scenes[nth - 1] = replacement
    cues = [
        c for c in timeline["captions"]
        if c["end"] <= scene["start"] + 0.001 or c["start"] >= scene["end"] - 0.001
    ]
    cues.extend(caption_cues(words))
    cues.sort(key=lambda cue: cue["start"])
    assert all(a["end"] <= b["start"] + 0.001 for a, b in zip(cues, cues[1:]))
    assert " ".join(s["narration"] for s in script["scenes"]) == " ".join(c["text"] for c in cues)

    vtt = "WEBVTT\n\n" + "\n\n".join(
        f"{stamp(c['start'])} --> {stamp(c['end'])}\n{c['text']}" for c in cues
    ) + "\n"
    (output / f"{lesson}.vtt").write_text(vtt)
    updated_timeline = dict(timeline, scenes=scenes, captions=cues)
    with ZipFile(output / f"{lesson}-recording.zip", "w") as z:
        z.writestr("script.json", json.dumps(script, ensure_ascii=False))
        z.writestr("timeline.json", json.dumps(updated_timeline, ensure_ascii=False))
        z.writestr("captions.vtt", vtt)
        z.write(master, "narration.flac")

    repaired_movie = output / f"{lesson}.mp4"
    run(
        "ffmpeg", "-nostdin", "-v", "error", "-y", "-i", movie, "-i", master,
        "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
        "-b:a", "192k", "-movflags", "+faststart", repaired_movie,
    )
    source_visual = visual_stream_digest(movie)
    assert visual_stream_digest(repaired_movie) == source_visual
    duration = float(capture(
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "csv=p=0", repaired_movie,
    ))
    assert abs(duration - timeline["duration"]) < 0.15
    encoded = waveform(repaired_movie)
    correlations = []
    for item in scenes:
        a = round(item["start"] * RATE)
        b = min(round(item["end"] * RATE), len(patched), len(encoded))
        correlation = float(np.corrcoef(patched[a:b:6], encoded[a:b:6])[0, 1])
        assert correlation >= 0.985, (lesson, item["n"], correlation)
        correlations.append(round(correlation, 6))

    digest = sha256(repaired_movie.read_bytes()).hexdigest()
    guide = json.loads(guide_path.read_text())
    guide.update(seconds=duration, sha256=digest)
    write(output / f"{lesson}-guide.json", guide)
    (output / f"{lesson}-poster.jpg").write_bytes(poster.read_bytes())
    write(output / f"{lesson}-qa.json", {
        "sha256": digest,
        "source_sha256": SOURCE_MOVIES[lesson],
        "source_visual_stream_sha256": source_visual,
        "scene_replaced": nth,
        "corrected_scene_recognition": recognized,
        "corrected_match_percent": match,
        "normalized_token_ratio": ratio,
        "scene_audio_correlations": correlations,
        "full_duration_seconds": duration,
        "caption_count": len(cues),
        "visual_stream_copied_without_reencoding": True,
    })
    print(json.dumps({
        "lesson": lesson, "scene": nth, "recognition": recognized,
        "match_percent": match, "token_ratio": ratio, "sha256": digest,
        "visual_stream_sha256": source_visual,
    }, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lesson", choices=SCENES)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    make(args.lesson, args.source, args.output)
