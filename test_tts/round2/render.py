"""Turns one queries.csv row into audio with Kokoro-82M. No Modal code, so it also runs locally.

The `render` column says what to do besides speaking the text:
    (empty)       speak it
    speed:X       speak it X times as fast
    noise:DB      add background noise at DB signal-to-noise ratio
    pause:S       pause S seconds at each "|" in the text
    lead:S        S seconds of silence first
    mask          replace the [bracketed] words with noise
    silence:S     S seconds of silence, no speech
    noise_only:S  S seconds of background noise, no speech
"""

import re

import numpy as np

SAMPLE_RATE = 24_000
SILENCE_THRESHOLD = 0.01
NOISE_ONLY_RMS = 0.03


def rms(audio):
    return float(np.sqrt(np.mean(np.square(audio)))) if len(audio) else 0.0


def seconds(value):
    return np.zeros(int(value * SAMPLE_RATE), dtype=np.float32)


def trim(audio):
    loud = np.flatnonzero(np.abs(audio) > SILENCE_THRESHOLD)
    if not len(loud):
        raise RuntimeError("Kokoro produced silence")
    return audio[loud[0]:loud[-1] + 1]


def background_noise(length, seed=0):
    """Pink noise with RMS 1: a synthetic stand-in for terminal noise."""
    rng = np.random.default_rng(seed)
    spectrum = np.fft.rfft(rng.standard_normal(length))
    frequency = np.fft.rfftfreq(length, 1 / SAMPLE_RATE)
    noise = np.fft.irfft(spectrum / np.sqrt(np.maximum(frequency, 50)), n=length)
    return (noise / rms(noise)).astype(np.float32)


def speak(pipeline, text, voice, speed=1.0):
    """Returns (audio, tokens), where tokens are (word, start seconds, end seconds)."""
    audio, tokens, offset = [], [], 0.0
    for result in pipeline(text, voice=voice, speed=speed):
        chunk = result.audio.cpu().numpy().astype(np.float32)
        for token in result.tokens or []:
            if token.start_ts is not None and token.end_ts is not None:
                tokens.append((token.text, offset + token.start_ts, offset + token.end_ts))
        audio.append(chunk)
        offset += len(chunk) / SAMPLE_RATE
    if not audio:
        raise RuntimeError(f"Kokoro produced no audio for {text!r} with {voice}")
    return np.concatenate(audio), tokens


def words(text):
    return re.findall(r"[\w'’]+", text.lower())


def mask_words(pipeline, text, voice):
    before, hidden, _ = re.fullmatch(r"(.*)\[(.+)\](.*)", text).groups()
    plain = text.replace("[", "").replace("]", "")
    audio, tokens = speak(pipeline, plain, voice)
    spoken = [t for t in tokens if words(t[0])]
    if [w for t in spoken for w in words(t[0])] != words(plain):
        # "I'm" can come back as two tokens; compare letters and fail if they still differ.
        if "".join(w for t in spoken for w in words(t[0])).replace("'", "") != "".join(words(plain)).replace("'", ""):
            raise RuntimeError(f"Word timings do not match {plain!r}: {spoken}")
    skip = len("".join(words(before)).replace("'", ""))
    keep_until = skip + len("".join(words(hidden)).replace("'", ""))
    position, covered = 0, []
    for word, start, end in spoken:
        size = len("".join(words(word)).replace("'", ""))
        if skip <= position and position + size <= keep_until:
            covered.append((start, end))
        position += size
    if not covered:
        raise RuntimeError(f"No timings for the hidden words in {text!r}")
    first = int(covered[0][0] * SAMPLE_RATE) if words(before) else 0
    is_end = position == keep_until
    last = len(audio) if is_end else int(covered[-1][1] * SAMPLE_RATE)
    audio = audio.copy()
    level = rms(trim(audio))
    audio[first:last] = background_noise(last - first) * level
    return audio


def render(pipeline, text, voice, instruction):
    kind, _, value = instruction.partition(":")
    amount = float(value) if value else None
    if kind == "silence":
        audio = seconds(amount)
    elif kind == "noise_only":
        audio = background_noise(int(amount * SAMPLE_RATE)) * NOISE_ONLY_RMS
    elif kind == "":
        audio, _ = speak(pipeline, text, voice)
    elif kind == "speed":
        audio, _ = speak(pipeline, text, voice, speed=amount)
    elif kind == "noise":
        speech, _ = speak(pipeline, text, voice)
        noise = background_noise(len(speech))
        audio = speech + noise * rms(trim(speech)) / 10 ** (amount / 20)
    elif kind == "pause":
        parts = [trim(speak(pipeline, part.strip(), voice)[0]) for part in text.split("|")]
        audio = parts[0]
        for part in parts[1:]:
            audio = np.concatenate([audio, seconds(amount), part])
    elif kind == "lead":
        audio = np.concatenate([seconds(amount), trim(speak(pipeline, text, voice)[0])])
    elif kind == "mask":
        audio = mask_words(pipeline, text, voice)
    else:
        raise ValueError(f"Unknown render instruction {instruction!r}")
    peak = float(np.max(np.abs(audio)))
    return audio * (0.95 / peak) if peak > 0.95 else audio
