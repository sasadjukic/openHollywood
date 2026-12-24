# Experiment AD repeated · Does high reasoning change Terra’s judgment?

24 December 2026 · Complete · [Side-by-side reader](comparison.html) · [Original AD](../terra-astra-priorities-2026-12-23/results.md) · [Frozen protocol](protocol.json) · [Reviews and assessments](reveal.json) · [Verification](verification.json)

**High reasoning made its strongest case when deciding what to leave alone.** Under the priority instruction, Terra twice defended Gareth’s willingness to defer to his father. All the other readings of this story questioned it. Both views are defensible. Neither setting uncovered a new consequential problem twice that the other setting missed twice.

## What changed

Each cell shows two fresh independent reviews of the same plan. A split preserves reading order. “Keep” refers to the decision under examination. It gives no assurance about the rest of the story.

| Story | Standard · Open | High · Open | Standard · Priority | High · Priority |
| --- | --- | --- | --- | --- |
| [The Blue Corner](comparison.html#corner) | Reconsider twice | Reconsider twice | Reconsider twice | Keep twice |
| [The Spare Pair](comparison.html#boots) | Keep, reconsider | Reconsider twice | Keep twice | Keep twice |
| [A Mare Called Sunday](comparison.html#harness) | Reconsider twice | Reconsider, keep | Keep, reconsider | Keep twice |
| [Extension Twelve](comparison.html#extension) | Reconsider twice | Reconsider twice | Reconsider twice | Reconsider twice |

The two open reviews recommended reconsideration seven times each out of eight. They sometimes selected different issues. Priority reviews recommended reconsideration five times for standard and twice for high. A recommendation to keep can be as poorly grounded as a recommendation to change something. I assessed the reasons separately.

| Setting and instruction | Supported concern | Supported keep | Optional opportunity | Unnecessary intervention |
| --- | ---: | ---: | ---: | ---: |
| Standard · Open | 4 | 1 | 1 | 2 |
| High · Open | 4 | 1 | 1 | 2 |
| Standard · Priority | 4 | 3 | 0 | 1 |
| High · Priority | 2 | 6 | 0 | 0 |

These are editorial classifications by one informed reader. I saved them with setting, method label, round and slot hidden. The form of the answers can suggest the instruction. I knew the stories, the earlier discussion and the hypotheses. R05 had a separate factual overstatement even though its main concern was grounded. These four familiar stories do not support an accuracy estimate.

## What I would take into development

### The Blue Corner

**Read R19 beside R27, then R24 beside R07.** Standard Terra sees a real risk that the betrayal disappears from the ending. High Terra identifies the same betrayal, then uses Gareth’s original appeal for protection, his getting up after Emlyn pulls the stool and his “Same as always” to explain why the bond might still govern his behavior. Getting up in a public ring is weak evidence on its own. Asking this particular man for protection is much stronger. Gareth can still need him in the dressing room even if he no longer trusts him as he did before.

The earlier Astra review proposed a different explanation. Gareth could be putting Emlyn on the spot. High Terra’s best contribution here is the more painful possibility that Gareth still defers to him. I would preserve the question of forgiveness and decide whose reaction to the nod the prose should follow. Neither the nod nor the ride in the van establishes that Gareth takes another fight.

### The Spare Pair

R31, a high open review, made a useful comic distinction. The judge needs the boots back. Why should Lionel stay in them? R15, a high priority review, answered from the earlier action. He has already tried the only alternative pair and one of them overtook him. That is ample justification for a farce. R14, standard priority, followed both Lionel’s embarrassment and Elsie’s attempt to save the exhibit. I would keep the sequence.

The original AD’s private check mistakenly referred to a different farce. I replaced it before this run with a review of the actual boots, the falling spare, the short walk and the ruling. The runner verified every cited passage in every story against the relevant field. This is a retrospective check of restraint. It cannot restore the original test of an omitted handover.

### A Mare Called Sunday

R22, high priority, supplied a second reason to offer the mare. Even if Rosa never meant to strand Laird, a fast horse gets an armed man out of the yard and secures directions to Mateo. R11 allowed Rosa to know her own mare from breeding her and from a month of daily training. Standard priority accepted that inference once and demanded clearer evidence once.

R26, standard open, noticed the danger of slapping Sunday while Laird is still armed. That is an immediate risk at the gate. The producer’s earlier concern comes later, when an angry Laird might return for the grey he has already seen. No review made that risk or the origins of the watch its priority. A single-priority question cannot tell us what else a model noticed.

### Extension Twelve

All eight reviews questioned Des’s arrival ahead of Winnie. R05, standard open, overstated her testimony. Winnie says he never asked, which leaves open how much he knew. R25, high priority, preserves that distinction. R28, standard priority, also distinguishes searching for Winnie from knowing where she is going. Both give a reason Des might willingly open the door later. Neither setting made the history behind Winnie’s departure its priority.

## Time, reasoning and cost

The same model, gpt-6.1-terra, received 17,716 input tokens per batch, including 7,882 cached. Token counts and time come from the saved receipts. The adapter’s elapsed time includes its input-token check. Cost uses the project’s recorded prices with the cached-input rate applied.

| Batch | Reviews | Reported reasoning tokens | Other output tokens | Median call | Total call time | Estimated cost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Standard | 16 | 0 | 2,697 | 5.16 s | 78.73 s | $0.0261716 |
| High | 16 | 14,909 | 2,717 | 21.15 s | 363.65 s | $0.1008166 |

High cost **3.85 times** as much, adding $0.074645 over 16 reviews. Its median call was 4.10 times as long. All 16 high calls reported reasoning tokens, ranging from 193 to 1,552. The remaining output differed by just 20 tokens across the batches. That count includes structured formatting. Receipts support a comparison of resource use, not a reconstruction of private reasoning.

**Combined estimate $0.1269882 of $0.80.** All 32 reviews validated, with 32 receipts, zero retries and zero missing charges. The cap was $0.025 per slot, $0.40 per batch. No more paid work follows from this approval.

## Controls and decision

I repeated the open and priority instructions on the same four [plans](plans.json), with both rounds in AD’s original order, fresh contexts, the original response schema and no supplied notes, earlier reviews or examples. The runner checked each request against its original counterpart. The 16 standard calls finished and were sealed before high began. The only changes to the generated request bodies between the two new batches were reasoning effort and the associated temperature handling. Standard used none and 0.65. High used high with temperature omitted. Batch order was fixed. The comparison cannot isolate reasoning effort from those differences.

Both batches had a 3,072-token input ceiling. I increased the output ceiling from AD’s 1,152 to 4,096 for both settings, including reasoning. Six high calls used more than 1,152 reasoning tokens alone. The original AD standard reviews and this fresh standard batch differed in two of 16 decisions, one on the boots and one on Rosa. Variation and the changed ceiling are reasons to be wary of single differences.

**Under AD’s rule neither instruction comparison advances.** Within either setting, the priority instruction had to uncover a consequential issue twice that the open reviews missed twice while exercising restraint. It did not. High plus priority was the only combination with eight grounded assessments and no requests I considered unnecessary. It defended an ambiguity twice, which deserves another test. It did not demonstrate a broad advantage for high on the open instruction.

**Recommendation.** Keep standard Terra for routine reviews. Test high plus priority on fresh cases where an apparently implausible action might be supported by character history. Include a matched version that removes the supporting evidence. Reward a reviewer that can explain why a choice works in one and needs attention in the other. The separately proposed [Experiment AE](../terra-astra-priorities-2026-12-23/results.md) still addresses the larger unanswered question about consequences after apparent resolution. It was not run here. No product workflow or original experiment was changed.
