# Car look

The look is rebuilt per material class, one rule per class, from the photos of this trim.
A rule rebuilds its material from nothing, so a base's lost or wrong textures never leak through.
Change the look in its own pass, after the build's checks pass, so a shape fault is never judged under a new colour.

## Mapping the base's materials

1. List the base's materials with the faces each one covers. When an earlier car's base came from the same author, start from that car's look rules: one author reuses material names, and an earlier car's rules were a near-complete start.
2. Map each material to a class below, by its name when the name says what it is.
3. When the base paints every part from one image of flat swatches, split each material by the swatch under each face first; each swatch is one real material.
4. When names say nothing, map by the material map of the review views.
5. List what the base draws in textures and not in geometry, such as rims, lamp internals and its own plates. A look rule that rebuilds the material hides them: keep the texture for a part you keep, and remove the base's own plates before you add yours.
6. Check that no material is left unmapped.

## The classes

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

## The paint palette

A car's paint is one material, named `paint`, driven by parameters, so a game can repaint the car in its real colours.

- **Name paint-only parts apart from fixed parts.** The body shell, the painted panels and body-coloured mirror caps or handles use `paint`. Trim, glass, lamps, tyres, rims and badges never use it, so a recolour never touches them.
- **Drive `paint` by three values:** the base colour, the flake of a metallic or pearl finish from 0 to 1, and the clearcoat from 0 to 1.
- **Give each car the factory colours of its exact model, generation and market,** each with the maker's colour name and paint code. Take the list from the maker's configurator or price list for that market and model year, then the code and a colour value from a paint-code database or a touch-up paint maker. Record each source.
- **Measure each colour's value from photos of a real car in that colour in daylight,** where such photos exist, and not from a sales swatch, which is brighter and more saturated than the paint.
- **Invent no colour.** A free custom colour belongs to the game's picker, labelled custom, and not to the palette.
- **Fix the paint of a livery,** such as a taxi's: its palette holds the livery's colour alone.

Write the palette in the facts, and export it in the glTF's root node extras:

```json
{
  "paint_palette": [
    {"name": "<factory colour name>", "code": "<maker code or empty>", "hex": "#rrggbb",
     "finish": "solid|metallic|pearl", "flake": 0.0, "clearcoat": 1.0}
  ],
  "paint_default": "<name>",
  "paint_fixed": false
}
```

Set `paint_fixed` to true for a livery.
Render the review set in `paint_default`, the colour the photo set shows.

## Plates

Draw each plate as its own texture, with an embossing map, from the country's real layout.

1. **Measure the layout on a head-on photo of a plate from the market:** the plate's size, the border, the country band, the character height, width, stroke and spacing, and how the groups are spread. Record the millimetres in the kit, so every car of that market shares one plate tool.
2. **Use an open typeface that follows the country's standard.** A plate drawn from measured millimetres in such a face reads as real at once; a made-up texture never did.
3. **Invent the number in the country's real pattern,** and give each car its own. Never copy a number from a photo.
4. **Put the plate on the base's own plate holder,** found by ray-casting, standing a few millimetres off the bumper.
5. **Check the front and the rear,** each readable from outside, left to right.

| Market | Size, mm | Layout to measure |
|---|---|---|
| Türkiye | 520 × 110 | A blue band with TR on the left; black characters about 80 high; a province number, letters, digits. A taxi's letter group starts with T. A fleet has its own pattern too, such as a city bus's 34 TN and four digits; read it from the fleet's photos. |
| Most of the European Union | 520 × 110 | A blue band with the stars and the country code; each country has its own typeface and grouping. |
| United Kingdom | 520 × 111 | White at the front, yellow at the rear. |
| United States and Canada | 305 × 152 | A state's or a province's own design. |

Check each size and layout against a photo before use, because countries allow more than one size.

## Liveries

A livery is the look of a variant, such as a taxi, on a car that already passes the bar.

- **Collect the variant's photos first:** the paint, the roof sign, the door markings, the plate.
- **Paint:** the variant's colour, measured from its photos.
- **A roof sign:** a small lit box as geometry, with its text on both faces reading the right way.
- **Door markings:** drawn from the photos as flat shapes and text in a font, one unit made once and reused on each door, and parented to the door so it swings with it.
- **A variant's plate pattern,** where the market has one.
- **An operator's livery on a long vehicle:** its colours, its logos and its fleet number, drawn as text and shapes from the photos like the door markings.

## Text

Never let an image model invent text, a badge, a logo or a plate, as `painted-projection.md` > 'Inscriptions and emblems' says.
Keep the maker's badges as the base's own geometry, where the brief's identity rules allow brands.
