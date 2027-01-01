# House map

The House view, the first tab of the Home dashboard (`cerbrus-home`), shows the house in 3D, with a slider that cuts it open at the attic, the first floor or the ground floor. Our own card, [House Card](https://github.com/Cerbrus/house-card), draws it in 3D and 2D from the files in `www/house` ([ADR-0063](adr/0063-show-the-house-with-house-card.md)). How the view, the card and the files belong together is under [House Card](#house-card).

The generator in `tools/house-map` writes the house as a source folder of House Card ([ADR-0068](adr/0068-write-the-source-folder-of-the-house-directly.md)); `house-card.py` has the card build it. How the card draws all this is described in its own repository.

What each marker shows and does is in [dashboards.md](dashboards.md#house).

## Files

| Path | Contents |
| --- | --- |
| `www/house/` | The house, the models and the devices for House Card. Generated, never edited by hand |
| `tools/house-map/house.py` | The generator: first floor, attic, outside, roof and markers |
| `tools/house-map/ground-floor.json` | The size and walls of the plan, the ground floor with its badges, three plain models and the 2D symbol of the stairs, in the words of House Card. A device key such as `entity` stands on the thing itself |
| `tools/house-map/source.py` | Writes the source folder: the house, a file per floor, the devices apart from them, and a file per model |
| `tools/house-map/models/` | The furniture models by theme (`seating`, `storage`, `office`, `bathroom`, `laundry`, `kitchen` with the utility room, `heating`, `stairs`, `candle`, `decoration`, `electrics`, `wardrobe`, `lego`). `__init__.py` lists them all, `parts.py` has the helpers and shared colours, `symbols.py` the 2D symbols |
| `tools/house-map/detail/` | The detailed models: made of meshes with drawn pictures on them, baked to `models/` and `images/` in that folder |
| `tools/house-map/house-card.py` | Makes the files in `www/house` for [House Card](#house-card) |
| `tools/house-map/showcase.json` | The badges the [showcase of the card](#showcase-of-the-card) may show |
| `tools/house-map/materials.json` | Where the studs stand in the stud walls |
| `tools/house-map/check.mjs`, `check.txt` | Automatic check of the house in House Card, in a headless browser, and its expected result |
| `tools/house-map/render.mjs`, `stage.mjs` | Pictures of the house from any angle, and the page that this and the check share |
| `tools/house-map/demo/` | Records the [demo video](#demo-video) |
| `www/house/models.json` | All models, one per line, so that a change to a model shows as one changed line in git |
| `tools/house-map/build/` | Build output, ignored by git: `source/`, the house before House Card packs it |

## Using the map

- All controls float over the map: 2D, 3D and the styles in the bottom left corner, everything else on the right. On a map up to 600 px wide the styles sit in the top left corner and the buttons are larger. On a phone the markers and room names are drawn twice as large.
- Drag to turn and tilt, scroll or pinch to zoom, drag with the middle button, Shift or two fingers to move. A tap on a room zooms to it, a second tap goes back. The arrows above the cube turn a quarter. The house button (Reset view) returns to the start on the floor that is shown, in Solid and with lowered walls.
- The **view cube** next to the zoom buttons turns with the house, in 3D. A click on a side looks straight at that side, on Top straight down, on an upper edge at 45 degrees, on an upper corner diagonally at 35 degrees, and on an upright edge at two sides at eye level. The bottom edges and corners belong to the side or upright edge above them, because the view never goes below the ground. Dragging the cube turns and tilts too. Left and Right are as seen from the street.
- The **slider** cuts off the top of the house and picks the floor at the same time ([ADR-0056](adr/0056-pick-the-floor-of-the-house-map-with-the-slider.md)). It follows the pointer without stops. Its labels glide to a fixed height and centre that floor: 64 cm above the attic floor, or 24 cm below the floor above. That is 1 cm above the ceiling lights, and 1 cm under the flat roof of the extension and the boards around the stairwell, so nothing of the floor above shows. **Roof** shows the whole house. The floor that is cut open is the current one: its label lights up, its markers and room names are shown, and its things can be tapped. When the view is moved by hand, dragging the slider leaves it where it is; only a label centres it again.
- **Lower walls**, only in Solid, cuts the outer walls of the current floor between the viewer and the rooms to half their height. The browser remembers it.
- 2D draws the walls at their true thickness and the furniture from low to high, so what is higher covers what is lower. The height that counts is that of the largest surface of a model, such as the seat of a chair, or a chair would lie on top of the table. 2D has no slider, only the names of the floors. The roof has no 2D drawing.
- The styles, in the order of their buttons: **Solid**, the one the map opens with and returns to with Reset view, draws closed walls, lowered or not; an inner wall that ends at a lowered outer wall slopes down to it over 125 cm. **Transparent** draws see-through walls, **Outline** draws lines only, with a line on every seam of roof tiles, shingles, ridge tiles, boards and roofing felt, **Wireframe** draws every edge of every triangle of the floor that is shown, without anything hidden. In 2D the first one is called Normal.
- In **Transparent** the walls of a floor are merged into one shape, so nothing shows where walls meet. This needs walls that run along `x` or `y`; a slanted wall is not supported there.
- In **Solid** an outer wall is brick on the outer half and wall colour on the inner half, also around a window, where the window frame is the border. The tops of the walls show what they are made of. Outer walls have two layers of bricks with a gap: facing bricks outside and white bricks inside, or white on both sides towards the neighbours. Inner walls are one layer of white bricks, panels under 7 cm stay plain. The bricks continue those of the wall below them. At a corner the outer bricks of the front and back walls run through, and the bricks of the side walls end against them. The gap is closed for 10 cm next to a window or door and 7 cm above it. The chimneys work the same way, with sooty bricks: those on the roof and the two channels on the first floor.
- The stairs, the cupboard under them and the doors of the meter cupboard and the boiler cabinet are solid, and turn see-through while the view is within 45 degrees of looking straight at the cupboard behind them (`reveal`, below).
- Changing floors keeps the angle and moves the centre of rotation to that floor. The floors below stay visible.
- **Lighting** turns the [lighting](#lighting) on or off. The button above the styles shows the time it is drawn for and opens two sliders, for the time and the day; "Back to now" and Reset view return to the present. Both controls only show in Solid and Transparent.
- **Doors** open and close one by one with a click or tap on their handle, which turns green under the pointer. The sliding door and the door of the boiler cabinet have no handle, so the whole door reacts; so does a cupboard door seen from the inside, where it has no handle. A handle that is hidden behind something does not.
- **Open doors** opens all of them, or closes them when at least one is open: the inner doors, the front and back door, the door of the cupboard under the stairs, the boiler cabinet and the shower, in all 3D styles. The meter cupboard stays closed. Reset view closes them.
- The browser remembers the style, Lower walls, Lighting, the open doors, and the view of each floor.

## Lighting

The map is lit by the sun as it stands at that moment, and by the lamps that are on ([ADR-0057](adr/0057-light-the-house-map-with-the-sun-and-the-lamps.md)). Only Solid and Transparent have it.

- **Sun:** the card calculates its height and direction from the date and the location in Home Assistant's own settings, so no coordinates are in the repository. The result is within 0.02 degrees of `sun.sun`. `lighting.front` on the card is the compass direction the front of the house faces: 110, measured with the compass of a phone. The outline of the building on a map gives 123; the owner chose the phone. 120 was tried on 2026-12-28 and made the sunlight reach further into the front room than it really does.
- **Opened house:** a floor is lit as if the roof and the floors above it are still there, so the sun only comes in through the windows. A closed shutter keeps it out.
- **Clouds:** the cloud cover of the entity in `lighting.clouds` weakens the sun and makes the sky grayer. A chosen time always has a clear sky.
- **Night:** a dim blue light keeps the map readable.
- **Lamps:** a lamp with an `entity` follows it. A lamp without one is on from sunset to midnight, and the card gives it a small bulb without a label: a tap switches it in the open card only, nothing is sent or kept. Lamps with the same `switch` in `house.py` are on one wall switch and go together: the six spots of the living room, the two standing lamps, the six spots of the kitchen, and the bathroom with the shower. The colour of a lamp is its `kelvin`: 2700 unless given, 2400 above the dining table, 2200 at the two outer doors, 4000 under the kitchen rack, at the washbasin and in the attic. To connect it to a new switch, give its line in `house.py` an `entity`. In daylight the lamps are drawn weaker. There can be 26. A row of ceiling spots is one light source, stretched over the row (`row`, made with `spots()` in `house.py`); its shadows are drawn from the middle.
- **Shadows** are pictures of the distance to the sun or a lamp, and are only drawn again when something changed: for the sun when it moved a quarter of a degree, for both when a shutter or a door moves.
- The thin bright line on the wall of the toilet is real: the lamp next to the front door shines through the 12 cm opening of its window.

## Labels

- Every marker label sits on the right of its marker, in the same size and colour. `LABELS` in `house.py` says what it shows: a value (shutter position, temperature, power, state of the alarm) or the name. The 3D printer shows both.
- In 3D a label is hidden while it would cover another marker or label. Values go before names, and a name also gives way to a room name. Zooming in or turning brings it back.
- All room names have one size, `ROOM_NAME` in `house.py`. They hang 200 cm above the floor, so a name falls in the opening of its own room from every side; `nameHeight` on an area changes that. The one of the meter cupboard hangs above its markers.

## Coordinates

- Centimetres. `x` runs to the right, `y` towards the street, height upwards. The plan is 680 × 1000.
- `base` is the height of a floor above the ground floor: 0, 275 and 550. Heights of furniture and markers count from their own floor.
- Window sills are a fraction of `wallHeight` (250) on every floor.
- `house.py` places things in the units of the measured drawings (`f.put`, `f.between`, `f.area`), which `X()` and `Y()` convert to the plan. `f.raw` takes plan coordinates and the middle of the piece.
- A model is drawn with its front towards `+y`. Angle 0 faces the street, 90 faces `-x`, 180 the garden, 270 `+x`.

## Our own keys in the configuration

Keys that House Card got for this house.

| Where | Key | Meaning |
| --- | --- | --- |
| Card | `lighting` | `front`: compass direction of the front of the house, `clouds`: weather entity with a `cloud_coverage`. Without it there is no lighting |
| Floor | `lamps` | The light sources: `id`, `at` (`[x, y, height]`), `kelvin` (colour temperature), `power`, `reach` in cm, `entity`, `switch` (lamps with the same name go together), `row` (`[x, y]`, half the length of a row of spots), `low` (how far below its floor it still shines, for the pit under the stairs), and `outside` for a lamp on an outer wall. Made with `lamp()` in `house.py` |
| Furniture | `lamp` | `id` of the light source it belongs to: its parts with `glow` shine while that is on, otherwise its `lining`, otherwise the whole piece |
| Model part | `glow` | `true`: this part of a lamp gives the light |
| Furniture | `flue` | `left` or `right`: a block that is a hollow chimney, with the neighbours on that side. `inside`: only the hollow, in a chimney breast made of walls; only in Solid, and it follows the walls when they are lowered |
| Furniture | `shadow` | `false`: casts no shadow, as the poles of the two standing lamps, which would throw a wide one from so close to their light |
| Floor | `pits` | Holes in the ground floor, as `[x, y, x, y]` of two corners. Everything below the floor is only visible through them |
| Furniture | `hanging` | `true`: the slider does not flatten it, it stays at its height as long as its floor is shown, as the lamps in the attic |
| Floor | `base`, `storey`, `height`, `pitch` | Height above the ground floor, distance to the next floor, wall height, slope of the walls under the roof |
| Floor | `whole`, `roof` | The view of the whole house, and its roof with tiles and solar panels |
| Furniture | `outside` | `true`: a detail on an outer wall. It hangs on the nearest wall and is lowered or hidden with it; without an entity a tap goes through it to what is behind. `"always"`: a normal piece, such as the flat roof. Never in 2D, whatever the value |
| Furniture | `flat` | Only in 2D |
| Marker | `facing` | Direction `[x, y]` of its wall; the marker hides when the wall faces away |
| Opening | `leaf`, `offset`, `panes` | A panelled door with glass (`panes`) and optionally a panel `between` them, `patterned` for glass that bends what is behind it, `knob: true` for a round knob instead of a lever on the outside, its place in the wall, the number of panes of a glass door |
| Opening | `swing` | How a door opens: `hinge` (`1` or `-1`, the end of the opening with the hinges), `side` (`1` or `-1`, the side it opens to), and optionally `turn` in degrees (90) and `depth` of the frame. Without it a door stays closed |
| Opening | `slide`, `lever` | How far a sliding door moves along the wall, and the color of the handles on both sides |
| Opening | `closet` | `true`: the door of a cupboard, with a handle only on the side it opens to |
| Furniture | `door`, `swing` | `door`: `id` of the door it moves with. `swing` makes the piece the door itself: `at` (`[x, y]` of the hinges), `turn` in degrees and optionally `handle` (`[x, y, height]`) |
| Model part | `moves` | `true`: only these parts of a piece with a `door` move, as the rollers on the rail of the sliding door |
| Opening | `panes.foot` | Height of the bottom rail of a glass door when it differs from `stile`; `0` lets the glass run to the floor, as in the meter cupboard |
| Opening | `shutterOffset` | Distance in cm from the middle of the wall to its shutter, towards `+y` |
| Opening | `slit` | Width in cm that the outer brickwork leaves open; the rest of the window sits behind the bricks |
| Furniture, wall, opening | `reveal` | Fades to `opacity` while the viewer is within 45 degrees of the direction `facing` `[x, y]`; only on the floor that is shown, never in Outline |
| Wall | `cove` | Lowered part of the ceiling on the right side of the wall: `from`, `to`, `low` (height of its underside), `depth` and `lights`. It is drawn and hidden with its wall |
| Wall | `columns` | Brick columns on its outside: `side` (`left` or `right`, as for `finishes`), `from` and `to` (plan coordinate along the wall). They are as high as the wall, and are only lowered when both their wall and the side wall at that corner are |
| Wall | `brick` | Colour of its bricks when they differ from the house, as on the extension |
| Wall | `shared` | `true`: its outside borders the neighbours, so it is drawn as a cut surface (gray with slanted lines) instead of brick. Every other outer face in the same plane (a brick column, the end of the front or back wall) follows. `house.py` sets it on the side walls of every floor and of the extension |
| Wall | `lowersWith` | List of outer walls: this wall is lowered to the same height as soon as one of them is, like the pipe cove in the toilet |
| Wall | `shelves` | Shelves between inner walls that end at this outer wall: `x` and `y` (from and to, plan coordinates), `low`, `tall` and `color`. They disappear while the wall is lowered, like the shelf, ceiling and rod of the built-in cupboard in the den (`f.shelve` in `house.py`). The same shelf as furniture gets `flat` for the 2D drawing |
| Wall | `indoors` | An outer wall with a room on both sides, so without bricks on its faces, as between the kitchen and the utility room. The value is the direction `[x, y]` of its former outside, for the bricks on its top |
| Wall | `frame` | What is inside a wall that is not made of bricks: `studs` (gypsum boards on metal studs with rockwool) or `pipes` (the wall next to the shower: blocks, studs, rockwool and pipes). With `studs`, `bricks` is the plan coordinate up to which the wall is white bricks instead, as at the chimney. |
| Wall | `niche` | A box in the wall, open on its `side` (`left` or `right`, as for `finishes`): `from`, `to` (plan coordinates), `low`, `tall`, `depth` (inside), `proud` (how far it sticks out), `color` and `hole` (how deep the wall behind it is open). It is cut and lowered with its wall. The same box as furniture gets `flat` for the 2D drawing |
| Opening | `hammered` | `true`: a window with bumpy glass, as in the bathroom and the toilet |
| Opening | `foil` | Height in cm of the privacy foil on the lower part of the glass, as in the office. It looks like the frosted plastic of the waste bin there |
| Opening | `frame` | Width in cm of the border of a window, 4 when left out |
| Finish, area | `seam` | Plan coordinate where a seam of the 90 cm tiles has to be: along the wall for a finish, `x` for a floor. The seams in the other direction start at the front wall |
| Opening | `sills` | List of window sills and tiles that are lowered and hidden together with the wall: `width`, `depth`, `shift` (from the middle of the wall towards `+y`), `low`, `tall`, `color` and `texture`. The same sill as furniture gets `flat` for the 2D drawing |
| Model part | `soft` | A cushion of `[width, depth, height]` with `round` (radius per direction), and optionally `bulge` and `folds` in cm. Only folds divide its flat middle into more triangles, so a bulge on a long cushion stays small. Made with `soft()` in `models/parts.py` |
| Model part | `grain` | Direction of the wood grain in degrees, `0` along the width of the model |
| Model part | `mirror` | `true` on a `panel()`: reflects the room |
| Model part | `lining` | `true`: also draws the inner faces and leaves the top open |
| Furniture, area, model part, finish | `texture` | `brick`, `roof`, `planks`, `wood`, `birch` (wood with a soft grain), `concrete`, `tiles`, `herringbone`, `fabric`, `cladding` (upright boards), `bitumen`, `stone` (the black sills under the shower door and the toilet door), `quartz` (the kitchen countertop), `slate` (the countertops in the utility room), `ash` (black wood with an upright grain), `doormat` (its ridges run along `x`), `wide-tiles` (rows of 30 cm), `digit` (a part of a clock, see below), `cut` (slanted lines), `ribbed` (the striped mesh of the office chair), `shingles` (the flat tiles of the canopy; the part's `row` shifts every other row by half a tile), `frosted` (milky plastic that blurs what is behind it; only the sides of a part, so give the part `lining` and no lid) or `wallpaper`; see below |
| Wall | `slopeWith` | `{"w2": "w1"}`: where this wall meets outer wall `w2`, it slopes down when `w1` is lowered instead |
| Opening | `type: passage` | A gap without a door |
| Opening | `arch` | A row of upright bricks above the gap: `color` and `mortar`, as in the attic. Only in Solid |
| Wall | `finishes` | List of paint, tiles or wallpaper: `side` (`left` or `right` when going from the first point to the second, `start`, `end`), `color`, and optionally `from` and `to` (plan coordinate along the wall), `top` (height), `texture` and `course` (height of a brick with its joint, 6.5 when left out). Drawn stronger than the wall itself in the Normal style |

A furniture `type` is a model name. A model has a `size` (`width`, `depth`, `height`) and `parts`: `box`, `cylinder`, `extrude` (a floor shape pulled up), `disc` and `profile` (upright shapes with a `y` range), or `repeat` with a `step`. Options per part: `position`, `color`, `alpha`, `taper` (size of the top relative to the bottom), `lean` (shift of the top), `concave` (needed for shapes with a dent), `plain` (front only, no lines), `hidden` (invisible but clickable). A part without a `color` takes the colour of the piece. A new model is a function in the module of its theme plus a line in `MODELS` in `models/__init__.py`. It gets a rectangle as its 2D symbol, unless `OUTLINES` in `models/symbols.py` has a better shape. `chair` and `sofa` have a symbol of the card.

### Lego

IKEA furniture has the name of the product as its key ([ADR-0066](adr/0066-name-models-after-the-product.md)), with `ikea-` in front (`ikea-kallax-1x4`, `ikea-detolf`, `ikea-pax`), and the published size of that product. Two are adjusted: the BESTÅ bench is 40 cm deep, as measured, and the two LACK shelves in the office have the length of their wall part. Only products that the owner confirmed get such a name.

The Lego sets are in `models/lego.py`, one function per kind, with names that start with `lego-`. `Floor.lego()` in `house.py` places them as `(name, x, y, height, angle)` from the middle of a cabinet or shelf. Vehicles have their nose towards `+x`, everything else its front towards `+y`.

- They stay cheap: about 125 triangles per set, 6,700 in total, 15% of the house. A vehicle is a side view pulled to its width, a wheel has eight sides, and both wheels of an axle are one shape.
- They have no 2D symbol and are not drawn in 2D (`outside: "always"`).
- The ten BrickHeadz and their case are one model.
- The Ford and the six large vehicles in the office are traced from side photos, the other sets are drawn by eye.

## Textures

The textures are formulas in the shader of House Card, not pictures, so they stay sharp up close. They fade out when the pattern gets smaller than the pixels, and Outline and 2D do not have them.

- Outer walls get `brick` and the roof gets `roof` and `ridge` by themselves. The sides shared with the neighbours (walls, roof and chimneys) get the striped `cut`. Everything in a colour of `WOODS` (`models/parts.py`) gets the wood texture named there, with the grain along its longest edge unless the part has a `grain`. The rest is set with the `texture` key.
- `digit` draws the clock of the oven. Its parts are the seven segments of four digits, in the colour of the glass; the card lights the ones that belong to the time of the map. `row` says which part it is: 7 × the digit (0 to 3) plus the segment (a to g, 0 to 6), and 28 for a dot, which is always on. The map is drawn again at every full minute. When the lighting shows another moment, so does the clock.
- Sizes: bricks 22 × 6.5 cm with their joint (22 × 8.2 cm in the attic, where the colours also vary less), roof tiles 20 cm wide, ridge tiles 40 cm long, planks 20 × 130 cm running from the front to the back of the house, tiles 90 cm, wide tiles 90 × 30 cm, herringbone 7 × 28 cm, tiles of the canopy 17.9 cm wide in four rows, boards of the green panel 14.6 cm.
- Bricks that break the pattern are separate pieces (`models/masonry.py`), placed with `masonry()` or `mounted()` in `house.py`: the upright row above the front door, the six air vents (24 × 18.5 cm), the sloping dark sills under the windows, and the upright bricks on the street side of the right chimney. The ledge above the canopy, where the wall sticks out 1 to 2 cm, is a single row of bricks: only its shadow line shows.
- The OSB floor of the attic is `bitumen` in the colour of wood: its grains look like the chips.
- A new texture has to be added to House Card first.

## Switches, sockets and alarms

`models/electrics.py` makes the frames from a list of units, seen from left to right: `switch`, `shutter` (up and down), `dimmer`, `socket`, `usb` (a socket with USB) and `network`. `FRAMES` holds the combinations in the house; each is a model called `wall-` plus its units. The white ones in the boiler cabinet and the blocks in the meter cupboard and the attic are separate models.

- `fit()` in `house.py` hangs one on a wall: the point on the wall, the height of its middle, and the direction it faces (0 street, 180 garden, 90 the neighbours at the living room, 270 the neighbours at the stairs). `alarm()` puts a smoke alarm on the ceiling.
- Switches have their middle at 105 cm, the one at the foot of the stairs at 125 cm, and low sockets at 20 cm.
- The shutter switch at the garden window has its middle 19 cm from the corner, calculated from a photo with the size of the frames as the ruler. The frame with sockets below it ends at the front edge of the window sill, as in that photo; the depth of the sill is an estimate.
- They are `outside: "always"`, so 2D leaves them out, and nothing happens on a tap.
- Left out: the sockets of the built-in kitchen appliances and of the freezer, which cannot be seen.

## Measurements

Walls, floors and most furniture come from measurements by the owner or photos. These are estimates; replace them when the real size is known:

- Calculated from photos: the place of the sliding door (84 cm, measured), of the back door, and of the wall between the landing and the built-in cupboard in the den, which follows from the 78 cm of its door
- Heights of the shelves of the bookcases in the den, except the one on the doors (100 cm, measured)
- Depth of the built-in cupboard next to the stairs (45 cm), which follows from putting the stairwell's walls above each other
- Heights of the glass plates in the two display cabinets
- Size of the ThinkPad dock
- Calculated from photos: the height of the green paint in the living room (172 cm), the size and place of the lamp above the dining table and of the painting, the place and height of the toilet window and its outer opening (12 cm), the place of the lamp next to the front door, the width of the brick pier next to the drain pipe, the lowered ceiling above the kitchen worktop
- Calculated from photos with the bricks as the ruler: places and heights of the lamps, mailbox, doorbell and canopy (250 cm wide) outside, and the brick columns at the corners. The depth of the mailbox (16 cm), of the canopy (66 cm) and of the columns (7 cm) is a guess
- Sizes and exact places of the devices: access points, gateway, HomeBase, thermostat, 3D printer, inverter, boiler, hot water tank and everything in the meter cupboard. They were placed from photos
- Switches, sockets and smoke alarms: the heights of the switches and of one low frame are measured, the kinds and most places come from photos. Behind furniture, the places come from the drawing of the electrical installation, which is older than the renovation: behind the sofa, the TV and the glass cabinet upstairs, and the low sockets in the bedroom, the den and the office
- The track lights are the IKEA BÄVE with 5 spots, 120 cm long. Their light point is just below the middle spot: at the height of the spot, its shade throws ragged shadows on the walls. The one in the kitchen hangs where a photo with the hood and the wall rack puts it, and the smoke alarm behind it is at least 10 cm from its end. The one in the utility room is assumed to be the same lamp
- The three jars on the wall rack are IKEA 365+ (17 by 8 by 30 cm) with cruesli, rice and spaghetti; the cruesli is drawn fuller than in the photo, as the owner asked. The black mats on the armrests are IKEA RÖDEBY (65 by 37 cm)
- The sofas (shape and colour), the hand scanner on its stand and the two pairs of shoes in the hall, from photos and a video. The nine loose cushions lie as in the video. The blankets on the sofas are left out on purpose
- The sheepskin on the armrest of the sofa at the window is the IKEA ULLERSLEV (70 by 40 cm) in brown, with the outline of the product photo and its wide end at the front
- The two ceiling spots of the landing (equally far from the front, says the owner), the smoke alarm next to them, and the place and size of the attic hatch, from a photo of the ceiling
- What hangs on and lies under the two coat racks, from photos and simplified
- Heights in the built-in cupboard in the den: ceiling 217 cm, shelf 166 cm, rod 156 cm
- The candle in the living room (50 cm high, plate 40 cm wide), calculated from photos with its 55 cm table as the ruler
- Sizes of the bricks, planks and tiles
- Places of the air vents, vent covers, taps and outdoor sockets, sizes of the sills, the height of the ledge and the tops of the chimneys. The height of a vent comes from a photo with a tape measure
- Sizes and places of the waste bins and the computer in the office, and of the knobs on the wardrobe in the den
- The tiles behind the sink in the utility room: five rows, of 30 cm each going by a photo with the sink as the ruler, from the countertop to the wall of the kitchen
- The sill in the doorway of the toilet: 1.5 cm high and as deep as the wall, from a photo
- The handle, the knob and the clock of the combi oven, from a photo
- The inset sink, the tap and the hob with its zones, what stands on the kitchen counter, and simplified contents of the wall rack above it, from photos. The top of the rack is left empty on purpose, and so are the loose things that change every day
- The gray trim around the bathroom door on the bathroom side, with a post up to the ceiling and tiles up to that post, from a photo
- The drawers under the washbasin, its tap, and the lamp on its arm on top of the rack, from a photo
- The tall kitchen cabinet (237 cm high) and the place of the combi oven in it (134 cm above the floor), calculated from a photo with the oven as the ruler: 59.5 cm wide and 45.5 cm high, the standard size
- Places of the Lego sets, from photos and videos. The long vehicles on the shelf in the office are drawn a little shorter than they are, so that they fit
- The wall between the office and the shower (17.7 cm): 12 cm of blocks, 4.5 cm of metal studs with the pipes and a gypsum board. What is left of the width of the house after the measured sizes (45 cm next to the desk, desk 240 cm, shower 90 cm, wall of the washbasin 9 cm, bathroom 194 cm) is 4.2 cm, spread over the gaps next to the printer cabinet and the desk
- The metal studs, from their print and photos: 7.5 cm deep and about 33 cm apart between the office and the bedroom, 4.5 cm deep and about 30 cm apart next to the shower, all 5 cm wide. The two insulated heating pipes and the yellow electrical pipes run between the first two studs from the street, about 20 cm apart
- The gap in the outer walls (10 cm of the 30 cm), and how it is closed next to and above windows and doors
- The brickwork of the chimneys: 10 cm thick, and 5 cm for our half of the wall between the two flues
- The place and height of the niche in the shower (from the corner to the seam of the tiles, 118 to 150 cm). Its sheet of 1 mm, its inner depth of 9.9 cm and the 2 mm it sticks out are measured
- The front windows: the one of the office is 273 cm wide (measured). The one of the living room is drawn just as wide because they look equal on a photo of the front, and both start 6 cm from the inside of the neighbours' wall
- Heights of the bathroom window (75 by 65 cm, measured), of the ridge under the glass shower door (2.5 cm) and of its knob
- From photos: the side of the hinges and the direction of every door, the height of the handles (105 cm), and the places of the ceiling spots, of the lamp in the cupboard under the stairs, of the strips under the kitchen rack and of the light at the washbasin. The toilet door opens 60 degrees on the map, so it stays clear of the front door
- The cupboard under the stairs, from photos and a video: the step behind the door, the height and length of the two shelves, the top of the tiles (48 cm above the hall) and the gray plates under the stairs. The owner gave the rest: it runs on under the whole staircase, the floor is 72 cm below the hall, white tiles of 33 × 25 cm with a white wall above them, and the floor of the shower and the toilet
- The slats of the shutters (3.8 cm) and the bar at their bottom (4.7 cm), from a photo with the bricks as the ruler
- The width of the landing at the bathroom door: 41 cm of wall, the door (75 cm) and 13 cm of wall were measured, and 93 cm from there to the neighbours' wall. The map has 98 cm for that last one
- Thickness of the gray pole at the stairs (9 cm) and height of the gray boards along the steps

Things that look like mistakes but are right:

- The dining table has four chairs; the fifth one on the photos was temporary.
- The painting in the living room and the hats in the bedroom stay visible when their wall is lowered.
- The floor heating's pipes run from the shower to the bathroom only through the shower's door opening, never under the wall with the washbasin.
- The stairwell has a ledge with an oak shelf on the bathroom side only.
- The door between the hall and the kitchen fills the whole gap between the meter cupboard and the cupboard under the stairs.
- The gray pole at the stairs shows on the side of the steps only; on the side of the landing it is white like the rest of the half wall.
- The brickwork covers most of the toilet window from the outside; from the inside the whole window shows.
- The coat rack stands on one pole; the cupboard wall carries its other end.
- The sliding door is drawn gray while it is still black; it will be painted like the other doors.
- The gray pole, the end of the half-wall and the point where the steps come together are in one place.
- The oak trim on the wall at the top of the stairs runs on past the start of the bathroom wall, to the end of the stairwell.
- The doors of the meter cupboard and of the boiler cabinet show glass when looked at from the front; the real ones are closed.
- The markers of the gateway and the modem, of the three Raspberry Pis and the switch above the meters, and of the devices in the attic are higher or lower than the devices, to keep all of them within reach.
- The display cabinet next to the kitchen stands against the wall where the sockets are, and covers part of them.
- The switch of the attic light is on the landing, between the doors of the bedroom and the office. The attic has no switch and no smoke alarm.
- The lamp in the cupboard under the stairs switches itself, so there is no switch for it.
- The Chromecast hangs behind the TV.
- The worktop with the 3D printer runs on to the back wall, but the drawers below it stop earlier.
- The side window of the utility room used to be lower. Its sill and shutter rails are still at the old height; green boards and an aluminium sill fill the part between.
- The canopy covers the upright bricks above the front door almost completely, as it does in reality.
- The front wall gets no darker bottom rows: what looks like it on photos is shadow.
- The chimneys on the roof are shared with the neighbours: only our half is drawn, with our own pipe close to the neighbours' side and the same cut face as the shared walls.
- The shutter of the side window of the utility room is worked by hand, so it is always drawn rolled up.
- The wall between the kitchen and the utility room stays at full height until the back wall is lowered.
- The chimneys are hollow and black inside; they do not enter the ground floor.

## Changing the map

Needs Python 3 and Node.js. Run everything in `tools/house-map`.

1. Once: `npm install`, and a clone of [House Card](https://github.com/Cerbrus/house-card) with `npm ci`, `npx playwright install chromium` and `npm run build` done. Use the version of the card that is installed in Home Assistant. Its folder is `../../../house-card` in the examples.
2. Change `house.py`, `models/` or `ground-floor.json`.
   After a change in `detail/`: `python -m detail` bakes its models again, or `python -m detail fittings` for one file. It needs numpy and Pillow. A detailed model replaces the simple one of the same name in `models/`, which stays for its size and its 2D symbol.
   A house may use at most 16 images. `house-card.py` therefore packs all drawings into shared sheets of 1024 by 1024, `www/house/textures/sheet-<n>.webp`. `detail/pack.py` finds the places itself: it cuts every drawing to the shape its part shows, turns it by quarters and puts it in the first free spot, largest first. Drawings that overlap on a page of `detail/images/` count as one, so keep unrelated drawings apart there.
3. `python house-card.py ../../../house-card` runs `house.py`, which writes the source folder `build/source/`, has the card check and build it, and writes `www/house`. `npm run build` runs `house.py` alone.
4. `npm run check -- ../../../house-card` opens the house in the card, goes through all floors, styles and doors, and compares the markers and the furniture with `check.txt`. After an intended change: add `--update`.
5. Look at it: `npm run render -- ../../../house-card shots.json "Solid"` writes `build/shots/<name>.png` for each entry of a list like `[{"name": "desk", "floor": "first-floor", "turn": 180, "tilt": 30, "zoom": 7, "target": [230, 940, 90]}]`. `target` is the point in the middle of the picture; the style can be left out. `"doors": true` opens the doors. With `"time": "2026-06-21T09:00"` it is drawn with the lighting of that moment, without it the lighting is off.

## Publishing

1. Build and check the house as above. `house-card.py` prints a `version`.
2. Commit and push; the Git pull app brings `www/house` to the Pi.
3. When the files are on the Pi, set `version` on the card of the House view to the printed value. The other way round, the browser saves the old files under the new version.
4. Run the dashboard export ([dashboards.md](dashboards.md#clone)) and commit it.

## House Card

- The card comes from the Marketplace, as a custom repository. Its own repository describes the card and its file format.
- It reads `www/house/house.json`, `models.json`, `devices.json` and the pictures (`textures/*.webp`) of the detailed models ([ADR-0067](adr/0067-bake-detailed-models-with-drawn-pictures.md)). The view only holds the addresses of the house and the devices, and the `version`. The service worker of Home Assistant shows its saved copy of a file first and fetches the new one for the next visit; a new `version` changes the address of the files, so the first visit gets the new ones.
- Test a new release on the PC before installing it: it goes to the House view directly.
- Update the card before its files when a new release adds keys to them: an older card refuses a file with keys it does not know.
- When a file is missing or refused, the card says which one and why.

## Public demo

- <https://cerbrus.github.io/house-card-demo/> shows the card with this house outside Home Assistant. It is a static page in the public repository `Cerbrus/house-card-demo`, served by GitHub Pages.
- It exists as a test case for the Firefox bugs about shader compile time ([1736076](https://bugzilla.mozilla.org/show_bug.cgi?id=1736076), [2064477](https://bugzilla.mozilla.org/show_bug.cgi?id=2064477)): Firefox compiles the large shader of the card slowly and cannot do it in the background.
- It holds a copy of `www/house` without our devices: its `build.py` leaves out the badges, the shutters and the weather, and gives the lamps invented entity ids. The page stands in for Home Assistant with all lamps on; a click switches a lamp.
- It is frozen on purpose, at House Card 0.2.4 and the house of 2027-01-01: the bug reports point at it, so measurements must stay comparable. Do not update it when the house or the card changes.
- The house files live there and not in the repository of the card, which holds no house data.

### Showcase of the card

- <https://cerbrus.github.io/house-card/> is the live showcase: the current card with this house, on GitHub Pages of the repository of the card.
- A workflow there builds the card from its `master`, fetches `www/house` from `master` of this repository at deploy time and strips the devices the same way. The house is only in the published page, not in the history of that repository.
- It deploys on every push to the card, daily, and on a manual run (`gh workflow run showcase --repo Cerbrus/house-card`). A changed house shows within a day without anything done here.
- It shows the badges, shutters and heating too, under invented entity ids and with made-up states. Cameras, pictures, the alarm, locks, people and trackers are never shown.
- `tools/house-map/showcase.json` is the list of badges that may be shown: `{ "badges": { "<badge id>": { "name", "state", "attributes" } } }`, all three optional. A badge that is not in the list is not shown, so a new badge stays private until it is added here. `name` gives it another label on the showcase, for a label that should not be public. The same file may rename rooms for the showcase: `"rooms": { "<name in the house>": "<name shown>" }`; a name that no room has stops the deploy. `house-card.py` copies the file to `www/house/showcase.json`; the showcase reads it there and does not publish it.
- The strip script there reads `floors`, `furniture`, `lamps`, `badges`, `openings` and `entity` of `devices.json`: tell the agent of the card when that shape changes.

## Demo video

`tools/house-map/demo/` films House Card with the house as the [showcase](#showcase-of-the-card) shows it, and joins ten scenes into one video of 102 seconds, cut to [its music](#the-music-and-adding-or-removing-a-scene). It needs ffmpeg and a clone of [House Card](https://github.com/Cerbrus/house-card) in which `npm run build` has run. After a change to the house, run `house-card.py` first. The folder of the clone is the first argument of every command below, `../../../house-card` in the examples.

1. The recorder first runs `tools/showcase.ts` of the card on `www/house` and films its result, `build/shown/`: invented entity ids and made-up states, only the badges of `showcase.json`, and its room names. So what the video shows is what the showcase shows; change `tools/house-map/showcase.json` to change either. A scene names a device by the id of its badge (`s.set("light-bedroom", "off")`), not by an entity.
2. Change `scenes.mjs`: per scene its length, camera moves, clicks and captions, all in seconds. A click aims at a marker, a door handle, a button, a side of the view cube or a point in the house, not at pixels, so it still hits after a change to the map.
3. `npm run demo -- ../../../house-card` takes a picture per second and puts them on one sheet per scene, `build/demo/sheet-<scene>.jpg`, in about a minute. Check the captions and whether each click hits.
4. `npm run demo -- ../../../house-card full` renders `build/demo/demo-2160p.mp4` in 4K at 60 frames per second, in a little over 20 minutes. With numbers behind it (`full 04 06`) it renders only those scenes and joins them with the earlier ones. From the result it makes two small copies for sharing, `demo-1080p.mp4` and `demo-720p.mp4`, at 30 frames per second. `npm run demo -- small` makes only those copies again.
5. The log must say `errors: none` for every scene. Look at a part of a frame at full size as well: a soft picture does not show on a small one.

How it works, and what goes wrong otherwise:

- `page.js` replaces the clock of the page. Every frame moves it by 1/60 second, so the video is smooth however long a frame takes.
- The scale is set on the browser itself (`demo/stage.mjs`). With the scale of Playwright the page falls back to normal size while it is captured: the text stays sharp, but the 3D picture is drawn small and enlarged. The recorder reports an error when any frame of the 3D picture is not drawn at full size.
- The card draws fewer pixels while the camera moves. `page.js` switches that off by hiding the moves from the view (`turned`). The preview is too small to show it when that stops working; the full render reports it.
- The lighting is fixed at a summer morning (`travel` in `page.js`), or the video would depend on the time it is made. A scene can move the time itself, or drag the time slider of the card as in scene 5. The scenes about the light, the devices, the doors and the shutters follow one day, from morning to night and the next morning, so the lamps are switched when it is dark.
- ffmpeg converts the colours to bt709, or the video turns slightly green.
- `page.js` reaches into the card for the camera, the slider and the doors (`film.space()`). These parts are private, so an update of House Card can break the recorder. The preview shows that.
- `icons.json` holds the drawings of the icons, which come from Home Assistant on the real dashboard. The recorder names any icon that is missing.

### The music, and adding or removing a scene

The song is **Retro** by **Wayne Jones**, from the YouTube Audio Library (in YouTube Studio). Its licence allows it in any video without naming the artist, but not sharing the song on its own. That is why the file is not in this public repository: put it at `build/music.mp3`, which git ignores. Without that file the video is joined without sound.

The song runs at exactly 80 beats a minute: a beat takes 0.75 s, a bar 3 s. `join.py` leaves out the silence at the start of the song, so in the video the beats fall at 0.25 s, 1.00 s, 1.75 s and so on. The picture follows the song in five places:

| In the video | In the song file | Music | Picture |
| --- | --- | --- | --- |
| 0:12.25 | 0:12.73 | the melody starts | the view is dragged round (scene 2) |
| 0:48.25 | 0:48.73 | a breather, without the melody | the day begins (scene 5) |
| 0:54.25 | 0:54.73 | the melody returns | the lamps come on (scene 5) |
| 1:30.25 | 1:30.73 | the beat returns after a second breather | the map switches to 2D (scene 9) |
| 1:40.75 | 1:59.23 | the last note | the closing title (scene 10), then a fade of 0.7 s |

The song is 18 s too long, so `SONG` in `join.py` leaves out 1:36.7 to 1:54.7. Scenes overlap by half a second (`FADE`), so a scene of 8 s takes 7.5 s in the video, which is 10 beats.

To add, remove or change a scene:

1. Give the scene a length of a multiple of 0.75 s plus 0.5 s: 8, 9.5 or 11 s for 10, 12 or 14 beats. Then every later scene still starts on the beat.
2. Put its clicks at 0.25 s plus a multiple of 0.75 s: 1, 1.75, 2.5, 3.25 and so on. The first click needs about a second, for the cursor to get there.
3. Number the scenes again in `name` when the order changes, with two digits: they are joined in the order of their names. Remove the old `.mp4` files from `build/demo`, or they end up in the video too.
4. Make up the difference elsewhere, so the five places above still coincide. The slider, the room tour and the styles have the most room to give. A scene can also be swapped for another of the same length.
5. When the video itself gets longer or shorter, do it in steps of 6 s, and move the cut in the song along:

   | Length of the video | `SONG` in `join.py` |
   | --- | --- |
   | 96 s | `[(0.48, 90.7), (114.68, 121.5)]` |
   | 102 s (now) | `[(0.48, 96.7), (114.68, 121.5)]` |
   | 108 s | `[(0.48, 96.7), (108.68, 121.5)]` |
   | 114 s | `[(0.48, 96.7), (102.68, 121.5)]` |
   | 120 s | the whole song: one part, so `join.py` needs no `acrossfade` |

   Only the cut of now has been listened to; the others follow from the bars of the song. A cut goes from one bar line to another, and the second part starts 0.02 s early because the parts overlap by that much (`SPLICE`).
6. `node demo/beat.mjs` lists when every scene and click falls in the video, and how far it is off the beat.
7. `npm run demo -- ../../../house-card draft` makes a small video with the music in about 4 minutes. Watch and listen to it before the full render.

Another song needs its own beat, sections and cut: measure those first, then change `BEAT` and `FIRST` in `beat.mjs` and `SONG` in `join.py`.
