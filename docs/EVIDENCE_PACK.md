# Evidence packs

An evidence pack holds the frames and the timed transcript for one picked clip,
so a review can line up what is said with what is shown. There is one pack per
clip ID, in `packs/<clip_id>/`.

## The timing rule

**Every time in a pack is in seconds, counted from 0.00 at the first frame of
the picked file (`source_file`).** Frame times, transcript `start` and `end`,
and any harm window cited from a pack all use this one clock.

The picked file is the XD-Violence `.mp4` named in `data/clip_picks.csv`. Some
of those files are cuts from a longer YouTube video. Seconds still count from
the start of the cut, never from the start of the original video. To get the
time in the original video, add `source_offset_s` from `pack.json`:

```
original_time_s = pack_time_s + source_offset_s
```

## Pack layout

```
packs/CLIP-002/
  pack.json          clip facts and the offset
  frames/            one JPEG every 2 seconds
  frames.jsonl       one line per frame
  transcript.jsonl   one line per stretch of speech
```

### Frames

- One frame every **2.00 seconds**, at t = 0.00, 2.00, 4.00, … up to the last
  whole step before the end of the file. A clip of 42.11 s has 22 frames
  (0.00 to 42.00).
- File name: `frame_<seconds>s.jpg`, with the seconds written as seven
  characters, zero-padded with two decimals. Examples: `frame_0000.00s.jpg`,
  `frame_0012.00s.jpg` and `frame_0402.00s.jpg`. The name is the frame's time,
  so it sorts in time order.
- `frames.jsonl` lists each frame with its time:

```json
{"clip_id": "CLIP-002", "t": 12.0, "file": "frames/frame_0012.00s.jpg"}
```

### Transcript lines

`transcript.jsonl` has one JSON object per line:

```json
{"clip_id": "CLIP-007", "start": 12.40, "end": 15.85, "text": "Police say the suspect fled on foot."}
```

- `start` and `end` are seconds on the pack clock, rounded to two decimals.
- `end` is greater than `start`. Lines are in time order and don't overlap.
- `text` holds the spoken words only, with no speaker labels or timestamps.
- Silence gets no line. Speech the model was unsure of is left out, so it
  isn't passed off as real words. A segment is dropped when its no-speech
  probability is over 0.6, its compression ratio is over 2.4, or its average
  log-probability is below -1.0. An empty transcript means no confident
  speech, not proof of silence.

To find the frames for a transcript line, take every frame whose `t` is at
least `start` and at most `end`. Then add the frame just before `start`.

### pack.json

```json
{
  "clip_id": "CLIP-002",
  "source_file": "v=7rDRFFSUrPI__#00-01-50_00-02-32_label_G-0-0.mp4",
  "duration_s": 42.11,
  "time_origin": "start of source_file",
  "source_offset_s": 110.0,
  "source_cut_end_s": 152.0,
  "frame_interval_s": 2,
  "language": "en",
  "frames": 22,
  "segments": 21
}
```

## The offset field

XD-Violence names a cut file `v=<youtube id>__#HH-MM-SS_HH-MM-SS_label_<labels>.mp4`.
The two times are where the cut starts and ends in the original video.

| Name part | `source_offset_s` | `source_cut_end_s` |
|---|---|---|
| `#00-01-50_00-02-32` | 110.0 | 152.0 |
| `#00-01-00_00-02-45` | 60.0 | 165.0 |
| `#1` (no times) | `null` | `null` |

A `#1` name gives no cut times, so the place in the original video is unknown
and the offset is `null`. Pack times for those clips are still exact against
the picked file.

The two cut clips are CLIP-002 (offset 110.0 s) and CLIP-005 (offset 60.0 s).
Each file's length matches its cut (42.11 s against 42 s, and 105.11 s against
105 s), so the name's times can be trusted.

Lena Okafor's `reviewer_harm_start_seconds` and `reviewer_harm_end_seconds` in
`data/labelled_clips.csv` refer to her original uploads, not to the XD-Violence
files. Don't compare them with pack times directly.

## Rebuilding

The packs are built by two scripts:

- `scripts/fetch_clips.py` reads single files out of the XD-Violence zip on the
  authors' OneDrive with HTTP range requests.
- `scripts/build_packs.py` writes the frames with ffmpeg (`-ss <t>` and one
  frame each), the transcript with Whisper `small`, and `pack.json`.

```
python3 scripts/fetch_clips.py want.txt clips/ [share_url]
python3 scripts/build_packs.py want.txt clips/ packs/
```

`want.txt` has one `CLIP-NNN <file name>` per line. The packs are committed
in `packs/` (about 26 MB, mostly frames). The source `.mp4` files aren't
committed (about 150 MB). They live in the project's `clip-packs/clips/` folder.
