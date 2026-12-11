---
name: house-style
description: The editorial and finishing preferences this project's work is judged against — cut rhythm, shot selection, delivery conventions, and the corrections that have already been given. Load before assembling, restructuring, or refining any cut so the same note does not have to be given twice.
user-invocable: false
---

# House Style

The craft guides in `docs/guides/` describe editing in general. This file
describes **how this editor wants it done** — the accumulated, specific
corrections that would otherwise have to be repeated every session.

Read it before any edit task. Append to it whenever a correction is given.

## The capture protocol

This file is only worth what gets written into it. When the user corrects an
editorial decision — rejects a cut, changes a shot choice, adjusts a duration,
says "not like that" — do not just fix it. Fix it, then add the rule here.

A useful entry has three parts:

- **The rule**, stated as an instruction, not an observation.
- **Why**, in the user's terms — what it was in service of.
- **The trap**, if there is one: what makes it easy to get wrong.

Write rules that are falsifiable. "Cut on motion" is a rule; "make it feel
dynamic" is not. If a correction is one-off and situational, it does not belong
here — this file is for what generalizes.

When an entry turns out to be wrong or too broad, edit it. A stale rule
confidently followed is worse than no rule.

---

## Pacing and rhythm

<!-- Hold lengths, when to cut early, what "too long" means for this material. -->

_Not yet captured._

## Shot selection

<!-- What earns a place in the cut; what gets dropped even when it's a good shot. -->

_Not yet captured._

## Cut points

<!-- Cut on motion vs on rest, handles, how much air before and after a beat. -->

_Not yet captured._

## Structure and openings

<!-- How a piece starts, what the first frames have to do, how it lands. -->

- Use the canonical Talisman-style CarsBG title card without a vehicle photo:
  brand header, make/model text, clean black/red treatment, then cut straight
  to a clear vehicle exterior. The title must identify the car, but the car
  itself belongs in the next shot. The trap is forcing the vehicle into the
  title card and diluting the established Talisman design.

## Rejected by default

Things not to add unless explicitly asked. Seeded from the rough-cut deliverable
contract in the `resolve-rough-cut` skill, which exists because this work gets
thrown away:

- Titles, captions, and text cards
- Transitions (an assembly is hard cuts)
- Effects and speed ramps
- Music beds
- Grading on a cut that was asked for as an assembly

## Music when explicitly requested

- Use a clean, natural instrumental bed with an intelligible arrangement and
  stable dynamics; avoid electronic/synthwave, glitch, breakbeat, aggressive
  bass, and heavily processed textures. The music must sound clear on ordinary
  phone speakers rather than compete with the car edit. The trap is choosing
  “automotive” electronic music that is technically valid but sonically busy
  or unclear.

## Delivery conventions

<!-- Aspect ratios, timeline naming, versioning, where renders go. -->

- Translate existing marker names and notes directly in Resolve when the user
  asks for marker translation. Preserve each marker's clip/timeline scope,
  frame, colour, duration and custom data; do not delete/recreate markers or
  add voice-over copy or facts. The user needs the translation where their
  collaborator reads it. The trap is returning translations only in chat.
- Keep all normal editorial, audio, title, VFX, and finishing work in the
  user's active timeline. Do not create, duplicate, version, or archive
  timelines as a safety mechanism: the user wants to use Resolve's Undo
  (`Ctrl+Z`) for reversals. Create a new timeline only when the user explicitly
  asks for a separate timeline, version, or variant. The trap is treating
  non-destructive versions as harmless housekeeping; they clutter the project
  and make the user's intended working cut unclear.
- For annotation-only changes, use the granular Resolve marker actions. Use
  `ti_add_marker` for markers that belong to an edited clip segment and reserve
  `timeline_add_marker` for genuinely timeline-wide notes. Avoid compound
  marker mutations that invoke automatic timeline versioning, verify the
  timeline list afterwards, and remove any accidental auto-archive
  immediately. The trap is assuming a marker-only edit cannot create an
  archived timeline.
- When the user asks for presenter-script notes "like the M markers", preserve
  the existing shot-label markers and add the spoken Bulgarian as one-frame
  Yellow **timeline-item markers** at each chosen clip's source-start frame, so
  every note sits at the segment's left edge and moves with that segment. Do not
  put these notes on the timeline ruler and do not create Text+ overlays.
  Prefix each note with `[ЖЪЛТ МАРКЕР — ТЕКСТ ЗА ГЛАС]`, keep the Cyrillic text
  UTF-8 clean, and attach stable custom data so the script pass is independently
  editable. The trap is confusing timeline markers with clip-local markers.
- CarsBG voice-over copy must earn every beat with a concrete, verifiable model
  fact, exact-listing detail, or specific visible observation. Reject generic
  car-ad padding such as "confidence", "premium feeling", "clean design" or
  "sporty character" when an engineering, dimension, equipment, provenance or
  ownership fact is available. Keep a roughly 50-second script near 120–130
  words and make the lines short enough to read naturally across the cuts. The
  trap is filling every segment with a sentence while saying nothing useful.
- When a model platform and the exact listed car have different drivetrain
  descriptions, the spoken copy must name the exact car's configuration only.
  Do not put "rear-wheel-drive platform" and "this car is AWD" into the same
  short voice-over line; although technically compatible, it sounds
  contradictory. Keep optional platform nuance in the written research notes.
  The trap is choosing engineering precision over listener clarity.

---

## Where personal grading taste lives

Colour and look preferences are **not** kept here — this file travels with the
repository. Grading taste lives in the user-level `colorist-assistant` skill and
in persistent memory. Load those for look selection, grade transfer, and the
Resolve API traps around them.

If any entry below would be specific to one person rather than to this project's
work, it belongs in the user-level skill instead, and this file should be
gitignored rather than committed.
