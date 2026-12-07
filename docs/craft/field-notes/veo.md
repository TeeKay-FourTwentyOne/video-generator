# Veo field notes

Current adapter and rates: `docs/production.md`, `mcp/video-generator/src/production/veo-spec.ts`.
Basics (entrance motion on static starts, VFX-heavy prompts): `../veo-techniques.md`.

## Filters and rejections

### A filtered take used to look like a hang
Silent RAI trips on submission looked like hung operations in older tooling; the
maintained poll now reports filtered or empty output as a terminal failure. The
reservation stays until evidence says otherwise.
**Apply:** if an operation never completes, inspect its record before any new attempt.
Source: claude-code · several productions · 2026-05 to 2026-09

### Near-portrait anchors trip; scene-embedded poses do not
A reference frame that reads as a portrait of a person is rejected; the same
character mid-wide, in the set, with props visible and the body angled, passes.
**Apply:** anchor characters in-scene. When a submission fails with no prompt
reason, suspect the input image and re-stage it wider before rewriting prose.
Source: claude-code · Hellzapoppin series · 2026-05

### Character macros trip the third-party-content filter
A chest close-up of a toy-like robot including its head was refused ("interests of
third-party content providers", support code 35561575). The same anchor cropped to
lamp, gripper and panel, with the prompt written about objects rather than a
character, was accepted.
**Apply:** for macro inserts, crop identity features out of the anchor and describe objects.
Source: claude-code · Borrowed Light · 2026-10-03

### Schematic faces trip even when small
A rounded head with dot eyes tripped Veo at small size (Nano renders it fine).
Faceless or blank seam-face forms animate fine and read more authored.
**Apply:** probe a schematic face early with one cheap attempt; plan a faceless or
all-stills fallback.
Source: claude-code · SECONDS, Dunham Hall · 2026-06

### Prose words trip independently of the picture
Body or clothing words on a sensitive first frame; "destroyed", "enemy",
"deserve" in combat aftermath; age words combined with body parts; and, in
dialogue, a prohibition plus an ambiguous listener plus "unreadable" (output
filter 15236754).
**Apply:** motion-only prose on sensitive frames; neutral nouns; role-neutral
descriptions; an explicit adult listener; keep dialogue verbatim and recast the
framing as a benign transaction.
Source: claude-code · several productions · 2026-06 to 2026-09

### Crowds and morbid clusters hang or trip
A dense humanoid pile wider than four or five figures tripped even faceless;
corpse and severed prose clustered RAI hangs.
**Apply:** cap crowd width; pre-bake a stills fallback at scoping for morbid beats.
Source: claude-code · 2026-07 to 2026-08

## Motion behavior

### Veo restores what the character "should" have
In a locked-off wide, an EMPTY chest socket was relit for about five seconds
despite a dark anchor and a prompt that said it stays dark. A featureless dome
head asked to "tilt up" stretched into an egg.
**Apply:** when a signature light or prop must stay absent, keep the character
small or in silhouette and do not ask featureless heads to move. If it happens,
repair locally and deterministically: track the ring with a gradient-vote circle
detector, paste the dark socket from a clean frame with a feathered mask, and
paste only on frames where the artifact is detected
(`tools/production/recipes/borrowed-light-fable-socket-fix.py`).
Source: claude-code · Borrowed Light · 2026-10-03

### Veo escalates in the last quarter of a take
A "glow spreads through the branches" prompt became a radial lightning burst from
4.8 s of 8; an approach walk ended in an unasked turn; the other draft's opening
take invented a lamp lift after four seconds.
**Apply:** schedule the beat inside the first two thirds of the take, expect to cut
before the end, and buy eight seconds to use five. Both Borrowed Light drafts used
about 68% of generated seconds.
Source: claude-code · Borrowed Light · 2026-10-03

### Removal and transfer gags fail in-shot
Veo walks a yank or snatch off politely; a prop that must leave a hand or socket
in-shot morphs (arm and bulb geometry changed during extraction in the other
draft); "the payload is the transformation" gags read as mush and fight the filter.
**Apply:** film the mover's arrival, land the removal on a hard cut with a sound
effect, and show the result already in place. The ellipsis is the technique.
Source: claude-code · Floss, Spider Arrest, Borrowed Light · 2026-09 to 2026-10

### Visible-cut endpoints
When a book-end must come apart, the last frame has to show two clearly separated
pieces, or Veo presses them back together.
Source: claude-code · 2026-08

### A reused last frame continues the previous motion
Using one shot's last frame as the next shot's anchor makes Veo continue the walk
rather than start the new beat.
**Apply:** compose a fresh anchor for a re-framed beat.
Source: claude-code · 2026-09

### First-frame anchors do not pixel-bind, and the join still works
A first-frame anchor restages geometry slightly on Fast and Quality alike.
Measured after human review on 2026-08-18: a one-frame restage reads as motion
inside a busy move and as a cut on a held beat.
**Apply:** land every join inside busy motion, end the first clip one frame before
the anchor, and gate with `tools/seam-check.py` (photometric and kinematic channels
reported separately). Door and prop pixel-binds are not a working technique.
Source: claude-code · Seamless Clip Joins, Personal Best · 2026-08

### Last-frame-only requests fail and still bill
A request with only a last frame errors (the adapter now refuses it locally).
Use first-only or first-plus-last.
Source: claude-code · 2026-07

### Identity drifts when a subject appears twice or is partly hidden
A character seen both real and in a reflection can drift in both copies; body
parts hidden by water or spray are re-invented across generations with size and
orientation drift.
**Apply:** keep the reflection face visible in the last frame; keep the subject
fully visible at any boundary; occlusion hides seams and breeds drift.
Source: claude-code · 2026-08

### Fast drifts gender; Quality for identity shots; skip Fast drafts
Specify gender explicitly on the Fast model. When identity is load-bearing use
Quality. A Fast "draft pass" rarely transfers: generate on Quality and iterate on
the image anchors instead.
Source: claude-code · 2026-06 to 2026-08

### Walla comes back as dialogue
"Indistinct conversation" returns fully legible lines.
**Apply:** transcribe every ambient-talk take, then keep, caption or bury it.
Source: claude-code · 2026-09

### Capitals and era words render as text
An ALL-CAPS word becomes a giant sign; "silent film" or vintage styling bakes in
title cards (Nano as well).
**Apply:** sentence case throughout and a closing no-text line; never ask for an
era's text style unless text is wanted.
Source: claude-code · 2026-06

### Book-end return frames
With identical first and last frames the motion returns to the anchor near frame
136 of 144 (6 s) and 88 of 96 (4 s); `matchscan.py` finds the cut frame and tail freezes.
Source: claude-code · 2026-07

### A displaced prop between book-end frames gets an invented agent
A pin-and-sheet close-up was book-ended with a last frame in which the clothespin
had restaged a little along the cord (the frame pair passed anchor-drift). Veo
explained the displacement by bringing in a hand with a second clothespin to re-pin
the corner, and the sheet never came free. The first-frame-only retake with a
gust-only prompt released the sheet on its own, though a hand still brushed the
sheet's edge for about fifteen frames early in the take.
**Apply:** when the end state can be reached by wind, gravity or light alone, prefer
first frame only and describe the force; if a last frame is used, the only thing
that may differ is the thing that moves, and "no hands, no people" belongs in the
prompt even for an object close-up.
Source: claude-code · Washing Day · 2026-10-03

### Continuation joins hold at the busy frame, not at the end of the take
A rising camera move decayed in energy through its eight seconds (mean frame delta
7.8 at frame 84 to 2.7 at 190). Anchoring the continuation on frame 120, where the
motion was still busy and the subject fully visible, gave seam-check PASS at
A:119 → B:0 (photometric ratio 1.10, velocity ratio 1.12); every head trim made it
worse (3 frames MARGINAL, 9 frames FAIL) because the restage grows as B plays.
**Apply:** scan the first clip's per-frame motion energy, anchor the continuation
where it is still high, end A at anchor minus one, and start B at frame 0.
Source: claude-code · Washing Day · 2026-10-03

### Cloth in a locked-off medium shot stays legible; cloth in a rising wide stretches
Across the balcony medium shots (pinning, a gust, unpinning, the sheet lifting out of
frame) the cloth, the hands and the red shirt held for the whole take; the same sheet
seen from below while the camera rose became a long twisted ribbon that stayed near
the line instead of climbing away. The rooftop wide let a second sheet emerge but
fused the two after about six seconds.
**Apply:** give cloth gags a locked camera and a human-scale frame; buy eight seconds
for the wide and plan to use the first six.
Source: claude-code · Washing Day · 2026-10-03

### A small prop leaving the body fails in-shot even in close-up
Two Quality takes asked for a wireless earbud to be taken out of an ear (a close-up with the hand
already at the ear, and a two-shot). In the close-up the fingers fiddled for three seconds, the hand
dropped with the earbud still in, and the earbud then vanished between two frames with no hand-off;
in the two-shot the hand went to the ear and came away with the earbud still in place. The look-up and
smile that followed were usable in both.
**Apply:** the removal note holds at prop scale: film the hand at the ear and, separately, the state
after; bridge them with a cutaway (the other person's reaction) and land a click on the cut. If the
beat must be seen, anchor the first frame with the prop already out and in the fingers, and ask only
for a look and a lowered hand.
Source: claude-code · Balcony · 2026-10-19

## Native audio

### Native audio is the default for on-camera lines
Keep audio generation on with explicit sound cues in the prompt; use ElevenLabs
only for narrator, computer or disembodied voices. Suppress native audio for a
stated reason, such as a silent film with a composed score or a budget that
cannot carry the doubled per-second rate (Borrowed Light).
Source: claude-code · 2026-06 to 2026-10

### Composite tests need their own mini-mix
An insert test delivered without a bed reads as a wrong-voice attribution bug.
Ship it as a mix (line about −16.5 dBFS RMS, bed about −23 ducked).
Source: claude-code · Floss · 2026-09

### Native courtyard ambience came back nearly silent
A locked-off wide with "clothespin clicks, swifts, a muffled radio far below" in the
prompt returned an almost silent air bed (−43 LUFS integrated, 0.7 LU range); the
balcony medium with cloth and pins returned a usable track (−20 LUFS) with a hard
cloth transient. Both carried no music lines or speech-like striations on a
spectrogram (the agent did not listen in real time).
**Apply:** treat native audio on distant wides as a maybe; keep the foley close to
the camera, and plan local clicks and cloth for the wide.
Source: claude-code · Washing Day · 2026-10-03

### "Quiet, natural, continuous conversation" comes back as legible, scene-apt lines
Six Quality takes with audio, each prompting background pairs to talk "quietly and naturally"
with no topic given, returned clear English dialogue in five of five rooms (café, tram, park,
laundromat, bar): weather, errands, the size of a sheet, the light. Whisper transcribed all of
it at no_speech_prob 0.00-0.03. The lines fitted their rooms and even rhymed across takes
(rain in the morning, "after all that rain" at noon). A foreground character told not to speak
did not speak in any take. The one line asked to be "too soft to make out" (the lead at a night
bus stop) was not audible at all: Whisper hallucinated a stock phrase (no_speech_prob 0.43,
avg_logprob -1.80) and the spectrogram showed traffic only.
**Apply:** when the background's words are wanted, ask for audible natural conversation and
let the model pick the topic; when a line must be inaudible, expect silence, not a murmur, and
filter Whisper by no_speech_prob and avg_logprob before trusting a caption.
Source: claude-code · Walla · 2026-10-08

### "She does not speak" is ignored: Veo lip-syncs the foreground face, with or without audio
Six audio takes of a listening woman with talkers behind her: in five of six she visibly
mouthed one of the background's lines. Dense face strips every second frame against Whisper's
word stamps help locate the motion, but a brief window in profile still needs playback review.
Three silent retakes
(no audio generation, the talkers named as the only speakers, "her lips stay closed and still,
she never speaks, mouths words, laughs or hums") did not fix it: one take mouthed words for 80
frames with no sound at all, one grinned open-mouthed for two seconds, one held for 66 frames
and then talked. Removing the dialogue track does not remove the mouth animation.
**Apply:** for a character who must stay silent among talkers, plan the cut before buying: use
the head of the take (her lips held in every take for the first 2 to 3 s), keep her in profile
or looking down when the lines land, or give her mouth business (a cup, a glass). Read her lips
on a 2-frame strip against the word stamps before accepting any range, and stop each room's
audio before her first line so the tail does not leak a syllable.
Source: claude-code · Walla · 2026-10-08

### A long two-clause line loses its second clause
A 19-word line with a colon in the middle ("And you, sweet voice below: the night keeps you the way a
ring keeps a stone") came back with the first clause clear (2.3–5.2 s) and the rest as mouth motion with
unintelligible sound to about 5.9 s; two Whisper models agreed, and the spectrogram showed weak,
unstructured harmonics after the clause. Three other lines of 12–15 words in the same film were delivered
verbatim, so the risk is the length and the pause, not the vocabulary.
**Apply:** keep a spoken line to one clause of about a dozen words per take, put the payload words first,
and split a longer verse across two takes or two speakers. Transcribe every dialogue take before cutting.
Source: claude-code · Balcony · 2026-10-19

## Cost behavior

### Every submission bills
Filter rejections, hangs and duration round-ups all count. Plan about 30% over
clip arithmetic. Use the maintained provider specifications for current estimates.
The ledger keeps a failed attempt reserved until evidence says otherwise.
Source: claude-code · 2026-05 to 2026-10

### Stills plus programmatic motion for stillness beats, Veo for narrative
A no-character stillness beat (landscape, explainer insert) is Nano stills plus
local motion at zero Veo cost; a narrative beat needs Veo for every shot, because
stills with motion read as a slideshow there.
Source: claude-code · 2026-06 to 2026-08

### Veo letters a scale bar even when told not to, and fuses the arrow into it
Four straight-down find takes with "a scale bar with plain alternating black and white segments and no numbers,
then a small plastic north arrow": one bar carried "P 8", one bar and arrow were a single striped pointer, one
placed no arrow, one was clean. A book-ended look-down take briefly doubled the bar while the hand placed it.
Three deterministic letter-removal rules on the moving bar failed (a shadowed white box defeated the white test;
the relaxed rule bleached stripes); the photograph frame was fixed with two hand-placed boxes in seconds.
**Apply:** plan the photograph as the frame that carries the bar, and cut the live reveal before the bar if it is
lettered; a one-frame box fill beats a per-frame patch.
Source: claude-code · October · 2026-10-08

### A transport error on poll is not a failed take
Two of seventeen polls ended with `fetch failed` after the operation had completed; re-polling the same operation
downloaded the take. Nothing was resubmitted.
Source: claude-code · October · 2026-10-08

### Stage the contact geometry before a pie-in-face gag
In House Special, a prompt-only upright pie instruction produced a horizontal tin below the face and an upward cream burst. A new starting frame placed the tin vertically at nose height with a visible approach gap; the replacement carried it into the face and withdrew it while leaving cream behind. The angle and prompt also changed, so this is an observed production correction, not an isolated model comparison.
**Apply:** inspect the actual contact geometry densely. Preserve the failed take, make the approach explicit in the starting frame, and trim later identity drift independently of whether the gag works.
Source: Codex · House Special · 2026-10-17

### Block the eyeline in the anchor's geometry, not in the prompt
Three courtyard takes of a man "looking up toward the balcony" had him looking anywhere but at her, because the
anchors put the balcony behind him: with his face to camera he could only face away from it. Re-blocked with the
camera at his side, low, the balcony in the upper corner he faces and her at the rail, and again from her point of
view looking down over the balustrade, every take held the gaze (and she was in his frame). The same wide also grew
spectacle glints on his small face from about two seconds in (two eye highlights at that scale read as glasses).
**Apply:** if a character must look at something, put it in the frame on the side they face; keep a wide's use short
when the face is small.
Source: claude-code · Balcony · 2026-10-19

### "Beautifully" invites singing
A line asked for "warmly and beautifully" came back sung (flat sustained harmonic bands on a spectrogram) and lost its
second clause after a colon. The retake asked for "her ordinary speaking voice, warm and clear, not singing and not
chanting, every word spoken plainly to the end of the sentence", with the line rewritten as one sentence, and came back
spoken and complete (gliding harmonics; Whisper verbatim).
Source: claude-code · Balcony · 2026-10-19

### Veo puts a prop back where it belongs
"He holds the earbud in his fingers, then lets his hand drop out of frame" became the hand rising to the ear and the
earbud going back in, then the look-up and smile with it in place. The retake used an anchor with no earbud anywhere
(chained off the first one: "change only this: the hand and the earbud are gone, the ear is bare") and nothing to do
but look up and smile; the earbud-in-fingers moment came from a 44-frame palindrome loop of the first take's clean
head. The close-up of her turning to find him also ended with her turning to the lens with a surprised face (the
eye-contact habit); only the first 2.4 s, the look up and to the side, were usable.
**Apply:** removals land on the cut; after the cut, give the model nothing to restore; expect the lens-look and keep
the clean head.
Source: claude-code · Balcony · 2026-10-19

### A locked-off high angle became a push-in and grew a second balcony
From her point of view over the balustrade, Veo pushed in slowly despite "the camera does not move", and as it did it
invented a lit balustrade along the top edge (about 9% of the height by 7 s) and legs between the balusters at the
bottom. The push itself was a gift (it ends on his face mid-line). A bottom-anchored `zoompan` 1.0 to 1.15 across the
segment plus a soft shade over the bottom sixth hid the band. `crop` cannot do this: its w/h expressions are evaluated
once, so a per-frame zoom written with `n` silently renders no zoom; `zoompan` with `in` is the per-frame tool.
Source: claude-code · Balcony · 2026-10-19

### Device dialogue can animate the visible speaker
In Perpetual Check, an earbud whisper and a phone's single-word verdict both came
with early mouth movement on the character in frame. Later ranges held the face
quietly. The edit used those ranges and placed the extracted device voices over
them, while keeping the final on-camera line synchronized to its native picture.
**Apply:** inspect the mouth during device speech. When the take contains a clean
quiet range, separate the sound cue from the picture before buying another take.
Source: Codex · Perpetual Check · 2026-10-22

### Veo writes the chatter you asked it to murmur, and sometimes the line is the cut
Every "chattering house" audience take came back with one fully legible line in the native track (1943 "I'm so glad
we decided to come tonight", 1973 "Bet I can eat more popcorn than you before the previews end", 1999 "Look who just
messaged me", 2026 "You have to read this thread, it's hilarious"). Transcribed with word timestamps, each line was
period-apt and the 1973 one gave the cut its best joke (the card lands on "end"). Lines that fell in the still beats
were excluded by the frame range rather than regenerated.
**Apply:** transcribe every native audience track before cutting; choose the head range to finish the line and the
tail range to exclude the next one; treat a good line as a gift, not a defect.
Source: claude-code · Coming Attractions · 2026-10-26

### A benign crowd walking out of a cinema can still be output-filtered; a plain marquee grows letters
The coda's "audience walks out under the marquee into the sun" tripped the output filter on the first attempt
(eight faces, two of them near-portrait from a chest-height anchor, "nudges him with her shoulder"). The retake from
a wider anchor with the interaction words removed passed. That take then grew red lettering on the "plain white"
marquee board from about frame 64 and drifted the locked camera into a slow tilt. The letters were painted out
deterministically (saturated-red mask in the top band, dilated, row-wise fill); the drift was kept as a breath.
In the same film the "cold white flicker lighting his face from the right" became a hard white bar across the
man's eyes for a whole 6 s profile take, absent from the anchor.
**Apply:** for a crowd-and-faces coda, anchor wide and keep interaction verbs out of the prose; expect blank
signage to fill in during the last half of a take and plan a programmatic patch or an early out-point; describe
screen light on a face as a soft glow, never as a directional beam.
Source: claude-code · Coming Attractions · 2026-10-26

### An empty first frame plus "walks into the frame from behind the camera" gives a clean walk-in; a walker frozen mid-frame in the anchor stays frozen
Coming Attractions, the ending (Quality, 6 s, 9:16, first-frame only). The robot's shot was anchored on the previous take's empty last frame and the prompt said it "enters at the bottom edge of the frame, close to the lens and large at first, its back to the camera, and walks away ... toward the brass doors". It did exactly that: eight empty frames, the shoulder and head entering bottom right close to the lens at about half a second, then the walk up the sidewalk to the doors and a hand on the door. Two earlier takes of the same beat, anchored with the robot already mid-frame in mid-stride among a crowd, left it stuck mid-stride for the whole take (the director's note: "it isn't walking in at all"). Veo animates an entrance it is told to make; it does not reliably resolve a pose the anchor froze.
**Apply:** for "X walks in", anchor on the empty scene (the previous take's last frame is a free, matching one) and script the entrance edge, the first size and the destination; do not anchor with the walker already mid-frame. Leave the "exactly the people already in frame" suppressor off that shot.
Source: claude-code · Coming Attractions · 2026-10-29

### The door shut itself and the sound cut came with it
A dusk doorway take ("they hold each other; behind him the wind swings the door shut with a solid wooden thud; audio:
wind through the open door, then the door closing hard, then only the fire") did all of it natively: the right leaf swung
shut on picture over about a second, the native track carried a low wind band under the open door and landed a single
thud at frame 128 of 192 (peak −5 dBFS), after which only the fire remained. Their faces touched for eight frames at the
meeting (not a staged kiss) and the hold stayed still for the rest of the take.
**Apply:** a sound cut that is physically caused by something in frame can be asked for in the prompt and measured in
the native track (per-frame RMS finds the frame); place the local beds to end on that frame.
Source: claude-code · November · 2026-11-02

### An object materialises as the character leaves the frame
In a six-second hearth take the man set the oar on the pegs, let go, and as he turned to walk out of frame a wooden
stump appeared beside the hearth at about frame 68 of 144 and stayed. clip-qa returned use_as_is. The first 64 frames were
clean and were the only ones needed.
**Apply:** when a take ends with a character leaving, expect the vacated space to fill in; plan the cut before the exit.
Source: claude-code · November · 2026-11-02

### A weaving sword renders as a sword
"Works at an upright loom with clay weights, passing the thread and beating it down with the weaving sword" gave the woman
a long flat grey blade that reads as metal in both takes that used the phrase. At the loom in a short shot it passes;
in a hold it would not.
**Apply:** say "a flat wooden batten" and never "sword" for the loom tool.
Source: claude-code · November · 2026-11-02

### The goose joined him instead of crossing
"A white domestic goose waddles across the lane in front of him; he pauses, steps around it" became a goose that appeared
at the wall beside his leg and climbed the steps with him. The entrance from behind the camera (back to the lens, the
oar blade sweeping in first) was exact.
Source: claude-code · November · 2026-11-02

### A selfie-framed face anchor passed with the room in frame
A head-and-shoulders front-camera anchor (arm's length, hallway wall, door and coat hook
behind, shoulders at the bottom edge) was accepted on the first Quality submission and on
the two that followed. The earlier near-portrait rejections had no scene around the face.
**Apply:** when the shot is a face to camera, keep the room in the anchor (a door frame,
a hook, the shoulders) rather than cropping to the head; probe with the first take.
Source: claude-code · Retake · 2026-11-03

### A held face to camera speaks in its first second, whatever the prose says
"Looks into the lens, neutral, mouth closed, never speaks" returned speech-shaped mouth
movement with sound for frames 3-19, and again at 126-138, in an otherwise obedient take;
the quiet-room prose and "No speech" did not stop it. A second take with turns described
first stayed closed; a third with a smile ladder stayed closed until the grin.
**Apply:** expect the mouth to open at the head of a held face take; plan the opening beat
from a held first frame or from a later clean range, and mute that native audio.
Source: claude-code · Retake · 2026-11-03

### Three expressions in one 8 s take, in order, with usable holds
"A small polite closed-lip smile, held two seconds; then a big open smile showing teeth,
held two seconds; then the smile fades and the face falls into a tired frown, held to the
end" came back in that order: neutral 0-12, closed-lip smile 18-54, open grin 60-112, the
collapse 114-120, the frown forming 122-136 (eyes dropping at 134-136), eye contact back
from 140 and the frown held to 191. The native track carried a loud burst under the grin.
**Apply:** a sequenced expression change is a good buy on one take when each step is given
a duration and the order is explicit; cut the beats on the app's or scene's own events and
budget the transitions at about six frames each.
Source: claude-code · Retake · 2026-11-03

### "About forty-five degrees" is a full profile
Both "turns the head quickly to the left, about forty-five degrees" and the slow version
went to a ninety-degree profile and held there; the quick one took four frames, the slow one
twelve. The angle prose did not land; the speed prose did, relatively.
**Apply:** write turns as what the camera should see ("until only the ear and cheek are
visible", "a quarter turn, the far eye still visible") rather than in degrees, and plan on
profiles when the angle is not load-bearing.
Source: claude-code · Retake · 2026-11-03

### Left and right are not reliable; the second turn repeats the first
"Turn slowly to their left ... then to their right" returned two turns to the same side (the
left) in one take. A retake that described the right turn in screen terms (toward the window
side of the frame, nose toward the left edge, the back of the head toward the door) turned left
first anyway, then swung through center into the correct right profile and held it; the usable
right turn was built from its return to center played backward.
**Apply:** do not trust handedness in prose. For a specific direction, anchor it to a landmark
in the frame, plan for the model to try the habitual side first, and keep the return-to-center
of a profile hold as a reversible slow turn-in.
Source: claude-code · Retake · 2026-11-03

### Five book-ended takes of one walk arrive at the same time; stagger them locally
Five Quality takes of a rise-and-cross between one first frame and one last frame, with five
different route sentences (slow, fast, a pause at the table, left wall, right wall), all rose
within frames 11-34 and were all at the far wall by about frame 150 of 192, then held. The
prose about tempo moved the start by under a second; the last frame pulled every walk into the
first half of the take. Stacked simultaneously they read as a blur of two or three bodies.
**Apply:** when takes from the same book-ends must read as distinct, author the difference in
time locally (offsets of a second or so per take, output extended with the held tail) rather
than asking the prompt for it; the first frames are static enough that a delayed take's frozen
head is invisible under the others.
Source: claude-code · Every Way Home · 2026-11-04

### The first frame of a take is anchor-exact; the last frame only approximately
Cutting from a 4 s book-ended turn (first frame B, last frame B2) straight into takes that
began on B2 showed a slight restage at the join. Measured frame by frame against the next
take's frame 0: the turn's frame 88 of 96 was closest (0.42 mean difference in the figure),
frame 95 was 0.95 and frame 75 was 1.48. Veo returns to the last-frame anchor around 88/96
and drifts after it, while a take's frame 0 matches its first-frame anchor to a few levels.
**Apply:** put the anchor-exact side of a cut on a take's first frame; when the outgoing
take ends on the same anchor, scan its tail for the closest frame rather than using the last
one, and cut there. The director judged the measured cut seamless.
Source: claude-code · Every Way Home · 2026-11-04

### A phone's-eye view of a face: the take draws the hands, the swing away, and sometimes the device
FACE DOWN (five Quality 9:16 takes with native audio from low, steep, from-below face anchors with the room in frame; none
filtered). "The camera is held in her own two hands below her chin; hands stay out of frame" still returned thumb tips or typing
fingers at the bottom edge in four of five takes (usable: they read as the typing), and in one the dark top edge of a phone
(removed with a 1.09 top-anchored zoom). "Only in the final second she lowers the camera and the view swings off her face
across the ceiling" was delivered on time in all four takes that asked for it: a real motion-blurred swing to cut to black on.
The words "puts the camera down" and "turns the camera over" made a literal camera body or phone appear in her hand a few
frames into the swing; the usable swing was the first 6 to 10 frames. A waking face opened with a yawn and both hands rubbing
the eyes for two seconds before settling into a closed-mouth typing hold; no take spoke or mouthed words.
**Apply:** for a device point of view, ask for the lowering by name and cut inside the first frames of the swing; call the
device "the lens" or "the view", never "the camera" or "the phone"; expect hands at the bottom edge and plan the overlay or a
small zoom around them; plan a face-down landing as a local construction (sweep of the last real frame, a surface plate, black).
Source: claude-code · Face Down · 2026-11-18

### A sound-only take writes the scene's dialogue, and its pauses are places to cut
Two text-to-video takes bought only for their audio (a dinner, a bedroom) returned ordinary legible lines at once ("I'm just
saying, it's a classic move.", "Hey there." ... "Long day, huh?" "Yeah." "Come here."), with near-silent room between phrases.
Splitting the bedroom take in the 0.8 s of room after "Hey there." let the greeting play under the lit shot and the rest in the
dark after it, with no audible join on the measurements. Whisper's segment stamps put two phrases in one span; the per-frame
RMS table and a spectrogram found the real phrase boundaries.
**Apply:** when a dark or off-screen scene needs people being easy with each other, a sound-only take is worth its seconds;
find phrase boundaries on the envelope, not the transcript stamps, and check where each line lands against the picture.
Source: claude-code · Face Down · 2026-11-18

### Shot/reverse-shot pairs: keep the second person out of the single
Three cuts in No Enemy jumped because an anchor showed both people at a spacing the reverse angle
contradicted: a two-shot placed the officer beside the seated Captain while the Captain's own angle
had him behind and far off, and an over-the-shoulder single made the Captain's chair read as turned
around. A solo anchor of the officer at his console, with nobody else in frame, cut cleanly against
the Captain's angle all three times.
**Apply:** when a scene is covered as singles, give each speaker an anchor with no part of the other
person in it unless both anchors were composed from one measured floor plan. Check the cut pair as
two stills before buying motion.
Source: claude-code · No Enemy · 2026-11-20

### A third-generation chained anchor comes back crunchier
A take started from the last frame of a take that itself started from a take's last frame returned
with visibly harsher texture and greyer hair and cloth from its first frame, though the anchor PNG
matched the source frame exactly. A fresh anchor at a new framing removed it.
**Apply:** chain at most once on a held shot; for the next beat cut to a new framing from a clean anchor.
Source: claude-code · No Enemy · 2026-11-20

### Output filter 15236754 on bridge-drama dialogue: single speakers, own angle, retry is free
Seven of seven two-speaker or Captain-in-two-shot takes with scripted lines such as "Return fire" and
"Status of the enemy vessel?" were withheld; the same lines passed as single-speaker takes from the
speaker's own angle, sometimes only on a second identical submission. The provider's operation record
states blocked videos are not charged; the maintained adapter drops that reason, so re-read the
operation and reconcile the reservation to zero with it as evidence.
Source: claude-code · No Enemy · 2026-11-20

### A clean anchor is not enough: book-end the take and match texture by measurement
*2026-11-21, Claude Fable 5.2 in Claude Code, NO ENEMY (Strangers shot, after the 4K master).*
A waist-up shot started from a clean anchor that matched its neighbours still came back with coarser
cloth from its first frame, and the hair darkened and flattened once the head bowed. Colour means were
unchanged; the difference was fine-texture energy (standard deviation of luma minus a 2 px blur on the
jacket: 17.4 against 12.5 in the neighbouring shot).
**Apply:** when a retake must sit between two existing shots, (1) make the last frame as an edit of the
first so the room stays pixel-stable, and generate between both, which held hair and uniform to the end;
(2) measure texture energy and colour on the same garment region in the neighbour and soften the take to
match (`unsharp=5:5:-0.4` here) instead of rerolling for texture; (3) keep the replaced segments exactly
frame-long in picture and sound so nothing downstream moves, and prove it with per-frame hashes and a
per-second audio difference against the approved cut.

### A face on pure black passed as a first frame; first = last book-ends make hideable seams but long takes
RIDE (Quality, 8 s, 9:16). A head-and-shoulders anchor of a woman in clown makeup on a completely black surround, with the
collar and sleeved shoulders filling the bottom of the frame, was accepted at the first submission and on four more; the
earlier near-portrait refusals did not recur. Three takes used the same anchor as first and last frame: each returned to it
by about frame 184, and the next take's frame 0 or 1 differed from it by a mean absolute 1.7 of 255, so 4-frame dissolves
between takes left no measurable step. The cost is length: every take used nearly its full 8 s, so a beat sheet written at
4 to 7 s a beat ran about 25% long, and a take cannot be left early because only its last frames match the anchor.
"Her mouth stays closed the whole time" did not hold (a silent gasp, a toothy grin, an open-mouthed flinch), and "she never
looks into the camera" failed for about 0.8 s at the tail of one take. A flinch "as if at a loud bang" and a cold light that
"sweeps onto her face" both came back large (a scream face, a full white-out).
**Apply:** budget a book-ended performance beat at its full 8 s when planning runtime, or ask for a 6 s take; put the beats
that must survive in the first five seconds; expect the mouth to open on any strong reaction.
Source: claude-code · Ride · 2026-12-06

### Exit and prop return in one generation
From the previous take's last frame, one prompt that timed the car's exit to "the first three seconds", left the stage
empty, and then rolled a hubcap on from the same wing produced both, in order, with the hubcap wobbling and dropping flat.
Source: claude-code · Ride · 2026-12-06

- 2026-12-06 · RIDE · Claude Code. A full-figure first=last take under a strong coloured light change kept the body but lost a small costume piece (a cap shrank to a knot for two seconds) and blew out the face; the same anchor under a neutral or low light held. Plan the costume-critical action outside the brightest part of a light cue, or carry it in a closer size.
- 2026-12-06 · RIDE · Claude Code. "A shiny domed chrome metal disc … rolls on its edge" (written to avoid the word hubcap in a shot that must show no car) returned a dome sliding flat. Name the object when its motion depends on what it is.

- 2026-12-06, RIDE (Claude): a three-word scripted line in an 8 s Veo 3.1 take was followed by a second, garbled spoken sentence in two takes out of three, even with "says once" and "says nothing more for the rest of the shot" in the prompt. The first take, which gave her four seconds of silent business before the line, stayed clean. Put the business before a short line, not after, and check the level envelope and a transcript past the line before cutting.

- 2026-12-06, RIDE (Claude): a seated figure who must stand and pick up the thing she was sitting on passed through it in two takes out of two (once the suitcase through her legs, once her legs through the suitcase), even when the prompt had her step clear and turn to face it. The lift, carry and set-down after that were clean. Start such a shot with her already standing beside the object, or cut in after the rise.
