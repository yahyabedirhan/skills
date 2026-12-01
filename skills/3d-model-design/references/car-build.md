# Car build

Turn the base into an assembly of real parts on real hinges, at the published size.
Every step here runs without a render, so finish and check all of it before the first render job.

## The car frame

Put the car in one frame that every tool and every car shares:

- the origin on the ground, midway between the axles;
- the nose along +y, +x to the car's right, +z up, in metres.

## Steps

1. **Import the base and drop its helpers:** cameras, lights and empties without meshes.
2. **Weld.** Merge vertices closer than about 0.2 mm, so pieces that touch become connected pieces. Test the weld on one side view first when the base is light, because a weld can disturb its normals.
3. **Find the wheels and the axles.** Take the wheels from their material names. Where the wheels are not objects of their own, read the axles from the lowest three centimetres of the model, fore and aft of its middle.
4. **Turn the car straight,** nose to +y, before any measurement from its vertices. The axle nearer the longer overhang is the rear, unless the facts say otherwise.
5. **Scale to the published length,** or to the wheelbase, and set the ground under the tyres.
6. **Print the placed size against the facts:** length, width, height, wheelbase and tracks. Stop when one differs by more than 1 %, and find out why: a wrong generation, a mirror left on, or a wrong scale. Check the body height, not the box's: a roof antenna made one car's box 16 % too high on a right body.
7. **Survey the pieces.** List every connected piece with its material, its triangle count and its box in the car frame, the largest first. A door, a bonnet or a tailgate that the base modelled as its own panel shows as a large painted piece in the panel's place.
8. **Split into named parts.** Give each part a region of the car frame, and send each piece to the part whose region holds it. Drop a piece that repeats another, because some bases hold their geometry twice. Start each wheel's region a few centimetres below the ground, because a tyre's lowest point lands just under z 0 after the placing.
9. **Set each pivot and its open angle,** as 'Parts and pivots' says.
10. **Rebuild the normals.** Drop the base's per-corner normals after the weld, and shade from the faces with a 35 degree split. Welded custom normals made clean paint look dented and speckled.
11. **Check the faces,** as 'Flipped faces' says.
12. **Run the checks without a render** below.

## Parts and pivots

| Part | Pivot | Opens |
|---|---|---|
| Body shell | none | — |
| Each front door | its front edge, on the line through its two hinges | about 65 degrees about a near-vertical axis |
| Each rear door | its front edge, at the B pillar | about 65 degrees |
| Bonnet | its rear edge, under the windscreen | about 60 degrees about the car's x axis |
| Boot lid of a saloon | its front edge, under the rear glass | about 80 degrees |
| Tailgate of a hatchback, an estate or an SUV | its top edge, at the roof | about 85 degrees |
| A sliding door | a rail, not a hinge | along the body |
| A long vehicle's folding door | each leaf on its own vertical edge, the leaves of a pair turning opposite ways | about 90 degrees inward |
| Each wheel | the hub, on the axle | spins, and the front ones steer |
| A long vehicle's dual rear wheels | both wheels of a pair on one hub | spin together |
| Mirrors, wipers, the fuel flap | their own mounts | optional |

- **Read each open angle from the open photos,** and use the table only as a stand-in.
- **Give a door its window frame and its inner card.** A door that opens as a skin, with its frame left on the body, fails the open shots.
- **Cut a panel out of a larger piece** when the base modelled it inside the shell, such as a tailgate: send the shell's faces inside the panel's box to the part.
- **Keep the glass with the panel that carries it:** the door glass with the door, the rear glass with a tailgate.
- **Parent every piece of a part to an empty at its pivot,** and store the axis and the open angle on the empty, so one command opens the car for the open shots.
- **Check each open part for collisions** with the wing, the pillar and the roof at its open angle.

## Flipped faces

An imported base often has faces wound both ways, and they show as holes, shards, a white band at an edge, or mirrored text.
Check and cure them as `construction.md` > 'Base models' says, before you delete any geometry.

## Wheels

- **Split each wheel into tyre and rim by connected piece first,** and by radius only inside a piece that holds both. Never cut the tyre into the rim: a cut by radius alone left saw-toothed wedges of rim on the tyre.
- **Give each wheel its own tread around its own axle.**
- **Check the tyre's outer diameter against the tyre size in the facts.**
- **Smooth a faceted tyre** with a subdivision on the tyre pieces only.
- **Check that each wheel is round and centred in its arch,** with the gap the photos show.

## The interior

An open door and the glass both show the inside.

- **Keep the base's interior** when it has one: seats, a dashboard, a steering wheel, door cards and a floor.
- **Lend one from a donor** when it has none. A flat black card behind the glass fails the open shots and the close views.
- **Make the glass see-through,** with the interior behind it, and never a dark panel.

## Checks without a render

Run these before the car joins a render queue, because a job fails or disappoints only when its turn comes.

- **The size print** of step 6.
- **A material map per review view:** cast rays from each review camera and write the first material each ray hits, as text or as a flat-colour image. It shows a wrong class on a panel, a missing part and an inner skin showing through.
- **A back-face count per view,** as 'Flipped faces' says.
- **The plate holder:** cast rays across each bumper to find the base's own flat plate panel, and put the plate there. A plate at a guessed height hung over the grille's slats.
- **An open-and-close run:** turn every hinged part to its open angle and back, and check for collisions.
- **A dark-part list:** every material whose base colour is under 0.02.
- **One build inside the renderer's own Python,** with no render, so a missing package fails now and not after the queue.
