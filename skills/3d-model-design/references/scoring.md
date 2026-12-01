# Scoring

The score says how close the model is to its references, from views whose cameras are solved, as numbers from 0 to 100.
It exists so that every pass is judged by the same ruler and progress is measured, not felt.

## The views

- **Score views:** the solved references the score compares against. Cover the subject's main sides, the top, and the diagonals and corners, because a model can match the sides and still be wrong at the corners. For a subject with an inside in scope, add interior views.
- **Check views:** at least two solved references the score never uses, such as a low diagonal and a close-up. Score them at every checkpoint but never tune on them; when a pass raises the score views and lowers a check view, the pass overfits.
- **Weights:** weight every view equally unless the brief says one matters more, such as the drone view of a stadium.

## The comparison render

Render the model from each solved camera at the reference's pixel size, so the two images align pixel for pixel.
Render under light like the reference's: a viewer capture under even, unshadowed light with dark reflections; a daylight photo under a sun at the photo's direction.
A fair render matters more than any measure, because a lighting difference moves every surface across the class thresholds below.
Keep the score render separate from the realistic render the user sees in check views and the journal.
Measure what a new light term changes before you make it the default, and keep it only where it closes a measured gap. A ground bounce proposed for faces that rendered 2.4 to 3.6 times too dark changed one subject's pixels by under 3 %, because its modelled paving already bounced light, and cost another 7.6 and 16.5 lines points by filling the shadow lines under its cornices.

## The measures

For each view, compute three measures:

- **Shape:** the intersection over union of the two silhouettes. It is robust across styles and lighting, and it is the first measure to raise.
- **Materials:** sort every pixel inside both silhouettes into material classes, such as paint, glass, dark plastic, metal and light, by fixed colour rules applied to both images. The measure is the mean intersection over union of the classes present in the reference. For photos whose colours vary with light, use a part segmentation instead, such as SAM 2 masks for roof, stands, facade and ground, and compare part by part.
- **Lines:** the edges of both images, such as Canny edges inside the silhouettes, and the F-score of edges that agree within a few pixels. It rewards panel lines, window frames and part outlines in the right places.
  Before you model a fine detail for this measure, check that the reference's own detail makes edges: take a row profile across it and compare its step with the edge detector's threshold. Ashlar joints that dipped 7 % in a photo stayed under Canny's threshold, so modelled joints could only add false edges; deep carving, which casts shadow, does make edges.

The view's score is the mean of the three; the overall score is the mean over views.
A semantic similarity, such as the cosine of DINOv2 features, can break ties between two passes with near-equal scores, but it is never the gate, because it rewards looking similar in kind, not being right.

Score each reference against itself once: every measure must return 100. Anything less means the classifier or the mask is broken.

### The texture measure

Materials blur away the grain, and lines need a camera within a few pixels, so neither sees joints, grain or weathering in a close photo whose camera solves only to decimetres.
Add a fourth measure, **texture**, for such views:

- **Compare statistics, not pixels.** Sample patches of a fixed size in metres inside each image's own silhouette, and compare the radially averaged power spectrum, the relative contrast and its gradient histogram, and the joint spacing and orientation from the autocorrelation. None of these needs the two images to align.
- **Leave colour out of it.** Divide each patch by its own mean luminance before every statistic, and group patches by each image's own luminance rank, not by colour classes. A first version on colour classes read a darker wall as better texture.
- **Use the camera for the scale only:** the metres per pixel at the subject, read where the camera ray meets the object's volume. A 10 % error changes only the patch size.
- **Score it on a denoised render of the model as built.** A score render that reduces textures to flat classes hides every grain and joint, and an undenoised render's speckle reads as joints.
- **Prove it before use.** The reference against itself scores 100; moved by 8 to 24 px it keeps above 90; blurred, tinted or re-exposed it must fall only for the blur; a flat wall, clean or speckled, must score as no texture.
- **Keep it off by default,** and turn it on per view as a ruler step. Report it beside the overall until its noise band is measured: on the denoised render, five renders gave a band of 0.13 to 0.14 points, ten times tighter than on the undenoised score render.
- **Read it only where the grain is resolved,** as 'Close views for surfaces' below says. At 5 to 30 cm a pixel, a library stone moved texture by about 1 point either way. At 2.6 cm a pixel the same stone raised its view by about 10 points.

Plan a colour pass from what each region of a view shows, not from the pooled mix of every view: moving nine garments toward the pooled colours raised one view by 4.2 and dropped another by 6.0.
Weight each class by its share of the reference, so a large wall counts more than a small lamp.
Average only the measures a view uses, and leave an unused measure empty rather than zero.

## The ruler

The **ruler** is everything that turns a model into a score apart from the model itself: the views, the measures each view scores, each view's solved camera, its score light (sun, sky, exposure and white balance), its masks and seeds, and the albedo mode.
The ruler never moves with the model, because a score from a moved ruler cannot be compared with the one before it.

- **Freeze the ruler before the passes.** Never derive the light or a mask from a fact the passes test.
- **Record the ruler's identity in every checkpoint,** with a digest per view of its camera, light and masks, so a score from another ruler is never compared by mistake.
- **A ruler step.** A checkpoint whose ruler differs from its baseline's, on an unchanged model, is a ruler step: keep it as the new baseline, and report its change without judging it. A light refit, a mask fix, a new view or a re-solved camera is a ruler step. The keep rule would otherwise read the score's movement as a pass and revert it. Write a new camera into the manifest only with its ruler step.
- **Never both.** A checkpoint that changes the ruler and the model together cannot tell either change apart from the other. Score the baseline's model on the new ruler first, then the pass against it.
- **Trace a mask from the photo's own edges,** not from the model's projection, because a mask that moves with the model cannot judge a placement.
- **Show a ruler fault on a photo the pass did not use, before the rescore,** when a ruler step follows a revert. A ruler changed after the result and kept for the result is a choice by the result.
- **Split a pass that covers several places by place,** so the place that passes the visual gate is kept when the others fail.
- **Mask what stands in front of the subject.** A view from a city mesh can treat a neighbour's roof in front of the subject as background, so a right model loses points there. When a check view falls, read its silhouette overlay first; if the loss lies behind an occluder, add an ignore polygon for it as a ruler step, then score the pass again.
- **Prove a light or parameter sweep deterministic:** put a throwaway setting first and repeat the reference setting last. Equal scores at both ends show that no setting leaks into the next. Verify the sweep's inputs in the same run: one sweep ran without its material library after a file format changed. A check that finds a feature by its pixels must report how many pixels it found, because a flat image matched every setting.
- **Change a ruler default per object, not for all at once.** An object that gains painted or image textures switches its score render to keep them, as a ruler step at that pass, with a fresh noise band; scores before and after the switch are not compared. A render that flattens textures to one colour gives paint nothing, and a render that keeps them can reward a photo on a flat wall, so hold the score views out of the painting.
- **Hash everything a score reads when you reuse renders,** the masks too, not only what the render reads.
- **Calibrate the ruler with shifted copies of each reference,** such as 2, 4 and 8 px shifts. A small subject lost 12 points at 8 px where a large one lost 5, so set targets per object, not one target for all.
- **Have an independent agent rescore from the written method** once the ruler is frozen. One such rescore found 3 faults in a ruler that its author trusted.

## The noise band

Measure each object's noise before its first keep decision: render the same model five times, varying the seed and the scene order, and take each view's and each total's standard deviation.
A change smaller than two times the noise is within noise.
Without a band, any fall reads as a loss, so make no keep decision on a view without one: two good passes were reverted for a fall of 0.08 on a view added after the band was measured.
Measure the band again when the albedo mode changes or a view is added.

- **Judge a pass by the band of the change, not the band of one score.** Two versions scored on the same references share the references' sampling and the seeds, which cancel in their difference. Score both versions in one run, bootstrap their difference with shared indices, and keep when the change exceeds that paired band. One figure ruler had a band of 12.87 for a score, and a paired band of 4.27 for a change of every figure and 0.30 for a change of two.
- **Split a paired band by measure before you choose what a ruler judges.** A measure that rests on a few samples cannot judge a pass until more samples are typed: on 36 people, stature and shoulder width had paired bands near 14 points, silhouette 8 and colour 2.8.
- **Pool the samples of every view when a measure is a statistic over samples,** not over views, and normalise each view's values by its own median first, so each view's calibration error cancels before pooling.
- **Score an animated surface at several moments,** such as water or flags, and measure its band over them: one sea's band was 5.6 points, most of it from whitecaps in the closest view. A viewer that draws only on change can skip a repeated camera pose, so nudge the camera by a millimetre per capture to draw a new moment.
- **Measure a seeded layout's band over several seeds,** such as a crowd or scattered vegetation, and keep a zone's seed when its outline changes. Renaming one zone redrew its people and lost 6.91 points to the reshuffle alone.
GPU renders differ on a few pixels between runs, so allow a small share of pixels to differ, or render the score on the CPU.
A pass that changes the score by exactly 0.00 never reached the comparison: check that the build read the changed input, and never edit inputs while a checkpoint waits in a queue.
A pass that gains far more than its change explains may have rendered something broken: a missing texture renders magenta with no error, and a texture measure read the magenta as +26 points. Check that every texture loads before you score a copied model. Compare each render's mean colour with its baseline's before you score it.

## Close views for surfaces

A measure sees a material only where the material is larger than a pixel and the render carries it.
Stone joints, grain and weathering live at centimetres, and far views see walls at decimetres a pixel, so a surface pass moves a far ruler only inside its noise: one stone library moved a far score by −0.02.

- **Add close views as a ruler step** before the surface passes: photos at a few centimetres a pixel, with cameras solved on measured points on the surface itself, such as placed windows and columns. A camera solved on a coarse city mesh cannot be closer than the mesh's cells allow.
- **Keep the far views as the guard,** and read a far ruler's revert and a close ruler's gain together. A weathering pass lost 1.03 on a far ruler and was reverted, yet gained clearly on a close view, where the photo's dark recesses show.
- **Score grain and joints with the texture measure** above, on a render that carries them.

## The keep rule

Write the keep rule before the pass is scored, because a rule chosen after the score is a choice by the result.

- **The usual rule:** keep the pass when the overall score rises by more than the noise band and no check view falls by more than its band.
- **The fact rule:** keep a pass that sets a measured fact when no view loses more than its noise band. Declare it as a fact pass before scoring.
- **The craft exception:** keep a sourced craft detail that the score views cannot resolve, such as joints below the views' pixel size, when it costs at most a small amount fixed in advance, such as 0.2 overall, and no check view falls by more than the same amount. Declare the exception in the pass's notes before scoring.
- **Store each verdict as data:** the scores, the baseline, the ruler's identity, the rule used and the time. Never rescore a checkpoint in place, so the history stays a true record.
- **Stop tuning when every try loses the same check view,** because the passes then fit the score views at the check view's cost.

## Diagnosis maps

After every score, write the images that show where points were lost, because they find the next pass in minutes:

- **Silhouette overlay:** reference-only pixels in one colour, model-only pixels in another.
- **Class confusion:** a table of reference class against model class, and a map of each class's misses and extras.
- **Edge map:** reference edges the model misses, and model edges the reference lacks.
- **Rendered values per class:** the model's median luminance and saturation inside each reference class, which shows a material sitting on the wrong side of a class threshold.

## Checks without a render

A full render can wait an hour in a shared queue, so check a pass in a minute before it joins the queue:

- **Score shape without a render.** A silhouette needs no light: project the model's triangles with each view's solved camera and fill them. One such check lay within 0.3 points of the ruler on photos and within 2.3 points on mesh views, always on the same side, and would have caught two passes lost to shape after a full render.
- **Match the proxy's coverage to the render's for thin geometry.** A proxy that fills every triangle read a crown's porosity as 0.05 where the render gave 0.15, so it hid leaves thinner than a pixel.
- **Relight the last score render per material before a colour pass.** One such check showed that measured colours would gain nothing, so the render was not spent.
- **Print a text map of the first material each view's rays hit,** to check a build's parts and looks.
- **Settle by measurement a loss you can declare in advance,** such as a hull length against the reference's, and keep the render job.
- **Check a new mask's median on open surface before a render;** an occlusion mask's must be near 1.
- **Draw the model flat-shaded from each photo's camera,** on the photo's own pixels, so a misplaced block or a part built in the wrong frame shows at once.

## The ceiling

At a plateau, compute what the current approach can reach at best: score the approach's ideal input, such as the traced material maps or a perfect silhouette, against the reference.
Where the ceiling is low, the approach itself limits the score; change the technique or accept the limit and tell the user.
A measure can have a low ceiling for a view's height alone: the texture of real chop averages out from a drone at 1.4 km, so read such a view against its ceiling, or take it from photos at the same height as the view.
Where the ceiling is high but the score is low, the rendering or the geometry loses the points; the diagnosis maps show where.

## The craft checklist

The score measures closeness; the craft checklist measures detail.
Study the quality benchmark and list the details it shows for its subject, translated to yours: for a stadium, individual seats, aisle stairs, railings, roof structure, floodlights, screens, pitch markings and facade columns.
At each checkpoint, count each detail present or missing, and put the benchmark and the model side by side in the same kind of view.
Report the checklist as present out of listed, beside the score.

## The visual gate

A silhouette score rewards a smooth blob in the right outline: a car blockout with fins at the arches, no wheels and stepped glass scored shape 94.93.
So never call a model good, seal it as a delivery or place it in a world on its score alone.

- **Write the gate for the subject's class before the passes,** as checks a person can see: for a car, round wheels in the arches, flush glass, clean surfaces, and lamps and grille as geometry.
- **Shoot review shots from fixed angles** at every checkpoint, and pass every check of the gate on them before a seal.
- **Add lines and close views to the ruler before you trust shape,** because shape alone cannot see the details the gate names.

## Targets and stopping

Set targets from the quality level in the brief. A hero model, for example, aims for shape 95 or more and overall 80 or more on its score views.
Stop raising the score when every target is met, or at a plateau after diagnosis shows the remaining loss is structural.
Report honestly: the score, the ceiling, the check views and the craft checklist together, with the limits named.
