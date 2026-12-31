# bboxy450-grimoire · Please retain credit when reusing this source.
# https://github.com/bboxy450/bboxy450-grimoire/blob/main/ATTRIBUTION.md
# Adapted from the operator-supplied “AI talking-head prompt” graphic.
import argparse
from pathlib import Path
import re

# End in hundredths of a second, spoken, direction
BEATS = [
    (25, False, "Breathe in with one relaxed, intact hand across the brow. Keep it there until release."),
    (195, True, "Let the viewer in on a secret."),
    (350, True, "Raise one eyebrow in disbelief."),
    (475, True, "Release the hand from the forehead."),
    (645, True, "Sweep a finger through empty air near the lens without digital trails. Tilt and wobble at 6.30."),
    (835, True, "Hand out of frame. Land the punchline wide-eyed. Push in 7.50–{end}."),
    (980, False, "Silent deadpan for exactly {duration} s. Lips closed, eyes shift slightly. Room tone only."),
    (1150, True, "Restart dryly without smiling."),
    (1315, True, "Ease back a few inches to a chest-up view."),
    (1485, True, "Edge closer for the final phrase. Fingers reappear at 13.50–13.90."),
    (1500, False, "Trail off on a breath. End mid-bob while still moving."),
]

SHOT = """[IMAGE 1] Require one authorized reference of one adult. Keep that person alone.
Anchor facial spacing to the front view and depth to the profile. Preserve hair,
clothing, visible markings and both hands across occlusions. Leave the reference
sheet and its backdrop out of the shot.
One uninterrupted real-time selfie, vertical 9:16, 720x1280, 30 fps.
Already reclining on a cream waffle pillow in warm diffuse window light. Tight overhead handheld front
phone camera, 24–26 mm equivalent. Allow slight drift and natural focus and
exposure shifts. Keep skin texture. No beauty filter, cuts, overlays, subtitles or watermarks.
One dry close natural phone voice in casual US English. Match lips to each phoneme.
Keep room tone and only cloth or grip sounds caused by movement. No music or added FX.
Speak only the words after SAY verbatim. Never voice cues, labels or times."""

QC = """[ ] Compare stills to the reference at 0.8 (face), 3.2 (brow), 5.2 (finger),
    7.6 (depth), 9.0 (eyes), 14.6 (hair, marks and wardrobe).
[ ] Watch at speed for cuts, frozen poses, hand continuity and focus recovery.
[ ] Listen against prompt.txt for exact words, lip sync, room tone and handling.
[ ] Measure the speech gap on the waveform. Check the last frame in motion."""


def build(lines, folder):
    count = sum(spoken for _, spoken, _ in BEATS)
    if len(lines) != count:
        raise ValueError(f"expected {count} lines of dialogue")

    prompt = [SHOT]
    review = [QC]
    start = index = 0
    for end, spoken, cue in BEATS:
        span = f"{start / 100:.2f}–{end / 100:.2f}"
        direction = span + "  " + cue.format(end=f"{end / 100:.2f}", duration=f"{(end - start) / 100:.2f}")
        review.append("[ ] " + direction)
        prompt.append(direction)
        if spoken:
            line = lines[index]
            index += 1
            if not any(c.isalpha() for c in line) or re.search(r"[][(){}*:<>]", line):
                raise ValueError(f"line {index} ({span}) needs plain dialogue")
            limit = (end - start) * 3 // 100
            if len(line.split()) > limit:
                raise ValueError(f"line {index} ({span}) max {limit} words")
            prompt.append("SAY  " + line)
        start = end

    frames = start * 30 // 100
    target = f"{start / 100:.2f} seconds, {frames} frames (0..{frames - 1})"
    prompt.insert(1, target + ". Follow the seconds exactly, even between frames.")
    review.insert(0, "[ ] Confirm 720x1280, 30 fps, audio and " + target)
    folder.mkdir()
    for name, rows in [("prompt.txt", prompt), ("review.txt", review)]:
        with (folder / name).open("x", encoding="utf-8") as file:
            print(*rows, sep="\n", file=file)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("script", type=Path)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    try:
        build(args.script.read_text(encoding="utf-8").splitlines(), args.folder)
    except (OSError, UnicodeError) as error:
        parser.error(str(error))
    except ValueError as error:
        parser.exit(1, f"{error}\n")
