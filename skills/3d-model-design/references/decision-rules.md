# Decision rules

These rules choose the next pass.
Each one names its evidence, so a later build can test it and change it.
The evidence is one long build's ledger of 664 checkpoints: half of its decided passes were reverted, a kept pass that tuned gained under 1 point at the median, and its 25 largest gains, from 3.6 to 30.7 points, each changed the technique.

## The rules

| Question | Rule | Where the method is |
|---|---|---|
| Can the ruler see it? | Name the measure the pass will move, and check that the ruler has it and can resolve it. When it cannot, a ruler step comes first. | 'What the ruler can see' below |
| Tune or leap? | Tune while passes are kept. Make a **leap** after two reverted passes on one part with one technique, or at a plateau. | 'Leaps' below |
| Split the part? | Split when the part plateaus and each child covers enough pixels to score. | [parts-and-components.md](parts-and-components.md) > 'The split rule' |
| Model or base model? | Start from a published base model for a standard organic or product form, such as a person, a tree or a car, when it passes the three checks. Build architecture and anything with exact repetition from measurements. | [construction.md](construction.md) > 'Base models' |
| Paint? | Paint one material tile or one component unit of a measured model, never a whole facade or object, and never text or emblems. | [painted-projection.md](painted-projection.md) > 'Scope' |
| Model or ruler? | Fix the ruler first when a measured fact is reverted, or when the score moves on an unchanged model. After a revert with a guessed cause, test that cause alone with a ruler step. | [scoring.md](scoring.md) > 'The ruler' |
| Score or eye? | The visual gate decides, and the user decides when the gate passes and a view falls. | 'When the visual gate overrules the score' below |
| Wait or move? | Move to another part when a queue, a download or a tool blocks this one. | `SKILL.md` > 'Passes' |

## What the ruler can see

A pass scored on a ruler that cannot see its change is unmeasured, whatever number comes back.
Before a pass, check each of these, and take a ruler step first where one fails:

- **The measure exists.** A ruler that scores shape only cannot see a colour or a variety pass.
- **The render keeps the change.** A score render that flattens textures to one colour gives a material pass nothing.
- **The part is large enough.** A correct skyline on a small part moved the whole object by 0.05; give the part its own part ruler first.
- **The camera is finer than the detail.** Where a photo's camera stood 5 to 8 px off, correct measured detail scored as extra edges and lowered lines. Re-solve the camera before a detail pass.
- **The view stands where the viewer stands.** A near level of trees, built to be seen from below, was scored from the air and from a far side view, which cannot see limbs.
- **The mask matches the object's openness.** A mask that fills an open structure's outline rewards boxes: a boat rebuilt from its photo's profiles passed the gate and lost 6 points of shape.
- **Every photo view has its own fitted light.** Views with no stored light rendered the mid tones at 90 against the photos' 144, and every material pass on them tuned against the wrong brightness.
- **The detail is larger than a pixel at the reference's distance.** Steps of 1.5 mm in a paving were invisible at the photos' distance, and the pass lost a check view.
- **A night pass has a night ruler,** as `night-readiness.md` says, before it is built.
- **A weather pass has a weather ruler,** as `weather.md` says, before it is built.
- **A ruler exists.** A model with no ruler takes one gate-only pass as a draft, judged on a before-and-after sheet. It gets its references and its ruler before the next pass.

When the measure will not move by design, declare that before scoring, and the pass is judged on the visual gate alone.

## Leaps

A **leap** is a pass that replaces a part's technique or its source instead of tuning its parameters.
It stays one pass, with one cause and the keep rule.

- **Remeasure before you rebuild.** Project the photo through its solved camera onto the part's plane with a metre grid, and read axes, widths and heights from it. One gate's columns stood 0.4 m off their axes after several tuned passes, and one build from measured axes gained 5.9 points of shape.
- **Rebuild the part, do not decorate it,** when its form came from a trace. A front traced from above carried the columns as bumps in a wall; one straight front on the measured line replaced it and gained 4 points.
- **Split a front into its elements,** each with its own measured size and place: each bay between its columns gained 15.9 points on one front, and every window as a detailed module of its type gained 10.6 on another.
- **Give a leap a source the old method lacked.** Five passes that traced a plan again from the same top view lost 1.5 to 15.9 points each, because the new trace had the old trace's fault.
- **Choose the leap from the diagnosis maps,** by the largest loss that the current technique cannot reach.
- **Give a leap one cause per job.** In one batch of reports, 11 of 15 single-cause passes were kept, and all 7 jobs that bundled or stacked causes were reverted. On two neighbouring gates, one builder lost 0.29 with four changes in one job and gained 1.47 with one.
- **Give a job one cause per region and measure.** Several fixes may share one render job when their regions do not overlap and each is judged on its own region: three fixes in one job gave two kept and one reverted, where one score for the bundle would have hidden the reverted one.
- **Split a pass by member or by place,** such as one species or one station per result, so the one that passes is kept when another fails.
- **Score geometry before colour, in separate passes.** One leap carried a shape gain of 2.19 that was reverted twice together with its colour loss. When the first half is reverted, rebase the second on the kept model before it is scored.
- **Take a material's structure before its colour.** A library material's own colour is not the object's: three buildings turned grey when library stone replaced their measured colour, while the joints and grain alone raised lines by 6.8.
- **Prove a method on one unit before a whole-scene job:** one lamp before a night pass on a world, one side view before a weld on a whole car, one species at render scale before a library.
- **Build a leap on the kept model only.** Score a doubtful fact alone first, because a leap built on an unscored fact inherits that fact's loss.
- **Derive coupled facts together from one source.** A corrected height alone exposed a wrong position and was reverted; position, height, roof form and pitch taken together from one mesh gained 9.9 with no view down.
- **Treat a leap proven on one member of a family as a hypothesis for the others.** Find what carried it, and test that at render scale first. A crown method gained 22 points on a pine and lost on a linden, because the linden's leaves were thinner than a pixel.
- **State the gain you expect on the part's own mask before scoring,** and record the plan beside the result.
- **Call a technique spent after its third revert,** and keep its measurements in the facts.

## When the visual gate overrules the score

- **A gain from a forbidden method is not a gain.** Photos traced onto flat walls gained 7 and 14 points and were rejected on sight as wallpaper. Revert such a pass whatever it scores.
- **A crude model can win on a ruler made from its own source.** Flat cells measured from a city mesh beat modelled architecture where the score views were renders of that mesh. Keep the architecture as a craft exception declared before scoring, and judge it again when the part holds its material and a photo view scores it.
- **A measured fact stays when its loss is inside the noise band.** Record it as a fact pass. A fact that loses more than the band shows a fault in the ruler or in the fact; find which before the next pass.
- **Keep a pass with a flat score and a clear visual gain,** when the notes declared before scoring that the score would not move. Three such passes, at +0.00 to +0.17, each passed the gate.
- **Look for the ruler's fault first when the gate passes and a view falls beyond its band.** In four such passes the cause was the ruler each time: a colour measure that punished a measured stone, views rendered from an outgrown mesh, a measure that saw one of three changes, and a filled mask on an open structure. Show the fault on evidence the pass did not use, fix it as a ruler step, and rescore.
- **When a bug fix lowers a shape score, look first for geometry that filled a neighbour's part of the mask.** That gain was the bug. Glass that hung past the ends of its walls had widened a row's silhouette into its attached neighbours, which the masks held; fixing the widths lost 0.15 and 1.55 while every opening came to stand inside its wall at eye level.
- **Report, do not decide, when no ruler fault is found.** Revert by the rule, show close before-and-after crops, and let the user decide.
- **Record a verdict that overrules the rule where the checkpoint is read:** in its `notes.md` and in the checkpoint index, with who gave it, and that a later verdict may overrule it. One front was kept at +0.14 on the orchestrator's verdict where the rule said revert; a builder reading only the index would revert it again.
- **A budget breach is not a question for the eye.** A pass over the frame budget is not kept on a visual verdict: split the costly feature from the look, so the part inside the budget lands.
- **A source that the model has outgrown loses its authority.** When a part was traced from a mesh and is rebuilt from measurements, the views rendered from that mesh fall a little while the photos rise: ten such views fell 0.16 to 0.78 in shape where the photos rose 2.5 to 3.7. Let photo views outrank those views for that part, as a declared ruler step, and name before scoring the views that will fall.
- **Check a materials loss for missing geometry before a colour pass.** One front rebuilt on its true stepped plan raised materials by 2.9 with no material change, through its shadows alone, while 7 of 8 colour and material leaps were reverted.
- **Do not tune colour to a colour-class measure.** A flat colour beat detailed parts on that measure three times, and a measured near-neutral stone lowered it while the model looked closer. The fault is the measure's; fix it as a ruler step.
- **Record the visual verdict at every checkpoint,** as one line: pass or fail, and what the review shots show. In the ledger, 621 of 638 checkpoints held no verdict, so nobody can say how often the score and the eye disagreed.

## Anti-patterns

| Anti-pattern | Why it fails |
|---|---|
| The one-shot: generate, score, discard, generate again | Nothing learned in one try survives into the next. |
| Vibe judgement from one angle | The other angles hold the faults. |
| Tuning a noisy number | A gain inside the noise band is chance, and measured facts get reverted. |
| Tuning past two reverts | The technique has reached its ceiling; a tuned pass gains under 1 point even when it is kept. |
| A pass with two changes | The score cannot say which change it measures. |
| A leap built on a reverted pass | Its gain stands on a losing base. |
| A pass kept with no score while a ruler exists | Nothing says what it gained over the last checkpoint. |
| A base model of a sister or a namesake | It loses on shape however good it looks. |
| A family of models that shares no kit | A fault cured on one member comes back on the next. |
| A ruler change inside a pass | The score moves for two reasons at once. |
| A camera solved on the model's own points | It agrees with the model, not with the world. |
| A mask traced from the model's own projection | It moves with the model, so it cannot judge a placement. |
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
