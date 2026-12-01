# A PROACTIVE STEP: a wide without its speaker, background-only dissolves, one dubbed voice

Source: claude-code · A Proactive Step · 2026-11-30

Recipes named below are in the archived workspace under `recipes/`.

## Veo

### A very wide shot of a lone speaker at a lectern is withheld under support code 29310472; the same speaker closer passes
Quality, 8 s, 9:16, native audio. Three submissions of a high wide with a small woman at a lectern on a lawn were withheld
with support code 29310472 ("You will not be charged for blocked videos"): one with five seated reporters seen from behind,
one with the same anchor and a plainer prompt, and one with the press removed and the take book-ended on the wide frame. The
fourth (press removed, first frame only) passed but dissolved into an unasked medium shot within ten frames and drifted her
face. The same woman full-length and waist-up from eye level passed on the first submission three times, and the wide with
nobody in it passed on the first submission.
**Apply:** do not plan a spoken line on a tiny figure in a wide. Buy the wide without people (it also carries the background
action), take the line from a closer take, and place the figure locally from the anchor-exact first frame. Re-read the
operation for the support code and reconcile the reservation to zero with it as evidence.

### A "locked-off" people-free wide still tilts; stabilise before pasting
The people-free wide drifted about 55 px vertically over 114 frames with under 2% scale change. ORB matches on the static
rows, a RANSAC similarity per frame smoothed over nine frames, and one fixed top-anchored crop removed the drift and the
replicated border; a feathered box paste of the figure then held (`wide-composite.py`). The director accepted the still
figure in the wide.
**Apply:** measure the drift of any plate before compositing onto it; a still figure at that size reads as a person standing.

### A take keeps talking after its line; leave it where the pose matches the next shot
The walk-in take was asked for "Good morning" and went on speaking; the close-up for the last line added words before it.
Both were used by leaving the take early. For the walk-in, a frame-by-frame search found the frame where her pose matched
the first frame of the next shot to about 3 px, and a three-frame optical-flow morph covered the remainder. For the close-up,
a six-frame flow morph joined the frame before the extra words to the frame where the wanted line starts.
**Apply:** when a take over-delivers, search for the pose match before buying another; a short flow morph hides a small
residual on a near-still talking head, and nothing larger.

## Anchors

### Check stage order across angles on the stills, not in the plan
Four anchors of one hillside at four stages of a growing graveyard were generated from one plate. The side angle planned as
stage two showed rows to the ridge, more than the wide planned as stage three, so the shots were reordered before any motion
was bought. A chained "exact base, change only this" removal of the press and then of the speaker kept the wide pixel-stable.

### Swap the room behind a subject by chaining from the outdoor anchor
The conference room was generated as an edit of the outdoor front anchor ("exact base; replace only the background"), which
kept the speaker and the lectern pixel-stable. That made the room take and the outdoor take start from the same figure, the
precondition for dissolving only the background between them.
**Apply:** when two settings must dissolve behind one person, make the second setting's anchor an edit of the first, never
a fresh generation.

## Edit, sound and finish

### Dissolve the background and hold the person with a per-frame matte
A plain cross-dissolve between the room take and the hillside take doubled the speaker, because two generated performances
never agree on the mouth and hands. The dissolve was applied to the background only: an Apple Vision person segmentation
matte per frame (`person-matte.swift`) held the figure and lectern from one take while the surroundings mixed
(`transitions.py`). The director asked that the outdoor setting be fully visible a couple of seconds before the shot ends,
so the dissolve was cut into the head of the outdoor shot. At the finishing size the transitions were rendered again from
the upscaled takes with the same mattes and flow, not upscaled from the 1080p render.
After publication the director judged the dissolves decently smooth but not perfect: the woman is a slightly different
size in the two generated takes, which the pose search and the short morph did not remove.
**Apply:** plan a setting change behind a speaker as a matte job from the start: anchors chained, the person from one take
only, and the transition rendered natively at each delivery size. Before rendering, measure her scale in both takes (head
height and shoulder width on the matched frames) and resize one take about a fixed point at the lectern so they agree;
matching position alone leaves a visible size step.

### Speech-to-speech conversion keeps the take's accent
All lines were first dubbed by converting each take's native audio to one designed ElevenLabs voice, which keeps the
performance timing exactly (0 ms envelope lag). The director then heard two lines as English-accented: the conversion had
carried over the accent of those takes' native voices. Those two lines were read again from text in the same voice and
fitted to the take: log-mel dynamic time warping against the take's audio, pauses of 120 ms or more written as silence, and
piecewise tempo changes (`fit-line2.py`); mean timing error was about 35 ms and 15 ms. An earlier fit on the loudness
envelope alone failed on the line with internal pauses. The new readings were louder and were levelled to within 0.6 dB of
the converted lines.
**Apply:** after converting takes to one voice, compare accent across lines before the mix, not only timbre. Where a line
differs, read it from text and fit it spectrally to the take's timing; check lip sync on the frames and level the lines
against each other.

### The automatic language guess fails under engine noise
A take with a diesel engine close by transcribed as Welsh with the default language detection; forcing English returned both
sentences verbatim. A short non-speech sound at the head of two takes was assigned the sentence's first words by the word
timestamps; transcribing from an offset after it returned the whole sentence, which showed the sound was not speech.
**Apply:** force the language before judging a dialogue take, and test head sounds by transcribing from an offset.

### The upscaler distorts a very small face; enlarge that region plainly
In the 4K of the wide, Real-ESRGAN redrew a face about 30 px high into a different one. The head region was replaced with a
Lanczos enlargement of the approved 1080p composite (`wide-4k-face.py`).
**Apply:** inspect every small face on full-size crops after upscaling and fall back to a plain resize for that region.
