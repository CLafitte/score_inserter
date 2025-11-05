## score_inserter.py

This tool scans a target audio file for silences longer than a user-defined duration and inserts random segments from another WAV file (e.g., background music or ambience). Each inserted segment is crossfaded for smooth transitions.

## Usage

```bash
python3 score_inserter.py \
  --input target.wav \
  --score music.wav \
  --min-silence-len 10 \
  --silence-threshold -40 \
  --crossfade 500
```

The output file will be saved as `<input>_scored.wav` unless `--output` is specified.

## Parameters
            
`--input`: Target WAV file (e.g. narration)	(required)

`--score`: Score or ambience WAV file	(required)

`--silence-threshold`: dBFS threshold for silence detection (-40)

`--min-silence-len`: Minimum silence length (seconds)	(10.0)

`--crossfade`: Crossfade length (milliseconds) (500)

`--seed`: Optional random seed
