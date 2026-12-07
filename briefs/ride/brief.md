# RIDE

[Current production record](README.md).

**Published:** https://youtube.com/shorts/wtgQIjANbycv

The published film departs from this brief: see the record and [coverage](coverage.md) for what was shot and cut. The brief below is the original intent.

Production brief v1 · 2026-12-05 · the supplied production spine, with the
character section (§5, HER) amended to follow the director's reference image.
The spine as supplied is preserved privately.

a][ productions · standalone comic short · 2026-12-05
Handoff target: Claude Code (NBP → Veo → ElevenLabs → ffmpeg). Written to survive without the director present.

---

## 1. Concept

A woman in white-face clown makeup waits in the dark. One hard light, black everywhere else, a tight close-up held like a serious portrait. She is waiting for a ride.

Three arrive. We never see them. Each is a light on her face and a set of sounds, and she answers each with her eyes. The first is cold white glare, bass through the doors and a long horn; she looks it up and down and declines. The second is warm and steady: a quiet hum, a polite double tap, a seatbelt chime. She is tempted, and wrinkles her nose. The third announces itself with a backfire. A lawnmower engine, a bulb horn, a dozen muffled voices, one weak yellow headlight flickering up from under her chin. Something metal falls off it and rolls away. She shuts her eyes, breathes out, looks into the lens for the first time and says the only line in the piece: "I have a type."

An audience laughs. Then the first cut of the film: the back of a small theater, a dark stage, her in a spotlight beside a tiny smoking car full of clowns. The lights bump up. She curtsies, folds herself in, shoes last, and the car putters into the wings to applause. A hubcap rolls back on, spins down, drops flat. Blackout.

Nothing in the first 27 seconds says "stage." The dramatic key light is a followspot. The rides she turns down are light and sound. The laugh arrives a second before the picture explains it.

The joke is on her taste, not on men. She turns down the sensible one.

---

## 2. Format

- Canvas 1080×1920 (9:16), 24 fps, H.264 (high, yuv420p) + AAC 48 kHz stereo.
- Runtime **38.0 s** (912 frames). Hard ceiling 40.0 s.
- Two setups only: one close-up (0.0–27.5 s), one wide (27.5–37.5 s). One visible cut, between them.
- Camera is fixed in every generated shot. The only camera movement is a slow push on the close-up, done in assembly (§8).
- On-screen text: none. No title, no card, no captions.
- No music anywhere.
- Loop: not engineered, but the blackout hands off to the black around her face, and the applause cuts to her silence.
- **Shorts safe area.** The player UI covers roughly the bottom fifth and a strip down the right edge. Her face sits inside about x 200–880, y 380–1250. In the wide, she and the car sit inside about x 60–900, y 650–1300. Confirm on a phone in the Shorts player.

---

## 3. Beat sheet

| # | Time (s) | Frames | Picture | Sound | Source |
|---|---|---|---|---|---|
| O | 0.0–4.0 | 0–95 | Close-up. She waits. | near silence; an engine approaches from 3.0 | V-O |
| C1 | 4.0–10.5 | 96–251 | Cold blue-white glare from the left. Up-and-down look, one eyebrow, no. Red glow, gust of air. | big engine, bass, long horn, revs, peel-out | V-C1 |
| C2 | 10.5–17.5 | 252–419 | Warm steady light. Tempted. Nose wrinkle, no. Orange blinks. | one cough; hum, window, double tap, chime, turn signal | V-C2 |
| C3a | 17.5–23.5 | 420–563 | Flinch. Weak yellow flicker from below. She looks down, far down. Her eyes follow something rolling away. | backfire, sputter, bulb horn, a crowd in a small car, hubcap | V-C3a |
| C3b | 23.5–27.5 | 564–659 | Eyes shut, breath out, eyes to the lens, the line, hold. | idle; one small honk; the line; the laugh | V-C3b |
| R1 | 27.5–32.0 | 660–767 | **The first cut.** Wide from the house, dark for 12 frames. Lights bump. Curtsy. She folds into the car, shoes last. | laugh into applause; lighting clunk; car door | V-R1 |
| R2 | 32.0–34.5 | 768–827 | The car putters off to the right, into the wings. | bulb horn, sputter, pop, applause | V-R2 |
| R3 | 34.5–37.5 | 828–899 | Empty stage. A hubcap rolls on, spins down, drops flat. | hubcap, a second laugh over the applause | V-R3 |
| K | 37.5–38.0 | 900–911 | Black. | applause; cut on the last frame | — |

**One take, then one cut.** O through C3b must play as a single unbroken close-up. The seams at frames 96, 252, 420 and 564 are hidden (§8). The cut at frame 660 is the only cut the viewer sees.

**Sound is cut to her face.** The times in this document are targets. Once the takes are chosen, every sound event (§7) is placed against what her face actually does in the take: the horn before the eyebrow, the bang on the flinch, the hubcap under her eyes. Never retime her to fit a sound.

**Eyeline.** She looks past the camera to the left (where rides come from) for the whole close-up. She looks into the lens exactly once, for the line.

Tolerances:
- R1 may run to +1.0 s if the climb into the car needs it. Take the time from O (minimum 3.0 s).
- C3b does not shorten. The hold after the line is the laugh's runway.
- If the piece must lose real time, **cut C1 whole** (31.5 s). Never trim inside C2 or C3: the sensible ride and the wreck are the joke; the flashy one is the warm-up.
- Keep the beat table as one structure in the script so a shift propagates.

---

## 4. Script

One line. One voice.

| ID | Beat | Target in–out (s) | Line |
|---|---|---|---|
| L1 | C3b | 25.2–26.2 | "I have a type." |

Rules:
- She says nothing else, makes no other vocal sound, and her mouth stays closed until L1. No sigh with voice in it, no "hm", no laugh.
- **Flat.** Quiet, level, a little tired, said to the lens as a plain fact. No smile on the line, no shrug, no eye-roll, no wink. If a take sounds like a punchline, it is the wrong take.
- After the line she holds the look for two seconds. One corner of her mouth may lift, late and barely.
- The line is decided. "I can fix him" was considered and set aside as well worn; do not swap it in.
- The drivers never speak. The only other voices are the muffled crowd inside the third car (no intelligible words) and the audience.

---

## 5. Look, people, objects

### Look
The close-up is lit and framed like a serious film portrait: one hard source, deep black, sharp eyes. Nothing in it is funny except what she does. The wide is a real small theater under ordinary warm stage light. Neither half is stylized, degraded or graded toward a period.

### HER — described identically in every prompt
**Amended 2026-12-05 on the director's instruction.** The director supplied a reference image for her and asked that it be the basis of the character, with one change: her outfit has sleeves. The reference (kept privately in the workspace) replaces the spine's original description, including its plainer face. The wording below is the agent's transcription of that image and is provisional until the character sheet (P0) is reviewed.

Close-up form:
> a young woman with grey-green eyes and dark brown hair pinned up in a loose, untidy bun, loose strands around her face, a small patterned cloth cap tilted on one side of her head, wearing white-face clown makeup: a matte white face, a round red painted nose, thin black eyebrows painted in high arches, a small blue four-pointed star painted around each eye, a red mouth with a small black dot at each corner, a wide off-white pleated cotton ruffled collar edged with one red stripe and one blue stripe, and below the collar a loose off-white cotton suit that covers her shoulders and arms

Full-figure form (the wide) adds:
> ; the suit is a loose one-piece with long full sleeves gathered at the wrists into small ruffles edged in red and blue, three large red pom-pom buttons down the front, and oversized round-toed red shoes

Her shoulders and arms are never bare: the sleeves are visible at the bottom corners of the close-up, under the collar.

She must not resemble any real performer or any existing character. No black-and-red jester palette, no colored hair, no painted smile extending past the mouth. The blue stars stay small and close to the eyes, as in the reference. If a plate reads as a known face or a known character, or as frightening, regenerate.

### The three rides, as light
The cars in C1–C3 exist only as a second light on her face. Direction is constant: a ride arrives from the left and leaves to the right.

| Ride | Arriving light (from the left) | Height | Leaving light (from the right) |
|---|---|---|---|
| One | very bright cold blue-white, hard, sweeps on fast | face height | deep red glow, brief, whips away |
| Two | soft warm amber-white, steady, eases on | face height | soft orange, blinks three times |
| Three | weak yellow, stuttering, mostly stays on | **from below**, under the chin | (stays; it is the one she takes) |

The third light comes from below because the car is small. It is the only information about size the viewer gets before the reveal.

### THE CAR — described identically in every prompt
> a very small rounded two-door car, about waist-high and two meters long, painted bright red with large yellow polka dots and a white roof, with small wheels and chrome hubcaps, one round headlight glowing dim yellow and the other dark, a thin trail of grey smoke from its exhaust pipe, and its windows filled with the faces of at least six people in white clown makeup, red noses and bright curly wigs, pressed against the glass

No badges, no plates, no lettering. It must not read as any identifiable production model. In the plates, the front wheel on the audience side has no hubcap; do not regenerate a clip for this detail alone.

### The theater
A small old proscenium house, about three hundred seats, stage opening about seven meters. Bare black-painted wooden stage floor, black back wall, deep red velvet curtains drawn open at both sides, a red velvet valance with gold trim across the top. The audience is seen only from behind, as dark silhouettes. No signs, no banners, no writing.

---

## 6. Footage plan

NBP plates first, then eight Veo clips with bookend frames, then assembly. Veo in 9:16 if Flow offers it for the model in use; otherwise 16:9 framed for a center 9:16 crop with everything in the middle third. All clips 8 s, audio on.

### Global prompt rules
- Clean physical description. Behavior is described; mood is not.
- Close-up prompts open with the close-up look line; wide prompts open with the wide look line; all end with the close line. HER and THE CAR are verbatim from §5 every time.
- **In close-up prompts, prompt the light, never the car.** Veo is literal and will put a vehicle in frame. Never use in a close-up prompt, including its audio note: car, vehicle, headlight, taillight, traffic, road, street, horn, engine, drive, ride, taxi, stage, theater, spotlight, audience, circus.
- **In wide prompts, never write "clown car" or "circus."** Veo's reflex is clowns pouring out. Nobody gets out of the car, ever.
- Never use anywhere: scary, creepy, horror, sinister, sad, lonely, sexy, glamorous, cinematic, epic.
- Close-up audio notes describe only her and the room. All ride sounds are built in assembly; Veo's close-up audio is discarded except the line (§7).
- Veo will want to subtitle the line. Reject subtitled takes.
- Any legible writing anywhere is a reject.

**Close-up look line:**
> Head-and-shoulders close-up of a woman facing the camera, centered in a vertical frame, camera at her eye level. One hard white light from above and slightly to the right of the camera lights her face and collar. Everything behind and around her is completely black. Sharp focus on her eyes.

**Wide look line:**
> Inside a small old theater with about three hundred seats, seen from the center aisle about eight rows from the stage, camera at standing eye height, vertical frame. The bottom third of the frame is the backs of the heads and shoulders of a seated audience in dark silhouette. Above them is the stage: a bare black-painted wooden floor, a black back wall, and deep red velvet curtains drawn open at both sides under a red velvet valance with gold trim. The whole stage is brightly and evenly lit with warm white stage light.

**Close line:**
> Camera is fixed on a tripod, no camera movement, no zoom. No music. No on-screen text, no captions, no subtitles, no signs or writing anywhere, no watermark.

### NBP plates
- **P0 — HER sheet.** Front, three-quarter and full figure in the suit and shoes, flat light. Lock before anything else.
- **P1 — the neutral close-up.** Per the close-up look line, from P0. Mouth closed, expression patient, eyes looking past the camera to the left. Eyes at about y 720, chin above y 1180. This single frame is the first and last frame of V-O, V-C1 and V-C2 and the first frame of V-C3a.
- **P2 — the yellow close-up.** An edit of P1, nothing else changed: add a weak yellow light from below and to the left on the underside of her chin and jaw; her eyes lowered, looking far down and to the left. Last frame of V-C3a, first frame of V-C3b.
- **P3 — THE CAR sheet.** Side-on and three-quarter, flat light, plain background.
- **P4 — the wide, lit.** Per the wide look line. HER (full figure) at center stage, facing the audience. THE CAR immediately to the left of her, side-on to the audience, nose pointing right. She should stand about 250 px tall; under 220 px, reframe closer. First frame of V-R1.

Check P1 against P2 by flipping between them: only the yellow light and her eyes may change.

### Veo clips

**V-O — waiting** (first frame P1, last frame P1) → O
> [close-up look line] She is [HER]. She stands still and waits. Her eyes look past the camera to the left. She blinks, glances slowly to the right and back to the left, and lets out one short breath through her nose. Her mouth stays closed. She never looks into the camera. Audio: near silence, faint room tone, one soft breath. [close line]

Use the last 4.0 s. The rest is spare neutral footage for patching seams.

**V-C1 — ride one** (first frame P1, last frame P1) → C1
> [close-up look line] She is [HER]. She looks past the camera to the left. A very bright, cold blue-white light sweeps quickly onto her face from the left side of the frame and stays there, hard and steady. She squints and draws her head back slightly. She looks down and to the left at something out of frame, slowly up, and slowly back down; she raises one eyebrow and gives one very small shake of her head. Then the blue-white light swings away and off her face; for a moment a deep red glow lights the right side of her face and fades. A gust of air blows the loose strands of her hair and her ruffled collar toward the right, and they settle. She looks past the camera to the left again, exactly as at the start. Her mouth stays closed the whole time. She never looks into the camera. Audio: near silence, one gust of air. [close line]

Priority if Veo cannot fit every beat: light on → up-and-down → head shake → light off. The red glow can be added in assembly as a graded overlay on the right side of her face; the gust cannot, so prefer takes that have it.

**V-C2 — ride two** (first frame P1, last frame P1) → C2
> [close-up look line] She is [HER]. She looks past the camera to the left. A soft, warm, steady amber-white light rises gently on the left side of her face and stays. She turns her eyes to the left and looks at something out of frame at her own eye level. She tilts her head, presses her lips together and considers it; her eyebrows lift and for a moment she almost smiles. Then she wrinkles her nose, gives one very small shake of her head, and makes a small apologetic smile with closed lips. The warm light slides slowly off her face; a soft orange light blinks three times on the right side of her face and is gone. She looks past the camera to the left again, exactly as at the start. Her mouth stays closed the whole time. She never looks into the camera. Audio: near silence. [close line]

Take rule: she has to nearly say yes. If the temptation does not read, the piece is a different joke. The refusal is fond, not contemptuous.

**V-C3a — ride three arrives** (first frame P1, last frame P2) → C3a
> [close-up look line] She is [HER]. She looks past the camera to the left. Suddenly she flinches hard, as if at a loud bang: her shoulders jump and her eyes squeeze shut. She opens one eye, then the other. A weak yellow light flickers on from below and to the left, lighting the underside of her chin and jaw, stuttering on and off, then mostly staying on. She looks to the left at her own eye level and finds nothing there, then lowers her eyes far down and to the left and stares at something small near the ground. Her eyebrows rise. Her eyes follow something rolling along the ground from the left, across to the right, and out of sight. She looks back down to the left. Her mouth stays closed the whole time. She never looks into the camera. Audio: near silence. [close line]

Take rule: the look down has to travel. She checks eye level first, then finds it by her knees.

**V-C3b — the line** (first frame P2) → C3b
> [close-up look line] A weak yellow light from below and to the left flickers on the underside of her chin and jaw. She is [HER]. She is looking far down and to the left. She closes her eyes and breathes out slowly through her nose. She opens her eyes, looks directly into the camera lens, and says quietly and flatly, without smiling: "I have a type." Then she holds the look into the lens without moving for two full seconds; one corner of her mouth lifts very slightly. Audio: her voice, quiet, close and dry; nothing else. [close line]

Take rules: §4. The two-second hold must be in the clip. The first frame she looks into the lens must be the first time in the whole film.

**V-R1 — the reveal** (first frame P4) → R1
> [wide look line] At center stage stands [HER, full figure], facing the audience. Immediately to the left of her is [THE CAR], parked side-on to the audience with its nose pointing to the right. She bends her knees in one small curtsy toward the audience. Then she turns, takes two steps to the door on the near side of the small car, opens it, ducks in head first, and folds herself into the crowded interior, pulling her oversized red shoes in last. She pulls the door shut. Nobody gets out of the car. The audience applauds; a few people raise their hands above their heads to clap. Audio: loud applause and cheering in a small theater, a small tinny car door closing. [close line]

Take rule: she ends inside, door shut, car not yet moving. Fallback if the climb is ugly: the door swings open toward the audience and hides her as she ducks behind it; it shuts and she is inside.

The clip is generated fully lit. The 12 dark frames and the bump are made in assembly (§8).

**V-R2 — the exit** (first frame: the last used frame of V-R1) → R2
> [wide look line] At center stage is [THE CAR], side-on to the audience with its nose pointing to the right, its door closed. The car shudders, puffs grey smoke, and drives slowly to the right across the stage, bouncing slightly, and goes out of sight behind the red curtain at the right side. Nobody gets out of the car. The stage is left empty. The audience applauds. Audio: a sputtering small engine, a rubber bulb horn honking twice, applause. [close line]

**V-R3 — the hubcap** (first frame: the last used frame of V-R2, stage empty) → R3
> [wide look line] The stage is empty. A single chrome hubcap rolls onto the stage from behind the red curtain at the right side, rolls to center stage, slows, wobbles in a tightening circle, and falls flat on the floor. Nothing else moves on the stage. The audience applauds. Audio: applause, a metal disc ringing as it spins down on a wooden floor, laughter. [close line]

Credit note: try V-R2 and V-R3 as one generation first (the exit, then the hubcap). Split them only if the hubcap fails. If Veo cannot roll a hubcap convincingly, composite one over the empty stage: a rendered disc with a contact shadow, or a separately generated hubcap on black. Composite, never merge.

Generation count: 8 Veo clips (7 if the exit and hubcap combine), 5 NBP plates.

---

## 7. Audio design

Everything before the laugh is built from scratch. The picture has no cars; the sound is the cars.

- **The room is a room.** No outdoor ambience at any point: no wind, no crickets, no city. The bed under O–C3 is very low hall air, about −55 LUFS. Every ride sound goes through one short hall reverb (decay about 1.4 s, wet about −18 dB), the same reverb the laugh lives in. It reads as a void the first time and as a theater the second.
- **Direction.** Rides arrive from the left and leave to the right, panned to match the light. The mix must still read in mono on a phone speaker.
- **The line.** Take Veo's performance of L1 and run its audio through ElevenLabs speech-to-speech into a designed voice, so the lips stay in sync: an American woman in her mid-twenties, low, dry, unhurried, slightly tired. Close and nearly dry, with the hall reverb about 6 dB lower than on the effects. Fallback: generate the line as text-to-speech, 6–8 variants, and time-fit the best one to the mouth (four syllables). Never use Veo's own voice.
- **The laugh.** A live room, not a laugh track: sudden, big, a few people half a second late. It starts 0.3 s after the last consonant of the line and plays over her face for a full second before the cut.
- **Applause** begins as the lights bump, peaks as the car exits, and continues through the blackout. It cuts dead on the last frame.
- **No music.** Ride one's bass is a pulse, not a song: synthesize it (a 50 Hz kick at 126 bpm, low-passed at 120 Hz, no pitch movement) so nothing resembles a recording.
- **Levels.** O is close to silence. The horn and the backfire are the loudest transients before the laugh (backfire peak about −3 dBFS). C2 is deliberately quiet after C1. The laugh and applause sit about −16 LUFS short-term. Cap −1 dBTP. No program-wide loudness normalization.

### Sound map (targets; place against the chosen takes)

| Time (s) | Event | ID |
|---|---|---|
| 0.0 | hall air begins, runs to 27.5 | S0 |
| 3.0 | big engine approaches from the left | S1 |
| 4.8 | brake chirp; **blue-white light on**; bass pulse begins (to 8.6) | S1, S2 |
| 5.2–6.6 | long horn | S3 |
| 8.6 | two revs | S4 |
| 9.2 | tire squeal, pass left to right; **red glow**; gust at 9.5 | S4 |
| 10.7 | one cough, far off, very low | S5 |
| 11.0 | quiet hum approaches, stops at 12.0; **warm light on** | S6 |
| 12.4 | window motor, down | S7 |
| 12.9 | polite double tap | S8 |
| 13.4–15.2 | seatbelt chime, three dings | S9 |
| 15.9 | window motor, up | S7 |
| 16.2 | turn signal, four ticks, on the **orange blinks**; hum leaves to the right by 17.3 | S10, S6 |
| 17.9 | backfire; **the flinch** | S11 |
| 18.3 | sputtering engine approaches, stops at 19.8 and idles (to 32.0); **yellow flicker on** | S12 |
| 20.2 | bulb horn, twice | S13 |
| 20.4 | muffled crowd inside the car (to 24.2) | S14 |
| 21.6 | clank; hubcap rolls left to right **on wood**; rings down by 23.2 | S15a |
| 23.5 | **eyes close**; the crowd hushes | — |
| 24.6 | one small bulb honk, alone | S13 |
| 25.2–26.2 | **L1** | — |
| 26.5 | the laugh | S16 |
| 27.5 | **cut to the wide**, dark | — |
| 28.0 | lighting clunk; **lights up**; laugh breaks into applause (to 38.0) | S17, S18 |
| 31.8 | car door shuts | S19 |
| 32.0 | bulb horn twice; car sputters off to the right with one small pop; gone by 34.2 | S13, S20 |
| 35.0 | hubcap rolls on; wobble at 36.0; flat at 36.8; second laugh | S15b, S16 |
| 37.5 | **blackout**; soft clunk | S17 |
| 38.0 | everything cuts | — |

The crowd going quiet at 23.5 and the single small honk at 24.6 are the car waiting for her answer.

### ElevenLabs SFX (3–4 variants each, pick by ear; every prompt ends `No music, no speech.` except S14)

| ID | Prompt | Length |
|---|---|---|
| S0 | The quiet air of a large empty hall, very faint, steady. | 30 s |
| S1 | A large powerful car with a deep rumbling engine approaches quickly, brakes to a stop with a short tire chirp, and idles with a low growl. | 6 s |
| S2 | (synthesized, see above) | 4 s |
| S3 | A deep, loud, two-tone car horn held for one and a half seconds, close. | 1.5 s |
| S4 | A powerful car revs its engine twice, then pulls away fast with squealing tires, passing from left to right. | 3 s |
| S5 | One person coughs once, far away in a large quiet hall. | 1 s |
| S6 | A quiet electric car approaches slowly with a soft whirr and stops gently. A second version: it pulls away slowly. | 3 s each |
| S7 | A car's electric window motor, one short smooth whirr. | 1 s |
| S8 | Two short polite beeps from a small car horn. | 1 s |
| S9 | A soft electronic car seatbelt reminder chime, three slow dings. | 2 s |
| S10 | A car turn signal ticking four times, close. | 2 s |
| S11 | One very loud engine backfire, a sharp bang with a short echo in a large room. | 1 s |
| S12 | A tiny old car with a sputtering, uneven engine like a lawnmower approaches slowly, rattling, stops, and keeps idling unevenly. | 15 s |
| S13 | An old rubber bulb horn squeezed twice, honk honk, close. A second version: squeezed once, softly. | 1 s each |
| S14 | A dozen excited people crammed inside a small closed car, all talking and laughing at once, muffled through glass, a party blower. No clear words, no music. | 5 s |
| S15a | A metal hubcap falls onto a wooden floor with a clank, rolls away across the boards, and spins down with a ringing wobble in the distance. | 2 s |
| S15b | A metal hubcap rolls across a wooden stage floor, wobbles in a tightening spin, and drops flat with a ring. | 2.5 s |
| S16 | An audience of about three hundred people in a small theater bursts into sudden loud laughter, live and natural. A second version: a smaller laugh. | 3 s each |
| S17 | A heavy theatrical lighting switch thrown, one solid electrical clunk. | 0.5 s |
| S18 | An audience of about three hundred people in a small theater applauding and cheering, sustained, with a few whoops. | 12 s |
| S19 | A small tinny car door closing. | 0.5 s |
| S20 | A tiny sputtering car pulls away slowly across a wooden floor with one small backfire pop, fading to the right. | 3 s |

---

## 8. Assembly (Claude Code)

1. **Plates (NBP).** P0, then P1 and P2 (flip-test them), P3, P4.
2. **Veo.** The five close-up clips first; the piece lives or dies there. Then the wide.
3. **Match the close-ups.** Before seaming, match each close-up clip's neutral frames to P1 (color transfer on the face region) so exposure and white do not step between clips.
4. **Seams.** Trim each clip inside its settled head and tail, where she is still and matches the bookend frame. Join at frames 96, 252, 420 and 564 with a 4-frame cross-dissolve. If loose hair ghosts in the dissolve, replace it with a 6-frame optical-flow blend (`minterpolate`) between the two frames. Patch from V-O's spare footage if a tail is short.
5. **If the seams will not hold:** stop trying to hide them and make them deliberate. Step the framing in at each seam (O and C1 at 100%, C2 at 108%, C3 at 116%) as hard cuts, and drop the continuous push. The reveal is then no longer the first cut, only the first change of setup; it still works.
6. **The push.** One continuous ease-in-out scale from 100% to 108% across frames 0–659, centered on the bridge of her nose. If the source is a 16:9 crop or the push visibly softens her eyes, drop it and leave the close-up locked off.
7. **The red glow (C1)**, only if the take lacks it: a soft red gradient on the right third of her face, 10 frames up, 8 frames down, masked to skin and collar.
8. **The dark wide and the bump (R1).** For frames 660–671, multiply the V-R1 footage to about 6% brightness, then restore two feathered regions measured off the first frame: an ellipse around her figure and the floor at her feet (the spotlight pool, 100%), and a small disc on the car's lit headlight (60%). At frame 672 go to the full lit footage over 2 frames. S17 lands on frame 672.
9. **Blackout.** Frame 900 is a hard cut to black, not a fade.
10. **Audio** per §7: hall air → ride one → cough → ride two → ride three → the line → laugh → applause → button → master. Place every event against the picture.
11. **Concat** per §3. Encode H.264 high / CRF 16 / yuv420p / 24 fps, AAC 48 kHz 192 kbps.
12. Keep in one structure in the script: the beat table, the seam frames, the sound map, the push, the dark-wide masks, the safe areas.

---

## 9. QA — on a real phone, in the Shorts player

- No vehicle, wheel, road or second person appears anywhere in the close-up. Frame-step the light sweeps.
- The close-up plays as one take. Watch 0–27.5 s three times looking only at her hair and collar; no pops at 96, 252, 420, 564.
- She looks into the lens exactly once, on the line, and never before.
- Her mouth is closed until the line. No subtitle burned in by Veo.
- C2: the temptation reads. Ask someone who has not seen this document what she thought of the second one.
- C3: the yellow light comes from below; her look travels from eye level down to it; her eyes follow the hubcap in the same direction the sound pans.
- The line is in sync, flat, and audible on a phone speaker over the idle.
- The laugh starts over her face, before the cut.
- R1: the wide is dark for half a second, then the lights come up in-shot with the clunk.
- She gets in by herself, shoes last, and the door shuts before the car moves. Nobody gets out of the car at any point.
- The car leaves to the right. The hubcap comes back from the right and ends flat.
- She does not resemble a real performer or an existing character; the car does not read as an identifiable model; no writing anywhere.
- No outdoor ambience anywhere in the mix. No music.
- Mono check on the phone speaker: the three rides are distinguishable by sound alone.
- Earbuds: the cough is there if you know to listen for it and missable if you do not.
- Her face clears the Shorts UI; so do she and the car in the wide.
- Loop it three times and listen to the seam from applause to silence.
- Runtime at or under 40.0 s.

---

## 10. Publishing

**Title:** RIDE

**Description (draft):**

> Waiting for a ride.
>
> RIDE (2026), 38 seconds. a][ productions.
>
> Made with Google Veo (via Flow), Nano Banana Pro, ElevenLabs (voice and sound effects), Claude (Anthropic) via Claude Code, and ffmpeg.

The description must not give away the stage or the line. Hashtags and the Reels cross-post are the director's call. Thumbnail: her neutral close-up (P1). Never the wide.

---

## 11. Decisions and reasoning

- **The rides are light and sound.** It keeps the close-up unbroken, saves the first sight of a car for the reveal, and makes the tiny car's scale a surprise. It is also cheap: the first 27 seconds is one framing and two anchor plates.
- **She is silent until the line.** Clowns are physical; her eyes do the refusing. It also keeps on-camera speech to four syllables, which is where voice replacement over a close-up is most exposed.
- **Three rides, and the middle one matters most.** Flashy, sensible, wreck. Turning down the sensible one makes the joke about her taste. "Men are clowns" does not work coming from a clown; "I keep picking them" does.
- **"I have a type."** Dry, short, and literal: she is one. Chosen over "I can fix him," which is louder but worn.
- **One take, then one cut.** If the close-up never cuts, the reveal is the first edit in the film and lands as a change of world, not a change of angle.
- **The laugh comes first.** For one second the viewer hears an audience with no explanation. The cut answers a question the sound has already asked.
- **The lights come up in the shot.** The cut lands in the dark so the viewer sees the stage as the void it was, then sees it become a stage.
- **Back of the house, vertical.** The tall frame takes silhouetted heads, stage and proscenium in one image, and keeps her small enough that the climb into the car is forgiving for Veo.
- **Nothing lies.** There is no fake street ambience. The key light is the followspot, the reverb is the hall, the hubcap rolls on wood, and someone coughs once at 10.7 s. A second viewing finds all of it.
- **The car waits for her answer.** The crowd inside hushes and one small honk asks. It is the only moment the wreck is polite.
- **Shoes last.** The one piece of slapstick she is allowed.
- **The hubcap.** It falls off as sound in the close-up and returns as a prop in the wide. The button needs no person on stage.
- **No music.** The rides are the score; the applause is the play-off. A sting would tell the audience it was a joke.
- **Her look.** White-face and a ruff, played as beauty, so the first horn is a surprise. Taken from the director's reference image (2026-12-05), with sleeves added to the outfit; kept clear of every well-known clown design.
- **The title** is Claude's working title: neutral, and it spoils nothing.
- **Prior-art check skipped**, per the standing direction for this project.

---

## 12. Open items

1. **9:16 availability** in Flow for the model in use.
2. **The seams.** Hidden single take, or stepped framing (§8, step 5). Decided on the first assembled pass of O–C3b.
3. **The line.** Speech-to-speech over Veo's performance, or a time-fitted text-to-speech read. Decided on the first takes.
4. **The climb into the car.** Direct, or hidden by the door (§6, V-R1).
5. **The hubcap.** Veo or composite; one generation with the exit or its own.
6. **The cough.** Keep it unless a cold viewer says it tipped the reveal.
7. **The push.** Keep unless it softens her eyes.
8. **The title.** RIDE unless the director prefers another.

Everything else is decided.
