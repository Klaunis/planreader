<a href="https://klaunis.github.io/planreader/"><img src="docs/cover.jpg" alt="PlanReader: be your own interior designer. From a floor plan, a sketch or a room photo to a 3D home and its price." width="100%"></a>

<p align="center"><br><a href="https://klaunis.github.io/planreader/"><img src="docs/open.jpg" alt="Open PlanReader" height="52"></a>&nbsp;&nbsp;<a href="https://github.com/Klaunis/planreader/issues/new/choose"><img src="docs/broke.jpg" alt="Tell me what broke" height="52"></a><br><br><b>Free. Works offline. No account. Nothing you open leaves your device.</b><br><br>Button showing an older version? <a href="https://raw.githack.com/Klaunis/planreader/main/index.html"><b>Open the latest one here</b></a>.</p>

## From floor plan to 3D to price
<img src="docs/story.gif" alt="Five steps: draw it, it becomes a plan, see it in 3D, walk in, know the price" width="100%">

## Copy a real room from one photo
<img src="docs/room-photo.jpg" alt="A room panorama with its corners and furniture marked, the plan made from it, and the room in 3D" width="100%">

<sub>First result, nothing corrected. One of the better ones, from a room the reader learned from, so expect less on your own photo.</sub>

## Change anything
<img src="docs/design.jpg" alt="The plan and the 3D home side by side" width="100%">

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
