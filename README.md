<p align="center"><a href="https://klaunis.github.io/planreader/"><img src="docs/cover.jpg" alt="PlanReader: be your own interior designer. A floor plan becomes a furnished 3D home with a price." width="100%"></a></p>

# PlanReader

**Be your own interior designer.** Start with a floor plan, a pencil sketch or a photo of a room. Change it, walk through it in 3D, and see what it will cost. It's free, works offline, and nothing you open leaves your device.

### [Open PlanReader](https://klaunis.github.io/planreader/)

No account and nothing to install. It runs in the browser, on a phone too. It's made for Indian homes first: BHK, feet and inches, sq ft and gaj, lakh and crore, and Indian prices.

> [!NOTE]
> PlanReader is still being built. It makes mistakes, and [the error rates are listed below](#how-often-is-it-wrong). [Tell me what went wrong or what you want next](https://github.com/Klaunis/planreader/issues/new/choose).

## Why it exists
A home is the biggest thing most families ever buy, and most of them approve the design from a flat drawing they can't picture and a price they can't check. The tools that would help are paid, need a strong computer, and take months to learn.

It wastes time on the other side too. Designers and 3D artists redraw the same plan by hand before the real work begins.

PlanReader puts the plan, the 3D and the price in one page. Move a wall and all three change.

## From floor plan to 3D to price

### 1. Start with what you have
Open a DWG, DXF, DWF, PDF or a photo of a plan, or pick one of 23 Indian flats. A sketch on paper works too. The walls come out straight and the furniture you drew comes along.

![A pencil sketch, the plan made from it, and the same plan in 3D](docs/sketch.jpg)

*The sketch is a made-up test drawing. Nothing was corrected.*

### 2. Or copy a real room from one photo
Take one panorama from the middle of the room. PlanReader finds the corners, windows, curtains and furniture and builds the room in 3D. A numbered list lets you fix what it got wrong.

![A room panorama with corners and furniture marked, the plan made from it, and the room in 3D](docs/room-photo.jpg)

*This is the first result, with nothing corrected by hand. It is one of the better ones, from a set of rooms the reader learned from, so expect less on your own photo. The floor lamp is missing.*

### 3. Make it yours
Drag walls, furnish every room in one click, choose a look, add lights. It keeps doors clear and tells you when something won't fit.

![The plan and the 3D home side by side](docs/design.jpg)

### 4. Walk in
Walk through the rooms, or press one button for a realistic picture. It's worked out on the processor, so no graphics card is needed.

![Two realistic pictures made inside the browser](docs/pictures.jpg)

### 5. See the price
Tiles, paint, doors, wardrobes, ceiling and wiring are counted from your plan, with rates for 16 Indian cities and links to where they came from. Type a real quote over any of them.

![The cost page, drawn as rooms on a plan](docs/cost.jpg)

### 6. Send it
A PDF pack for your family, client or contractor, a drawing to true scale, a 3D home that opens on a phone, or files for AutoCAD and Blender.

## On a phone
<p align="center"><img src="docs/phone.jpg" alt="Four phone screens: start, plan, 3D and cost" width="100%"></p>

## Who it's for
| You are | What you can do |
|---|---|
| **Buying or doing up a home** | See your flat furnished before you pay, check the area you were sold, and know the likely cost before you talk to a contractor |
| **An interior designer** | Go from the client's plan to a furnished 3D layout and a cost sheet, then send a home they can walk through |
| **A 3D artist** | Skip the tracing. Get a Blender scene with real openings and hinged doors, camera spots for each room, and a page where clients approve work |
| **An architect** | Keep plan, 3D, areas and quantities together at the early stage, and print to scale |
| **A student** | Learn how rooms, sizes and light work by moving things around |

[Everything it does](docs/FEATURES.md)

## How often is it wrong?
These were measured through the whole app on plans, drawings and rooms the readers never trained on, **before anyone corrects anything**. Everything it gets wrong can be fixed by dragging.

| What it reads | How often it's wrong | Tested on |
|---|---|---|
| Printed floor plans | 25.4% of rooms come out missing or the wrong shape (29.6% on Indian layouts, 35.9% on European ones). When a room is found, its area is typically 1.3% off | 450 real layouts, redrawn in many styles |
| Hand drawings, plain | 19% of rooms | 242 made-up drawings of real layouts |
| Hand drawings, messy | about 45% of rooms | 60 made-up drawings |
| Furniture in a drawing | 29% of pieces missed, 3.9 wrong extras per home | 60 made-up drawings |
| Things in a room photo | 32% missed, 1.4 wrong extras per room | 20 panoramas, compared with a much larger AI |
| Corners in an ordinary phone panorama | about 30% need moving | 48 cut from 8 real rooms |

Most test drawings were made by a program from real layouts, because real ones are private. So results on your own plan may be worse. Prices are middle market rates, not quotations. [Full results and how they were measured](docs/ACCURACY.md), and [what it can't do yet](docs/LIMITS.md).

## Help make it better
I'm a 3D visualiser, and I'm building this with Claude. The most useful thing you can send is a case where it failed.

- [A plan or sketch came out wrong](https://github.com/Klaunis/planreader/issues/new?template=plan.yml)
- [A room photo came out wrong](https://github.com/Klaunis/planreader/issues/new?template=room.yml)
- [I have an idea, or something is confusing](https://github.com/Klaunis/planreader/issues/new?template=idea.yml)

If you write code, or have plans you're allowed to share, start with [CONTRIBUTING.md](CONTRIBUTING.md).

**Being worked on now:** reading messy sketches better, finding corners in ordinary phone panoramas, reading handwritten sizes, curved walls, and testing on more real phones.

## Run it yourself
Download this folder and double-click `index.html`. That one file is the whole app.

To change the code:
```
npm install
npm test
npm run build
```

<details><summary>What's inside</summary>

| Folder | What it holds |
|---|---|
| `src` | The app, in plain JavaScript. `three.js` draws the 3D |
| `model` | Six small readers, about 6 MB together. They run on the processor |
| `training` | How each reader was trained, so you can repeat it |
| `test` | Checks and the scoring behind the table above |
| `samples` | A plan to try |

</details>

## Licence and credits
MIT for the code. Furniture models, open plan collections and libraries are listed in [CREDITS.md](CREDITS.md). The room in the panorama above is from [open-hdri-1k](https://huggingface.co/datasets/leodriesch/open-hdri-1k) (CC0).
