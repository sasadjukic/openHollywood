# Innocence · first Blueprint comparison

[Blueprint One](Blueprint-One.md) · [Blueprint Two](Blueprint-Two.md)

Which story would you rather read, and what moment made the difference? Choose One, Two, a tie, or “couldn’t judge.” After recording your first impression, consider what each man’s choice costs the other and what the saloon or the office of sheriff makes possible.

## Conditions and result

Both projects started from the original *Innocence* text, recovered byte for byte. Each received the original project constraints and seed, the same six Terra roles, matched sampling settings for each role and the same technical retry allowance. The Responses API omits the project seed from generation requests. The first reviewable version in each project reached the ordinary human approval checkpoint. Both projects are still waiting there.

The reading order was randomized before generation. Each copy presents the original prompt, logline, central conflict, relationships, scene plans and proposed ending, followed by the supporting Blueprint material. Story text comes from the saved version. The presentation resolves internal references to their display names. Critic reports and the reading key are held separately.

| Pair total | Result |
| --- | ---: |
| Pre-run estimate | $0.14 |
| Approved ceiling | $0.40, split $0.20 per path |
| Completed generations | 12 |
| Input tokens | 42,261 |
| Output tokens | 13,235 |
| Cached input tokens reported | 0 |
| Conservative usage-based cost | $0.11900125 |
| First offers / human approvals / manuscripts | 2 / 0 / 0 |

The cost uses the experiment’s conservative allowances of $1.25 per million uncached input tokens and $5 per million output tokens. Billing may be lower. Each path used one completed generation per role.

One integration request encountered an HTTP 400 during input-token counting. The provider rejected a description beside a schema reference. Moving that description onto the referenced definition preserved its wording and output requirements. The token counter accepted the equivalent schema, and the workflow resumed from the saved character and world artifacts. This interruption preceded generation. The journal shows six generation receipts per project.

The coordinator verified every dispatched request against its archived digest, checked the original prompt and the absence of producer notes, and matched incoming artifact contents to their saved versions. The integration checks confirmed that the control received a premise with an ending and the alternate received an unresolved encounter plus character and setting contributions. Both published offers validated as complete Story Blueprints. The local experiment directory holds the route key, version IDs, exact request bodies, checkpoint databases and receipts.

## Blind reading · 2026-12-10

The producer chose **Blueprint Two** before the routes were revealed. It felt closer to the requested period revenge story. The producer specifically cited Kansas and The Cottonwood Saloon and expected Two to need fewer notes and changes before production. The reading concerned the overall plan and its setting. The producer did not single out a scene or approve a version for drafting.

<details>
<summary>Route reveal and trace of the story choices</summary>

| Reading copy | Planning path | First offered version |
| --- | --- | --- |
| One | Current planner, v12 | `ee8e166e-784d-4b48-ad8a-bdcee5bcaabf` |
| Two | Alternate encounter planner, pilot v1 | `56fbdc1e-7937-4415-9407-d5970de8e83c` |

In Two, the brief left the precise place, year and outcome open. The premise architect chose **Kansas in 1898** and gave Mason a signed account that could reach a newspaper by morning. Its encounter ended with Mason facing a choice between shooting and trying to extract a confession. The world builder named **The Cottonwood Saloon**. It also gave the out-of-town paper a practical role. Laramy can intimidate people in his own town, but his badge cannot guarantee control over what another town prints.

The character architect then wrote into both men’s arcs that Laramy reaches for his gun and Mason shoots him. That choice had already been made in the cast material when the integrator received it. The integrated Blueprint made Laramy’s death and the cost of Mason’s decision explicit. Mason loses the chance to hear a confession. Ada can report what she witnessed in the saloon, and the fate of Mason’s written accusation stays open.

In One, the premise architect had already chosen the deputy’s letter, Laramy’s confession, the wounding of the murdered woman’s sister Ruth, and Mason’s surrender to the circuit judge. Ruth pays a personal price for bringing the truth out. By the time the character and world specialists entered, that reckoning was already the ending.

</details>

## Character planner refinement

On 2026-12-10 the producer chose to refine the alternate path. The frozen candidate is **`encounter-pilot-v2`**. The blind reading above evaluated v1.

The character planner now supplies `choice_under_pressure` for every character and relationship. For a person, it describes what they want, what could sway them and what they could lose. For a relationship, it describes what one can ask, offer or withhold and what a response could cost the other. The instruction also covers outcomes implied in stakes and histories. A producer-specified ending stays fixed, with room for choices along the way. The integrator receives the planner’s words verbatim in the ordinary arc fields alongside the world specialist’s contributions. It owns the final turn and ending.

In the offline rehearsal, Mason usually helps Laramy find his note. Changing the relationship alone made that kindness feel like an order. The fixture integrator had Mason wait, and a different man struck first. When the producer specified who must strike and who must survive, the same silence led to that prescribed ending. These authored variations verify the handoff. Free-text descriptions can still imply a verdict, so the first fresh reading should also trace where the decisive act entered the plan.

The [opt-in planner](../../../scripts/alternate_blueprint_pilot.py) exposes `refined_encounter_planner()` for an isolated first-offer run. The frozen module’s SHA-256 is `298ee2742a94f7304062ea08be3575aeeee56fb31e2a470413f442ab1f4bb085`. The six v1 role definitions matched their archive. The v2 cast role carries the creative change. V2 also incorporates the strict-schema compatibility correction documented above.

All 15 [focused rehearsal checks](../../../tests/evaluations/test_innocence_rehearsal.py) passed within the 157 affected Python regression tests. The 58 frontend tests, lint, formatting, type checks and production build passed. Verification used local fixtures and incurred $0 in model charges. [Regression results](../../../data/diagnostics/character-planner-refinement-2026-12-10/verified.xml)

**Step 3 is complete.** This familiar pair stays outside the fresh-premise preference totals.
