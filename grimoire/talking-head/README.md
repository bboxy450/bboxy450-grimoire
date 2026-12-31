# [Talking head](talking-head.den)

Play the punchline straight. In [the sample](example.txt), the speaker buys a
phone lockbox, then explains how to open it. Let “With an app.” land before
the long look into the camera. Resist filling that silence.

## Rehearse offline

Run from the repository root with Python 3.11+ and a fresh output name.

```sh
python3 grimoire/talking-head/prompt.py grimoire/talking-head/example.txt take
```

Copy the UTF-8 example outside the checkout. Replace its eight lines in order,
one spoken phrase per line. Line five gets the push-in. Keep actions out of
the dialogue. The builder rejects blank lines, lines without letters, marked
directions like `[laughs]` and speaker labels with colons. Plain words like
“laughs” will be spoken. Each beat allows three whitespace-separated words
per second, rounded down over the whole beat. Rehearse aloud against the
seconds in `take/prompt.txt`. Long words can still run over.

For a broken control, change line three to “I needed to focus.”
Run the same command with your copy and another fresh output name. Expect
exit 1, “max 3” and no new folder. Existing destinations give exit 2.

## Direct and review

Paste only `take/prompt.txt`. At render time attach exactly one authorized
reference image of one adult to [IMAGE 1]. Confirm permission for the
likeness and dialogue yourself. The builder never opens images or contacts
a renderer. Exit 0 checks the text and writes the two files.

For a real clip, optionally run this with FFmpeg’s ffprobe installed.

```sh
ffprobe -v error -count_frames -show_entries stream=codec_type,width,height,avg_frame_rate,nb_read_frames,duration:format=duration -of json take.mp4
```

Compare the video dimensions, average rate, decoded frame count and duration
against `take/review.txt`. Check for an audio stream spanning the take.
An average rate alone cannot establish a steady cadence. Play the clip with
sound, then step through the six stills and measure the pause on the audio
timeline. Mark each box only after checking the footage. Log the first
mismatch by second and keep each revision separate.

Adapted from the supplied “AI talking-head prompt” graphic (@simonecanciello).
[Please keep the credit attached.](../../ATTRIBUTION.md)
