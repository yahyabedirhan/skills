# References and cameras

A reference is only useful for scoring when you know the camera that took it.
Collect enough references to see every side, solve each one's camera, and record both in the reference manifest.

## Sources

Go down this list, and stop when every side of the subject that is in scope is covered:

1. **Viewers you can drive:** Google Earth's 3D view and Google Maps' satellite and 3D views for buildings and places, Sketchfab and other web viewers for reference models. A drivable viewer gives any angle, a known up direction and often orthographic views.
2. **Official and architectural material:** the architect's and engineers' project pages, plans, sections and elevations. A drawing with a scale bar is the best source of dimensions.
3. **Open photo archives:** Wikimedia Commons categories, Mapillary street-level images, and sites that document the subject, such as stadium or vehicle databases.
4. **Social media and video:** recent photos and video frames, for the current state of a subject that changes, such as signage or seats.
5. **Web search** for facts: dimensions, counts, materials and dates, each with its source.

Capture public pages only, with the user's browser when a page needs it.
A page that asks for a sign-in or a consent is a step for the user: ask the user to open it, and never accept it for them.
A source an agent cannot fetch, such as a free download that needs a browser or a busy shared folder, is a request to the user: record it, ask in the next session with the user, and work on another source meanwhile.
Use the newest references for a subject that changes, and record the date of each, because a model mixing two eras matches neither.

## The reference set

One reference image is never enough. Before any modelling pass, a subject needs at least 10 high-quality photos of its exact version, such as one model year and trim of a car:

- every side, and the three-quarters between them
- a high view that shows the top
- close-ups of its parts, such as lamps, wheels and fittings
- its moving parts opened, where it has them, such as doors, hatches and covers

Give each photo a solved camera and a role, score or check, in the manifest.
A photo of another version is a fact reference at most, because versions of one product differ in exactly the parts a pass works on.

## Reference quality

Rate each candidate before it costs any work, because a weak reference costs a camera solve, a mask and every pass scored on it.

- **Check that a viewer is truly 3D** before you plan views on it. A draped photo on terrain shows roofs but no facades, and a day of capture planning once rested on one.
- **Look at the thumbnails before a bulk download,** and keep only shots where the subject fills the frame. Galleries of tours, events and the empty subject beat galleries of action: one bulk download of 208 match photos gave almost nothing, about 1 usable frame in 30.
- **Date every reference from its original file.** Read the EXIF of the original through the archive's API, because resized copies lose it, and times guessed from shading were hours wrong. Trust EXIF over a gallery's date.
- **Test the EXIF clock's time zone against the photo,** such as the sun's direction or the brightness of two faces, because cameras often record UTC as local time.
- **Model one period only.** Signage, paint and seats change within a few years, so drop references from another period even when they are sharper.
- **Take the layout of things that move from one dated photo,** such as parked cars or moored boats, and use views of other dates only for what stays. A layout scored against two dates matches neither, and the keep rule then judges the movement, not the model.
- **Test what a reference shows, not what its name says:** check what stands behind and around the subject, its GPS and countable features such as its bays, because a misnamed photo can show a neighbouring subject or another face. A GPS fix, though weak for a pose, tells which face a photo looks at: two close photos filed under one entrance stood on another front, 6 m from the camera solved there.
- **Read the edges of a crop** before you trust what a reference lacks. A detail removed because a close-up ended just before it is a loss no score sees.
- **Treat a mesh viewer's colours as a style layer.** Water, vegetation and roof colours in 3D map viewers are often painted, so take colours from dated photos.
- **Distrust map outlines and coarse elevation models at the metre scale.** Map outlines were 4 to 7 m off, and a 30 m surface model minus a bare-earth model correlated at 0.19 with real building heights. Use them as seeds, then measure from solved references.

## Capture

- **Orthographic captures:** when a viewer offers an orthographic camera, capture front, side, rear and top with the same scale. Measure the scale in pixels per metre from a known length, and record it.
- **Fixed perspective cameras:** for diagonals and corners, set the viewer's camera numerically when it allows, such as through the URL or a script, so the capture is repeatable.
- **Plain conditions:** capture with the viewer's plain light, a plain background and its interface hidden, at a fixed window size, because every difference that is not the subject costs score points that no pass can earn back.
- **Video frames:** pick sharp frames, record the timestamp, and treat each frame as a photo.
- **Interior views:** for a subject whose inside is in scope, capture views from where a person stands, such as seats in a stadium or the driver's seat in a car.

## The reference manifest

Keep one file, such as `references/manifest.json`, with one entry per reference:

```json
{
  "id": "ge-ne-45",
  "file": "references/ge-ne-45.png",
  "source": "Google Earth 3D, https://earth.google.com/...",
  "captured": "2026-11-25",
  "shows": "north-east corner from 45 degrees above",
  "role": "score",
  "camera": { "kind": "perspective", "position": [0, 0, 0], "target": [0, 0, 0], "up": [0, 0, 1], "fov_deg": 35, "solved_by": "pnp, 8 points, 1.2 px error" }
}
```

`role` is `score`, `check` or `fact`: a fact reference gives a dimension or a detail but is never compared pixel by pixel.

## The reference quality bar

A score view or check view must meet a bar, because a poor reference moves the score by its own fault and not by the model's.
Check each view against four parts of the bar before it joins the scorecard:

- **Resolution:** the image's short side is 720 px or more. A smaller image blurs the edges that the lines measure reads.
- **Date:** the manifest records when the image shows the subject: an EXIF date, or a bound such as "before 2023-09-28" for a city mesh. A view with no date can show another state of the subject.
- **Period:** the date lies in the subject's period, the state that the model shows, such as the stadium after its renaming. A bound date before the period may stay in a view that scores shape only, when the shape did not change.
- **Camera error:** the solved camera misses by no more than the lines measure's edge tolerance, 3 px, for a view that scores lines, and by no more than 1 % of the short side for a shape-only view. Read the error from an independent check, such as the offsets of placed elements, before the solve's own residual. A residual over fewer than six points does not count: a fit through four points nearly meets each of them, and the South-West photo of one building gave 1.08 px over four points and 5.37 px over its windows.

A **texture-only** view is exempt from the camera part: it scores the texture measure alone, which needs the camera only for the metres per pixel and for a render of the same surface, so a pose within decimetres is enough.
Solve it on a few sharp features with known world points, let the focal length go free from the EXIF start, and keep a second photo taken from the same place on that camera's centre.
A view that misses the bar for a known reason records the reason in its manifest entry as `bar_exception`.
A view whose camera misses the lines tolerance after every refit can still score shape and materials: drop only its lines, because removing the whole view loses a sample the other measures need.
Otherwise, re-solve its camera, find a better image, or make it a fact reference.
Record each view's verdict at every checkpoint, so a weak score view is visible next to the score it moves.

## Solving a camera

Solve the camera of every score view and check view.

- **Orthographic captures:** the camera is the capture's direction, its scale in pixels per metre and the pixel of one known point. Check it by rendering a box of known size from it.
- **Photos with known points:** mark six or more points whose 3D positions you know, such as the corners of a pitch, the base and top of a tower, or the ends of a wall, and solve the pose and focal length with OpenCV's `solvePnP` and `calibrateCamera`, or with fSpy and its Blender importer from vanishing lines. A large known rectangle on the ground, such as a pitch or a car park, makes the solve strong.
- **Check the solve:** render the blockout from the solved camera and overlay its outline on the reference. An error over a few pixels at known points means a wrong point or a wrong dimension; fix it before scoring, because every later score inherits the error.
- **Re-solve only from points measured apart from the model,** such as surveyed points, a point cloud or published dimensions. A camera fitted on the model's own silhouettes favours that model: two real base models scored 2.7 and 4.0 points of shape below the carved solids whose silhouettes had set the cameras. Solve the cameras again, as a ruler step, when a model is replaced.

### Solving well

A low reprojection error proves only that the points agree with each other, so constrain the solve until a wrong camera cannot fit.

- **Spread the points over the whole subject, near and far.** Points close together drew a model 3 times too large. Far points fix the direction but not the range: cameras solved on them alone stood 14 to 64 m off.
- **Use physical priors:** a handheld photo at about 1.6 m eye height, a deck or a window at a known height, and one shared position for photos taken seconds apart. Bound every angle to a physical range. Without priors, cameras landed under the ground.
- **Treat a phone's GPS tag as a weak prior at most.** One photo's GPS lay 44 to 46 m from every camera its points allowed, because a fix beside buildings and water can be tens of metres off.
- **Treat a viewer's URL camera as a first guess.** Street-level panoramas needed about 6 m of position and 6 to 8 degrees of tilt beyond their URL values. Solve them on plan lines, with one offset for all frames of one panorama, and capture a second frame that sees a corner, because one square-on frame leaves the position loose.
- **Fit one offset per source, not one free pose per view,** when several captures come from one viewer or one map. Free refits reached sub-pixel errors on cameras that were wrong.
- **Sweep the focal length when EXIF is missing or the frame is cropped,** and keep the best fit. A free-focal solve diverged to a 628 px median error where a sweep found 4 px. A crop changes the effective focal length, and a perspective-corrected photo moves the principal point hundreds of pixels off centre.
- **Solve on lines when the reference is too soft for points:** fit the model's skyline to the photo's sky edge, and pin roll with vertical lines and depth with a ground line. A skyline alone leaves the depth layers loose.
- **Confirm which face a symmetric subject shows,** with the sun, GPS, text or the ground, because a mirrored camera fits a silhouette just as well.
- **Ray-cast from each solved camera before scoring,** and check that the camera stands in free space. One solved camera stood inside a solid stand.
- **Keep a camera's fitted features out of its tests.** A camera solved on a feature cannot measure that feature's position, and two cameras that share a fitted point do not confirm each other. Hold some elements out of each solve to measure placement.
- **Test a camera on points measured apart from the model,** such as a symmetric form in a point cloud: rectify the photo onto the form's plane and compare its axes. Cameras solved on the model's own elements fitted them to 1 to 4 px and stood 1.3 to 3.1 m off, because such a camera agrees with the model, not with the world.
- **Test a frontal camera at a second depth,** such as columns against the pilasters behind them, or on a far symmetric form off its solve plane. A camera solved on one plane fitted its anchors to a pixel and drew everything off that plane 8 % wrong, and another stood 45 m off.
- **Check a photo's time against its own shadows.** An EXIF time carries no time zone, and an offset tag can be false. One photo's sun stood at 11:31, not the tagged 08:31; the corrected light raised materials by 7.5 on an unchanged model.
- **Read a reference at native resolution before you trust an earlier reading of it.** A handoff called a parapet's balusters real, and a crop showed a carved parapet.
- **Count collinear points as one constraint.** A row of points on one line fixes no pose, however many they are. Register the photo to a rectified frontal photo of the same plane to get points all over the plane.
- **Solve a street photo from its own straight lines:** three families of line segments give the vanishing points, and the EXIF focal length turns two of them into the rotation. Solve each vanishing point on every second segment and measure how far the others miss it.
- **Take the scale from one known length on a known plane,** then test it with things the solve did not use.
- **Check what a reference shows from its camera's place in the plan,** not from its name. A photo named for one front showed another building's front.
- **Overlay known geometry and the mask on the photo before you blame the camera,** because a wrong mask or a misread point looks the same as a wrong solve.
- **Clear the line of sight in a point-cloud render:** leave out mesh points between a street camera and the subject, such as a tree crown overhead, because they fill the render and look like a wrong camera.
- **Place objects near the camera by fitting their projected silhouettes to their outlines,** and cross-check with a view from above. A ray near the camera crosses a height plane at a grazing angle, so back-projection at one height leaves depth loose: five boats side by side fell on one spot.
- **Type a far object's ground or water line on a 3x zoom,** because every height counts from that line: a line typed 20 px high on a boat 230 m off moved every deck by about 1 m.

## Facts

Record each dimension, count and material with its source in the brief or a `facts.md` file.
When two sources disagree, record both and say which the model uses and why.
When no source states a fact, measure it from a solved reference and mark it measured, so a later reader knows how certain it is.
When no source states a fact and no reference can measure it, mark it as a Gap and write the stand-in value the model uses.
Read the base of every stated dimension before you use it, because a height can count from a roof or a podium and not from the ground.
Read a small part's size with ticks projected from the solved camera on an enlarged crop: height ticks every metre along the part's axis and width marks at its foot turn a crop into a measured drawing. One part read as 2.6 m wide on an orthophoto measured 3.8 m this way.
Prefer photo ticks to a city mesh for anything under about 3 m, because the mesh smears a thin part into its neighbours: a mesh profile made a tower's base 3.7 m wide where the photos showed 2.8 m, and set its bands 0.5 to 0.9 m too low.
Take a size from several scales in a photo, such as fittings, windows and the camera's range, and keep their spread as a known error: one vessel's scales gave 40 to 66 m, and the model took the median.
