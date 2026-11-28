"""Synthesize every query in queries.csv with several Kokoro-82M voices on Modal.

Model: https://huggingface.co/hexgrad/Kokoro-82M (Apache-2.0, 24 kHz output).

Setup (once):
    pip install -r test_tts/requirements.txt
    modal setup

Run from the repo root:
    modal run test_tts/generate_audio.py
    modal run test_tts/generate_audio.py --voices af_heart,bm_george

Output:
    test_tts/audio/wav/<voice>/<id>_t<turn>.wav
    test_tts/audio/mp3/<voice>/<id>_t<turn>.mp3
"""

import csv
from pathlib import Path

import modal

SAMPLE_RATE = 24_000

# Mix of American (af_/am_) and British (bf_/bm_), female and male voices,
# picked from the better-graded voices in the model card's VOICES.md.
DEFAULT_VOICES = [
    "af_heart", "af_bella", "af_nicole", "af_sarah", "af_aoede",
    "am_michael", "am_fenrir", "am_puck",
    "bf_emma", "bf_isabella",
    "bm_george", "bm_fable",
]

HERE = Path(__file__).parent
QUERIES_CSV = HERE / "queries.csv"
AUDIO_DIR = HERE / "audio"


def _warm_model_cache():
    """Runs at image build time so weights, voices, and G2P data are baked into the image."""
    from kokoro import KPipeline

    for lang_code in ("a", "b"):
        pipeline = KPipeline(lang_code=lang_code)
        for voice in DEFAULT_VOICES:
            if voice[0] == lang_code:
                list(pipeline("Warm up.", voice=voice))


image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("espeak-ng", "ffmpeg")
    .pip_install("kokoro>=0.9.4,<1", "soundfile", "numpy")
    .run_function(_warm_model_cache)
)

app = modal.App("see2hear-query-tts", image=image)


@app.cls(gpu="T4", timeout=1800, scaledown_window=60)
class Synthesizer:
    @modal.enter()
    def load(self):
        from kokoro import KPipeline

        # Kokoro selects its phonemizer by language: "a" = American, "b" = British English.
        self.pipelines = {code: KPipeline(lang_code=code) for code in ("a", "b")}

    @modal.method()
    def synthesize(self, voice: str, items: list[tuple[str, str]]) -> dict[str, tuple[bytes, bytes]]:
        """Returns {clip_name: (wav_bytes, mp3_bytes)} for one voice."""
        import io
        import subprocess
        import tempfile

        import numpy as np
        import soundfile as sf

        pipeline = self.pipelines[voice[0]]
        clips = {}
        for name, text in items:
            chunks = [np.asarray(audio) for _, _, audio in pipeline(text, voice=voice)]
            if not chunks:
                raise RuntimeError(f"Kokoro produced no audio for {name!r} with {voice}")
            buffer = io.BytesIO()
            sf.write(buffer, np.concatenate(chunks), SAMPLE_RATE, format="WAV", subtype="PCM_16")
            wav = buffer.getvalue()

            with tempfile.TemporaryDirectory() as tmp:
                wav_path, mp3_path = Path(tmp, "in.wav"), Path(tmp, "out.mp3")
                wav_path.write_bytes(wav)
                subprocess.run(
                    ["ffmpeg", "-loglevel", "error", "-i", str(wav_path),
                     "-codec:a", "libmp3lame", "-q:a", "2", str(mp3_path)],
                    check=True,
                )
                clips[name] = (wav, mp3_path.read_bytes())
        return clips


@app.local_entrypoint()
def main(voices: str = ",".join(DEFAULT_VOICES)):
    voice_list = [v.strip() for v in voices.split(",") if v.strip()]
    unknown = [v for v in voice_list if v[0] not in "ab"]
    if unknown:
        raise SystemExit(f"Only American (a*) and British (b*) English voices are supported: {unknown}")

    with QUERIES_CSV.open(newline="") as f:
        items = [(f"{row['id']}_t{row['turn']}", row["transcript"])
                 for row in csv.DictReader(f) if row["transcript"].strip()]

    print(f"{len(items)} queries x {len(voice_list)} voices = {len(items) * len(voice_list)} clips")
    synthesizer = Synthesizer()
    # One voice per call keeps each response small and reuses the same warm container.
    for voice in voice_list:
        clips = synthesizer.synthesize.remote(voice, items)
        for fmt, index in (("wav", 0), ("mp3", 1)):
            out_dir = AUDIO_DIR / fmt / voice
            out_dir.mkdir(parents=True, exist_ok=True)
            for name, data in clips.items():
                (out_dir / f"{name}.{fmt}").write_bytes(data[index])
        print(f"  {voice}: {len(clips)} clips")
    print(f"Done. Audio written to {AUDIO_DIR}")
