<a href="https://klaunis.github.io/planreader/"><img src="docs/cover.jpg" alt="PlanReader: be your own interior designer. From a floor plan, a sketch or a room photo to a 3D home and its price." width="100%"></a>

<p align="center"><br><a href="https://klaunis.github.io/planreader/"><img src="docs/open.jpg" alt="Open PlanReader" height="52"></a>&nbsp;&nbsp;<a href="https://github.com/Klaunis/planreader/issues/new/choose"><img src="docs/broke.jpg" alt="Tell me what broke" height="52"></a><br><br><b>Free. Works offline. No account. Nothing you open leaves your device.</b></p>

## New: your room in 3D, from one photo
<img src="docs/new-room.gif" alt="A panorama of a bedroom is scanned and turns into the same room in 3D" width="100%">

Stand in the middle of the room. Take one panorama, all the way round. That's it. The walls, windows, curtains and furniture come back in 3D, and you can move them.

## New: draw it on paper, get a home
<img src="docs/new-sketch.gif" alt="A rough pencil sketch becomes a plan, then a 3D home" width="100%">

A rough sketch is enough. Take a photo and the walls come out straight, with the furniture you drew.

<sub>Both show the first result, with nothing corrected. They are among the better ones, and the room is one the reader learned from. The sketch is a made-up test drawing. Expect to fix a few things on yours, the app shows you how.</sub>

## New: a drawing board
<img src="docs/board.jpg" alt="A wobbly line drawn with a finger becomes straight walls, then a 3D home" width="100%">

No paper? Draw with your finger or mouse. It straightens your lines, puts real sizes on them, and makes it 3D.

## Then make it yours
<img src="docs/story.gif" alt="Five steps: draw it, it becomes a plan, see it in 3D, walk in, know the price" width="100%">

Never used design software? The app explains each step in a small box. Press OK and carry on.

## Change anything
<img src="docs/design.jpg" alt="The plan and the 3D home side by side" width="100%">

## Know where the money goes
<img src="docs/money.jpg" alt="A cost line opened room by room, brand prices compared, and a daybook of payments" width="100%">

Tap any cost to see which room it goes to. Add brands and their prices. Write down each payment and see what's left. If the builder's room sizes don't add up, it shows the gap and offers a fix.

## More inside
<img src="docs/tour.jpg" alt="Copy a real room, sketch to plan, your own costs, check the area, for 3D artists, send it" width="100%">

## Works on a phone
<img src="docs/phone.jpg" alt="Four phone screens: start, 3D, costs and sending" width="100%">

## Who it's for
<img src="docs/who.jpg" alt="Home owners, designers, 3D artists and architects" width="100%">

## How often is it wrong?
<img src="docs/errors.jpg" alt="Wrong before fixing: neat sketch 19% of rooms, printed South Asian plan 25.4%, Indian 29.6%, European 35.9%, room photo 32% of things missed, messy sketch about 45%" width="100%">

You fix mistakes by dragging. Most tests used made-up drawings of real homes. [Full results](docs/ACCURACY.md) and [limits](docs/LIMITS.md).

## Still being built
I'm a 3D visualiser making this with Claude. **I'd love your feedback**, above all when it fails.

[A plan came out wrong](https://github.com/Klaunis/planreader/issues/new?template=plan.yml) | [A room photo came out wrong](https://github.com/Klaunis/planreader/issues/new?template=room.yml) | [I have an idea](https://github.com/Klaunis/planreader/issues/new?template=idea.yml)

- [x] Plans, sketches and room photos to 3D
- [x] Indian prices for 16 cities
- [ ] Read messy sketches better
- [ ] Find corners in ordinary phone panoramas
- [ ] Read handwritten sizes
- [ ] Curved walls

<details><summary><b>For developers</b></summary>

`index.html` is the whole app. Download it and double-click. To change the code:
```
npm install
npm test
npm run build
```
`src` is the app, `model` the small readers it runs on the processor, `training` how each was trained, `test` the checks and scores. See [CONTRIBUTING.md](CONTRIBUTING.md).

</details>

[Everything it does](docs/FEATURES.md) | [What changed](CHANGELOG.md) | [Credits](CREDITS.md) | MIT licence
