# Car references

A car's name is not its identity.
One name covers several generations, each generation has facelifts, and each trim changes the wheels, the lamps and the bumpers.
Settle the identity first, because the photos and the base model are both chosen by it.

## The identity card

Write the card in the brief, each field with its source:

| Field | Example | How to settle it |
|---|---|---|
| Make and model | Volkswagen Tiguan | The request. |
| Generation | second generation, with its code and years | The maker's history page or an encyclopedia. A request for "the current one" needs the year the user means. |
| Facelift | before or after the mid-life facelift | The years, then the marks: the lamps' shape, the grille, the badge's place. |
| Body style | five-door SUV, short wheelbase | The maker's range for the market. |
| Trim | the grade most seen in the market | The market's price list, then what the street photos show. |
| Market | Türkiye | The request or the world the car goes into. |
| Colour | a factory colour, by the maker's name and paint code | The photos, then the maker's colour list for that generation and market. |
| Variant | none, or taxi | The request. |
| Operator | none, or a fleet's livery, logos and fleet number | A long vehicle's photos: a city bus reads by its operator more than by its trim. |

- **Ask the user only for a field the sources leave open,** and ask once, with your recommended default.
- **Write the visible marks** that tell this car from the generation before, the other facelift and the next trim: three to six marks, each one a thing a photo shows. They are the test for every photo and every base model.
- **Settle the generation, the facelift and the body style before any download.** Hold the trim and the colour as provisional, and confirm them at the end of References as the grade and colour the photo set shows best. A model in a grade that no photo shows cannot be checked.
- **Record a market name.** One car can carry two names in two markets, and a search under the other name finds photos, drawings and base models.

## The dimensions

Record, each with its source: length, width without mirrors, height, wheelbase, front and rear track, front and rear overhang, ground clearance, tyre size and rim diameter.

- **Take them from the maker's data sheet for the generation and the facelift,** because a facelift changes the bumpers and with them the length.
- **Compute the tyre's outer diameter from its size,** such as 215/65 R17: twice the width times the aspect ratio, plus the rim diameter.
- **Save a dimensioned drawing or blueprint** as a measuring fact. Check it against the data sheet: one drawing's wheelbase was 2.7 % short. A drawing of the car before its facelift gives the shell, the doors and the glass, and the photos give the front and the rear.
- **Never build the body from the drawing.** A solid cut from four views is a carved blob.

## The photo set

Collect at least 10 photos of the closed car on the card from different angles, and the close-ups, open and interior shots on top, about 18 in all, each at least 1,600 px on its long side, sharp, and unobstructed, before any modelling.
Where the market's main listing sites serve less, take their largest size: arabam.com serves at most 1440 × 1080, and its photos are still the best set for a Turkish car.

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
- **When no level side or level rear photo exists,** read the roof line and the tail from two three-quarter views with solved cameras, and record the gap; the dimensioned drawing then fixes the profile's heights.
- **Go back to this stage when a pass needs a view the set lacks.** A surface judged without a photo of it comes out even and synthetic.

## Sources

- **Dealer and used-car listings** in the market: one car, all round, with the trim named.
- **The maker's press site:** high resolution, clean light, close-ups and interiors.
- **Car review sites and encyclopedias with open licences:** dated photos with the generation named.
- **Blueprint and dimension sites:** drawings as measuring facts.
- **Street photos from the place the car goes into:** the trims, the colours and the plates really seen there.

Photos are references for comparison only.
Never ship one, never project one onto the model, and never copy a real plate number from one.

Record each photo in the reference manifest, as `references-and-cameras.md` says, with the identity it shows.

## The base model

Search for a published model of the exact car in every source: Objaverse and Objaverse-XL, Sketchfab through the user's account, Thingiverse, Printables, Grab3D, Free3D, and the user.
Pass each candidate through the three checks before any build work; `construction.md` > 'Base models' has the licence and provenance rules.
Record the result in `references/base-models.md`.
One pass on a real base overtook ten passes on a carved body.

## The identity check

Compare the candidate with the identity card and its visible marks, field by field.

| Result | Decision |
|---|---|
| The same generation, facelift, body style and trim | Use it. |
| The right generation and body, another facelift or trim | Use it only when the differing parts can be rebuilt from the photos, such as bumpers, wheels or lamps. List each difference as a planned pass. |
| Another generation, another body style, or a sister car | Reject it. A fine model of a sister loses on shape however good it looks: a model of a 73 m ship stood in for a 57 m one, and that view fell 18.9 points. |

Three of four car bases in one fleet arrived in the wrong trim.
Each was accepted with its differences listed, and each difference became a pass.

## The quality check

Import the candidate and look at it in flat views and in a wireframe.

- **It is modelled, not generated or scanned.** A modelled car has separate panels, clean edge loops along its shut lines, round wheels and symmetric halves. Reject an AI-generated blob: fused panels, melted lamps, uneven wheels, noisy triangles and no symmetry.
- **Its panels are, or can become, separate pieces.** Weld it first, then survey its connected pieces: a base that looked like an unusable triangle soup became clean hinged panels after a 0.2 mm weld.
- **Its lamps, grille and wheels are geometry,** and it has an interior, or one can be lent by a donor. A base made for a game often draws its rims, lamps and plates in textures; list each as a planned pass.
- **Its materials are named for what they are,** or painted from a palette of flat swatches that can be split by swatch. Either gives one look rule per class.
- **It is better than what exists.** Compare it in flat views with the kept model. A donor of the same family had flat walls and painted windows, and gave no part.
- **Its triangle count fits the use:** enough for close views, and able to be reduced for far levels.

## When no base passes

Tell the user, with the candidates and why each failed, and take the donor route unless they supply a base:

1. Take the nearest car of the same maker and platform that passes the quality check as a donor for the part structure, the wheels and the interior.
2. Place the donor at its own published length first, and record that length in the facts beside the target's, so the size check of the build does not stop on the difference.
3. Warp the donor's body to this car's published dimensions: move its vertices by a piecewise map along the length that lands the axles on their stations, and map the top line station by station from the roof line of this car's side photo. A plain scale of the height is not a warp: it turned a fastback into a tall hatch, not into the SUV it was meant to be.
4. Rebuild the nose and the tail from the photos, and do not warp them: the nose's height, the grille and the tail's angle carry a car's identity. Rebuild the lamps, the bumpers and the glass line the same way.
5. Accept the donor body when the placed size matches the facts within 1 %, the shut lines stay smooth in a side view, and the first review reads as this car and not as the donor.
6. When the first review still reads as the donor, list which of the nose, the roof line and the tail it reads by, and make each one a geometry pass from the photos before any look pass.

Expect more passes than a true base needs, and record the car as built from a donor.
