#!/usr/bin/env python3
"""
score_inserter.py
-----------------
Audio utility for filling silences in a WAV file with random clips of a target soundtrack WAV file. 

This tool:
  1. Detects silences longer than a user-defined threshold.
  2. Extracts random-duration segments from a secondary "score" WAV.
  3. Inserts them with crossfades for seamless transitions.
  4. Exports a new scored WAV file.

This is a proof-of-concept for later expansion. Comments welcome. 

Dependencies:
  pip install pydub tqdm
"""

import argparse
import random
from pathlib import Path
from tqdm import tqdm
from pydub import AudioSegment, silence


# ----------------------------
# Silence detection
# ----------------------------
def detect_silences(audio: AudioSegment, silence_thresh: float, min_silence_len: float):
    """
    Return list of (start_ms, end_ms) tuples for silences longer than threshold.
    """
    silences = silence.detect_silence(
        audio,
        min_silence_len=int(min_silence_len * 1000),  # sec → ms
        silence_thresh=silence_thresh
    )
    # Flatten any overlapping silences
    merged = []
    for s, e in sorted(silences):
        if merged and s <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(e, merged[-1][1]))
        else:
            merged.append((s, e))
    return merged


# ----------------------------
# Random clip extraction
# ----------------------------
def pick_random_clip(score: AudioSegment, duration_ms: int) -> AudioSegment:
    """
    Randomly extract a clip of the given duration from the score audio.
    """
    if duration_ms >= len(score):
        return score

    start_ms = random.randint(0, len(score) - duration_ms)
    return score[start_ms:start_ms + duration_ms]


# ----------------------------
# Crossfade insertion
# ----------------------------
def insert_with_crossfade(base: AudioSegment, insert: AudioSegment,
                          start_ms: int, end_ms: int, crossfade_ms: int) -> AudioSegment:
    """
    Replace a segment in `base` with `insert`, using crossfades at the edges.
    """
    before = base[:start_ms]
    after = base[end_ms:]
    # Apply fades to the inserted clip itself
    insert = insert.fade_in(crossfade_ms).fade_out(crossfade_ms)

    combined = before + insert + after
    return combined


# ----------------------------
# Main processing routine
# ----------------------------
def process_audio(input_path: Path, score_path: Path, silence_thresh: float,
                  min_silence_len: float, crossfade_ms: int, seed: int | None = None) -> AudioSegment:
    """
    Core pipeline: detect silences, insert clips, return scored AudioSegment.
    """
    if seed is not None:
        random.seed(seed)

    target = AudioSegment.from_file(input_path)
    score = AudioSegment.from_file(score_path)

    silences = detect_silences(target, silence_thresh, min_silence_len)
    print(f"[INFO] Found {len(silences)} silence(s) longer than {min_silence_len:.1f}s.")

    processed = target
    # Process in reverse order so time indices stay valid
    for start, end in tqdm(sorted(silences, reverse=True), desc="Inserting score"):
        silence_dur = max(0, end - start)
        clip = pick_random_clip(score, silence_dur)
        processed = insert_with_crossfade(processed, clip, start, end, crossfade_ms)

    return processed


# ----------------------------
# CLI entrypoint
# ----------------------------
def main():
    parser = argparse.ArgumentParser(description="Insert randomized score clips into silences of a WAV file.")
    parser.add_argument("--input", required=True, help="Target WAV file.")
    parser.add_argument("--score", required=True, help="Score or ambience WAV file.")
    parser.add_argument("--silence-threshold", type=float, default=-40.0, help="Silence threshold in dBFS.")
    parser.add_argument("--min-silence-len", type=float, default=10.0, help="Minimum silence length in seconds.")
    parser.add_argument("--crossfade", type=int, default=500, help="Crossfade length in milliseconds.")
    parser.add_argument("--seed", type=int, help="Random seed for reproducibility.")
    parser.add_argument("--output", help="Output filename (default: <input>_scored.wav)")
    args = parser.parse_args()

    output_path = Path(args.output) if args.output else Path(args.input).with_name(
        Path(args.input).stem + "_scored.wav"
    )

    print(f"[INFO] Processing '{args.input}' with score '{args.score}' ...")
    result = process_audio(
        Path(args.input),
        Path(args.score),
        args.silence_threshold,
        args.min_silence_len,
        args.crossfade,
        args.seed
    )

    result.export(output_path, format="wav")
    print(f"[DONE] Exported scored file to: {output_path}")


if __name__ == "__main__":
    main()
