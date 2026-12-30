# Everything PlanReader does

- **Opens** DWG (R12 to 2018 and later), DXF, DWF, DWFx, PDF, PNG and JPG. It straightens crooked scans and works out the rooms
- **Sorts big files.** One file can hold dozens of sheets. It shows each drawing, ticks the floor plans, and opens several as floors of one building
- **Reads coloured drawings.** Offices give each kind of line its own colour, so it finds the wall colour and reads by that when the first look falls short
- **Uses what the CAD file knows:** true size, wall and door layers, and the room names written on the plan
- **Edits like a design tool.** Drag a wall and the rooms on both sides follow. Type a room's size and the wall moves. Doors, windows, sliding glass, passages, notes and measurements
- **Reads a photo of a hand drawing.** Pen or pencil, on plain, ruled or graph paper. It straightens the walls and lines them up, and the result is a normal plan you can edit
- **Copies a room from one panorama.** It marks the windows, doors and open sides, hangs the curtains in their own colour, and puts the furniture, TV, pictures, lamps and rug where they stand, in the colours of the photo. Pictures on the wall keep their real image. A numbered list next to the photo lets you untick or change anything it got wrong. You start in 3D on the spot where the photo was taken
- **Copies the furniture from a drawing too,** by hand or printed: beds, sofas, dining sets, wardrobes, stairs, kitchen and bathroom fittings become real pieces in their places
- **Scans a real home, room by room.** On a phone, stand in the middle of a room, aim at each floor corner and tap, then tap both sides of each door and window. Or give it a panorama from the middle of the room. It numbers the corners it finds, darkens the part where the photo starts repeating, and you pull the numbers right. Each wall has a letter, so you type a real length on the wall you measured. Rooms are joined at their doors into one rough plan
- **Starts from an Indian home.** 23 flats and builder floors, from 1 RK to 4 BHK with a servant room, with pooja, utility and wash areas. 222 more layouts from an open collection are one click away
- **Speaks the way Indian homes are sold:** BHK, feet and inches, sq ft and gaj, lakh and crore, carpet, built-up and super built-up area with loading
- **Right-click anywhere** (press and hold on a phone) to add a room, door, window or piece of furniture right there
- **Click a room and the 3D goes there.** While walking, click the floor to move, or pick a room from the bar
- **Feature walls in one click:** a glowing panel and wall lights behind each bed, slatted wood and a hidden ceiling glow behind each TV, only where the wall has room
- **Several floors**, copied upstairs with one click
- **Every piece is yours to change:** size, shape, turn, height off the floor, and the colour of each part, so a chair's seat and legs can differ. Common Indian sizes are one click
- **Match a piece from a photo.** You say what it is and how big, and the app takes the colours from your photo. It doesn't copy the shape. For an exact piece, add your own `.glb` model
- **66 pieces of furniture and lights at real sizes** that stick to walls. 24 of them use 3D models of real products, packed into about 0.7 MB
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
- **A Studio tab for 3D artists,** with eight tools: what the drawing doesn't tell you, what changed in a revised drawing, colours from a mood photo, camera spots for every room, a suggested walkthrough that keeps to open floor and turns the camera to the best view, a ready Blender scene with real openings and hinged doors, a clay to final reel, and an approval page where clients comment without an account
- **For clients and families:** one file that opens in a phone browser, so they can walk around the home
- **Indian prices for 16 cities and smaller towns, at three levels,** with links to where they came from and the date they were checked. Tiles, marble and wood are priced apart, and cupboards follow the board and finish you pick. Type a real quote over any of them. GST is shown on its own line
- **Costs, carpet area and a shopping list** in full boxes and litres, and a list of the costs people forget
- **Three tool sets:** home owner, designer, architect
- **Says what to buy.** Pick the board, finish and ceiling, and the plan turns into sheets, boxes, slabs, bags of glue and litres of paint, with extra for cutting and full packs only. Type a supplier's minimum order and it shows how much you'd be left with. It warns when a material won't last near water
- **Lists the work in order,** showing only the steps this home needs, so nothing gets broken open twice
- **Fits who you are.** Home owner, designer and architect each get their own steps, from opening a plan to sending it out
- **Works on a phone.** One finger moves around the plan, and a wall or piece moves only after you tap it. Undo is always in view
- **Packs for different people:** family, client, contractor (with the rates left blank), builder or bank, or your own choice of pages
- **Sends out** those packs as PDF, a drawing printed to true scale (1:50, 1:100 and so on), AutoCAD `.dxf`, `.glb` for Blender and 3ds Max, `.svg`, and large 3D pictures

## Made for slow computers
The plan reader is under 0.5 MB and runs in plain JavaScript. So do the ones for hand drawings (0.4 MB), drawn furniture (0.4 MB), room corners (0.7 MB) and things in a room (3.2 MB). The 3D view draws only when something changes, joins all walls into a few shapes, and lowers its own quality when a computer struggles. With no graphics card at all, a furnished four-bedroom home still drew in about 15 to 65 thousandths of a second a frame in testing.
