# Decision rules

These rules choose the next pass.
Each one names its evidence, so a later build can test it and change it.
The evidence is one long build's ledger of 638 checkpoints: half of its decided passes were reverted, a kept pass that tuned gained under 1 point at the median, and its 25 largest gains, from 3.6 to 30.7 points, each changed the technique.

## The rules

| Question | Rule | Where the method is |
|---|---|---|
| Tune or leap? | Tune while passes are kept. Make a **leap** after two reverted passes on one part with one technique, or at a plateau. | 'Leaps' below |
| Split the part? | Split when the part plateaus and each child covers enough pixels to score. | [parts-and-components.md](parts-and-components.md) > 'The split rule' |
| Model or base model? | Start from a published base model for a standard organic or product form, such as a person, a tree or a car. Build architecture and anything with exact repetition from measurements. | [construction.md](construction.md) > 'Base models' |
| Paint? | Paint one material tile or one component unit of a measured model, never a whole facade or object, and never text or emblems. | [painted-projection.md](painted-projection.md) > 'Scope' |
| Model or ruler? | Fix the ruler first when a measured fact is reverted, or when the score moves on an unchanged model. | [scoring.md](scoring.md) > 'The ruler' |
| Score or eye? | The visual gate decides. | 'When the visual gate overrules the score' below |
| Wait or move? | Move to another part when a queue, a download or a tool blocks this one. | `SKILL.md` > 'Passes' |

## Leaps

A **leap** is a pass that replaces a part's technique or its source instead of tuning its parameters.
It stays one pass, with one cause and the keep rule.

- **Remeasure before you rebuild.** Project the photo through its solved camera onto the part's plane with a metre grid, and read axes, widths and heights from it. One gate's columns stood 0.4 m off their axes after several tuned passes, and one build from measured axes gained 5.9 points of shape.
- **Rebuild the part, do not decorate it,** when its form came from a trace. A front traced from above carried the columns as bumps in a wall; one straight front on the measured line replaced it and gained 4 points.
- **Split a front into its elements,** each with its own measured size and place: each bay between its columns gained 15.9 points on one front, and every window as a detailed module of its type gained 10.6 on another.
- **Give a leap a source the old method lacked.** Five passes that traced a plan again from the same top view lost 1.5 to 15.9 points each, because the new trace had the old trace's fault.
- **Choose the leap from the diagnosis maps,** by the largest loss that the current technique cannot reach.

## When the visual gate overrules the score

- **A gain from a forbidden method is not a gain.** Photos traced onto flat walls gained 7 and 14 points and were rejected on sight as wallpaper. Revert such a pass whatever it scores.
- **A crude model can win on a ruler made from its own source.** Flat cells measured from a city mesh beat modelled architecture where the score views were renders of that mesh. Keep the architecture as a craft exception declared before scoring, and judge it again when the part holds its material and a photo view scores it.
- **A measured fact stays when its loss is inside the noise band.** Record it as a fact pass. A fact that loses more than the band shows a fault in the ruler or in the fact; find which before the next pass.
- **Record the visual verdict at every checkpoint,** as one line: pass or fail, and what the review shots show. In the ledger, 621 of 638 checkpoints held no verdict, so nobody can say how often the score and the eye disagreed.

## Anti-patterns

| Anti-pattern | Why it fails |
|---|---|
| The one-shot: generate, score, discard, generate again | Nothing learned in one try survives into the next. |
| Vibe judgement from one angle | The other angles hold the faults. |
| Tuning a noisy number | A gain inside the noise band is chance, and measured facts get reverted. |
| Tuning past two reverts | The technique has reached its ceiling; a tuned pass gains under 1 point even when it is kept. |
| A pass with two changes | The score cannot say which change it measures. |
| A ruler change inside a pass | The score moves for two reasons at once. |
| A camera solved on the model's own points | It agrees with the model, not with the world. |
| Score views made from the model's own source | A copy of the source wins, and better geometry loses. |
| One shared offset for a group | It cannot fix errors of opposite sign. |
| A guessed colour to fix one side | The light or the exposure is wrong, not the material. |
| Wallpaper: a photo on a flat wall | Its baked light disagrees with the scene, and it casts no shadow. |
| One painted or photographed view over a whole facade or object | It sits misaligned on the building, and it serves one wall only. |
| Invented text or emblems | An image model returns shapes that look like text and say nothing. |
| A job queued on files that still change | The job reads the files when its turn comes, not when it was queued. |
| A new ruler default for every object at once | Each object pays a ruler step, and objects that never needed it lose their history. |

## The ledger

Keep a **method ledger** in every long build: one row per checkpoint, with the method, the result, the score change, the visual verdict, the reason and the evidence path.
Generate the rows from the checkpoints, and write the findings by hand: the methods that worked, the methods that failed, and the gaps.
Change a rule on this page only from a ledger's evidence, and state the evidence beside the rule.
