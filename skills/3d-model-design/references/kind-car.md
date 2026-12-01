# Kind: car

Build one real car that reads as a photograph of that exact car, closed and open and close up, and, when the brief asks, in its world and drivable in a game.
This file holds what a car adds to the core framework in `SKILL.md`: its stages, a checklist per stage, its bar, its sources and its faults.

Two failures recur.
The first is the **carved blob**: a body fitted to silhouettes until the shape score is high.
It scores above 94 and looks 3D-printed, with no wheels in its arches and no panel gaps.
A real **base model**, improved, beats it in one pass.
The second is the **wrong car**: a fine model of another generation, facelift or trim.
No look pass hides a wrong bumper, so settle the car's identity before anything is downloaded.

The **visual gate** is the judge.
A score reports proportions and regressions, and it never decides that a car is good.
Where this file and the core framework disagree, this file decides for a car; 'What a car changes in the core' lists each point.

## Parameters

- `<bar-car>`: a finished car that the user accepted as the quality bar, with its review shots. It is the Brief's quality benchmark for a car. When none: this car is the first, so line 8 of 'The bar' is left out, the beside-the-bar sheet has two columns, the car and its photo, and the car becomes `<bar-car>` when the user accepts it.
- `<car-kit>`: the folder of shared car tools, with the fixes proven on earlier cars. When none: make `_tools/car-kit/` beside the car projects, and write each tool to its contract in 'The car kit' when its stage first needs it.
- `<leap-agent>`, `<polish-agent>`, `<scout-agent>`: the agents of 'Model routing'. When none: this session does every stage itself.

## Stages

A car walks the core framework with these stages, one car at a time, each car in its own project:

```text
Identity → References → Base model → Build → Look → Review → Passes ⟲ → Game-ready → Delivery
```

| Car stage | Core stage | Product |
|---|---|---|
| Identity | Brief | `brief.md` with the identity card and the car's brief fields; the dimensions in the facts. |
| References | References | The photo set and its manifest; a drawing as a measuring fact. |
| Base model | Plan | `references/base-models.md`: the chosen base, its checks and each difference's decision. |
| Build | Blockout | The placed, split car with pivots, and its checks without a render. |
| Look | Passes, materials | The look rules in the facts; plates and livery. |
| Review | Scorecard and Checkpoints | A checkpoint with the four sheets and a verdict. |
| Passes | Passes | One checkpoint per render job. |
| Game-ready | Delivery, for a game | The rigged glTF and the drive test's record. |
| Delivery | Delivery and Journal | The delivered file, its measures, the in-world shots, the journal and the handoff. |

Base model through the first Review is the car's **leap**: one run that takes the car from a base to near the bar.

### The car's brief fields

Add these to the Brief, and ask the user once, together, for the ones the request leaves open, each with your default:

- **Identity:** the facelift, the body style, and the trim and colour when the user has a wish.
- **Quality level:** hero.
- **Drivable:** whether a player enters and drives the car, and in which game engine. When no: skip Game-ready.
- **World:** the scene the car goes into, and whether it must read at night. When none: skip line 9 of 'The bar' and the in-world shots. When night: read `night-readiness.md`.
- **Brands and plates:** whether the maker's badges may show; the plate is always an invented number.
- **Accounts and bases:** which model libraries the user is signed in to, and whether a base with a provenance gap may be used.
- **`<bar-car>` and `<car-kit>`:** where they are, when they exist.

### What a car changes in the core

- **The judge:** the visual gate on the review sheets decides every pass. A score is optional, so the scorecard's views, noise bands and keep rule apply only when the car is scored; unscored, a fix is kept or reverted by eye on its own region.
- **The checkpoint:** the four sheets, a before-and-after crop per fix and `notes.md`; a score table and diagnosis maps only when scored.
- **The verdict:** one of pass, near, mid or far. Pass is the core's pass; the other three are a fail with its distance.
- **The plateau:** three passes that change nothing a person sees, in place of the score's plateau.
- **A pass:** several fixes may share one render job when their regions do not overlap.
- **Photos:** at least 1,600 px on the long side, and each manifest row also records the licence and the identity the photo shows.
- **Facts:** `facts.md` records each fact with its source, and `facts.json` holds the values the tools read.

Each stage ends on its checklist.
Go on only when every line holds, and go back when a later stage exposes a gap.
No pass count and no time limit ends the pass loop; only the bar or a blocker for the user ends it.

## The bar

A car passes when a person who knows the car accepts every review shot as that car.
Each line is judged on the sheets, never on a score:

1. **Closed:** four round wheels with tyres and rims stand in their arches; the glass sits flush in its frames; the surfaces are clean, with no fins, steps, slivers, dents or specks; the panel gaps run where the car has them.
2. **Detail as geometry:** the lamps with their inner parts, the grille, the badges, the mirrors, the handles and the wipers are modelled, not painted on.
3. **Light:** the paint, the glass and the chrome mirror the street; the tyres read as rubber and not as black discs.
4. **Open:** the doors, the bonnet and the boot open on their hinges onto an interior.
5. **Identity:** the generation, the facelift and the trim match the photos, and every accepted difference is listed.
6. **Text:** the plates and any livery read as real, in the real layout.
7. **Close views:** the grille, a headlamp and a wheel hold up at close range.
8. **Beside the bar:** on the beside-the-bar sheet, the car stands level with `<bar-car>` in every row. Left out for a fleet's first car.
9. **In its world:** the car reads right where it is used, by day, and by night when the brief asks. Left out when the brief names no world.

The user's verdict on the beside-the-bar sheet is final.
A car whose brief says drivable must also pass the exit of 'Game-ready'.

## Identity

Write the card in the brief, each field with its source:

| Field | Example | How to settle it |
|---|---|---|
| Make and model | Volkswagen Tiguan | The request. |
| Generation | second generation, with its code and years | The maker's history page or an encyclopedia. A request for "the current one" needs the year the user means. |
| Facelift | before or after the mid-life facelift | The years, then the marks: the lamps' shape, the grille, the badge's place. |
| Body style | five-door SUV, short wheelbase | The maker's range for the market. |
| Trim | the grade most seen in the market | The market's price list, then what the street photos show. |
| Market | Türkiye | The request or the world the car goes into. |
| Colour | a paint from the maker's palette for that year | The photos, or the commonest colour on the market's listings. |
| Variant | none, or taxi | The request. |

- **Ask the user only for a field the sources leave open,** and ask once, with your recommended default.
- **Write the visible marks** that tell this car from the generation before, the other facelift and the next trim: three to six marks, each one a thing a photo shows. They are the test for every photo and every base model.
- **Settle the generation, the facelift and the body style before any download.** Hold the trim and the colour as provisional, and confirm them at the end of References as the grade and colour the photo set shows best. A model in a grade that no photo shows cannot be checked.
- **Record a market name.** One car can carry two names in two markets, and a search under the other name finds photos, drawings and base models.

### The dimensions

Record, each with its source: length, width without mirrors, height, wheelbase, front and rear track, front and rear overhang, ground clearance, tyre size and rim diameter.

- **Take them from the maker's data sheet for the generation and the facelift,** because a facelift changes the bumpers and with them the length.
- **Compute the tyre's outer diameter from its size,** such as 215/65 R17: twice the width times the aspect ratio, plus the rim diameter.
- **Save a dimensioned drawing or blueprint** as a measuring fact. Check it against the data sheet: one drawing's wheelbase was 2.7 % short. A drawing of the car before its facelift gives the shell, the doors and the glass, and the photos give the front and the rear.
- **Never build the body from the drawing.** A solid cut from four views is a carved blob.

- [ ] Every field of the identity card has a value and a source, or is marked as a Gap with the stand-in the model uses.
- [ ] The card names the visible marks that tell this generation, facelift and trim from its neighbours.
- [ ] The published dimensions are in the facts: length, width, height, wheelbase, tracks, overhangs and tyre size.

## References

Collect at least 10 photos of the closed car on the card from different angles, and the close-ups, open and interior shots on top, about 18 in all, each at least 1,600 px on its long side, sharp, and unobstructed, before any modelling.

| View | Count | What it fixes |
|---|---|---|
| Front, level | 1 | The grille, the lamps, the width. |
| Rear, level | 1 | The tail lamps, the plate's place, the badges. |
| Each side, level | 2 | The profile, the wheels, the glass line, the shut lines. |
| Each three-quarter, front and rear | 4 | How the surfaces turn; the main review angles. |
| High view | 1 | The roof, the bonnet's shape, the glass. |
| Close-ups: headlamp, tail lamp, grille, wheel | 4 | The inner parts that must be geometry. |
| Open: doors, bonnet, boot | 2 or more | The hinges, the frames, the interior. |
| Interior from the driver's door and the driver's seat | 2 or more | The dashboard, the seats and the wheel, for the open shots and a first-person view. |

- **Prefer one car photographed all round on one day,** such as a dealer's listing: its colour, trim and wheels agree in every view.
- **Add the maker's press photos** for clean close-ups, and note that a press car is often the top trim.
- **Check every photo against the visible marks** before it joins the set. A set that mixes two facelifts teaches two fronts.
- **Check each photo's pixel size before saving it,** and take the largest file the page offers.
- **Collect a variant's own photos:** for a taxi, the paint, the roof sign from both sides, the door markings and a head-on plate.
- **Collect night photos** of the lamps lit when the car must read at night.
- **Go back to this stage when a pass needs a view the set lacks.** A surface judged without a photo of it comes out even and synthetic.

### Sources

- **Dealer and used-car listings** in the market: one car, all round, with the trim named.
- **The maker's press site:** high resolution, clean light, close-ups and interiors.
- **Car review sites and encyclopedias with open licences:** dated photos with the generation named.
- **Blueprint and dimension sites:** drawings as measuring facts.
- **Street photos from the place the car goes into:** the trims, the colours and the plates really seen there.

Photos are references for comparison only.
Never ship one, never project one onto the model, and never copy a real plate number from one.

Record each photo in the reference manifest, as `references-and-cameras.md` says, with the identity it shows.

- [ ] At least 10 photos of the closed car match the identity card in generation, facelift and trim.
- [ ] The set covers the front, the rear, both sides, the four three-quarters, a high view, close-ups of a headlamp, a tail lamp, the grille and a wheel, and the doors, bonnet and boot open.
- [ ] A variant has its own photos: a taxi's paint, roof sign, door markings and plate.
- [ ] The manifest records each photo's source, licence, date and what it shows.
- [ ] A dimensioned drawing or blueprint is saved as a measuring fact.

A car with fewer photos is not built yet: collect more, or report the gap to the user.

## Base model

Search for a published model of the exact car in every source: Objaverse and Objaverse-XL, Sketchfab through the user's account, Thingiverse, Printables, Grab3D, Free3D, and the user.
Pass each candidate through the three checks before any build work; `construction.md` > 'Base models' has the licence and provenance rules.
Record the result in `references/base-models.md`.
One pass on a real base overtook ten passes on a carved body.

### Identity

Compare the candidate with the identity card and its visible marks, field by field.

| Result | Decision |
|---|---|
| The same generation, facelift, body style and trim | Use it. |
| The right generation and body, another facelift or trim | Use it only when the differing parts can be rebuilt from the photos, such as bumpers, wheels or lamps. List each difference as a planned pass. |
| Another generation, another body style, or a sister car | Reject it. A fine model of a sister loses on shape however good it looks: a model of a 73 m ship stood in for a 57 m one, and that view fell 18.9 points. |

Three of four car bases in one fleet arrived in the wrong trim.
Each was accepted with its differences listed, and each difference became a pass.

### Quality

Import the candidate and look at it in flat views and in a wireframe.

- **It is modelled, not generated or scanned.** A modelled car has separate panels, clean edge loops along its shut lines, round wheels and symmetric halves. Reject an AI-generated blob: fused panels, melted lamps, uneven wheels, noisy triangles and no symmetry.
- **Its panels are, or can become, separate pieces.** Weld it first, then survey its connected pieces: a base that looked like an unusable triangle soup became clean hinged panels after a 0.2 mm weld.
- **Its lamps, grille and wheels are geometry,** and it has an interior, or one can be lent by a donor. A base made for a game often draws its rims, lamps and plates in textures; list each as a planned pass.
- **Its materials are named for what they are,** or painted from a palette of flat swatches that can be split by swatch. Either gives one look rule per class.
- **It is better than what exists.** Compare it in flat views with the kept model. A donor of the same family had flat walls and painted windows, and gave no part.
- **Its triangle count fits the use:** enough for close views, and able to be reduced for far levels.

### When no base passes

Tell the user, with the candidates and why each failed, and take the donor route unless they supply a base:

1. Take the nearest car of the same maker and platform that passes the quality check as a donor for the part structure, the wheels and the interior.
2. Warp the donor's body to this car's published dimensions: move its vertices by a piecewise map along the length that lands the axles on their stations, then scale the width and the height.
3. Rebuild what differs from the photos as geometry on the warped shell: the lamps, the grille, the bumpers and the glass line.
4. Accept the donor body when the placed size matches the facts within 1 %, the shut lines stay smooth in a side view, and the first review reads as this car and not as the donor.

Expect more passes than a true base needs, and record the car as built from a donor.

- [ ] The search covered every source named above, and each candidate is recorded with its previews.
- [ ] The chosen base matches the identity card, and each difference is listed with a decision: accept as a planned pass, or reject the base.
- [ ] The base is a modelled car with separate panels, not a generated blob or a scan.
- [ ] Its source, author, licence, provenance, triangle count and download date are recorded.
- [ ] When no base passes: the user knows, and the donor route in the reference is chosen.

## Build

Turn the base into an assembly of real parts on real hinges, at the published size.
Every step here runs without a render, so finish and check all of it before the first render job.

### The car frame

Put the car in one frame that every tool and every car shares:

- the origin on the ground, midway between the axles;
- the nose along +y, +x to the car's right, +z up, in metres.

### Steps

1. **Import the base and drop its helpers:** cameras, lights and empties without meshes.
2. **Weld.** Merge vertices closer than about 0.2 mm, so pieces that touch become connected pieces. Test the weld on one side view first when the base is light, because a weld can disturb its normals.
3. **Find the wheels and the axles.** Take the wheels from their material names. Where the wheels are not objects of their own, read the axles from the lowest three centimetres of the model, fore and aft of its middle.
4. **Turn the car straight,** nose to +y, before any measurement from its vertices. The axle nearer the longer overhang is the rear, unless the facts say otherwise.
5. **Scale to the published length,** or to the wheelbase, and set the ground under the tyres.
6. **Print the placed size against the facts:** length, width, height, wheelbase and tracks. Stop when one differs by more than 1 %, and find out why: a wrong generation, a mirror left on, or a wrong scale.
7. **Survey the pieces.** List every connected piece with its material, its triangle count and its box in the car frame, the largest first. A door, a bonnet or a tailgate that the base modelled as its own panel shows as a large painted piece in the panel's place.
8. **Split into named parts.** Give each part a region of the car frame, and send each piece to the part whose region holds it. Drop a piece that repeats another, because some bases hold their geometry twice.
9. **Set each pivot and its open angle,** as 'Parts and pivots' says.
10. **Rebuild the normals.** Drop the base's per-corner normals after the weld, and shade from the faces with a 35 degree split. Welded custom normals made clean paint look dented and speckled.
11. **Check the faces,** as 'Flipped faces' says.
12. **Run the checks without a render** below.

### Parts and pivots

| Part | Pivot | Opens |
|---|---|---|
| Body shell | none | — |
| Each front door | its front edge, on the line through its two hinges | about 65 degrees about a near-vertical axis |
| Each rear door | its front edge, at the B pillar | about 65 degrees |
| Bonnet | its rear edge, under the windscreen | about 60 degrees about the car's x axis |
| Boot lid of a saloon | its front edge, under the rear glass | about 80 degrees |
| Tailgate of a hatchback, an estate or an SUV | its top edge, at the roof | about 85 degrees |
| A sliding door | a rail, not a hinge | along the body |
| Each wheel | the hub, on the axle | spins, and the front ones steer |
| Mirrors, wipers, the fuel flap | their own mounts | optional |

- **Read each open angle from the open photos,** and use the table only as a stand-in.
- **Give a door its window frame and its inner card.** A door that opens as a skin, with its frame left on the body, fails the open shots.
- **Cut a panel out of a larger piece** when the base modelled it inside the shell, such as a tailgate: send the shell's faces inside the panel's box to the part.
- **Keep the glass with the panel that carries it:** the door glass with the door, the rear glass with a tailgate.
- **Parent every piece of a part to an empty at its pivot,** and store the axis and the open angle on the empty, so one command opens the car for the open shots.
- **Check each open part for collisions** with the wing, the pillar and the roof at its open angle.

### Flipped faces

An imported base often has faces wound both ways, and they show as holes, shards, a white band at an edge, or mirrored text.
Check and cure them as `construction.md` > 'Base models' says, before you delete any geometry.

### Wheels

- **Split each wheel into tyre and rim by connected piece first,** and by radius only inside a piece that holds both. Never cut the tyre into the rim: a cut by radius alone left saw-toothed wedges of rim on the tyre.
- **Give each wheel its own tread around its own axle.**
- **Check the tyre's outer diameter against the tyre size in the facts.**
- **Smooth a faceted tyre** with a subdivision on the tyre pieces only.
- **Check that each wheel is round and centred in its arch,** with the gap the photos show.

### The interior

An open door and the glass both show the inside.

- **Keep the base's interior** when it has one: seats, a dashboard, a steering wheel, door cards and a floor.
- **Lend one from a donor** when it has none. A flat black card behind the glass fails the open shots and the close views.
- **Make the glass see-through,** with the interior behind it, and never a dark panel.

### Checks without a render

Run these before the car joins a render queue, because a job fails or disappoints only when its turn comes.

- **The size print** of step 6.
- **A material map per review view:** cast rays from each review camera and write the first material each ray hits, as text or as a flat-colour image. It shows a wrong class on a panel, a missing part and an inner skin showing through.
- **A back-face count per view,** as 'Flipped faces' says.
- **The plate holder:** cast rays across each bumper to find the base's own flat plate panel, and put the plate there. A plate at a guessed height hung over the grille's slats.
- **An open-and-close run:** turn every hinged part to its open angle and back, and check for collisions.
- **A dark-part list:** every material whose base colour is under 0.02.
- **One build inside the renderer's own Python,** with no render, so a missing package fails now and not after the queue.

- [ ] The car stands in the car frame, and its length, wheelbase and height match the facts within 1 %.
- [ ] Each door, the bonnet and the boot lid or tailgate is its own part, pivoted on its hinge line, with its open angle.
- [ ] Each wheel is its own part on its axle, with a tyre and a rim as separate materials.
- [ ] An open door shows an interior: seats, a dashboard and a steering wheel, at least in simple form.
- [ ] A ray-cast from the review cameras finds no back-facing hit on the outside surface.
- [ ] The material map of each review view shows the right class on every panel.

## Look

The look is rebuilt per material class, one rule per class, from the photos of this trim.
A rule rebuilds its material from nothing, so a base's lost or wrong textures never leak through.
Change the look in its own pass, after the build's checks pass, so a shape fault is never judged under a new colour.

### Mapping the base's materials

1. List the base's materials with the faces each one covers.
2. Map each material to a class below, by its name when the name says what it is.
3. When the base paints every part from one image of flat swatches, split each material by the swatch under each face first; each swatch is one real material.
4. When names say nothing, map by the material map of the review views.
5. List what the base draws in textures and not in geometry, such as rims, lamp internals and its own plates. A look rule that rebuilds the material hides them: keep the texture for a part you keep, and remove the base's own plates before you add yours.
6. Check that no material is left unmapped.

### The classes

Starting values for a physically based material, to check against the photos in the street scene:

| Class | Covers | Starting values |
|---|---|---|
| Paint | the body shell and every painted panel | The photo's colour as base colour; a clear coat at full weight, coat roughness about 0.03 to 0.05. A metallic paint adds a fine flake; a solid paint does not. |
| Glass | the windows | A thin clear sheet with a faint green-grey tint. Privacy glass at the rear is darker. See-through, with the interior behind. |
| Lamp cover | the clear covers of the lamps | Clear glass, with the reflector and bulb modelled behind it. |
| Lens | tail lamps and indicators | Coloured clear plastic over lit internals: red, amber or clear, from the photos. |
| Light source | running lights, light guides | An emissive surface, off or low in a day shot. |
| Chrome | badges, strips, grille bars | Metal at roughness about 0.05 to 0.1. |
| Painted alloy | silver rims | Metal-flake paint at roughness about 0.3, not chrome. Rims that read as mirrors are a common fault. |
| Machined face | a two-tone rim's cut face | Bare metal at low roughness beside the painted pockets. |
| Gloss black | pillars' covers, mirror caps, grille surrounds | Black at low roughness with a clear coat. |
| Matte plastic | cladding, lower bumpers, arch trims | Black or dark grey, about 0.02 to 0.04, with a fine grain as a bump. |
| Rubber | tyres, window seals | About 0.02 to 0.03, roughness about 0.8, with the tread and the sidewall relief. |
| Brake disc | discs and callipers | Dull metal. |
| Interior | seats, dashboard, door cards | Dark fabric and plastic, lighter where the photos show it. |

- **Take each colour from the photos of this trim,** as the median of its region under a known exposure, and keep it in the facts with its source.
- **Keep every dark part at 0.02 or above.** A tyre at 0.004 to 0.012 fell under the tone curve's toe, and the wheels rendered as flat black discs. Look at each dark part with the image brightened before you judge its geometry.
- **Match the trim's parts:** body-colour or black mirror caps, chrome or black door strips, the rim design and finish, lit or unlit fog lamps. Each is a look rule or a planned pass.
- **Lower a reflector's or a lens's emission** until a day shot shows it unlit.
- **Move a panel to the paint** when the base shows it in another colour than the photos, such as a black roof on a body-colour car.

### Plates

Draw each plate as its own texture, with an embossing map, from the country's real layout.

1. **Measure the layout on a head-on photo of a plate from the market:** the plate's size, the border, the country band, the character height, width, stroke and spacing, and how the groups are spread. Record the millimetres in the kit, so every car of that market shares one plate tool.
2. **Use an open typeface that follows the country's standard.** A plate drawn from measured millimetres in such a face reads as real at once; a made-up texture never did.
3. **Invent the number in the country's real pattern,** and give each car its own. Never copy a number from a photo.
4. **Put the plate on the base's own plate holder,** found by ray-casting, standing a few millimetres off the bumper.
5. **Check the front and the rear,** each readable from outside, left to right.

| Market | Size, mm | Layout to measure |
|---|---|---|
| Türkiye | 520 × 110 | A blue band with TR on the left; black characters about 80 high; a province number, letters, digits. A taxi's letter group starts with T. |
| Most of the European Union | 520 × 110 | A blue band with the stars and the country code; each country has its own typeface and grouping. |
| United Kingdom | 520 × 111 | White at the front, yellow at the rear. |
| United States and Canada | 305 × 152 | A state's or a province's own design. |

Check each size and layout against a photo before use, because countries allow more than one size.

### Liveries

A livery is the look of a variant, such as a taxi, on a car that already passes the bar.

- **Collect the variant's photos first:** the paint, the roof sign, the door markings, the plate.
- **Paint:** the variant's colour, measured from its photos.
- **A roof sign:** a small lit box as geometry, with its text on both faces reading the right way.
- **Door markings:** drawn from the photos as flat shapes and text in a font, one unit made once and reused on each door, and parented to the door so it swings with it.
- **A variant's plate pattern,** where the market has one.

### Text

Never let an image model invent text, a badge, a logo or a plate, as `painted-projection.md` > 'Inscriptions and emblems' says.
Keep the maker's badges as the base's own geometry, where the brief's identity rules allow brands.

- [ ] Every material of the base maps to one class rule, and no material keeps the base's own look by accident.
- [ ] The paint colour, the rim finish and the lamp colours come from the photos of this trim.
- [ ] No dark part has a base colour under 0.02, and dark parts were checked brightened.
- [ ] Both plates show an invented number in the country's real layout and typeface, and read from outside.
- [ ] Every text face reads the right way from both sides.

## Review

A car is judged by eye on a fixed set of shots, beside its photos and beside the bar car.

### The review set

Render all of it in one render job, at the same size and exposure for every car:

| Group | Shots |
|---|---|
| Closed | Front three-quarter, rear three-quarter, side, and front, each from eye level at about 1.5 m. |
| Open | Front three-quarter, rear three-quarter and side, with every door, the bonnet and the boot at their open angles. |
| Close | The grille, a headlamp, a tail lamp and a wheel. |
| In its world | The car where it is used, by day and by night, once it is delivered. |

- **Check a new camera's first frame before the full job,** with a fast preview. A camera inside a part, or facing a wall, wastes the job.
- **Queue the job from a snapshot of its inputs** when the files must keep changing.

### The street scene

- **Light the car with an HDRI of a real street,** as the only light and the backdrop, so paint, glass and chrome mirror a street. Take a free one, such as a CC0 street from Poly Haven, and record it; use the same one for every car of a fleet.
- **Project the HDRI's lower half onto the ground** from its capture height, about 1.6 m when its page gives none, and scale the ground's albedo by the sky's measured light, so the car's shadow falls on real asphalt.
- **Let the far ground take the projected street's mean colour,** or it reads as a grey wall.
- **Project onto a dome whose wall stands where the street's objects stand.** On a flat ground, everything that stands, such as parked cars, smears along it.
- **Set the exposure from the sky's light,** so white paint lands just under white.
- **Path-trace the review shots,** denoised. A rasterised preview is for checks only, because it mirrors nothing.

### The sheets

Save four sheets in each checkpoint:

- **The review sheet:** the closed and open shots in one fixed layout.
- **The close sheet:** the close views.
- **The side-by-side:** each closed shot beside the reference photo of the same view, matched by eye. A solved camera is needed only when the car is scored.
- **The beside-the-bar sheet:** this car, `<bar-car>` and this car's photo in three columns, one row per closed view.

Add a **before-and-after** sheet for each pass, cropped to the region the pass changed.
Save them in the checkpoint's folder as `review-sheet.jpg`, `close-sheet.jpg`, `side-by-side.jpg`, `beside-the-bar.jpg` and `before-after.jpg`, beside `notes.md`.

### The verdict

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

- [ ] One job rendered the closed shots, the open shots and the close views, path-traced in the street scene.
- [ ] The review sheet, the close sheet, the side-by-side with the photos and the **beside-the-bar sheet** are saved in the checkpoint.
- [ ] The verdict is written as one word (pass, near, mid or far) with every fault listed by region.
- [ ] A fresh agent that did not build the car judged the sheets, and its faults are in the list.

## Scoring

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

## Passes

After the leap, a car is near the bar with a list of faults.
The pass loop closes them, the most visible first.

### The loop

1. **List the faults** from the last review, by region, and order them by how soon a person sees each on the beside-the-bar sheet.
2. **Diagnose each fault you take,** with the table below and the checks without a render. A fault on a part's outline is geometry; a fault only in its shading is the shader or the normals. Measure the outline before you choose the fix.
3. **Build the fixes for one render job.** One cause per region: several fixes may share a job when their regions do not overlap, such as the plate, the tyres and the door markings.
4. **Check each fix without a render,** as 'Checks without a render' above says.
5. **Render the review set once,** and lay out the sheets with a before-and-after crop per fix.
6. **Judge each fix on its own region:** keep it when the region is closer to the photo and nothing else changed, and revert it alone otherwise. Three fixes in one job gave two kept and one reverted; one score for the bundle would have hidden the reverted one.
7. **Write the checkpoint:** the verdict, each fix kept or reverted with its reason, the faults left, and the visual verdict in one line.
8. **Put each proven fix into `<car-kit>`,** as 'The shared kit' says.
9. **Go to step 1,** or end the loop in one of the two ways below.

While a job waits in the render queue, work on what needs no render: references, measurements, the next fixes and the kit.

The loop ends only in two ways:

1. **The bar:** every line of 'The bar' holds, and the user accepts the beside-the-bar sheet.
2. **A blocker only the user can lift,** such as no base model, too few photos or an account: report it with what is needed, and go on with every part that is not blocked.

A plateau does not end it: change the technique, as 'Plateaus' says, report, and go on.

### The fault table

Each row came from a real car.
Add a row when a new fault is cured.

| Fault seen | Cause | Cure |
|---|---|---|
| Holes, shards or a white band at an edge | Faces wound the wrong way, culled on import | Ray-cast for back-facing hits; recalculate normals; mark thin sheets two-sided. Delete no geometry first. |
| Dented, wavy or speckled paint | The base's per-corner normals after the weld | Drop the custom normals; shade from the faces with a 35 degree split. When dents stay, smooth the painted pieces only. |
| Wheels as flat black discs | Tyre and rim base colours under 0.02 | Rubber at 0.02 to 0.03; check with the image brightened. |
| Rims that read as mirrors | A chrome material on painted alloy | Painted alloy at roughness about 0.3. |
| A saw-toothed edge where the rim meets the tyre | The wheel cut into tyre and rim by radius | Split by connected piece first; never cut the tyre into the rim. |
| Tyre shoulders as coarse teeth | The tread shader's sipes, not the geometry | Measure the tyre's outline; when it is smooth, lower the sipes' depth and count in the shader. |
| Faceted tyres in close views | Too few segments | Subdivide the tyre pieces only. |
| A plate that sinks into the bumper, or hangs over the grille | A guessed plate height | Ray-cast for the base's plate holder; stand the plate a few millimetres off. |
| The base's own plate shows beside yours | The base draws its plate in a texture or a separate piece | Remove the base's plate pieces, or repaint that region, before adding yours. |
| Black headlamps, flat tail lamps or flat rims | The base drew them in a texture that a look rule replaced | Keep the base's texture on that part, or model the part. |
| A bonnet or a door that opens as strips | The panel is several pieces, and the part's region caught only some | Widen the region, or require a minimum span, so the whole panel goes to one part. |
| Mirrored text on a sign or a plate | Face winding against the UVs | Check which way the face reads from outside; lay the UVs out again. |
| A flat dark panel for a window | Opaque glass, or no interior | Thin clear glass with an interior behind. |
| Doors that open as skins | The frames and cards left on the shell | Cut the frame and the inner card into the door part. |
| A black roof, mirror cap or strip where the photos show paint or chrome | The base's trim differs | A look rule for that region, from the photos. |
| A wrong bumper, grille or lamp for the trim or facelift | The base's identity differs | A planned geometry pass from the photos, or a base that matches. |
| Lamps that glow in daylight | Emission too high | Lower the lens's and the reflector's emission. |
| A bright spot inside an unlit lamp | The reflector mirrors the sky | Accept it when the photos show the same; else dull the reflector. |
| A far ground like a grey wall, or smeared parked cars | The street projection | The projected mean colour for the far ground; a dome wall for standing objects. |
| A car too long, too low or with wheels off their arches | A wrong scale, or a wrong generation | The size print against the facts; then the identity check. |

### Plateaus

A plateau is three passes that change nothing a person sees on the beside-the-bar sheet.
It means the technique is spent, not that the car is done.

- **The surface stays wrong:** the base's geometry is at fault. Search again for a better base, or rebuild that panel from the photos on the base's shell.
- **The identity stays wrong:** the base is the wrong trim or facelift. Rebuild the differing parts from the photos, or lend them from a donor of the right trim.
- **The look stays synthetic:** the references are too thin. Go back to References for close photos of that surface.
- **Nothing is wrong that you can name:** have a fresh agent judge the sheets beside the bar car, and ask the user what they see first.

Report a plateau with the sheets, what was tried and the new technique, and go on.

### The shared kit

A fleet repeats its faults unless its fixes travel.
Two faults that one car had cured came back on the next car, because its job was queued from the older tools.

- **Keep the tools in one shared folder,** `<car-kit>`, and copy them into each car's project when it starts.
- **Put a fix into the kit when its render proves it,** before the next car's job is queued.
- **Copy the kit again at the start of each session on an older car,** and note the kit's version in the checkpoint.
- **Keep one facts file per car** for everything that differs between cars: dimensions, part regions, hinge points, look rules and the plate number. A fix that needs a car's own number belongs in its facts, and the rule that reads it belongs in the kit.
- **Test a method on one member before the family.** A method carried from one car to the next unchanged where its anchors were physical: the placement stood on the wheels' lowest vertices, and the materials were read from ray-cast maps.

### The handoff

When another agent takes the car, write the handoff with `/handoff`: the last checkpoint and its sheets, the faults by region, the fixes built and not yet rendered, each marked as a hypothesis, the next adjustments with the file and key each changes, and how to rebuild the car from the base.

## Game-ready

Make the car drivable: a player walks up to the driver's door, gets in, and drives it through the city in first and third person.
Run this stage after the car passes the bar, because a rig on a model that still changes is rework.
[game-ready.md](game-ready.md) has the rig, the collision pieces, the mass, the levels of detail, the driver's nodes, the lights, the export and the drive test, with the node names every vehicle shares.

- [ ] Each wheel has its own pivot at the hub and a spin axis along the axle; each front wheel also has a steer pivot on its kingpin line.
- [ ] The suspension travel of each axle is recorded, and each wheel moves through it without cutting its arch.
- [ ] A simplified collision hull encloses the body, in a few convex pieces, with the wheels left out.
- [ ] The mass and the centre of mass are recorded, with their source.
- [ ] Each level of detail meets its triangle budget, and the switch between levels shows no pop from its switching distance.
- [ ] The driver's seat position, the eye point, the steering wheel's pivot and an entry point at the driver's door are named nodes.
- [ ] The head, tail, brake, reverse and indicator lights are separate named materials or nodes that switch on alone.
- [ ] The interior holds up in a first-person view: dashboard, instruments, steering wheel, seats, door cards, mirrors and the view through every pane.
- [ ] The car is exported as glTF with the node names of the reference, and the engine loads it with no fix by hand.

**Exit:** the drive test passes in the game engine. The car spawns on its wheels and stays still; it accelerates, brakes, steers and reverses; it meets a kerb, a slope and a wall without sinking, flying or tipping from a standstill; the player enters and leaves by the driver's door; every light switches; and the frame time stays inside the budget with the planned number of cars in view.

A car's own values, as stand-ins until a source gives them:

- **Steering lock:** about 35 degrees at the front wheels.
- **Suspension travel:** about 8 cm up and 8 cm down from the rest height.
- **Centre of mass:** between the axles by the front-to-rear weight split, on the centre line, about 0.5 to 0.6 m high, and higher for an SUV or a van.
- **Eye point:** about 0.65 m above the driver's hip point, on the side the market drives on.
- **Levels of detail:** hero at the full model; near at about 40 % of it; mid at about 10 %; far under 2,000 triangles.
- **Lights:** head, tail, brake, reverse and four indicators, each switched alone; the brake light brighter than the tail light in the same lamp.

## Delivery

Deliver the car where it runs, as `webgl-delivery.md` says: a GLB with its parts and pivots, its levels of detail, and the budgets measured.
Then place it in its world, and render it there by day and by night.

- [ ] The delivered file opens every hinged part from its pivot.
- [ ] Triangles, draw calls, texture memory and file size are measured against the brief's budgets.
- [ ] The in-world shots, day and night, are in the last checkpoint.
- [ ] The journal is written, and the handoff lists the faults left, the next adjustments and how to rebuild.
- [ ] The base model's credit and licence are recorded for publication.

## Model routing

Do every stage yourself by default.
When the project or the user sets the agents of this table, hand a stage over to the agent it names, with the checkpoint and the handoff as `/handover` says.

| Stage | Agent | Why |
|---|---|---|
| Collecting for Identity, References and the base-model search | `<scout-agent>` | Searching and downloading take many calls. The session that builds the car writes the identity card and checks every photo and candidate against it, because a wrong car costs every later stage. |
| The base-model checks, Build, Look and the first Review | `<leap-agent>` | One leap takes the car from a base to near the bar, and its judgments shape every later pass. |
| Passes | `<polish-agent>` | Each pass has one named cause, a known cure in the fault table, and a region to judge. |
| Game-ready | `<polish-agent>`, with the drive test run in the engine | The rig follows fixed names and measured values. |
| The verdict at each Review | a fresh agent with no build context, then the user | The builder sees what it meant to build. |
| Sheets, manifests and render-queue waits | scripts in `<car-kit>` | No model is needed. |

Run one leap per car, then polish.
Start a second leap only at a plateau, with a new technique.

## The car kit

The car kit is the shared folder of tools that every car's project copies.
Use the tools `<car-kit>` holds; where one is missing, write it to its contract here and add it to the kit.
Each tool reads the car's own values from its facts file, so the tools hold no car's numbers.
The leap needs Place, Survey, Split, Material map, Look, Plate, Review render and the three sheet tools; write the scoring and rig tools only when their stage is reached.

| Tool | Stage | Contract |
|---|---|---|
| Size check | References | Prints each image address's pixel size without saving the image. |
| Place | Build | Imports a base model, drops helpers, welds, finds the wheels and axles, turns the nose to +y, scales to the published length or wheelbase, grounds the tyres, rebuilds normals at the split angle, and prints the placed size against the facts. |
| Survey | Build | Lists every connected piece with its material, triangle count and box in the car frame, the largest first. |
| Split | Build | Sends each piece to the named part whose region holds it, drops repeated pieces, cuts panels out of larger pieces, and parents each hinged part to an empty at its pivot with its axis and open angle. Opens every part on request. |
| Material map | Build, Passes | Casts rays from a camera and writes the first material each ray hits, and the count of back-facing hits. |
| Look | Look | Applies the facts' look rules: the first rule whose name prefix matches a material sets its class preset and overrides. Splits palette materials by swatch, sets two-sided materials, adds tread, plates and a roof sign. |
| Plate | Look | Draws a market's plate from its measured layout and an open typeface, as a colour image and an embossing map. |
| Review render | Review | Renders the closed, open and close shots in the street scene, path-traced, in one job. |
| Review sheet | Review | Lays the closed and open shots out in the fixed layout. |
| Side-by-side | Review | Lays each render beside its photo. |
| Beside the bar | Review | Lays this car, the bar car and the photo in three columns, one row per closed view. |
| Camera solve | Scoring | Solves every photo's camera and the car's named points together from typed points, the wheelbase, the plate's size and mirror symmetry. |
| Score | Scoring | Scores shape, lines and materials through the frozen cameras, writes the checkpoint and its side-by-sides, and appends the index. |
| Deliver | Delivery | Builds the GLB with its parts, pivots and levels of detail, and measures it against the budgets. |
| Rig export | Game-ready | Names the nodes, writes the custom properties, builds the collision pieces and exports the game's glTF. |

`facts.json` in each car's project holds what differs between cars:

| Key | Holds |
|---|---|
| `identity` | The identity card's fields. |
| `dims` | Length, width, height, wheelbase, tracks, overhangs, ground clearance, tyre size. |
| `base` | The base model's file, its wheel name pattern, its nose direction, what it is scaled by, and the split angle of its normals. |
| `parts` | Each part's region in the car frame, its side, its hinge point, its axis and its open angle. |
| `look` | The look rules, in order: the material name prefixes, the class preset and its overrides. |
| `look_fixes` | The car's own fixes: two-sided materials, a roof moved to the paint, the tread, plate places, palette swatches and a roof sign. |
| `plate` | The market and the invented number. |
| `views` | Each photo's rough angle, and which photos are check views. |
| `game` | The suspension travel, the mass, the centre of mass, the seat and eye points, and the triangle budget per level. |
