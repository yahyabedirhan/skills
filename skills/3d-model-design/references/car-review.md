# Car review

A car is judged by eye on a fixed set of shots, beside its photos and beside the bar car.

## The review set

Render all of it in one render job, at the same size and exposure for every car:

| Group | Shots |
|---|---|
| Closed | Front three-quarter, rear three-quarter, side, and front, each from eye level at about 1.5 m. |
| Open | Front three-quarter, rear three-quarter and side, with every door, the bonnet and the boot at their open angles. |
| Close | The grille, a headlamp, a tail lamp and a wheel. |
| In its world | The car where it is used, by day and by night, once it is delivered. |

- **Stand the cameras back for a long vehicle** by its length over a car's 4.4 m, and aim them at its middle height, as `render_review.py`'s `--long` and `--target-z` do.
- **Check a new camera's first frame before the full job,** with a fast preview. A camera inside a part, or facing a wall, wastes the job.
- **Queue the job from a snapshot of its inputs** when the files must keep changing.

## The street scene

- **Light the car with an HDRI of a real street,** as the only light and the backdrop, so paint, glass and chrome mirror a street. Take a free one, such as a CC0 street from Poly Haven, and record it; use the same one for every car of a fleet.
- **Project the HDRI's lower half onto the ground** from its capture height, about 1.6 m when its page gives none, and scale the ground's albedo by the sky's measured light, so the car's shadow falls on real asphalt.
- **Lay plain asphalt under a long vehicle** when its near ground runs past the street's clear ground, as `--plain-ground` does: the projection then smears the street's kerbs and cars under it.
- **Let the far ground take the projected street's mean colour,** or it reads as a grey wall.
- **Project onto a dome whose wall stands where the street's objects stand.** On a flat ground, everything that stands, such as parked cars, smears along it.
- **Set the exposure from the sky's light,** so white paint lands just under white.
- **Path-trace the review shots,** denoised. A rasterised preview is for checks only, because it mirrors nothing.

## The sheets

Save four sheets in each checkpoint:

- **The review sheet:** the closed and open shots in one fixed layout.
- **The close sheet:** the close views.
- **The side-by-side:** each closed shot beside the reference photo of the same view, matched by eye. A solved camera is needed only when the car is scored.
- **The beside-the-bar sheet:** this car, `<bar-car>` and this car's photo in three columns, one row per closed view.

Add a **before-and-after** sheet for each pass, cropped to the region the pass changed.
Save them in the checkpoint's folder as `review-sheet.jpg`, `close-sheet.jpg`, `side-by-side.jpg`, `beside-the-bar.jpg` and `before-after.jpg`, beside `notes.md`.

## The verdict

Write one verdict per review:

| Word | Meaning |
|---|---|
| pass | Every line of the bar holds. |
| near | It reads as a photographed car of this model; a short list of faults remains. |
| mid | It reads as this car, with faults a person sees at once. |
| far | It does not read as a photographed car: a blob, shards or no parts. |

- **List every fault by region,** such as "rear quarter: dented paint", so each becomes one pass.
- **Have a fresh agent judge the sheets,** with the photos and the bar's nine lines and no build history. The builder sees what it meant to build.
- **Look at each image yourself before you write about it.** A fix that is built and not rendered is a hypothesis, and the notes say so.
- **Report to the user with the beside-the-bar sheet** when the verdict reaches near, and at pass. The user's verdict is final.

## Scoring and its limits

A score is optional for a car.
Use one for proportions, and to catch a pass that moves the shape.

- **Solve each photo's camera from named hard points,** not from silhouettes: the hubs, the rim's top and bottom, the plate's corners, lamp tips, badge, windscreen corners and roof corners. A car's symmetry defeats feature matching, which pairs the left side with the right.
- **Constrain the solve with published facts:** the wheelbase, the tracks, the plate's size and mirror symmetry. Give each photo high points as well as low ones, or the height is weakly held: one visual hull came out 16 cm too low.
- **Check that the background differs between the front and the rear photos** before you trust structure from motion on a dealer's set. A dealer turns the car between shots, so the cameras fit the house behind it.
- **Freeze the cameras,** and never refit them to the model. Cameras refitted to a blob reward the blob.
- **Solve the cameras again after a base swap,** as a ruler step, before the new base is scored. Cameras fitted on the old model's silhouettes favour the old model: two real bases scored 2.7 and 4.0 points of shape below the carved solids they replaced, and looked far better.
- **Score lines and materials as two thirds of the total,** against edges in traced corridors (the glass line, lamps, grille, arches, shut lines) and sampled regions (paint, glass, dark trim, bright trim). A blob has neither, so it cannot win.
- **Check the camera conversion into the renderer** before a measure reads a render: render the model's silhouette there and compare it with the scorer's.
- **Never tune the model to raise a score.** When the score and the eye disagree, find the ruler's fault, as `decision-rules.md` says, and report.
