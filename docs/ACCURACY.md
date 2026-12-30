# How good is the reading?

Measured through the whole app, from picture to editable walls, on plans the model never trained on. Most are deliberately hard: office working drawings, coloured CAD sheets full of joinery, pale plans under electrical notes, crooked scans:

| Test | 150 Indian homes | 150 real South Asian layouts | 150 real European homes | 150 invented layouts |
|---|---|---|---|---|
| Rooms found with the right shape | 70.4% | 74.6% | 64.1% | 74.1% |
| Plans with every room right | 35.3% | 30.7% | 15.3% | 49.3% |
| Typical error in a room's area | 1.6% | 1.3% | 1.5% | 1.5% |
| Typical error in total area | 2.7% | 0.7% | 1.3% | 1.2% |

**Read this with care.** The real layouts come from the ResPlan and Swiss Dwellings collections, but the drawings of them were made by `../training/plangen.py` in many styles, because the original pictures aren't in the collection. So this measures real homes in made-up drawing styles. I also looked at seven real British and American plan pictures. Most walls came out well. A plain gap in a wall is read as an open passage, so open-plan homes can be split into more rooms than they have. Mistakes remain around bay windows, built-in cupboards and solid chimney blocks, and all of them can be fixed by dragging.

The Indian homes in this test are stretched and mirrored versions of two layouts kept out of training, so they are the least varied column. Training on the other nine Indian layouts lifted rooms found there from 65.2% to 70.4%, and homes with every room right from 22.7% to 35.3%. European homes stay the hardest, because many open into each other without doors.

**Hand drawings.** On 242 drawings of homes it never saw, it found 81% of rooms with the right shape and got every room right in 31.4%. The reader for printed plans, on the first 40 of them, found 39%. Straightening keeps 97.8% of the rooms. Rooms change shape when they're squared up, so against the crooked original outline 59.6% still match. The drawings are made by `../training/rough.py` from real layouts, with wobble, slips, shadows and paper lines. On 60 messier ones, with hollow walls, size lines, arrows and scribbles, it found 55.4% of rooms. Only two photos of real sketches were tried. A small flat came out with its outer walls and both rooms right, plus one false strip. A busy survey sketch of an open home came out with most of its walls in place, but it needed a few gaps closed by hand.

**Room scan.** With the aim off by about half a degree, all 123 rooms in 11 homes came out within 10% of their true area, and every home joined up correctly. That is a calculation, not a phone test. From a 360° photo alone, before anyone corrects a corner: on 150 made-up rooms the area was typically 6.6% off, and on 8 real photos of about five rooms, corners marked by hand, 17.5% off. Ordinary phone panoramas, which show little floor, are harder: on 48 cut from those real photos it found 70% of corners and got every corner in only 31%. Pulling the numbered corners to the right place is part of the job. Once they are right, being one degree off in a corner changes the room's proportions by under 1%. So the photo gives a starting shape, not a measurement.

**Copying a room from a photo.** The small reader learned from ADE20K photos and from the answers of a much larger model (EoMT). On 20 panoramas it never saw, it found 68% of the things the larger model found, with 1.4 wrong extras per room. That compares it with the larger model, not with a person's list. Where things stand comes from the room's shape and the height of the camera, so an item partly hidden can be off by half a metre. AC units and ceiling details are not copied.

**Furniture from drawings.** On 60 made-up drawings, 71% of 1284 pieces were found in the right place, with 3.9 wrong extras per home. Beds, dining sets and side tables do best. Toilets, basins and showers are the ones it mixes up most.

**These scores are for the model alone, on plain pictures.** With a CAD file or a PDF the app also uses wall colour, layers and room names, which this test does not measure.

**Where the training plans come from.** ResPlan is South Asian homes. Swiss Dwellings is real European flats: 12,661 different homes, with whole buildings kept aside for testing. The invented plans add thick walls, tilted plans and room names in several languages. Other parts of the world are not well covered yet, and more open collections are welcome.

**Sizes need one real measurement.** Until you measure something you know the length of, sizes are guessed from door widths and the app says so.
