# Game-ready

A game-ready model is one a player uses in a game engine: a vehicle to enter and drive, a door to open, a seat to sit on.
It needs a rig, a physics shape, light switches and, for a vehicle, an interior that holds up from the driver's seat, on top of the look that passed its visual gate.
Run this stage after the passes, on the delivered parts, and change no look in it.
The sections below are written for a road vehicle; a kind file gives its own values, and another kind takes the sections that fit it.

## Node names

Name the nodes the same way on every vehicle, so one vehicle script drives the whole fleet:

| Node | What it is |
|---|---|
| `body` | The shell and everything fixed to it. |
| `wheel_fl`, `wheel_fr`, `wheel_rl`, `wheel_rr` | Each wheel's spin node, at its hub. |
| `steer_fl`, `steer_fr` | The parent of each front wheel, on its kingpin line. |
| `door_fl`, `door_fr`, `door_rl`, `door_rr`, `bonnet`, `boot` | Each hinged part, with its origin on its hinge line. |
| `steering_wheel` | The wheel in the cabin, with its origin on the column's axis. |
| `seat_driver`, `seat_passenger`, and one per rear seat | Each seat's hip point. |
| `eye_driver` | The driver's eye point for the first-person camera. |
| `entry_driver`, and one per door | Where a player stands to get in, on the ground beside the door. |
| `light_head_l`, `light_head_r`, `light_tail_l`, `light_tail_r`, `light_brake_l`, `light_brake_r`, `light_reverse`, `light_indicator_fl`, `light_indicator_fr`, `light_indicator_rl`, `light_indicator_rr` | Each light's emissive surface, or a node at its place. |
| `collision` | The parent of the collision pieces. |
| material `paint` | The one paint material on the paint-only parts; the root node's extras hold `paint_palette`, `paint_default` and `paint_fixed`. |
| `com` | The centre of mass. |

Store each hinged part's axis and open angle, each wheel's radius, and the suspension travel as custom properties on its node, so they survive the export in the node's extras.

## Wheels and suspension

- **Put each wheel's origin at its hub centre,** with the spin axis along the car's x axis. Check that a full turn keeps the tyre's outline still.
- **Put each front wheel under a steer node** on its kingpin line, and turn it to the full lock the photos or the data sheet give, about 35 degrees. Check that the tyre clears the arch at full lock.
- **Record the suspension travel** up and down from the rest height, from the data sheet or as a stand-in of about 8 cm each way, and move each wheel through it to check the arch.
- **Record each wheel's radius and width** from the tyre size, since the physics wheel uses them and not the mesh.
- **Keep the brake disc and calliper off the spin node,** so the calliper stays still while the wheel turns.

## Collision

- **Build the collision hull as a few convex pieces:** the lower body, the cabin, and the bonnet and boot where they stand apart. A single convex hull fills the space above the bonnet, and a mesh of the visual body is too costly and catches on kerbs.
- **Leave the wheels out of the hull,** because the physics wheels are rays or cylinders of their own.
- **Keep the hull's underside at the real ground clearance,** so the car crosses a kerb as the real one does.
- **Add simple collision for an open door** only when the game lets doors hit things.

## Mass

- **Record the kerb weight from the data sheet.**
- **Place the centre of mass** between the axles by the front-to-rear weight split, on the centre line, at a height of about 0.5 to 0.6 m for a car and higher for an SUV or a van. Mark the height as a stand-in when no source gives it.
- **Check that the car does not tip at rest or in a steady turn** on the test ground. A centre of mass set too high tips it, and one at the ground makes it handle like a toy.

## Levels of detail

Set a triangle budget per level in the brief, and measure each level:

| Level | Seen | Starting budget | What it keeps |
|---|---|---|---|
| Hero | the driven car, and close views | up to the full model | Everything, with the full interior. |
| Near | cars within a street's length | about 40 % of the hero | Separate wheels and lamps; a simpler interior. |
| Mid | cars across a square | about 10 % | One body, round wheels, flat lamps, a dark interior block behind real glass. |
| Far | traffic in the distance | under 2,000 triangles | The silhouette and the colours. |

- **Protect the silhouette, the wheels' roundness and the glass line** in every reduction.
- **Render each level beside the next from its switching distance,** and accept it when no change shows.
- **Let the engine make its own levels** only when its result passes the same test.
- **Count the draw calls of the hero level,** since each material on each part costs one.

## The driver

- **Place `seat_driver` at the seat's hip point,** on the side the market drives on.
- **Place `eye_driver` where a seated driver's eyes are,** about 0.65 m above the hip point, and check the view from it: over the dashboard, through the windscreen, to both mirrors.
- **Place `entry_driver` on the ground** beside the driver's door, clear of the door's swing.
- **Check that a figure of average size fits:** seated at the hip point with its hands on the wheel and its head under the roof.
- **Give the steering wheel its own node,** turning about the column's axis.

## Lights

- **Give each light its own emissive material or node,** so a script switches the head, tail, brake, reverse and each indicator light alone.
- **Take each light's colour from the night photos:** white or warm head lights, red tail and brake lights, amber indicators.
- **Make the brake light brighter than the tail light** in the same lamp.
- **Add a light source for each head lamp** in the engine, aimed at the road, and check its pool on the ground at night.

## The first-person interior

From `eye_driver`, the player sees the cabin for the whole drive.

- **Model what the eye point sees:** the dashboard and its instruments, the steering wheel and its column, the centre console, the door cards, the seats, the pillars, the roof lining, and the mirrors.
- **Keep the texel density of the dashboard at the hero level's,** because it fills a third of the view.
- **Check every pane from inside:** the glass is clear both ways, and no inner face is culled.
- **Check the mirrors' places** against the interior photos.

## Export

- **Export as glTF binary,** Y-up, in metres, with the node names above, the materials named by class, and the custom properties as extras.
- **Check the exported file's contents:** the nodes and their origins, the primitives per material, the triangle count per level, and the image sizes.
- **Load it in the engine and fix the export, not the scene,** when something is wrong: an engine import that needs hand edits breaks on the next export. `webgl-delivery.md` > 'Other engines' lists the faults an engine such as Godot finds in a glTF.

## The drive test

Run the test in the engine, on a test ground with a flat area, a kerb, a slope and a wall, and record each line as pass or fail:

1. **Rest:** the car spawns on its four wheels at its real ride height and stays still.
2. **Drive:** it accelerates, brakes to a stop, steers both ways at full lock and reverses.
3. **Wheels:** each wheel spins with the speed, the front wheels steer, and no wheel cuts its arch over the kerb.
4. **Ground:** it climbs the kerb and the slope without sinking, bouncing off or flying.
5. **Contact:** it stops against the wall and does not pass through it.
6. **Stability:** it does not tip in a steady turn at city speed.
7. **Entry:** the player walks to `entry_driver`, the door opens, the player sits at `seat_driver`, and leaves the same way.
8. **Views:** the first-person view from `eye_driver` and the third-person view both show no hole, no culled face and no clipping.
9. **Lights:** each light switches alone, by day and by night.
10. **Paint:** each palette colour repaints the paint-only parts and nothing else; a fixed livery refuses a repaint.
11. **Cost:** the frame time stays inside the budget with the planned number of cars in view, each at its level.

Record a short capture of the test in the checkpoint.
A failed line is a fault for the pass loop, with one cause per pass.

## Buildings and ground

A building or a stretch of ground that a player walks on takes these nodes:

| Node | What it is |
|---|---|
| `collision` | The parent of the collision solids: a few per wing, and the walkable ground with its kerbs, steps and ramps. |
| `door_<name>` | A door a player uses, with its origin on its hinge line. |
| `entry_<name>` | Where a player stands before that door, on the ground. |
| `light_window`, `light_lamp_<name>` | The lit windows as one emissive material, and each lamp's light. |

## The walk test

Run the test in the engine, and record each line as pass or fail:

1. **Ground:** a player walks every footway, square and path of the area without falling through or catching on a join.
2. **Edges:** the player steps up each kerb and stair, and no step is higher than a player can climb where the real place has none.
3. **Walls:** the player cannot pass through a wall, a fence, a trunk or a piece of furniture.
4. **Entries:** each door opens from its entry point, and the player goes in and out.
5. **Seams:** the edge between two areas has no gap, step or hole.
6. **Night:** the lit windows and the lamps switch on, and the ground under a lamp is lit.
7. **Cost:** the frame time stays inside the budget at each viewer position.

