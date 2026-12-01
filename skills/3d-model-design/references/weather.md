# Time of day and weather

A model is weather-ready when it reads correctly by day, at night and in its planned weather, each beside dated photos of that weather.
Build the day first, then add a time or a weather as a variant beside it, so a review compares the two under one camera.
Night has its own reference, [night-readiness.md](night-readiness.md).

The values here are adapted from the `blender-time-of-day` and `blender-weather-fx` skills of EL4CTEO/blender-skills at `ab601e2`, MIT, which cite Lagarde for wet surfaces, Gunn and Kinzer for drop speeds and Koschmieder for visibility.

## Sky and sun

- **Light one scene with one sun.** A sky texture's own sun disc also lights the scene in Blender 5.3, so turn it off when a sun lamp is the sun, and clamp an HDRI's sun for the same reason.
- **Take the sun's colour and strength against the sky from one model,** so the sky and the sun agree: a sun at sunset is about RGB (1.0, 0.22, 0), at noon about (1.0, 0.86, 0.68).
- **Set a time's brightness on a grey card,** not by eye: meter an 18 % grey between the ground and a wall that faces the sun, and scale the environment's light so the card lands at the time's level. Practical lights keep their real power and read correctly against it.
- **Put the sun to the side or behind the main view.** Front light flattens form; a low sun gives long shadows and a warm key against a cool sky.
- **Give practical lights real colour temperatures:** sodium about 2000 K, tungsten 2700 K, warm LED 3000 K, neutral LED 4000 K.

## Fog and haze

- **Set fog density from visibility:** extinction per metre = 3.912 / visibility in metres. Clear air is 5,000 to 20,000 m, haze 1,000 to 3,000 m, mist 500 to 1,000 m, fog 100 to 500 m.
- **Use the engine's height fog in real time,** with the same extinction, and a volume only in an offline render.
- **Light shafts need four things:** a strong key, something to occlude it, forward scattering, and volumetric shadows.

## Rain

Rain reads from four layers together: haze, falling streaks, splashes on the ground and wet reflections. Any one alone looks fake.

- **Make every surface wet by its porosity.** Porous materials, such as asphalt, concrete, stone, brick, wood and fabric, darken by 20 to 50 % as water fills their pores. Metal, glass, plastic and car paint do not darken; they only gain a water film.
- **Add the water film as a clear coat,** and lower roughness under it. A still film is roughness 0 to 0.05, a rippled one 0.05 to 0.15, with IOR 1.33.
- **Put puddles on faces that look up and in low places,** as a mask. Inside a puddle the surface is a mirror, about roughness 0.02, and the material's own relief is flattened, because water fills it. A thin darker rim round each puddle sells it.
- **Add rain streaks under sills and copings,** as runs of the water film down walls.
- **Draw a falling drop as a streak,** speed times half a frame long: rain falls at about 7 m/s, 9 m/s when heavy, so a streak at 24 fps is about 15 cm. Tilt it with the wind, 2 to 5 m/s for a slant.
- **Light rain from behind or the side,** against a darker background, such as street lamps or a bright sky behind it. Rain lit from the front disappears.
- **Keep the visible density low:** 5 to 80 streaks per cubic metre from light to storm. A storm reads better with haze and wind than with more drops.
- **Clear the drops nearest the camera,** about 1.5 m, because huge blobs ruin a shot.

## Weather in a real-time engine

Weather in a game is the engine's own system: particles, post-processing and material parameters.
From Blender, deliver meshes and masks that the engine's shaders read, never rain or snow as geometry.

- **Write a weather mask per vertex,** such as R for puddles, G for snow and B for wall streaks, and export it as the active colour attribute, linear.
- **Drive the wet look in the engine's material** from that mask and one global wetness value: darken the porous base colour, lower roughness, flatten the puddles' relief.
- **Draw rain as GPU particles that collide with the depth buffer,** with ripple decals on the ground: in Godot, `GPUParticles3D` with a collision heightfield and a `ShaderMaterial` that reads `COLOR`.
- **Lift puddle decals 2 mm or more off the ground,** never coplanar.
- **Hold rain to the frame budget,** with the planned number of viewers' cameras, and measure it as `webgl-delivery.md` says.

## The weather ruler

Score a weather variant beside dated photos of that weather in the same place, with its own measures beside the day ones: the darkening of each porous class, the share of ground that mirrors, and where the puddles lie.
A day ruler cannot see a wet pass, so build the weather ruler before the pass, as `decision-rules.md` > 'What the ruler can see' says.
