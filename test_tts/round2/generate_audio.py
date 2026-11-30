"""Generates every row of queries.csv in three Kokoro-82M voices on Modal.

Run from the repo root:
    modal run test_tts/round2/generate_audio.py
    modal run test_tts/round2/generate_audio.py --voices af_heart

Output, ready to add to Xcode as one folder:
    test_tts/round2/clips/manifest.json
    test_tts/round2/clips/<voice>/<id>_t<turn>.wav   24 kHz mono 16-bit
"""

import csv
import json
import re
from pathlib import Path

import modal

# The three best-graded US voices in Kokoro's VOICES.md: A, A-, B-.
VOICES = ["af_heart", "af_bella", "af_nicole"]
# Rows with no speech are the same for every voice.
NO_VOICE = "none"
# These depend on the app's listening timers, which a file-based recognizer skips.
MICROPHONE_CASES = {"S1", "S2", "S5", "S7", "S8"}

HERE = Path(__file__).parent
CLIPS = HERE / "clips"


def _warm_model_cache():
    from kokoro import KPipeline

    for voice in VOICES:
        list(KPipeline(lang_code=voice[0], repo_id="hexgrad/Kokoro-82M")("Warm up.", voice=voice))


image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("espeak-ng")
    .pip_install("kokoro==0.9.4", "soundfile", "numpy")
    .run_function(_warm_model_cache)
    .add_local_python_source("render")
)
app = modal.App("see2hear-query-tts-round2", image=image)


@app.function(gpu="T4", timeout=1800)
def synthesize(voice: str, rows: list[dict]) -> dict[str, tuple[bytes, float]]:
    """Returns {clip name: (wav bytes, seconds)}."""
    import io

    import soundfile as sf
    from render import SAMPLE_RATE, render

    pipeline = None
    if voice != NO_VOICE:
        from kokoro import KPipeline

        pipeline = KPipeline(lang_code=voice[0], repo_id="hexgrad/Kokoro-82M")
    clips = {}
    for row in rows:
        audio = render(pipeline, row["text"], voice, row["render"])
        buffer = io.BytesIO()
        sf.write(buffer, audio, SAMPLE_RATE, format="WAV", subtype="PCM_16")
        clips[clip_name(row)] = (buffer.getvalue(), len(audio) / SAMPLE_RATE)
    return clips


def clip_name(row):
    return f"{row['id']}_t{row['turn']}"


def expected(label):
    """Maps a rubric label to the app's reply fields."""
    if label == "IGNORE":
        return {"kind": "none", "label": None, "gateID": None}
    if gate := re.fullmatch(r"ACCEPT_GATE_([1-6])", label):
        return {"kind": "ready", "label": "gate", "gateID": int(gate[1])}
    if label in ("ACCEPT_WASHROOM", "ACCEPT_RESTAURANT"):
        return {"kind": "ready", "label": label.removeprefix("ACCEPT_").lower(), "gateID": None}
    if label.startswith(("ASK_", "REJECT_")):
        return {"kind": "clarify", "label": None, "gateID": None}
    raise ValueError(f"Unknown label {label!r}")


def load_rows():
    with (HERE / "queries.csv").open(newline="") as f:
        return list(csv.DictReader(f))


def manifest_entry(row, voice, duration):
    return {
        "file": f"{voice}/{clip_name(row)}.wav",
        "voice": voice,
        "id": row["id"],
        "caseID": row["case"],
        "turn": int(row["turn"]),
        "text": row["text"],
        "rubricLabel": row["label"],
        "expected": expected(row["label"]),
        "needsMicrophone": row["case"] in MICROPHONE_CASES,
        "seconds": round(duration, 2),
    }


def write_clips(clips, rows, voice):
    (CLIPS / voice).mkdir(parents=True, exist_ok=True)
    entries = []
    for row in rows:
        wav, duration = clips[clip_name(row)]
        entry = manifest_entry(row, voice, duration)
        (CLIPS / entry["file"]).write_bytes(wav)
        entries.append(entry)
    return entries


@app.local_entrypoint()
def main(voices: str = ",".join(VOICES)):
    rows = load_rows()
    spoken = [r for r in rows if r["text"]]
    silent = [r for r in rows if not r["text"]]
    entries = []
    for voice, subset in [(v, spoken) for v in voices.split(",")] + [(NO_VOICE, silent)]:
        entries += write_clips(synthesize.remote(voice, subset), subset, voice)
        print(f"{voice}: {len(subset)} clips")
    (CLIPS / "manifest.json").write_text(json.dumps(entries, indent=1, ensure_ascii=False) + "\n")
    print(f"Wrote {len(entries)} clips and manifest.json to {CLIPS}")
