# Terra plans and writes three short stories

Prepared December 1, 2026. Live dispatch is pending the reader’s approval of the plan and **$5.25 total ceiling**. Three fresh projects are staged in isolated SQLite databases. Provider calls to date for these projects total zero. [Frozen inputs, budgets and usage references](../../data/diagnostics/terra-premise-trio-2026-12-01/prepared/manifest.json)

## Story inputs

Send only the premise below and its ordinary short-fiction constraints into the first planning step. Keep the working titles as project labels. Use standard-fiction maturity, a 2,500–5,000-word target and no factual research. The September comedy retains its original genre field, `fiction`. The new projects use `horror` and `drama` respectively. Terra chooses the cast, setting details, scene count, point of view and ending. Previous drafts, review comments and the reasons for choosing the prompts stay outside model context.

### 1. Perfect Silence

A perpetually over-scheduled young professional tries to achieve "perfect silence" by meticulously curating every aspect of their life, from their social media presence to their dinner plans. The comedy comes from the intense, farcical social anxiety and internal panic that results when their meticulously controlled, minimalist existence is inevitably disrupted by the most mundane, yet utterly absurd, social interaction.

### 2. Between Floors

Two strangers are trapped in a stalled lift. When one tells a lie, a third voice quietly corrects it. After a while, one of the strangers starts lying on purpose.

### 3. The Piano Buyer

A young woman quits music school and takes the bus home without telling her father. She arrives just as he’s showing the family piano to a buyer. He’s selling it to pay for what he thinks will be her next term.

The first premise was copied from `input_state.premise` of the original September Blueprint run `af546246-78d6-4a57-92f8-e9c9fc049a4d`. The two new premises match the paragraphs the reader selected. Neither exact text appeared in the local project archive before staging. [September source manifest](../../data/diagnostics/terra-september-replay-2026-11-29/perfect-silence/case.json)

## Usage estimate

| Stage, all three stories | Expected calls | Input tokens | Output tokens | Estimated cost | Proposed maximum |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pre-production | ~19 | 51,270 | 22,788 | $0.1780 | $0.75 |
| Production | ~80 | 1,501,231 | 81,772 | $2.2854 | $4.50 |
| **Combined** | **~99** | **1,552,501** | **104,560** | **$2.46** | **$5.25** |

The planning estimate uses the mean token counts of five September Gemma Blueprint runs at the same planning prompt and graph versions, repriced for Terra. The production estimate uses the mean of five completed Terra v61 replays of those stories. They include metered retries. Extrapolating the smallest and largest stage workloads to three stories gives a combined **$2.20–$2.86** comparison range. Terra designing its own stories may change the scene count, context size and number of revisions. The range describes the reference workloads, and the ceiling governs dispatch. [Historical planning and production totals](../../data/diagnostics/terra-premise-trio-2026-12-01/prepared/manifest.json)

OpenAI’s published Standard rates per million tokens are $1.00 input, $0.05 cached input and $5.00 output. The estimate conservatively prices every input token at the $1.25 short-retention cache-write rate, matching the project’s reservation policy. The actual charge depends on metered usage and cache treatment. Use the ordinary synchronous OpenAI Responses route, standard service tier and explicit reasoning effort `none`, matching the Terra production references. [OpenAI Terra model and pricing](https://developers.openai.com/api/docs/models/gpt-6.1-terra)

| Per-story limit | Pre-production | Production |
| --- | ---: | ---: |
| Dollars, including retries | $0.25 | $1.50 |
| Attempt limit | 12 | 40 |
| Total input / output tokens | 100,000 / 25,000 | 1,000,000 / 60,000 |
| Per-call input / output tokens | 24,000 / 8,000 | 96,000 / 8,000 |
| Full-call dollar reservation | $0.07 | $0.16 |
| Active time | 1 hour | 2 hours |

## Execution on approval

1. Run the three projects in the order above, taking each from premise through export before starting the next. Check the pending seed hash, model profile and prompt contracts. Use the existing project OpenAI route for `gpt-6.1-terra` on all six planning roles and all four production roles. Pre-production uses prompt v9 and graph 4. Production uses prompt v61, graph 9 and up to two revision cycles per scene. The new project seeds are recorded in the manifest.
2. Treat approval of this plan as the reader’s advance instruction to accept each first valid Blueprint as written. At the ordinary checkpoint, archive the Blueprint the workflow actually offered and its version ID, record the reader’s delegation, and apply the standard approval action to the matching interrupt with no revision instruction. Start drafting from that exact version without asking the reader to open or approve the artifact again. Automatic structural validation and ordinary model retries still apply.
3. Reserve before dispatch, include retries and keep any unresolved dispatch reserved. Enforce the stage limits per story. If a story exhausts its allowance, preserve its work and use the other stories’ own allowances for their runs. Pause further spending if a provider failure leaves accounting ambiguous. Capture the returned model, stage usage, any failure and all first drafts, reviews and accepted versions.
4. Deliver clean manuscripts first. Record original and approved Blueprint versions, usage by stage and final prose length separately. Verify each manuscript against the ordered accepted scene versions. Prepare a blind pair of the new *Perfect Silence* and Terra’s earlier production on Gemma’s Blueprint, with the key separate. The other two stories are standalone reads.

## Offline verification

All three clean seeds contained a single pending Blueprint run and zero generated artifacts, model invocations or human decisions. Disposable copies exercised the ten specialist routes, the real Blueprint checkpoint, approval of the exact offered version, production budget configuration, and final Markdown export. Synthetic responses supplied the creative content for the rehearsal. Each rendered request used Terra, strict structured output, standard tier and reasoning effort `none`. Live model acceptance and story lengths will be observable during the approved run. [Preparation and rehearsal](../../data/diagnostics/terra-premise-trio-2026-12-01/prepare.py) · [Rehearsal receipts](../../data/diagnostics/terra-premise-trio-2026-12-01/prepared/manifest.json)
