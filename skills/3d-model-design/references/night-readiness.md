# Night readiness

A model is night-ready when it reads correctly by day and under its own night lights, with each lit subject lit like its real lighting system.
Make the model night-ready as part of its build, not after it, because fixtures and glazing are geometry and materials that the day passes would otherwise leave out.

## The model

- **Model each fixture as geometry,** such as a lamp, a floodlight or a strip, and place each light on its fixture.
- **Give glazing its own material,** so lit windows can glow without lighting the wall around them.
- **Keep base colour apart from light colour.** A surface keeps its day base colour at night, and the light carries the colour, so one material serves both views.
- **Write the subject's fixture list in the facts:** each fixture's type, place, direction, count and colour, each with its source.

## Light colour and power

- **Use night references from the current lighting system,** and date them, because a lighting renewal changes colours and directions. A photo from before a renewal teaches the wrong light.
- **Measure light colour from the night photos** as the difference in log-chroma between zones of one photo, so the camera's white balance cancels. Calibrate it with a lamp of known type in the frame where one exists.
- **Set light power from a target illuminance in lux,** not by eye, so lights agree across models.
- **Tune night materials in linear terms under the night stage light,** because a linear 0.3 is still 58 % in sRGB. A colour tuned to a photo exposed for the city's lights reads as a pale slab.
- **Split a surface's light into direct, transmitted and bounced** before you change the surface. On one surface the split was 9 %, 38 % and 62 %, so its lamp was not the cause.
- **Remember that a holdout still lights the model:** surroundings left out of the alpha still bounce light. Keep holdouts out of diffuse and glossy rays when only their silhouette should count.

## The night ruler

Score the night view with its own measures beside the day ones: the colour temperature per zone, the luminance ratios between zones, and a vertical brightness profile per lit face.
Compare each lit subject with its night photos in place, brightness and colour.

## Delivering lights to WebGL

- **Bake the lights into emissive materials** and light maps for a WebGL budget, and keep real lights for the few that cast moving shadows.
- **Draw small lights as geometry,** such as one instanced mesh of soft quads, not as texture pixels. Lamp pools on a coarse texture blurred into blotches; quads keep their size at any distance for one draw call.
- **Turn off mipmaps on a sparse emissive map seen at grazing angles,** because its smallest mip levels average the whole map and make far surfaces glow.
- **Offset a ground decal by units only, with a small lift.** A slope-scaled offset pushes the decal through what stands in front of it at low angles.
