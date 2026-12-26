# Backrooms entities | What the player can trust

**V0.1: keep the offices lonely and the Service Halls dangerous in one
specific place.** The [scope lock](../../AGENTS.md) and [entity seed](../../data/seed/entities.seed.json)
give us one original threat, the Flicker Stalker. The creatures below are
references, not a spawn list.

## Three different premises

- **Original, 2019.** The [anonymous May 12 reply](https://bibbase.org/network/publication/anonymous-22662718)
  suggests that a distant presence may have heard you first. It gives us
  neither a named monster nor a numbered level. The uncertainty matters.
- **Wikidot, later and [multi-canon](https://backrooms-wiki.wikidot.com/faq).**
  [Level 0](https://backrooms-wiki.wikidot.com/level-0) separates even people
  who entered together. Reports of shapes do not establish a resident species.
  [Level 1](https://backrooms-wiki.wikidot.com/level-1) supports settlements
  and predators. Hunts intensify during lighting failures, but lit halls
  are not guaranteed safe. Its side corridors are comparatively sheltered;
  our named Flicker Corridor is a deliberate local exception.
- **Kane Pixels, separate screen continuity.** [Found Footage](https://www.youtube.com/watch?v=H4dGpz6cnHo)
  turns an empty yellow interior into a pursuit. In [Pitfalls](https://www.youtube.com/watch?v=0XwlWXtpaCM)
  an apparent call for help draws an isolated explorer toward danger. The
  voice precedes reliable identification. That does not establish a Wikidot
  Skin-Stealer, a Hound or a biological origin for the pursuer.

## Six Wikidot comparisons

All six appear in the [Level 1 common entity table](https://backrooms-wiki.wikidot.com/level-1).
The middle column summarizes that fiction; the last is design judgment only.

| Entity | Tell and response in the source | Where it fits and where it fails |
| --- | --- | --- |
| [Duller, 6](https://backrooms-wiki.wikidot.com/entity-6) | Rustling at a partition can precede a reach from the other hall. Move away from the shared wall. | Parallel L1 aisles. A visible Duller often flees; not another pursuit enemy. Never imply that the Stalker can reach through concrete. |
| [Clump, 5](https://backrooms-wiki.wikidot.com/entity-5) | A rush of many footfalls may be one creature. Withdraw quietly rather than investigating. | A blind L1 junction. Best sound reference; a crowd cue near the station would be indistinguishable from friendly traffic. |
| [Hound, 8](https://backrooms-wiki.wikidot.com/entity-8) | Growling: stay unseen. If confronted by the low, four-limbed figure, eye contact buys only a moment. | Open L1 bays with a retreat route. The entry mentions footage resembling L0, not confirmation of a resident population. |
| [Smiler, 3](https://backrooms-wiki.wikidot.com/entity-3) | Eyes and teeth reflect in darkness. Extinguish carried light, maintain eye contact and back away slowly. | The profile favors dark L2/L3 spaces. Unfair without controllable light; not a rule for L1 flickers. |
| [Nguithr'xurh, 16](https://backrooms-wiki.wikidot.com/entity-16) | Suspended web balls mark a trap. Detour around their footprint; the creature rarely needs to chase. | L1 high bays with a visible bypass, never a mandatory exit. Wikidot flags this entry as outdated. |
| [Skin-Stealer, 10](https://backrooms-wiki.wikidot.com/entity-10) | Borrowed speech can fail to answer a question. Withdraw calmly. Silence alone proves nothing. | A remote L1 distress call, not a loyalty test. Never invite attacks on protected crew or squadmates. |

## Our Stalker

**Current editor behavior.** [Level 0's four office layers](../technical/THRESHOLD.md)
use environmental hazards, not four monster tiers. The [session](../../Content/Python/ld_expedition.py)
updates the hunter during deployment near Flicker Corridor. The
[threat model](../../scripts/expedition_threat.py) raises acquisition from 12 m
to 18 m for the last 1.5 s of a 6 s cycle. Pursuit retains 18 m when light
returns. Leaving 1.6 m reach during the separate 1.25 s warning cancels the
strike. Low sanity can produce an uncertain message, not a second actor.

The [combat adapter](../../Content/Python/ld_expedition_combat.py) ducks the hum
and plays a flicker cue. Strike warnings use a separate `cry` clip, but the
[gunshot table's Scream result](../../data/seed/noise_responses.seed.json)
can play that same clip without a strike.
A field pistol hit interrupts for 1.5 s, not a kill. An `EntityApproach`
gunshot roll draws investigation to the shot position. Ordinary footstep audio
is not a hearing trigger. Scanner clues in the [design brief](../design/FIRST_ENTITY.md)
are not a demonstrated counter here.

**Presentation proposals only:**

1. At the first bend, frame the [existing narrow mint slit and uneven hands](../../scripts/model_stalker.py)
   against a pale pillar. Let the player see the patrol cross a gap before
   committing. Keep the exit visible; no borrowed face, voice or silhouette.
2. Give distant gunshot responses a different sound. Reserve the cry and
   visible strike warning for one decision: move out of reach now. A hum drop
   means wider detection, not imminent contact. Never fake either cue in the offices.
3. Check the encounter without a pistol, then muted. At 15 m from the creature
   inside its corridor, compare fresh detection in steady light versus flicker.
   Confirm that restoring light alone does not end pursuit and that stepping
   clear during windup works without guessing from sound.
