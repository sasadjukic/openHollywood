# Mistral Large 4 story comparison

The reader selected `mistral-large-4:cloud` to compare with Terra on the same three approved Blueprints. The reading question is how much editing each manuscript would need to feel human-written, with particular attention to transitions, scene descriptions and dialogue. The production requests use the established v61 prompts. Reader notes and earlier manuscripts are available only to the coordinator.

## Verified inputs and route

*Perfect Silence* has five scenes. *The Bone Labyrinth* and *The Seamstress* have six each. The three archived approvals, Blueprints, ordered plans, characters and starting Bibles matched the prior comparison. Each Mistral seed has its own production run and profile. All 68 synthetic specialist calls completed in offline copies. The rehearsals used all four production roles and exported all 17 scenes. [Input hashes, run IDs and rehearsal receipts](../../data/diagnostics/mistral-story-comparison-2026-11-30/prepared/verification.json)

On November 30 the local Ollama daemon reported version 0.40.19. The tag `mistral-large-4:cloud` resolves to remote model `mistral-large-4` at `https://ollama.com`, with manifest digest `45a25dbe7227b9a82da1ae76181138b2d7b24a69c21f788c17b40755086887de`. The model advertises 1,048,576 tokens of context and lists thinking as a capability. The daemon did not report its thinking modes or default. The rehearsed wire request sends `think: false`, 104,000 tokens of context and at most 8,000 output tokens. The live guard checks the returned model, token counts and absence of thinking. [Ollama model listing](https://ollama.com/library/mistral-large-4)

## Usage and limits

At $0.70 per million input tokens and $2.10 per million output tokens, the three completed Gemma workloads would cost $0.83 on Mistral and the three DeepSeek workloads would cost $1.36. The midpoint is about 76 attempts, 1.29 million input tokens, 92,112 output tokens and **$1.09** across the three stories. *Perfect Silence* accounts for about $0.37, *The Bone Labyrinth* $0.32 and *The Seamstress* $0.40. These estimates use uncached rates. [Ollama pricing](https://ollama.com/pricing)

The Mistral runner has a separate **$1.61 ceiling**. Each story has at most 40 attempts including retries, 1,000,000 input tokens, 60,000 output tokens and two hours. Each call reserves up to 96,000 input and 8,000 output tokens, worth $0.084. The runner checks the whole batch and the current story before each dispatch. It retains the reservation and stops on unresolved usage.

At preparation time all three seeds remained pending with zero live usage. Automatic approval review blocked the first live launch pending explicit user approval to send the unpublished archived inputs and generated drafts and editorial context to Ollama Cloud for Mistral. The earlier production authorization covered Gemma and DeepSeek. [Comparison runner](../../data/diagnostics/mistral-story-comparison-2026-11-30/trial.py)

## First live attempt

The user approved the Mistral transfer. The first *Perfect Silence* writer request reached `mistral-large-4` and finished with `stop`. Ollama returned a nonempty thinking field despite the explicit `think: false`. The model ID and token counts passed their checks. The thinking check stopped the batch before the application accepted a scene. The transport retained the response hash and usage. It did not save the generated prose. Neither of the other two titles was dispatched. [Request reservation](../../data/diagnostics/mistral-story-comparison-2026-11-30/live/perfect-silence/mistral/call-01/reservation.json) · [Response receipt](../../data/diagnostics/mistral-story-comparison-2026-11-30/live/perfect-silence/mistral/call-01/response.json)

Ollama reported 4,259 input tokens and 1,998 output tokens. At the frozen uncached rates the attempt used **$0.0071771**, leaving **$1.6028229** of the original ceiling. All usage for the one attempt is accounted for. [Batch closure](../../data/diagnostics/mistral-story-comparison-2026-11-30/live/closure.json)

Mistral documents that Large 4 always reasons, even at its lowest supported effort. The effective reasoning level of this Ollama call is unknown. A continuation that permits native reasoning would record that difference, pass only final answer content into the normal validators, and carry the first attempt forward against the same token, attempt and spending limits. [Mistral reasoning modes](https://docs.mistral.ai/inference/conversations/reasoning)

The user approved this continuation. The runner kept the rehearsed request bytes and accepted the model’s native reasoning behavior. It records whether the provider returned thinking, discards that text before application processing, and charges the full provider-reported output count. The original *Perfect Silence* call counts against the same batch and story limits. [Continuation record](../../data/diagnostics/mistral-story-comparison-2026-11-30/live-native/scope.json)
