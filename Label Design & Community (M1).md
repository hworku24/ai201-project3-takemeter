# Milestone 1 — Community & Label Design (working notes)

> These are working notes for Milestone 1. They feed directly into `planning.md` (Milestone 2).
> The example posts below are **illustrative**, written to capture the exact discourse patterns
> found on r/soccer. Real, collected examples come in Milestone 3.

## Community: r/soccer

r/soccer is one of the largest football (soccer) communities online (~5M members), and it produces
an enormous volume of text every day — pre-match threads, live match threads, post-match tactical
threads, transfer rumor discussion, and general debate. The discourse spans the full quality range:
detailed tactical breakdowns sit right next to one-line emotional outbursts and confident, evidence-free
hot takes. This range is exactly what makes it a good classification target — the labels below have to
discriminate genuinely different *kinds* of posting that all coexist in the same threads.

Crucially, the analysis vs. hot-take vs. reaction distinction is something r/soccer regulars *already
police implicitly*: comments like "source: trust me bro," "where's the actual analysis," or "ratio'd
hot take" show the community itself treats these as recognizable categories. The labels are grounded in
how people there actually talk about take quality, not imposed from outside.

## Labels (3)

### analysis
**Definition:** The post makes a structured argument about football, backed by specific and verifiable
evidence — a tactical observation, a sequence of match events, a positional/system point, or a real
statistic used as part of the reasoning (not decoration).

Clear examples:
1. "Arsenal's buildup kept stalling because Rice dropped into the back line, which emptied the
   half-spaces and let City press the center-backs without any risk. Once Arteta pushed him higher
   after the hour mark, the xG flipped — Arsenal generated almost nothing in open play before that
   change."
2. "United keep conceding from the same channel: on transitions both fullbacks tuck inside, so the far
   post is unmarked. Three of the last five goals against them came from a cross into exactly that
   spot — it's a structural problem, not bad luck."

Uncertain case (see edge-case rule below):
- "Bruno is so overrated, he turns the ball over constantly and his pass completion is only like 75%."
  — has a number in it, but the number is decorative.

### hot_take
**Definition:** A bold, confident opinion or claim stated without genuine supporting evidence — the
post asserts a position rather than arguing for it. The claim may even be correct, but no real
reasoning is offered.

Clear examples:
1. "Haaland is massively overrated. Take him out of this City side and he's a mid-table striker."
2. "Vinicius is the best player in the world right now and it's not even close."

Uncertain case:
- "Pep overthinks every Champions League knockout and it costs them every year." — bold claim with a
  gesture at a pattern but no specific evidence.

### reaction
**Definition:** An immediate emotional response to a specific moment or event — a goal, a result, a red
card — expressing a feeling in the moment with little or no argument or claim about football beyond the
emotion itself.

Clear examples:
1. "WHAT A GOAL. I'm actually shaking. GET IN!!!"
2. "95th minute again. I'm completely done with this club, I can't keep doing this."

Uncertain case:
- "Absolute disgrace of a performance, sack him now." — emotional outburst, but it also contains an
  implied opinion/claim (the manager should be sacked).

## Hardest anticipated edge case + decision rule

**The "one-stat hot take."** The single hardest boundary is **analysis vs. hot_take** when a bold
opinion has a number or fact dropped into it to *sound* credible — e.g.,
"Bruno is overrated, his pass completion is only 75%." It cites a stat (looks like analysis) but is
framed as an accusation and the stat is cherry-picked decoration (looks like hot_take).

**Decision rule:** If you mentally strip the opinion framing and the post still contains *specific,
verifiable evidence that genuinely supports the claim through reasoning*, label it **analysis**. If the
evidence is vague, cherry-picked, or decorative — present only to make an assertion sound credible
rather than to reason toward it — label it **hot_take**. The Bruno post is hot_take: one isolated,
context-free percentage attached to an accusatory claim is decoration, not an argument.

**Secondary edge (reaction vs. hot_take):** A short emotional line that also contains a claim
("disgrace, sack him now"). Rule: if the post's core is an *opinion/claim about football* (player is
overrated, manager should go, team is better), it's hot_take even if emotionally charged; if the core
is purely *expressing a feeling about a moment* with no real claim, it's reaction.

## Mutual-exclusivity check

With the decision rules above, a randomly chosen post can be assigned to exactly one label in the large
majority of cases. The two genuine overlaps (one-stat hot take; emotional-claim) are both resolved by an
explicit, one-sentence rule, which is the requirement. No catch-all "other" bucket is needed.

## 2–3 sentence summary (for planning.md)

r/soccer is a ~5M-member football community whose discourse, especially in match and post-match threads,
ranges from rigorous tactical breakdowns to evidence-free hot takes to raw emotional reactions — often
in the same thread. TakeMeter classifies a post as **analysis** (a claim argued with specific,
verifiable evidence), **hot_take** (a bold claim asserted without real evidence), or **reaction** (an
in-the-moment emotional response with little to no argument). These distinctions matter to the community
because regulars already judge takes on exactly this axis, so a classifier that captures it is measuring
something the community itself recognizes as discourse quality.
