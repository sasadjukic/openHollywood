# Can Terra improve an idea before choosing an ending?

**2026-12-12 · Five blind readings complete.** The producer preferred the first revision of *Paid in Advance*. All four comedies tied. The 15 comparison Blueprints and the additional Western attempt remain paused at human approval. No producer note, example plot, critic report or previous finished Blueprint went into the creative passes. No manuscript was started.

[Findings and reading key](findings.md) · [Terra’s questions, alternatives and selections](editorial-record.md) · [Independent Western](independent-western.md)

## Reading order

| ID | Title | Requested genre | Reader choice |
| --- | --- | --- | --- |
| OH-TP-001 | Paid in Advance | Western suspense | **[One](trio-1/Blueprint-One.md)** · [Two](trio-1/Blueprint-Two.md) · [Three](trio-1/Blueprint-Three.md) · One preferred |
| OH-TP-002 | Opening Night | Broad farce | [One](trio-2/Blueprint-One.md) · [Two](trio-2/Blueprint-Two.md) · [Three](trio-2/Blueprint-Three.md) · Three-way tie |
| OH-TP-003 | The Leaving Present | Dry social comedy | [One](trio-3/Blueprint-One.md) · [Two](trio-3/Blueprint-Two.md) · [Three](trio-3/Blueprint-Three.md) · Three-way tie |
| OH-TP-004 | Two Beginners | Quiet romantic comedy | [One](trio-4/Blueprint-One.md) · [Two](trio-4/Blueprint-Two.md) · [Three](trio-4/Blueprint-Three.md) · Three-way tie |
| OH-TP-005 | The Spare Room | Contemporary comedy, degree of silliness open | [One](trio-5/Blueprint-One.md) · [Two](trio-5/Blueprint-Two.md) · [Three](trio-5/Blueprint-Three.md) · Three-way tie |

Issue one trio at a time. Show each original prompt and all three complete Blueprints in the same format. Record the choice, including ties or none, the size of the difference and the moment that mattered most. For suspense, look for a convincing limit to what someone is willing to risk and a consequence that survives the confrontation. For comedy, look for a funny action, the response it provokes and the payoff. The choice concerns development potential. A reader preference never approves a manuscript run.

The generation order, editorial selections and extra Western attempt stayed private through the five main readings. The coordinator committed to the shuffled positions before generation. Each path occupied each reading position at least once and at most twice. All five impressions matched the issued copy hashes before the reveal.

## Blind impressions

**Paid in Advance · Blueprint One.** The producer loved the premise and One’s opening and expected this version to need the fewest changes. The margin was unspecified. Paying for the funeral shows how firmly Jonah has made up his mind. The producer found his willingness to leave his gun behind in scene 3, *Terms for the Road*, implausible. His brother’s letter in scene 4, *The Sealed Tin*, could change his mind. The story still needs a convincing reason for Jonah to wait until the letter is recovered.

**Opening Night · Three-way tie.** The producer found the premise funny and thought all three Blueprints could become good stories. None had a meaningful advantage. If pressed to choose one to write, the producer would take One, which made them smile. They credited some of that reaction to reading it first. Many of the same moments felt familiar by the time they read Two and Three. Keep this observation about reading order separate from the score.

**The Leaving Present · Three-way tie.** The producer found the versions very similar and the cordial endings disappointing. Leila could have used a speech about June to reveal a workplace tension and turn the lunch upside down. The producer also noticed that strong openings in several stories seemed to lose momentum around scene 3.

**Scene check.** In One, Leila secures a meeting for the following morning in scene 3. When Martin asks her to speak in scene 4, she thanks June for teaching her the work she now wants to do. Two moves the discussion to the office and ends with a scheduled review. In Three, Martin agrees to the promotion in scene 3 and gives the thanks himself in scene 4. The shared shift is toward arranging how the colleagues will work together. Only One puts Leila in charge of the tribute.

**Question for the review after all five readings.** Where does the opening conflict last force someone to make a difficult choice? Compare scene 3 with the surrounding scenes, allowing for differences in story length. Look for cases where a later action makes someone reconsider, including quiet scenes. Trace any loss of tension back to the saved direction and the integrated scene plan. This is a reader hypothesis raised during the test. The original scoring rule stays unchanged.

**Two Beginners · Three-way tie.** The producer understood why Nora and Daniel enrolled and what each hoped to get out of the class in every version. The small differences in the openings and how they reached the ending gave no version a clear advantage. The producer compared the Italian class to sharing a swimming lane in *Slow Lane* and wanted a second subject to sustain their dialogue. This concern is about the eventual writing. No prose was generated for this trial.

**Question for the later writing review.** What can one character say about a subject beyond the shared activity that changes what the other is willing to reveal or do? All three plans give Daniel a lonely homecoming and Nora a classroom she associates with her late mother. Check whether the two experiences shape the same conversation and give each character a reason to respond.

**The Spare Room · Three-way tie.** The producer saw comic potential in all three. Margaret arriving at the door was a surprise, but the offer to pay for the boiler drew little resistance. The producer wanted Nina's pride to matter enough for her to push back against Margaret. The [audit of Nina’s choice](findings.md#what-happened-to-ninas-pride) follows the offer from the character notes through the rejected alternative and the three endings.

## Development and selection

1. Run the alternate planner’s brief, premise, character and world specialists once. Save those exact versions and assemble the starting direction. No integration or critique has happened yet.
2. Give Terra the original prompt and the starting direction. Ask which early invention has narrowed the story. Terra supplies a question, two possible answers, its preferred answer and a revised direction. It can change model-invented details in the brief, encounter, cast, relationships, locations and world rules. The producer’s premise, format, maturity and interactive constraints stay fixed.
3. Ask a separate selector to compare the starting direction and the first challenger in shuffled order. Record what would be lost in each choice and whether the selector would stop. Preserve the incumbent in a tie.
4. Always build the second pass on the first challenger. Ask what the person facing defeat has already risked, what they would still risk, what could credibly stop them and how that choice affects someone else. Terra considers two alternatives and updates all dependent facts. An earned retreat can win. There is no instruction to force violence, a twist or a tragic ending.
5. Compare the second challenger with the retained direction. Record both the choice under a two-pass limit and the choice if the early stopping decision had been binding. Both selector calls see anonymous directions without the proposals’ explanations.
6. For *Paid in Advance* only, give the same resolution question and allowance to a separate call starting from the original direction. Compare it anonymously with the sequential second attempt and keep its separate Blueprint sealed. This checks whether building on the first revision was useful on one premise.
7. Run every direction separately through the same integration and critique stages in isolated SQLite projects. The original reuses the four upstream calls through the executor’s saved versions. Each challenger imports its validated planning artifacts without extra sampling. Check that the exact proposed direction reaches integration. Pause every project at mandatory human approval.

This is an experiment in editorial revision. Terra supplies concise written alternatives and editorial decisions. The harness keeps these outside the blind copies. The comparison cannot isolate sampling variation in the final integration. Trace each reader’s observation back to the saved direction and the scene where it appeared or disappeared.

## Controls and spending

- All live requests use `gpt-6.1-terra` with `reasoning.effort=none`, Standard Fiction, strict structured output, and no temperature, top-p or seed sent to OpenAI. Maturity is a separate future comparison.
- The [frozen protocol](../../../data/diagnostics/terra-two-pass-2026-12-12/protocol.json) records the exact five prompts, project seeds, source hashes and assignment commitment. Its SHA-256 is `b8c9c3aec6afa52fd275cf904351ea1fa33fd3d07902620a5aee2b693525607f`.
- $2.70 total ceiling. The Western has $0.70 including the independent attempt. Each comedy has $0.50. One reservation covers up to 24,000 input and 16,000 output tokens, with a maximum of $0.11 per attempt. No borrowing between premises.
- Plan for 18 calls on the Western and 14 per comedy, 74 total. Allow at most one technical retry per stage within each project and four extra attempts per premise. A missing generation receipt consumes the full reservation as an unknown actual charge. A pending reservation blocks resumption until resolved. A local STOP file in the coordinator root prevents further dispatch.
- [Experiment runner](../../../scripts/terra_two_pass.py) · [Offline integration test](../../../tests/evaluations/test_terra_two_pass.py) · [Previous reasoning comparison](../terra-reasoning-2026-12-12/README.md)

## Generation audit

| Premise | Blueprints at approval | Receipts | Missing receipts | Counted against cap | Cap |
| --- | ---: | ---: | ---: | ---: | ---: |
| Paid in Advance | 4 | 18 | 0 | $0.3114 | $0.70 |
| Opening Night | 3 | 14 | 0 | $0.2299 | $0.50 |
| The Leaving Present | 3 | 14 | 1 | $0.3204 | $0.50 |
| Two Beginners | 3 | 14 | 0 | $0.1963 | $0.50 |
| The Spare Room | 3 | 14 | 0 | $0.2120 | $0.50 |
| **Total** | **16** | **74** | **1** | **$1.2700** | **$2.70** |

The 74 receipts report 383,428 input tokens, 138,692 output tokens and zero reasoning tokens. Their estimated cost was $1.16000460. An HTTP 520 on *The Leaving Present* had no receipt. Its actual charge is unknown. The full $0.11 reservation counts against both caps. The one successful retry used the same inputs and instructions with only the technical failure details added. Token totals exclude the unresolved attempt.

The [local audit](../../../data/diagnostics/terra-two-pass-2026-12-12/audit.json) covers 52 successful specialist calls and 22 editorial calls. It checked the frozen assignments, every revision’s parent, both alternatives and each selection record, the inputs used at integration, the approval state and the first three reading copies. All 69 focused tests passed, along with Ruff, formatting and strict mypy checks.

## Interpretation

The [full comparison](findings.md) traces the five readings back to the original and revised directions, checks the scene 3 observation and compares early stopping with a forced second attempt. The first stopping point preserved the only preferred Blueprint. Forcing pass two displaced it. Keep the revision process experimental.

## Separate maturity comparison

After the blind readings, test the [two fiction modes](../../../open_hollywood_bible/product_contract_and_benchmarks.md#standard-fiction) on matched prompts. Verify which maturity instruction reaches each specialist. Keep the planner, reasoning, prompts, budgets and approval point fixed across each pair. Score how far the character is prepared to go, what changes their mind and which consequences endure. Record the severity of the confrontation separately. A harsher ending can still leave the character’s decision unexplained.
