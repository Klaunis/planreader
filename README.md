# PlanReader

**Open any floor plan and change it. Move the walls, furnish it, walk through it, cost it. In a browser, on an ordinary laptop, with nothing uploaded.**

## The problem
Interior work starts with a plan, but the plan usually arrives as a phone photo, a PDF, or a CAD file full of notes and dimensions. Before anyone can design, someone traces the walls again, works out sizes, builds the 3D, and starts a cost sheet from zero. When a wall moves, all four go out of date. A home owner can't do any of it, so they agree to a layout they can't picture and a price they can't check.

## Who it's for
- **3D visualisers and interior designers** who redraw plans before the paid work begins
- **Architects** at early design stage, who want 2D, 3D, areas and quantities to stay in step
- **Home owners** who want to see and price their own flat before saying yes

## How it solves it
| Before | With PlanReader |
|---|---|
| Trace the plan by hand | Open the DWG, DXF, DWF, PDF or photo and it draws the walls, doors and windows as things you can move |
| Hunt for the right sheet | It finds every separate drawing in the file and ticks the floor plans |
| Build the 3D separately | The 3D is the same plan. Move a wall and both change |
| Arrange furniture and hope it fits | It furnishes each room so every door opens and every piece can be reached |
| Count tiles and paint in a spreadsheet | Quantities, costs and a shopping list come from the plan |
| Send pictures back and forth | Send one file that opens in a phone browser and can be walked through |

## What it does
- **Opens** DWG (R12 to 2018 and later), DXF, DWF, DWFx, PDF, PNG and JPG. It straightens crooked scans and works out the rooms
- **Sorts big files.** One file can hold dozens of sheets. It shows each drawing, ticks the floor plans, and opens several as floors of one building
- **Reads coloured drawings.** Offices give each kind of line its own colour, so it finds the wall colour and reads by that when the first look falls short
- **Uses what the CAD file knows:** true size, wall and door layers, and the room names written on the plan
- **Edits like a design tool.** Drag a wall and the rooms on both sides follow. Type a room's size and the wall moves. Doors, windows, sliding glass, passages, notes and measurements
- **Starts from nothing, or from a real home.** 222 real layouts are built in, sorted by bedrooms and area
- **Feature walls in one click:** a glowing panel and wall lights behind each bed, slatted wood and a hidden ceiling glow behind each TV, only where the wall has room
- **Several floors**, copied upstairs with one click
- **59 pieces of furniture and lights at real sizes** that stick to walls. 24 of them use 3D models of real products, packed into about 0.7 MB
- **Overlap furniture freely.** In 3D the smaller piece stands on the bigger one, or tucks underneath if it fits. Nothing ends up inside anything else
- **Furnishes every room** with a small model that learned from 10,000 furnished homes, plus hard rules: no blocked door, room to open the wardrobe, a clear way through. A piece that can't meet them is left out, and it tells you. Pieces you placed yourself stay put
- **Lights every room** by the lumen sum designers use, then shows the home at night. All lamps are worked out into one small picture, so 100 lights cost no more to draw than one
- **Live 3D beside the plan.** Move furniture in 3D, change floors and wall colours, set the month, hour and north to see where the sun falls
- **Walk inside** with W A S D or the arrow keys. A garden, city, hills or sea shows through the windows
- **Move with your phone.** Turn the phone to look around and take steps to walk. Phones only allow this on an https page, so use the live link, not the saved file
- **Realistic pictures.** The app follows light as it bounces around the room, on the processor, so no graphics card is needed. Press once: a small first look comes in seconds, it measures how fast the computer is, picks a size that finishes in about a minute, and says what it is doing and how long is left. Finish it as natural, moody or bright.
- **One Find box (Ctrl+K)** reaches every tool, piece, room and look, so the screen stays short
- **Options.** Keep a layout, try another, and compare area, cost and problems side by side
- **A drawing set in one print:** plans, door and window schedule, rooms and finishes, and every wall drawn to 1:50
- **A design coach** that finds common mistakes and repairs them: doors that hit furniture, no space beside the bed or in front of a wardrobe, rooms with no window or door, narrow doors, small rooms. Vastu notes if you want them
- **Seven complete looks** for floors, walls and furniture, changed in one click
- **Learns your taste.** It counts the pieces, sizes and colours you choose, on your device only, and uses them when it furnishes the next room
- **For 3D artists:** saved camera views that survive design changes, lens control, plain white model, 3840-wide pictures and 360° panoramas
- **For clients and families:** one file that opens in a phone browser, so they can walk around the home
- **Costs, carpet area and a shopping list** in full boxes and litres, with your own rates, and a list of the costs people forget
- **Three tool sets:** home owner, designer, architect
- **Says what to buy.** Pick the board, finish and ceiling, and the plan turns into sheets, boxes, slabs, bags of glue and litres of paint, with extra for cutting and full packs only. Type a supplier's minimum order and it shows how much you'd be left with. It warns when a material won't last near water
- **Lists the work in order,** showing only the steps this home needs, so nothing gets broken open twice
- **Fits who you are.** Home owner, designer and architect each get their own steps, from opening a plan to sending it out
- **Works on a phone.** One finger moves around the plan, and a wall or piece moves only after you tap it. Undo is always in view
- **Packs for different people:** family, client, contractor (with the rates left blank), builder or bank, or your own choice of pages
- **Sends out** those packs as PDF, a drawing printed to true scale (1:50, 1:100 and so on), AutoCAD `.dxf`, `.glb` for Blender and 3ds Max, `.svg`, and large 3D pictures

## Made for slow computers
The model is under 0.5 MB and runs in plain JavaScript. The 3D view draws only when something changes, joins all walls into a few shapes, and lowers its own quality when a computer struggles. With no graphics card at all, a furnished four-bedroom home still drew in about 15 to 65 thousandths of a second a frame in testing.

## How good is the reading?
Measured through the whole app, from picture to editable walls, on plans the model never trained on. Most are deliberately hard: office working drawings, coloured CAD sheets full of joinery, pale plans under electrical notes, crooked scans:

| Test | 150 real South Asian layouts | 150 real European homes | 150 invented layouts |
|---|---|---|---|
| Rooms found with the right shape | 74.6% | 64.3% | 71.9% |
| Plans with every room right | 29.3% | 18% | 47.3% |
| Typical error in a room's area | 1.3% | 1.5% | 1.6% |
| Typical error in total area | 0.6% | 1.4% | 1.4% |

**Read this with care.** The real layouts come from the ResPlan and Swiss Dwellings collections, but the drawings of them were made by `training/plangen.py` in many styles, because the original pictures aren't in the collection. So this measures real homes in made-up drawing styles. I also looked at seven real British and American plan pictures. Most walls came out well. A plain gap in a wall is read as an open passage, so open-plan homes can be split into more rooms than they have. Mistakes remain around bay windows, built-in cupboards and solid chimney blocks, and all of them can be fixed by dragging.

Adding the European homes and the harder drawing styles to the training lifted rooms found on this same test from 71.9% to 74.6% on South Asian layouts, 58.8% to 64.3% on European homes and 70.1% to 71.9% on invented ones. European homes stay the hardest, because many open into each other without doors.

**These scores are for the model alone, on plain pictures.** With a CAD file or a PDF the app also uses wall colour, layers and room names, which this test does not measure.

**Where the training plans come from.** ResPlan is South Asian homes. Swiss Dwellings is real European flats: 12,661 different homes, with whole buildings kept aside for testing. The invented plans add thick walls, tilted plans and room names in several languages. Other parts of the world are not well covered yet, and more open collections are welcome.

**Sizes need one real measurement.** Until you measure something you know the length of, sizes are guessed from door widths and the app says so.

## Run it
Download this folder and double-click `index.html`. There is nothing to install and it works offline.

## Change it
```
npm install
npm test
npm run build
```

Retrain the model: `pip install numpy opencv-python torch shapely`, follow the notes at the top of `training/resplan.py` and `training/swiss.py`, then `cd training && python train.py 100 && python export.py`. It takes under two hours on two CPU cores.

## Limits
- CAD files: 3D-only files, password-protected files and very old packed DWF files don't open. Drawings with everything on one layer are read like a picture. Big halls and factories come out badly, because the reader learned from homes.
- The coach uses rules of thumb from common furniture-spacing guides and the usual figures quoted from India's National Building Code 2016. They are written by hand, not learned. Local rules can differ.
- It is for design and early drawings. The coach does not replace structural, fire or building-rule checks. An architect or engineer has to do those.
- It measures the drawing, not the building. Check with a tape.
- Room names are read from CAD files and from PDFs that contain text. In photos and scans it guesses the type from size, and you can change it.
- The buying list is an estimate. Pack sizes and wastage are common figures for India, so check them against the label, and measure on site before ordering. The view outside the windows is painted, not a photo.
- Realistic pictures are smaller or slower on old computers, and don't match V-Ray or Corona. Kitchen, bathroom and outdoor pieces are still plain shapes.
- The view outside the windows is painted by the app and looks drawn.
- Phone movement counts steps, so your position drifts. It was tested with simulated sensors, not on real phones.
- When a PDF or picture has no true size, the app may use sizes written on it and can get them wrong. Measure one wall first.
- Walls are straight. There are no curved walls or sloping roofs yet.
- Sun times ignore neighbouring buildings and your clock's time zone.
- The rates are examples, not market prices.

## Help wanted
Open plan collections from more countries, real plan pictures you have the right to share, curved walls, and reading room names from photos.

## Credits
Furniture models come from Amazon Berkeley Objects (Amazon.com, CC BY 4.0). The full list and what was changed is in `licenses/furniture.md`. Amazon and the brands have nothing to do with this project.

Furniture placement was learned from ProcTHOR-10K by Deitke and others (Apache 2.0), https://github.com/allenai/procthor-10k. Those homes were made by a program with human-written rules, so they teach sensible placement, not taste. DWG, DXF and DWFx files are read with ezpzfile-cad (MIT). The reader for older DWF files is our own, written from the published format description.

Swiss Dwellings by Archilyse AG, licensed CC BY 4.0, https://zenodo.org/records/7788422, gave the European homes. They were turned square to the page, thinned out and redrawn in many styles.

Real layouts for training and for the start screen come from ResPlan by Mohamed Abouagour and Eleftherios Garyfallidis, licensed CC BY 4.0, https://github.com/m-agour/ResPlan. They were converted to metres, filtered, and redrawn as editable walls. If the collection removes a plan, please open an issue and it will be removed here too.

The light, realistic pictures and design rules are physics and hand-written rules, not learned from images or videos.

Built with Claude. MIT licence for the code. Uses three.js (MIT), pdf.js (Apache 2.0) and the Jost font (OFL).
