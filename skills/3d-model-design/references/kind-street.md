# Kind: street

Build the hard ground of a place and what stands on it: roads and paving by class, kerbs, markings, signs, signals, bollards, benches, lamps, shelters, rails and tracks.
This file is the street's entry: its two layers, its stages with a checklist each, its bar and its exits.
The soft landscape beside it is `kind-landscape.md`.

Three failures recur.
The first is the **drape**: a satellite photo laid over the ground, which reads as wallpaper from eye level and scores zero on its own material classes.
The second is the **full grid**: every joint of a paving modelled where the photo shows half of them, which lost points on lines.
The third is the **clean tile**: weathering judged with no photo of that surface in that state, which comes out even and synthetic.

## Parameters

- `<bar-ground>`: a finished stretch of ground that the user accepted, seen from the air and from eye level. When none: line 8 of 'The bar' is left out, and the first accepted stretch becomes it.
- `<bar-furniture>`: a finished station of street furniture that the user accepted. When none: the same.
- `<street-kit>`: the folder of shared street components, such as a bollard, a lamp, a bench and a kerb stone. When none: start one, as `parts-and-components.md` > 'Components' says.

## Layers

| Layer | What it is | Judged from |
|---|---|---|
| Ground | Carriageways, footways, squares, kerbs, steps, markings, tracks, each with its material class. | The air, for class and width; eye level, for joints and wear. |
| Furniture | What stands on the ground, built as components and placed by station. | Eye level, at each station's own photo. |

## Stages

```text
Brief → References → Network → Ground classes → Stations → Surfaces → Review → Passes ⟲ → Game-ready → Delivery
```

| Street stage | Core stage | Product |
|---|---|---|
| Brief | Brief | The area, the surface state, such as dry or wet, and the viewer's positions. |
| References | References and Scorecard | Aerial views with class masks; street photos per station with solved cameras. |
| Network | Blockout | Centrelines, measured widths, kerb lines and levels. |
| Ground classes | Passes | Each area's class and its tiled material. |
| Stations | Passes | Each station's furniture, placed from its solved photo. |
| Surfaces | Passes | Joints, markings and wear. |
| Game-ready | Delivery, for a game | Drivable and walkable collision, kerb heights, lanes. |

### What a street changes in the core

- **The judge:** the score decides a pass, with a score per material class; the visual gate decides whether a stretch or a station is done.
- **Review shots:** per stretch, one aerial shot and one from eye level along the street; per station, the view of its photo, each beside the photo, with close crops of joints and wear.
- **The brief's extra fields,** asked once, together: the area, the surface state, the viewer's positions, day and night, the shared texel density, and where `<bar-ground>`, `<bar-furniture>` and `<street-kit>` are.

## The bar

1. **Network:** each road, footway and square has its measured width and its kerb line, and paved areas that the map lacks are present.
2. **Class:** each area shows its real material class, such as asphalt, setts, slabs or gravel, laid as a tiled material by world position.
3. **Edges:** kerbs are stones with a face of the measured height, and steps and ramps are geometry.
4. **Joints and markings:** the joints a photo shows are present at the measured period and phase, and lane lines and crossings stand where the views show them.
5. **Furniture:** each piece is a component at its measured size, standing where its station's photo has it.
6. **Wear:** the ground reads as used at eye level, in the state the brief names, and not as clean rendered tiles.
7. **Light:** the ground takes the scene's shadows, and lamps light it at night when the brief asks.
8. **Beside the bar:** the ground stands level with `<bar-ground>`, and a station with `<bar-furniture>`.

The user's verdict on the review shots is final.

## Stage checklists

### Brief

- [ ] The surface state is written: dry or wet, and the season. A wet street is a variant of its own, built after the dry one.
- [ ] The viewer's positions are named: aerial, walker and driver.

### References

- [ ] Aerial views have a mask per material class, and paved areas that the map lacks are traced into the masks as a ruler step.
- [ ] Each station has a street photo of the right state, with a camera solved from the photo's own straight lines and tested on held-out lines.
- [ ] Each photo's scale comes from one known length on a known plane, and is tested with things the solve did not use.
- [ ] A ground mask is traced from the photo's own edges, not from the model's projection.
- [ ] The ruler scores each material class, so a ground pass is judged where its materials lie.

### Network

- **Measure each road's width on its own masks, side by side.** Widths voted from the views' masks, per way and side, raised shape by 14 points and the check views by 16; map tags held a width on 16 of 2,880 ways.
- **Score a doubtful fact alone before you build on it.** A kerb height taken on trust lost 4 points, and the pass built on it could not be judged.

- [ ] Every way has a centreline, a width per side and a class, each with its source.
- [ ] Kerb lines, levels and slopes follow the terrain, with no gap or overlap at a join.

### Ground classes

Lay each class as a tiled library material by world position, in place of any photo draped on the ground.
Six tiled materials by class raised one ground from 22 to 39, with asphalt from 0 to 17.

- [ ] Each area has one class, and each class one library material at the shared texel density.
- [ ] A class's colour is the median of its whole mask in the photos, not of a patch that mirrors the sky.
- [ ] The scene's sun casts shadows on the ground; a still scene draws its shadow map once.

### Stations

A station is one place with its own photo: a bus stop, a crossing, a stretch of median.
Build and judge each station on its own, so one that passes is kept when another fails.

- **Place each element by ray casting from the solved camera:** a foot onto the pavement, an arm onto the plane of its mast.
- **Seed a thin element's mask with its own projection,** and clip the result a few pixels beyond it, because a pole against a bright sky leaks into a wide wedge.
- **Make each piece a component,** so every bollard and lamp of the area is one module. Build a component from close photos of that piece and its measured size, from a base model that passes the checks of `construction.md` > 'Base models', or modelled from its profile.
- **Place furniture that repeats between stations by its rule,** as `construction.md` > 'Repetition' says: the count, phase and spacing of lamps, bollards and trees along a kerb, measured at a station and checked on the aerial views.

- [ ] Each station's elements stand within the photo's tolerance of their typed pixels.
- [ ] Each element type is a component in `<street-kit>`, pinned by version.

### Tracks

Rails for a tram or a train are part of the ground.

- **Measure the gauge, the rail's head width and the distance from the kerb** on an aerial view and a street photo, and check the gauge against the operator's published figure.
- **Set a street-running rail flush in its paving,** with its groove as geometry where a walker sees it, and the paving class between and beside the rails from the photos.
- **Build a platform as a kerb of its measured height,** with its edge strip and shelter as a station.
- **Build the poles, arms and overhead wire as components,** placed by their measured spacing.

- [ ] The track's centreline, gauge and rail level are in the facts, each with its source.
- [ ] A wheel set of the published gauge runs the whole line without leaving the rails.

The vehicle that runs on the track has no kind yet and follows the core framework.

### Surfaces

- **Model only the joints the photo shows.** A full slab grid lost 3 points of lines, and the visible joints alone gained 6.6.
- **Fit a joint grid's period and phase to the photo's own joint map** along the projected joint lines; a period read from long segments missed by 5 %.
- **Check a detail's size in pixels at the photo's distance before a pass.** Slab rims and 1.5 mm steps were invisible there, and the pass lost a check view.
- **Get a photo of the same surface in the same state before a wear pass.** Without one, wear comes out as an even dirt.
- **Score geometry and colour in separate passes,** and rebase the second on the kept model when the first is reverted.

- [ ] Joints, markings and wear are each judged on close crops beside the photo.
- [ ] A black measured below any real albedo is raised to about 0.02.

### Review and passes

Judge the ground from the air and from eye level, and each station beside its photo.
Choose each next pass with `decision-rules.md`.

The work ends only in two ways:

1. **The bar:** every line holds, and the user accepts the review shots.
2. **A blocker only the user can lift,** such as no photo of a surface in the brief's state: report it and go on with the other stations.

### Game-ready

- [ ] The ground's collision follows the carriageway, the footway and the kerbs, with each kerb at its real height.
- [ ] Steps and ramps are walkable, and a car climbs a dropped kerb and stops at a full one.
- [ ] Lanes, directions and crossings are data that traffic and walkers can read.
- [ ] Furniture has simple collision; a lamp and a signal have light nodes that switch.
- [ ] Furniture is instanced, and its far level is baked for a group.

**Exit:** the walk test of `game-ready.md` passes, and the drive test's ground lines: in the engine, a player walks every footway and drives every carriageway of the area without falling through, catching on a join or floating over a kerb, by day and by night, inside the frame budget.

### Delivery

- [ ] The ground and its furniture stand on one coordinate system with the buildings and the landscape.
- [ ] The class map, the network and the station data are delivered apart from the meshes.
