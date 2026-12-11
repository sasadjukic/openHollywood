# Where the conflict enters *Innocence*

Offline Blueprint rehearsal · 2026-12-09 · Step 2

**Mason gives Laramy a note he can no longer reach. The room takes it from him and sings Mason’s name as the murderer.** Mason has spent years wanting to hurt this man. In the instant that counts, he still knows how to help him. That was the turning point in the authored rehearsal. It first appeared when the integrator received both Mason’s habit and the saloon’s custom.

The producer supplied the frame-up, the scarred face, the sheriff’s drinking, the planned meeting, the change in the conversation and the violent finish. The former singing partnership, Ada and the murder ballad are rehearsal inventions. The test used in-process fixture responses and disposable local projects. [Original prompt and experiment plan](../../open_hollywood_bible/alternate_blueprint_plan.md#1-recover-the-original-innocence-prompt)

## Two paths from the same starting point

| Handoff | Archived first *Innocence* offer | Authored alternate rehearsal |
| --- | --- | --- |
| Brief | Added that Mason wanted an acknowledgment and that the bartender would witness it. | Kept the violent finish as a commitment. Left open what Mason still wanted from the sheriff. |
| Premise | Made a witnessed admission the condition for revenge. Chose the shooting, the letter and the county attorney. | Invented a shared past. The two men once sang for supper. Ada, the woman who was later murdered, wrote their best tune. Over a drink Mason hums the first notes. Laramy finds the harmony without looking up. The voice gets through the beard and scars before the face does. |
| Character | Gave the bartender a stake in getting the evidence out. | Mason wants to hear Ada’s words again. The only voice that sounds right beside his belongs to Laramy. When Laramy runs out of breath, Mason has a habit of giving him his next note. Laramy wants the pleasure of sounding like their younger selves again. Each man needs something the other can withhold. |
| World | The confession and letter have a destination in the county. | The saloon serves rail crews. They know a murder ballad set to Ada’s tune, with Mason named as her killer. In this house, the company sings the last line. Mason can start the song. He has good reason to fear who will finish it. This is an invented custom of this particular bar. |
| Integration | Built the scenes around securing and delivering the confession. | Mason picked the supper crowd. He reminds Laramy that they were singing together when Ada died. Laramy draws breath for the verse. Mason gives him the missing note, and the rail hands sing the accusation. Laramy offers to take Mason’s part for him. Mason strikes him while he is still making the offer. |

**Where the story was still open.** After the encounter, the men could recognize each other and still refuse to sing. After the character pass, Mason had a reason to come in and a reason to stay silent. After the world pass, we knew what taking a breath in that room might cost him. None of those artifacts committed either man to the final blow. The first specific ending appears alongside the scene decisions in integration.

Here is how that pause might sound. I wrote this illustration after the checks. The fixture writer never received it.

> Laramy found the high part with his eyes shut. For two bars Mason was pleased.
>
> “You’ve still got it,” he said.
>
> The sheriff opened his eyes. “Mason?”
>
> Down the bar, somebody set his glass aside to sing.
>
> “You know what they put at the end of this one?” Laramy asked him.
>
> “I know what Ada put.”
>
> Laramy drew breath. Mason drew his with him.

This also exposed a weakness in the fixture. Ada has written something that both men value, yet we never hear one line of hers. The public version can make us feel Mason’s humiliation while leaving his loss abstract. In a live reading, I’d want to know what the reader missed when the room took over. I’d keep that observation in the coordinator’s notes so the model can discover an entirely different story from the original prompt.

## Change one fact and watch the second scene

| Input delivered to integration | Middle of the story | Ending chosen for the fixture |
| --- | --- | --- |
| Mason usually supplies the missing note. The room takes the last line. | His oldest kindness gives the room the pitch on which to condemn him. | Laramy offers to sing for him. Mason strikes him mid-offer. |
| Change **only Mason’s habit**. He waits for Laramy to find his own note. | The old partner leaves a silence. The rail hands fill it without help from either man. | Laramy takes Mason’s refusal personally and strikes first. |
| Restore Mason’s habit. Change **only the house custom**. Everyone waits for the singer to finish. | In the quiet, Laramy gives Mason exactly what he came for. He sings Ada’s original line. | Mason thanks him for remembering it, then strikes him. Gratitude and revenge survive the same exchange. |

I compared the actual integration inputs after stripping version identifiers. The character variation changed one value in Mason’s dossier. The setting variation changed one world-rule statement. The original prompt, encounter, relationship, other specialist content, model settings and allowances matched. The alternate replies and outcomes were scripted against those delivered inputs. This demonstrates where a model would get the opportunity to choose. Whether a model takes it remains the question for Step 3. [Cast, encounter and world fixtures](../../tests/fixtures/innocence_encounter.json) · [Local handoff receipts](../../data/diagnostics/innocence-encounter-offline-2026-12-09/handoffs.json)

## What the executable rehearsal verified

- **Clean start.** Both planning paths began with the original prompt fingerprint in a fresh SQLite project, an empty first artifact packet, the original seed and matching creative constraints and budgets. Later packets carried the exact versions created by that project. The control exercised the current v12 contract with fixture content. Separately, the actual historical v10 premise and four-scene first Blueprint loaded successfully from the archive. The historical Blueprint’s content digest was `eb63541551d8459ed43ab4d06318779fc01539a76f66ca06543279056bfd2cf3`.
- **Ending ownership.** The versioned encounter schema rejects arc and ending fields. The alternate integrator received the open encounter and emitted a complete ordinary Story Blueprint. We inspected early prose fields as well, since an assumption, a relationship arc or even a dramatic question can quietly dictate the answer.
- **Prescribed ending.** A separate control appended one instruction that Mason strikes Laramy once and Laramy lives. It held across three routes. In the withheld-note version it also changed who struck: left open, Laramy did. With the instruction, Laramy asks Mason for the note and Mason strikes him. The choice in the middle survived.
- **Approval and retry.** A deliberately invalid beat reference caused exactly one integration retry with the same input versions. Both paths reached approval despite the fixture critic recommending revision. After reopening the durable checkpoint, replaying the same approval left one decision and dispatched zero additional planning calls. All three fixture scene writers received the approved Blueprint version. The second writer’s packet contained the turn and the last writer’s packet contained the ending.

The prototype is confined to tests. In disposable databases it uses the existing premise slot with an explicit `encounter-v1` discriminator and its own planning prompt version. Porting the experiment to a live run would require a versioned runtime route that distinguishes that intermediate from saved ordinary premises. The fixture writer demonstrates delivery of the plan. Literary preference, prose quality and model cost have no measurements in this rehearsal. [Prototype](../../tests/innocence_rehearsal.py) · [Regression checks](../../tests/evaluations/test_innocence_rehearsal.py)

**Verification.** Eight focused checks passed across seven isolated projects, including the current path, three open-outcome alternate cases and three prescribed-ending cases. Initial sandbox runs stalled while Windows asyncio initialized its loopback socket. One evidence capture also needed its parent directory created. The completed fixture run used working local loopback and recorded the test results and immutable input identities. [Focused results](../../data/diagnostics/innocence-encounter-offline-2026-12-09/rehearsal.xml) · [Handoff receipts](../../data/diagnostics/innocence-encounter-offline-2026-12-09/handoffs.json)

All 3,165 Python tests and 58 frontend tests passed. Ruff lint and formatting, strict mypy, frontend formatting, ESLint, TypeScript and the production build also passed. [Verification record](../../data/diagnostics/innocence-encounter-offline-2026-12-09/verification.json)
