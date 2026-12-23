# bloxd.io: full decode

What I could work out about bloxd.io from the files its site sends to the browser, in one file. First taken from the live site in December 2026 (client version 891), then checked against the version live on **23 December 2026**. Section 1 lists what changed. Later sections describe version 891 unless they say otherwise.

## Summary
- bloxd runs on its own **Rust engine compiled to WebAssembly**. The old **Babylon.js + Noa** game engine has now been removed.
- There are **3 builds of the game core**: WebGPU, WebGL 2 and WebGL 1. The page tries WebGPU first, unless something rules it out.
- **JavaScript runs the page**: menus, the server connection, input, sound, workers. **The core runs the game**: world, movement, drawing, messages.
- JavaScript passes data to the core through four **shared queues**: net, input, cmd and worker.
- The world is **32 × 32 × 32 chunks** of block numbers, stored as compressed runs.
- The browser can **generate terrain itself** from the map's settings.
- Custom worlds have a full **scripting system**, and shader packs have their own.

## Corrections
Earlier versions of this document got these wrong:
- Translations are **not** the biggest part of the site. None ship in these files.
- The 3 compute shaders make **shadows and clouds**. They don't hide unseen blocks.
- The ten small game-mode files are **not empty**.
- Chunk 313 is **world generation**, not a code sandbox. Chunk 178 is **textures and models**, not the block list.
- Chunks are **32 blocks** wide, not 64.
- The "babylon" setting starts the **WebGL 2 core**, not the old engine.
- The memory zones and part of the message section are now marked as **guesses**.

## Contents
1. What changed in the new version (start here)
2. The rest of the new version
3. World, rules and systems
4. bloxd.io: everything, decoded
5. bloxd.io main WASM — what its 305 imports actually call
6. bloxd `bloxd-wasm-webgpu` chunk, decoded
7. bloxd workers WASM: what it calls
8. bloxd networking: how it works
9. bloxd `wasmPlay` chunk, decoded
10. bloxd `wasmClientJoin` chunk, decoded
11. bloxd `wasmClientGame` chunk, decoded
12. The rest of the WASM pieces
13. bloxd WASM core: what the message bytes look like
14. How bloxd's game memory is organised
15. bloxd `babylon-backend` chunk, decoded
16. bloxd renderer capture, decoded
17. bloxd network capture, decoded
18. Extracted tables
19. Functions and block properties
20. What the scrambled names do
21. Shader declarations
22. Trait tables
23. Items, guns and more block fields
24. Factory machines and recipes

Not included: exact memory positions or layouts of players and entities, and a byte map of each message.

---

<!-- from bloxd-whats-new.md -->
## bloxd: what changed in the new version

Compares the version decoded first (client version 891, main file `ad8fa6df`) with the one live on 23 December 2026 (main file `6adffc56`). I couldn't find a version number in the new files.
**[Confirmed]** = read directly in the files. **[Guess]** = my best reading, not proven.

### The short version
- The **old game engine is gone**. Only a plain copy of Babylon.js is left, for a chart in Studio.
- **Terrain building moved further into Rust.** The workers module more than doubled in size.
- **Glass panes** arrived, and the highest block ID jumped from 8,832 to **11,222**.
- **Head hits** are now the melee critical hits, not falling hits.
- The game core works the same way and grew by about 3%.

### 1. The old engine has been removed
- **[Confirmed]** `babylon-backend`, `procGenWorker`, `homeDesign` and `homeDesignFoundation` no longer exist as files.
- **[Confirmed]** The old engine's biggest file (physics, terrain meshes, animations) had 844 names found nowhere else. **None** are in the new files. The same goes for all 44 from `babylon-backend`.
- **[Confirmed]** The Babylon.js library still ships (1.2 MB, chunk 334), but only one page file asks for it: the **heatmap in Studio** that shows creators where players went.
- **[Confirmed]** The `babylon` setting is still accepted. It still means the WebGL 2 core.
- This settles an open question from the first version, where one shared file could still load the old engine.

### 2. The Rust modules
| Module | Old size | New size | Functions |
|---|---|---|---|
| WebGL 2 core | 6.59 MB | 6.84 MB | 3,273 → 3,366 |
| WebGPU core | 6.12 MB | 6.31 MB | 3,363 → 3,425 |
| WebGL 1 core | 5.31 MB | 5.51 MB | 3,132 → 3,205 |
| **Workers** | 223 KB | **507 KB** | 173 → **347** |
| `bloxd_wasm_bg` (old base) | 397 KB | **removed** | 391 → 0 |
| Animation, models, recorder, replay | — | almost the same | no change |

- **[Confirmed]** The core's outside calls barely changed: 305 → 307 (WebGL 2), 398 → 398 (WebGPU), 287 → 289 (WebGL 1).
- **[Confirmed]** All the short scrambled names (such as `yhB5`) are different. Names listed elsewhere in this document only fit the old version. What the calls do still applies.
- **[Confirmed]** The core has new source files for noise (`simplex.rs`), byte handling (`bytes.rs`) and `object_blocks/hood.rs`.

### 3. Terrain building
- **[Confirmed]** The workers module now has its own code for **caves, ravines, filling, loot chests and noise**. Source names include `caves/mod.rs`, `loot/mod.rs` and `worldgen_caves.rs`.
- **[Confirmed]** The JavaScript generator asks Rust for a cave chunk first, and uses its own slower method if Rust isn't available.
- **[Confirmed]** The world rules are the **same**: sea level 0, bedrock at -100, the same five ores at the same depths, and biome weights that still add up to 252.

### 4. Blocks
- **[Confirmed]** New **glass panes**: plain, 16 colours and patterned. They join up with their neighbours. Crouch while placing one to keep its edges.
- **[Confirmed]** Every way a pane can join has its own block ID. **[Guess]** That's most of the jump to 11,222.
- **[Confirmed]** Meshing (turning blocks into shapes) has a new file just for panes, `greedy/panes.rs`.

### 5. Rules and creator tools
- **[Confirmed]** From 21 December: a melee hit is critical only if it hits the **head**, for **1.25×** damage. Before, it was a falling hit for 1.35×. The server checks the aim.
- **[Confirmed]** The scripting list is the same size: **261** entries, with none added or removed.
- **[Confirmed]** New world option `airKeepsSurfaceVelocity`: jumping off a conveyor keeps its speed until you land.
- **[Confirmed]** Selling in your own game: payouts are due to start in January. The membership lock dropped from 30 days to **7**.
- **[Confirmed]** Shop items can show the SuperGem or MemberCore icon, once you're allowed to sell.

### 6. The game-mode toolbox (`wasmClientGame`)
- **[Confirmed]** 30% bigger, but mostly from code **moved in**: vehicle settings, sound limits and slow-down checks.
- **[Confirmed]** Really new: clicking between players while spectating moves the camera at once, before the server answers. Sky pictures also load through a queue.

### 7. The page hub (`wasmPlay`) and ambient particles
- **[Confirmed]** New **ambient particles**: leaves, snow, ice, fireflies, water drips, and glints on crystals and ores. Off on phones and on the Low graphics setting. bloxd controls when they're switched on.
- **[Confirmed]** The page learns a lobby's lighting setting before you join, so the right graphics are ready sooner.
- **[Confirmed]** The last waiting steps for the old Noa engine are gone.

### 8. Around the game
- **[Confirmed]** New text and screens for match history, saved matches, Play of the Game, SuperGem subscriptions, gift cards and creator earnings.
- **[Confirmed]** The newest update notes: gift cards and the Infection Mall map (16 December), Snowball Forts (11 December), nine new characters (4 December) and achievements (2 December).
- **[Confirmed]** The same 26 game-mode files exist. The Plots one grew 16%.
- **[Confirmed]** The site is now 706 script files, 41 MB in total.

### How far this goes
I compared every file by name, size and text, then read the parts that changed most. I then decoded the changes in `wasmClientGame`, `wasmPlay` and `wasmClientJoin` separately (see their sections), and matched every code module in the site against the old version (see "The rest of the new version"). I didn't join a live game on this version. The other sections describe version 891 unless they say otherwise.

---

<!-- from bloxd-new-everything.md -->
## The rest of the new version, decoded

Covers everything else that changed between version 891 and the one live on 23 December 2026.
**[Confirmed]** = read directly in the files. **[Guess]** = my best reading, not proven.

### How I checked
I split both versions into code modules (about 13,000 each side) and matched every new one to its closest old one. Of the roughly 7,000 that aren't tiny, **about 9 in 10 are the same or nearly the same**. I then read the main ones that really changed. Many modules are copied into several files, so I counted those once.

### 1. Match history (new)
- **[Confirmed]** Your profile now lists your **Bed Wars** matches: win, loss or draw, team, place, kills and deaths, final kills, beds broken, and awards.
- **[Confirmed]** Opening a match shows a full report: every player, the winners, and extra stats.
- **[Confirmed]** **Play of the Game (POTG)**: the best moment of a match, which you can watch from the report.
- **[Confirmed]** Replays expire. **Saving** a match keeps it longer. There's a limit on how many you can keep and how many you can save per day. Guests can't save.
- **[Confirmed]** You can hide your history, but you still appear in other players' matches.

### 2. Friends and safety
- **[Confirmed]** New **Block non-friends** switch: they can't chat with you, see your chat, invite you, join your worlds or send friend requests. You can still send them one.
- **[Confirmed]** The friends feed can be **filtered**: games played, achievements, published games, streaks reached, streaks lost.
- **[Confirmed]** When gifting, you can pick a friend from a list instead of typing a name.
- **[Confirmed]** New support messages point to free help for players who are being bullied or having a hard time.

### 3. Shop
- **[Confirmed]** **SuperGem packs as a subscription**: once, every 7 days, or every month. This is a test.
- **[Confirmed]** **Weekly HyperRank** at $7.99 next to $11.99 a month. Also a test.
- **[Confirmed]** **Lobby promo**: a pop-up in a lobby showing one character pack, its perks and a Buy button.
- **[Confirmed]** **New outfit pieces**: a hat, two tops, trousers, shoes, a Team Race shirt and Team Race gloves.
- **[Confirmed]** **Quicker checkout**: the page prepares the payment before you press Buy.
- **[Confirmed]** MemberCores plans can be upgraded the same day. The price takes off days you've paid for but not used. You can change plans once every 24 hours.

### 4. Earning from your own games
- **[Confirmed]** A new **earnings page** with a bar. SuperGems and MemberCores spent in your games fill it, and each milestone unlocks money.
- **[Confirmed]** Payouts start in January. Memberships start filling the bar "soon".
- **[Confirmed]** The page explains who takes a share first: app stores, servers, marketing, and the team.
- **[Confirmed]** You must accept the **Creator Agreement**, or your items come off sale. A Bloxd developer approves each item, and can reject a change while the old version keeps selling.

### 5. In the game
- **[Confirmed]** An **experimental new HUD** you can try in settings. "Still in development."
- **[Confirmed]** Chat was reworked: smoother scrolling, fewer lines on touch screens, and it folds away after a match.
- **[Confirmed]** The menu buttons, the player list, and the FPS and position text can be moved or resized.
- **[Confirmed]** Lobby leaderboards can be split into one table per team.
- **[Confirmed]** Placing glass panes shows a tip about crouching.

### 6. Game modes
| Mode | What changed |
|---|---|
| **Brainrot BedWars** | New. "Collect Brainrots, defend your bed and break enemy beds." Each Brainrot gives its team a power, like double gold or turning invisible after breaking a bed. **[Confirmed]** Not out yet: it only shows up on bloxd's own private test site. Evolving a Brainrot for one match is set to cost 67 SuperGems |
| Plots | Knows about glass panes and more block shapes |
| Snowball Forts | A lobby status box: countdown, team pads and player list |
| Car Dash | Small changes to how barriers and police cars are placed |
| Secret Santa | On-screen lessons for moving, mining, placing and the shop |
| Greenville, Shooting | Smaller. Shared parts moved to common files |

### 7. Phones and weak computers
- **[Confirmed]** **Graphics crash while hidden:** when Android closes the graphics program behind a hidden tab, the game can now recover in place instead of reloading. Up to 3 times a day, at least 3 minutes apart.
- **[Confirmed]** **Pictures after a crash:** they're decoded again from saved copies, 4 at a time, and it keeps retrying with longer waits.
- **[Confirmed]** **Loading:** the game waits for chunks to stop arriving (4 quiet seconds) before doing extra background work.
- **[Confirmed]** **Freeze notes:** when the game stalls, it records why: hidden tab, lost focus, timers stopped, or a computer waking from sleep.
- **[Confirmed]** **Cosmetics** are saved in batches, about one a second, and the page now knows if a save failed.
- **[Confirmed]** The Android app can cancel a video ad you skipped before it opened.

### 8. What bloxd is testing
bloxd ships a list of its own experiments, with short notes. These are its results and plans, not mine.

**New tests**
| Test | Question |
|---|---|
| iOS 15 shaders one at a time | Do more players reach the world? |
| Replay recorder loaded earlier on iOS | Less stutter in the game? |
| Sharpness on slow desktops (two tests) | Does dropping the picture quality further help? |
| Night sky memory in the Android app | Does dropping the images by day stop freezes? |
| Images decoded again on iOS | Do models keep showing after a graphics crash? |
| Keep WebGPU on 4 GB Android | Fewer page reloads? |
| WebGPU compatibility mode on Android | As good as WebGL 2? |
| Weekly HyperRank, SuperGem subscriptions | Do they sell more? |

**Finished tests**
| Test | Result in bloxd's notes |
|---|---|
| Drawing block icons in a background worker | Didn't cause more crashes, so kept |
| One model worker on iPads instead of two | Kept two |
| Counting JavaScript memory on iOS | Didn't cut crashes, so dropped |
| Sharper picture on weak phones | Was less sharp, so dropped |
| Warming up graphics while joining | Cut stutter, so kept |

**Gone from the list, no result given:** new-player tutorials for Bed Wars, Pirates and Tsunami; a home page made for phones; antialiasing off on low-memory iPhones; drawing the in-game UI early; smaller UI on big screens.

### 9. Behind the scenes
- **[Confirmed]** 7 new service addresses (121 → 128): match history, match report, save and remove a match, block non-friends, payout progress, and delete a creator item.
- **[Confirmed]** 13 new feature switches and 7 removed (101 → 107).
- **[Confirmed]** The default texture pack file grew from 4.7 MB to 7.8 MB. **[Guess]** Part of that is the glass pane pictures.
- **[Confirmed]** The animation, model, recorder and replay modules each grew by less than 1 KB. Nothing new found in them.

### What I left out
- The scrambled anti-tamper code, on purpose. It changes in every version.
- Exact player and entity memory positions, and the byte-by-byte message list. Those mainly help people make cheats.
- What bloxd's servers do. That code never reaches the browser.

---

<!-- from bloxd-world-and-systems.md -->
## bloxd: world, rules and systems

Read from the live site's December 2026 files. Labels used here:
**[Confirmed]** = read directly in the code or bloxd's own docs. **[Guess]** = my best reading, not proven.

### 1. How the world is stored
- **[Confirmed]** The world is cut into **chunks of 32 × 32 × 32 blocks**. The world generator refuses any other size ("chunk size N is not the encoder's 32").
- **[Confirmed]** Each block is one number (its ID), 16 bits. The highest ID is **11,222** (it was 8,832 in version 891). Rotated or altered versions of a block get their own ID, with names like `Crystal|meta|rot2|side`.
- **[Confirmed]** A raw chunk is 32,768 blocks, or 64 KB. It's squeezed by storing **runs**: "how many in a row", then "which block". Each number takes 7 bits per byte, and the top bit means "more follows". An all-stone chunk shrinks to a few bytes.
- **[Confirmed]** This is the "voxel-crunch" format. The Rust worker names it in an error ("malformed voxel-crunch runs"), and the older JavaScript code contains the same method.
- **[Confirmed]** Special blocks (chests with loot and so on) are kept in a separate list beside the chunk.
- **[Confirmed]** The generator also makes a 32-character **fingerprint** (hash) of each chunk.
- **[Guess]** The fingerprint lets the server say "you can build this chunk yourself, and it should match this" instead of sending the blocks. The core does have a step named `chunkHash`, but I didn't trace the exchange.

### 2. How terrain is generated
**[Confirmed]** The page's own world-gen worker can build terrain from the map's settings and seed. All of this section is from that code.

Order of work for each chunk:
1. Pick the biome for each column.
2. Work out ground height, water height, how high caves may reach, and lakes.
3. Place the top block, then up to 4 blocks of soil, then stone.
4. Add ores, then carve caves, then decorate the caves.
5. Bedrock at **y = −100**. Sea level is **y = 0**.
6. Flowers and grass, buildings, trees, then water.
7. Lily pads, then riverbeds (sand at the edge, clay or chalk patches), then fixed landmarks.

**Height** comes from layers of simplex noise (smooth randomness): big slow hills plus small bumps. For example, one layer adds ±20 blocks over about 250 blocks, another ±5 over 65, another ±1 over 14.

**Stone** is mostly plain: out of 107 parts, Stone 100, Andesite 4, Diorite 2, Granite 1.

#### Biomes and how common they are
Weights from the default table. They add up to 252, so plains is about a quarter of the picks.

| Biome | Weight | Biome | Weight |
|---|---|---|---|
| plains | 62 | cherryForest | 6 |
| rollingHills | 32 | redDesert | 4 |
| plumForest | 24 | meadowPlains | 4 |
| desert | 23 | snowyPlains | 4 |
| forest | 16 | bluebellForest | 4 |
| snowyMountains | 16 | frozenBadlandsPlains | 4 |
| jungleForest | 12 | frozenBadlandsForest | 4 |
| pineForest | 12 | tallGrassPlains | 2 |
| oasis | 8 | snowyPineForest | 2 |
| pearForest | 6 | manyCactusDesert | 1 |
| autumnForest | 6 | | |

Some worlds use their own set instead. One has dustFlats, scorchedMesa, shatteredHighlands, ruinFields, saltFlats and survivorGrove.

#### Default ores
| Ore | Height range | Patch radius | How full a patch is |
|---|---|---|---|
| Coal | −60 to 40 | 3 | 50% |
| Iron | −80 to 15 | 2 | 50% |
| Gold | −100 to −75 | 2 | 40% |
| Diamond | −100 to −85 | 2 | 28% |
| Moonstone | −85 only | 2 | 50% |

Each patch is flat (one block high).

#### Ore block IDs
**[Confirmed]** Read from the game's own block list, version live on 23 December 2026.

| Ore | ID | Pure variant |
|---|---|---|
| Coal | 40 | 7650 |
| Iron | 41 | 7651 |
| Gold | 42 | 7652 |
| Lapis Lazuli | 43 | none |
| Emerald | 44 | none |
| Diamond | 45 | 7653 |
| Moonstone | 465 | 7654 |
| Lunite | 3218 | none |
| Copper | 7869 | 8067 |
| Voltite | 7902 | 8068 |
| Comet | 8022 | none (Isotope Comet is 8252) |
| Uranium | 8110 | 8545 |

- Pure ores give **9 times** the drops and take **9 times** as long to mine. Checked for all of them except uranium.
- Only coal, iron, gold, diamond and moonstone are in the default ore list above.

#### Caves and buildings
- Cave kinds: pits, ravines and round caverns. Lava is the default filler at the bottom.
- Cave decoration: Crystals (more common deeper down) and Glowing Mushrooms.
- Buildings include large jungle, maple, palm, pine and spectral trees, jungle rocks, and Draugr and Magma dungeons with loot chests.
- Surface buildings sit at least 25, 50 or 100 blocks apart, depending on the biome's setting.

### 3. From blocks to picture
**[Confirmed]** steps, except where marked:
1. Server bytes arrive on the WebSocket. JavaScript copies them into a shared queue and the core reads them.
2. The core times these jobs by name: `netRead`, `movementTick`, `blockEdits`, `chunkIngest`, `chunkHash`, `meshLight`, `lightCompute`, `netSend`, `coreFrame`. **[Guess]** They run in roughly that order.
3. Changed chunks go to the **meshing workers**. A worker copies the bytes in, builds the faces and light, and sends the result back.
4. Neighbouring faces that look the same are merged into one big rectangle, stored in 12 bytes.
5. The graphics card draws one square thousands of times, and each copy reads its own 12-byte record.
6. The game can slip an **extra frame** between two normal ones on some devices (the code mentions iOS), and turns that off if it runs badly.

If a worker runs out of memory or crashes, it reports `lost` with a reason.

### 4. Which renderer you get
**[Confirmed]** from the picking code:
1. A forced choice wins: page address, then saved key, then an old saved setting.
2. Your WebGPU setting is next, then whether your shader pack needs WebGPU.
3. Otherwise bloxd **tries WebGPU**, unless something rules it out.
4. If WebGPU is ruled out: WebGL 2, then WebGL 1.

| Setting value | What it means now |
|---|---|
| `lite` | WebGPU core |
| `webgl2` | WebGL 2 core |
| `babylon` | **WebGL 2 core** (the old name is kept, but it no longer starts the old engine) |

Reasons WebGPU gets ruled out: no WebGPU, software-only graphics, Firefox 148, old Chromium on Windows, some Intel and AMD graphics, a recent graphics crash, too few memory slots, or being in a test group that is held back.

**The old engine:** removed in the 23 December 2026 version. Game play only ever picks one of the three Rust cores.

### 5. Shader packs
**[Confirmed]** Players can write shader packs in WGSL (the WebGPU shader language). Settings sit in `pack.json`, currently at `apiVersion` 5.

| You can change | Function names |
|---|---|
| Terrain | `bloxdTerrainVertex`, `bloxdTerrainSurface`, `bloxdTerrainLight` |
| Water and lava | `bloxdLiquidSurface`, `bloxdLiquidLight` |
| Players, mobs, items | `bloxdModelVertex`, `bloxdModelSurface`, `bloxdModelLight` |
| Sky and clouds | `bloxdSkyLight`, `bloxdCloudTexture` |

- Helpers cover time, sun direction, shadows, fog, noise and reading textures.
- Built-in presets are Low, High and Ultra. Example packs include Clouds, Crack, Dissolve and Invert.
- The three **compute shaders** serve this system:
  1. Fill a 3D block of **sun shadow** around you.
  2. Bake the **cloud** cells into a texture.
  3. Work out how far each cloud cell is from an edge, so clouds draw faster.

### 6. What the server and client say to each other
Kinds of messages only. No byte layouts.

- **[Confirmed]** Joining: ask for a seat over HTTPS, then open a WebSocket.
- **[Confirmed]** In the traffic capture, the server sent state updates about every **50 ms** and the client sent about every **33 ms**.
- **[Confirmed]** The server can change about 130 per-player options at any time, such as speed, jump, health, fog and camera.
- **[Confirmed]** Each game mode also has its own named messages:

| Mode | Example messages |
|---|---|
| Skyblock | WorkbenchOpened, QuestTrack, QuestDialogue, MapTravel, ForgeSword, DungeonEnter, DailyRewardDone |
| Greenville | TutorialAction, OreSell, LumberAction, FarmAction, GaragePick, DemolitionPick |
| Secret Santa | View, Give, LongIntro, FlyoverReady |
| Plots | Entered, GuideSkip |
| Goal Rush | ballState, frozen, pitchInfo |
| Tsunami | startCountdown, stopCountdown, startIncomeTicking, stopIncomeTicking |

**The "traffic code" [Confirmed]:** a short-lived pass from bloxd's main server, needed to join. The page earns it with a Cloudflare Turnstile check, or an app check on mobile, then caches it.

### 7. Web services behind the game
**[Confirmed]** About 135 addresses appear in the code, in two main groups:

| Group | What it handles |
|---|---|
| `/index/…` | Sign-in (Google, Apple, Microsoft, CrazyGames, Game Center, Play Games), names, gift cards, account deletion, replays, creator statistics |
| `/social/…` | Friends, parties, invites, achievements, season pass, inventory and gifts, shader packs, creator sales, game boosts, reports, outfits, moderation |

### 8. What each small game mode file does
**[Confirmed]** Most rules run on the server. These files only add small things on your side.

| Mode | What its file does |
|---|---|
| Bedwars | Opens Upgrades and Items shops, sets the wallet and board title |
| Bridge Battle | Opens Permanent Upgrades, Items and Prestige shops |
| Clutch | Quartermaster opens the Armoury |
| Cooking | Opens the shop at two fixed blocks |
| Defusal | Clicking any shop model opens the shop |
| 99 Nights | Clicking a Workbench opens crafting |
| PvP Civ | Weaponmaster opens the weapon shop |
| Sky Islands | Opens Perks and Returning Player Bonus shops |
| Hide and Seek, Murder Mystery | Turn off cosmetic pets (guess: they would give you away) |
| Goal Rush | Crowd noise gets louder as the ball nears a goal |
| Tsunami | Countdown and income labels, seven shops, names for giant numbers |
| Classic | Draws items moving through pipes, and factory machines |
| SMP 2 | Starter quest cards and daily rewards |

### 9. Making your own worlds: the scripting system
**[Confirmed]** The site ships its own manual inside chunks 119 and 123. Press **F8** in a custom world to open World Code.

- **At least 227 functions**, such as `setBlock`, `giveItem`, `applyEffect`, `playSound`, `raycastForBlock`, `setChunkAsSchematic` and `promptProductPurchase`.
- **86 events** (87 in the 23 December build) you can react to, such as `tick`, `onPlayerJoin`, `onPlayerChangeBlock`, `onPlayerAttack`, `onChunkLoaded` and `doPeriodicSave`.
- **135 player options** (136 in the 23 December build), **19 settings for how one player sees another**, **66 mob settings** and about **35 vehicle settings**.
- Saved data: per lobby and per player.
- Guides for teams, map voting, shopkeepers, dialogue, schematics, and selling products or memberships.
- The editor uses the real TypeScript compiler, plus an AI helper panel for world code.

**How a vehicle setting is decided:** the default, then the vehicle type (car, boat, glider…), then its tier (such as Off Roader), then any value set for that one vehicle. The last one wins.

**Size limit:** bodies stop growing at 25 blocks wide and 90 tall. Beyond that only the picture grows.

### 10. Items
- **[Confirmed]** 18 guns, each with its own damage, clip size, reload time, spread and kickback: AK-47, M16, MP40, TAR-21, M1911, One Shot Pistol, Double Barrel, AWP, Deagle, Striker-12, VSR, Minigun, SKAR, FMR, Block-19, Mini Izu, GPMG, DMR.
- **[Confirmed]** 35 vehicle items, from Boat to Monster Truck, including four mining drills.
- **[Confirmed]** Forged swords are built from a blade, a guard and a handle, in nine materials: Wood, Stone, Iron, Gold, Diamond, Moonstone, Magmasteel, Sanguine and Astral.
- **[Confirmed]** Small block shapes are built on an 8 × 8 × 8 grid inside one block.

### 11. Recent history
From the site's own update log:

| Date | Update |
|---|---|
| 2026-12-16 | SuperGem gift cards, Infection mall map |
| 2026-12-11 | Snowball Forts |
| 2026-12-02 | Achievements |
| 2026-11-11 | Shader Packs page |
| 2026-10-22 | Build a Factory 2 |
| 2026-10-07 | Skyblock |
| 2026-09-30 | Lucky Bedwars |
| 2026-09-29 | Stairs |
| 2026-09-22 | Oasis biome |
| 2026-06-03 | Day and night |

### 12. How players, mobs and messages work
This explains the ideas only. It leaves out memory positions, field order and message bytes.

#### What counts as an entity
**[Confirmed]** Players, mobs, vehicles, dropped items, thrown items and placed models are all **entities**, each with its own ID. Players and mobs together are called **lifeforms**.

| Kind of information | Examples |
|---|---|
| Who it is | ID, name, type |
| Where it is | Position, direction faced, speed |
| Condition | Health, shield, effects, alive or dead |
| Looks | Skin, held item, armour, pose, size, see-through level |
| Links | Vehicle and seat, things following it, a pet's owner |

#### Each player gets their own view
**[Confirmed]** The server can set how one player sees another: visible or not, name colour, name tag, see-through level, and whether they can be attacked. So the same player can look different to two people.

#### Who decides what
| Action | Your browser | The server |
|---|---|---|
| Moving | **[Guess]** Moves you at once so it feels instant. The core has a file named `prediction.rs` | **[Guess]** Checks or corrects it. I can't see how |
| Changing a block | Asks | **[Confirmed]** Runs the world's rules, which can refuse, before the block is set |
| Hitting someone | Sends the attack | **[Confirmed]** World rules can change or cancel the damage |
| Dropping an item | **[Confirmed]** Can show it early if the game allows that | Decides the real result |
| Using things | **[Confirmed]** Some actions show early | **[Confirmed]** Can refuse them |
| Player options | Follows them | **[Confirmed]** Sets them |

#### A block change, start to finish
1. You click, and your browser asks to change the block.
2. The server runs "may this player do this?" The world's code can say no.
3. If allowed, a second step runs just before the block is set. It can cancel the change or stop the drop.
4. The block changes, and players nearby are told. **[Guess]** for this last step.

#### Timing
- **[Confirmed]** The server runs its world code **20 times a second**, which matches the updates seen in the traffic capture.
- **[Confirmed]** Your browser sends about **30 messages a second**.
- **[Guess]** Your screen draws faster than that, so other players' movement must be smoothed between updates.

#### The main kinds of message
| Direction | Kind | What it's for |
|---|---|---|
| Both | Join | Enter the room and get your session |
| Server to you | Full state | One complete copy at the start |
| Server to you | Changes | Only what changed since last time, usually under 50 bytes |
| Both | Events | One-off things such as chat, sounds and game-mode news. **[Guess]** on the exact contents |
| You to server | Your updates | Movement and actions. **[Guess]** on the exact contents |

#### How mobs think
**[Confirmed]** Each mob is always in one state. Settings such as chase distance, attack distance and speed decide when it switches.

| State group | States |
|---|---|
| Resting | idle, disabled, watching |
| Wandering | idleBeforeTurning, turning, idleBeforeWalking, walking |
| Fighting | chasing, turningBeforeCharging, charging |
| Escaping | runningAway |
| Following orders | following, walkingToPosition, runningToPosition |

A charging mob aims at where you **were** when it started, so you can dodge it.

### Not covered
- Exact memory positions and layouts of players or entities, and a byte map of each message. Section 12 explains the ideas instead. The exact details mainly help cheats.
- Server code. It never reaches the browser.
- The scrambled anti-tamper code.

---

<!-- from bloxd-everything.md -->
## bloxd.io: everything, decoded

All 723 JavaScript chunks (101 named + 622 numbered, about 32 MB) and all 9 WASM files the game can load.
Builds on: `bloxd-wasm-imports.md`, `bloxd-wasm-workers-imports.md`, `bloxd-networking.md`, `bloxd-wasm-messages.md`, `bloxd-memory-overview.md`, `bloxd-babylon-backend.md`, `bloxd-wasm-webgpu.md`.

---

### 1. `bloxd-wasm-webgl1` (asked for first)
- JS: `bloxd-wasm-webgl1.07afda32.chunk.js` (43 KB). WASM: `bloxd_wasm_webgl1_bg.0964f1ed09d3a696edcb.wasm` (5.3 MB).
- **The same game core, built for old devices that only have WebGL 1.**

| | WebGL1 build | WebGL2 build | WebGPU build |
|---|---|---|---|
| WASM size | 5.3 MB | 6.6 MB | 6.1 MB |
| Exports | 177 | 181 | 180 |
| Imports | 287 | 305 | 398 |

How it copes without WebGL 2 features:
- **Extensions instead of built-ins:** `ANGLE_instanced_arrays` (draw many copies at once) and `OES_vertex_array_object`. It also checks for texture-level-of-detail support.
- **Its own code folder** (`gl/gl1/`: buffers, images, textures, uniforms) rewrites the WebGL 2 parts the old API lacks.
- **Texture arrays don't exist** in WebGL 1, so block textures are packed into flat atlases instead ("its atlas arrays on WebGL1").
- **Dropped features:** frame ring, VAO pool, the render-probe debug tool, camera tint, the "looks" shader presets, and a particle checker.
- If the device is too weak, it says so: "the device lacks what the WebGL1 renderer needs".

---

### 2. All WASM files
| File | Size | Job |
|---|---|---|
| `bloxd_wasm_webgl_bg` | 6.6 MB | **Main game core**, WebGL 2 |
| `bloxd_wasm_webgpu_bg` | 6.1 MB | Same core, WebGPU ("lite" setting) |
| `bloxd_wasm_webgl1_bg` | 5.3 MB | Same core, WebGL 1 (old devices) |
| `bloxd_wasm_workers_bg` | 0.2 MB | Chunk meshing + world gen, in worker threads |
| `bloxd_wasm_models_bg` | — | 3D models (zstd-compressed) |
| `bloxd_wasm_anim_bg` | — | Compiles animation packs |
| `bloxd_wasm_recorder_bg` | — | Records replays |
| `bloxd_wasm_replay_bg` | — | Plays replays back |
| `bloxd_wasm_bg` | — | Shared base module |

Only one of the three core builds loads per player.

---

### 3. Named chunks, by job (101)

#### Game core loaders and play
| Chunk | Size | Job |
|---|---|---|
| `wasmPlay` | 240 KB | **The hub.** Opens the WebSocket, loads the core, WebGL contexts, pointer lock, workers |
| `wasmClientGame` | 274 KB | Input (keyboard, gamepad), camera, replays, stats |
| `wasmClientJoin` | 9 KB | Join / resume / leave a room (WebSocket handshake) |
| `wasmClientLoad` | 4 KB | Pre-downloads the core and tests WebGL 2 before joining |
| `wasmMatchmaking`, `wasmMatchmakingCore` | tiny | Lobby, leaderboard, character preview, join waiting |
| `wasmInGameUi` | tiny | In-game UI hooks |
| `bloxd-wasm-webgl` / `-webgl1` / `-webgpu` | 43–49 KB | Glue for each core build |
| `renderLite` | 18 KB | Starts the WebGPU path |
| `controller` | 226 KB | Controls, gamepad support, key bindings |
| `playGameSources` | 70 KB | Downloads game code with retries |
| `clientGamePlugins` | 27 KB | Shared add-ons for game modes |

#### Background workers
| Chunk | Size | Job |
|---|---|---|
| `meshWorkerLoader` | 28 KB | Turns blocks into 3D shapes |
| `worldgenWorker` + `Loader` | 622 KB | Generates terrain |
| `procGenWorker` | 1.1 MB | Procedural generation (structures, features) |
| `modelWorkerLoader`, `modelPool` | 26 + 8 KB | Loads 3D models off the main thread |
| `wasmZstdDecoder` | 10 KB | Unzips compressed downloads (zstd) |
| `blockIconWorker`, `figurePictureWorker` | small | Draws inventory icons and player pictures |

#### Game modes (`clientGame-*`, 26 files)
Each mode has its own client add-on. Biggest: **carDash** (985 KB), **buildAFactory2** (384 KB), **skyblock** (267 KB), **greenville** (180 KB), **plots** (91 KB), **secretSanta** (91 KB), **snowballForts** (55 KB), **containmentBreach** (47 KB), **frontline** (39 KB), **shooting** (34 KB), **oneBlock** (17 KB).
Ten modes (bedwars, bridgeBattle, clutch, cooking, defusal, hideseek, murderMystery, ninetyNineNights, pvpCiv, skyIslands) are **tiny but not empty**. Most just open a shop when you click a character. See `bloxd-world-and-systems.md`.

#### Art and content data
| Chunk | Size | Job |
|---|---|---|
| `defaultTexturePack` | 4.6 MB | Built-in textures, block metadata, skybox |
| `glLookLow` / `glLookClassic` | 987 / 76 KB | Graphics presets (shader "looks") |
| `builtDefaultAtlas` | 302 KB | Block texture atlas layout, average colours |
| `modelCatalogue` | 286 KB | Every 3D model, cape, cosmetic |
| `itemSprites` | 273 KB | Item pictures for particles |
| `blockFaceTable` | 47 KB | Which texture goes on which block face |
| `textureNameTable` | 40 KB | Texture name list |
| `blockModelIcons`, `blockIconDrawing` | 27 + 6 KB | Inventory icons |
| `packAssets`, `packTerrain`, `texturePackFeed`, `texturePackStorage` | small | Custom texture packs |
| `icons-*`, `fa-renderer` | 100 KB | Font Awesome UI icons |
| `homeDesign`, `homeDesignFoundation` | 64 KB | Home page look |

#### Replays and recording
`wasmRecorder`, `wasmReplay`, `wasmClientReplayViewer`, `wasmReplayVideoExport` (uses AudioContext to export video with sound), `replayHookSkyblock`, `wasmClientPreviews`.

#### Telemetry and session replay
| Chunk | Job |
|---|---|
| `errorLogging` (134 KB) | Error reporting: console, CSP errors |
| `sessionReplayRecorder` (237 KB), `sessionReplayPostHog*` (290 KB) | **Records your page session** (PostHog) so devs can watch bugs. Uses IndexedDB to buffer |
| `sessionReplayTailRecovery` | Uploads recordings cut off by a crash |
| `jsHeapCutPlay`, `diagSink` | Memory and diagnostics reports |

#### Debug tools (off for normal players)
`renderDebug`, `frameDebug`, `stallDebug`, `memoryDebug`, `menuDebug`, `scrollDebug`, `spawnDebug`, `playerCountDebug`, `boardRasterDebug`, `leaveCoverDebug`, `touchAudit`, `yesNoDebug`, `webGpuLossDebug`, `debugDeviceHeader`, `renderProbe`.

#### Legacy
`babylon-backend`: add-on for the old Babylon + Noa engine (see its own report).

---

### 4. Numbered chunks (622, 28 MB)
Sorted by what each file contains. The "other" group is a catch-all, so treat the split as approximate.

| Group | Count | Size | What |
|---|---|---|---|
| React UI | 114 | 8.9 MB | Menus, shop, friends, settings, editor, creator statistics |
| Other game code and data | 457 | 8.6 MB | World generation, items, rules, shared helpers |
| TypeScript compiler | 1 | 3.8 MB | For the custom-world code editor |
| Embedded pictures and 3D models | 2 | 3.1 MB | Mostly chunk 178 |
| Babylon.js parts | 41 | 2.2 MB | Old engine library |
| Editor type definitions | 2 | 0.5 MB | Autocomplete for world code |
| PostHog | 1 | 0.4 MB | Statistics library |
| Shader sources and docs | 4 | 0.4 MB | Shader pack presets and starter kit |

**No other-language text ships in these files.** An earlier version of this report said translations were the biggest part of the site. That was wrong.

Notable ones:
- **371 (3.8 MB):** the TypeScript compiler. **369:** its standard type definitions. **367:** the code editor.
- **178 (3 MB):** about 500 embedded textures and 3D models.
- **127 (1.3 MB):** the old engine's player physics, animations and materials. **341 (1.1 MB):** Babylon.js core.
- **313 (1.1 MB):** world generation, plus the chunk compression.
- **122:** creator statistics studio. **131:** AI helper panel for world code.
- **119 / 123:** bloxd's own scripting manual and function list.
- **103 to 108:** items, guns, vehicles, forged swords. **296:** item statistics.
- **128:** Skyblock quests and shops. **153:** in-game UI. **267:** update log. **333:** lobby management.
- **173 / 284:** shader pack starter kit and presets. **338:** PostHog.

---

### 5. The whole game in one picture
```
Home page (React)  ──►  wasmClientLoad (pre-download + GPU test)
       │
       ▼
Matchmaking (HTTPS, msgpack)  ──►  wasmClientJoin  ──►  WebSocket
       │                                                │
       ▼                                                ▼
wasmPlay (hub) ── picks one core: WebGPU / WebGL2 / WebGL1
       │                    ▲ bytes in/out via shared ring buffer
       ├── workers: meshing, world gen, proc gen, models, zstd
       ├── wasmClientGame: input, camera, stats
       ├── clientGame-<mode>: extra code for the current game mode
       └── texture packs, models, icons, telemetry
```

### Limits
- WASM function names are stripped, so behaviour is read from source-file names, error text and the JS glue.
- Model/anim/recorder/replay/base WASM files were listed, not taken apart.
- No exact addresses or byte layouts of player or entity data (as agreed).

---

<!-- from bloxd-wasm-imports.md -->
## bloxd.io main WASM — what its 305 imports actually call

The module is a Rust build compiled with **wasm-bindgen**. The import names (`yhB5`, `H9w0`, …) are minified and meaningless, but each maps to a JS glue function whose source still contains the real browser-API names (those can't be minified). This groups all 305 by what they reach.

| what it does | imports |
|---|---:|
| WebGL rendering | 161 |
| wasm-bindgen glue (other) | 94 |
| wasm-bindgen glue (objects, errors, type checks) | 20 |
| Memory / typed-array bridge | 12 |
| wasm-bindgen glue (invoke JS callback) | 6 |
| DOM / canvas / input | 4 |
| Console | 4 |
| Time / Math | 3 |
| Storage | 1 |

**Reading it:** this is the **rendering** module. The only outside-world APIs it reaches are **WebGL** (all the draw/shader/texture/framebuffer calls — doubled because the build supports both a WebGL1 and a WebGL2 context, so most GL methods appear twice), one **localStorage** access, plus a little time and console. There is **no** networking, audio or keyboard/mouse input in this module — those live in bloxd's other two WASM files (`bloxd_wasm_workers_bg.wasm` and the client-join glue). Everything labelled *wasm-bindgen glue* is plumbing: moving objects, strings and numbers between Rust and JS, not the game "calling" anything.

### Outside-world API names, by how many imports use each

- `texSubImage2D`: 4
- `texSubImage3D`: 4
- `getContext`: 3
- `now`: 3
- `readPixels`: 3
- `activeTexture`: 2
- `attachShader`: 2
- `bindBuffer`: 2
- `bindFramebuffer`: 2
- `bindRenderbuffer`: 2
- `bindTexture`: 2
- `blendEquationSeparate`: 2
- `blendFuncSeparate`: 2
- `bufferData`: 2
- `clearColor`: 2
- `clearDepth`: 2
- `clear`: 2
- `colorMask`: 2
- `compileShader`: 2
- `copyTexSubImage2D`: 2
- `createBuffer`: 2
- `createFramebuffer`: 2
- `createProgram`: 2
- `createRenderbuffer`: 2
- `createShader`: 2
- `createTexture`: 2
- `cullFace`: 2
- `deleteBuffer`: 2
- `deleteFramebuffer`: 2
- `deleteProgram`: 2
- `deleteRenderbuffer`: 2
- `deleteShader`: 2
- `deleteTexture`: 2
- `depthFunc`: 2
- `depthMask`: 2
- `depthRange`: 2
- `detachShader`: 2
- `disable`: 2
- `drawArrays`: 2
- `drawElements`: 2
- `enableVertexAttribArray`: 2
- `enable`: 2
- `flush`: 2
- `framebufferRenderbuffer`: 2
- `framebufferTexture2D`: 2
- `frontFace`: 2
- `generateMipmap`: 2
- `getError`: 2
- `getParameter`: 2
- `getProgramInfoLog`: 2
- `getProgramParameter`: 2
- `getShaderInfoLog`: 2
- `getUniformLocation`: 2
- `linkProgram`: 2
- `pixelStorei`: 2
- `polygonOffset`: 2
- `renderbufferStorage`: 2
- `shaderSource`: 2
- `texParameterf`: 2
- `texParameteri`: 2
- `uniform1f`: 2
- `uniform1i`: 2
- `uniform2f`: 2
- `useProgram`: 2
- `vertexAttribPointer`: 2
- `viewport`: 2
- `addEventListener`: 1
- `beginQuery`: 1
- `bindBufferBase`: 1
- `bindBufferRange`: 1
- `bindVertexArray`: 1
- `blitFramebuffer`: 1
- `bufferSubData`: 1
- `close`: 1
- `createQuery`: 1
- `createVertexArray`: 1
- `deleteSync`: 1
- `deleteVertexArray`: 1
- `drawArraysInstanced`: 1
- `drawElementsInstanced`: 1
- `endQuery`: 1
- `fenceSync`: 1
- `getExtension`: 1
- `getItem`: 1
- `getQueryParameter`: 1
- `getSupportedExtensions`: 1
- `getUniformBlockIndex`: 1
- `isContextLost`: 1
- `renderbufferStorageMultisample`: 1
- `texStorage2D`: 1
- `uniform1ui`: 1
- `uniformBlockBinding`: 1
- `vertexAttribDivisor`: 1
- `vertexAttribIPointer`: 1

### Every import, grouped

#### WebGL rendering (161)
- `lFOY` → activeTexture
- `DrjM` → activeTexture
- `RTxw` → attachShader
- `DZHi` → attachShader
- `V1ro` → beginQuery
- `FSG2` → bindBufferBase
- `fmSw` → bindBufferRange
- `ewYk` → bindBuffer
- `JaZn` → bindBuffer
- `TAXb` → bindFramebuffer
- `REOe` → bindFramebuffer
- `mgyi` → bindRenderbuffer
- `Lux8` → bindRenderbuffer
- `cDEH` → bindTexture
- `AH9r` → bindTexture
- `kudw` → bindVertexArray
- `Or9m` → blendEquationSeparate
- `HTMx` → blendEquationSeparate
- `V9q6` → blendFuncSeparate
- `o6W8` → blendFuncSeparate
- `sB9X` → blitFramebuffer
- `M5CI` → bufferData
- `aXe9` → bufferData
- `KQaB` → bufferSubData
- `ZZ2k` → clearColor
- `XdLO` → clearColor
- `YKWK` → clearDepth
- `iTXS` → clearDepth
- `ipa2` → clear
- `bnoE` → clear
- `PaiT` → colorMask
- `HkSi` → colorMask
- `Mg3c` → compileShader
- `dhM4` → compileShader
- `xbCk` → copyTexSubImage2D
- `DwEI` → copyTexSubImage2D
- `clgb` → createBuffer
- `C7hB` → createBuffer
- `J3ml` → createFramebuffer
- `DMoO` → createFramebuffer
- `mqGd` → createProgram
- `mAIL` → createProgram
- `lsU6` → createQuery
- `WivU` → createRenderbuffer
- `dGRT` → createRenderbuffer
- `SSF1` → createShader
- `DSIe` → createShader
- `ebXw` → createTexture
- `hfJS` → createTexture
- `Cmd6` → createVertexArray
- `tdmZ` → cullFace
- `zaU3` → cullFace
- `S6qo` → deleteBuffer
- `tgTU` → deleteBuffer
- `sBYk` → deleteFramebuffer
- `eOd8` → deleteFramebuffer
- `yneD` → deleteProgram
- `me2X` → deleteProgram
- `I85h` → deleteRenderbuffer
- `umip` → deleteRenderbuffer
- `cHCt` → deleteShader
- `ts2Z` → deleteShader
- `Cei7` → deleteSync
- `jCrq` → deleteTexture
- `sRx6` → deleteTexture
- `ajXU` → deleteVertexArray
- `UFhl` → depthFunc
- `XWUS` → depthFunc
- `MII2` → depthMask
- `lIlD` → depthMask
- `Auxh` → depthRange
- `zgFv` → depthRange
- `MMuH` → detachShader
- `Vf6c` → detachShader
- `vjw7` → disable
- `SWJl` → disable
- `UQhQ` → drawArraysInstanced
- `WU3x` → drawArrays
- `QN9T` → drawArrays
- `xmvk` → drawElementsInstanced
- `N1CW` → drawElements
- `cY04` → drawElements
- `Mmdd` → enableVertexAttribArray
- `nP4R` → enableVertexAttribArray
- `aUKZ` → enable
- `ZDB5` → enable
- `qxY9` → endQuery
- `yiGM` → fenceSync
- `YGgG` → flush
- `E7Lr` → flush
- `lOnE` → framebufferRenderbuffer
- `hClW` → framebufferRenderbuffer
- `Wqlz` → framebufferTexture2D
- `xBWe` → framebufferTexture2D
- `KA90` → frontFace
- `ktvM` → frontFace
- `vdGW` → generateMipmap
- `Cxhq` → generateMipmap
- `cXet` → getContext
- `CHHt` → getContext
- `rq99` → getContext
- `hUHA` → getError
- `kHVn` → getError
- `Hq5c` → getExtension
- `wpYf` → getParameter
- `V1HO` → getParameter
- `GjL3` → getProgramInfoLog, setInt32
- `N87B` → getProgramInfoLog, setInt32
- `maoy` → getProgramParameter
- `RK3i` → getProgramParameter
- `IPZW` → getQueryParameter
- `GCB7` → getShaderInfoLog, setInt32
- `YoQM` → getShaderInfoLog, setInt32
- `Pl1z` → getSupportedExtensions
- `SxJP` → getUniformBlockIndex
- `ZEta` → getUniformLocation
- `VnDy` → getUniformLocation
- `jN9p` → isContextLost
- `tTrJ` → linkProgram
- `oiAI` → linkProgram
- `nViM` → pixelStorei
- `XxWW` → pixelStorei
- `iQeD` → polygonOffset
- `XeiM` → polygonOffset
- `AEXK` → readPixels
- `bzk4` → readPixels
- `rInD` → readPixels
- `CZMk` → renderbufferStorageMultisample
- `Ok0V` → renderbufferStorage
- `IB9z` → renderbufferStorage
- `P9Ku` → shaderSource
- `XwYi` → shaderSource
- `uOlq` → texParameterf
- `hRJf` → texParameterf
- `FiMI` → texParameteri
- `h5Ee` → texParameteri
- `cLfN` → texStorage2D
- `FDyw` → texSubImage2D
- `rvaw` → texSubImage2D
- `eRkk` → texSubImage2D
- `TkkA` → texSubImage2D
- `fCEl` → texSubImage3D
- `yf6Q` → texSubImage3D
- `PwnW` → texSubImage3D
- `naN5` → texSubImage3D
- `FbHV` → uniform1f
- `UV9t` → uniform1f
- `RiWc` → uniform1i
- `Dtlv` → uniform1i
- `gqbA` → uniform1ui
- `RCzl` → uniform2f
- `ZVBL` → uniform2f
- `I0Bt` → uniformBlockBinding
- `gzkR` → useProgram
- `vrbu` → useProgram
- `JbUE` → vertexAttribDivisor
- `qXjb` → vertexAttribIPointer
- `gXo3` → vertexAttribPointer
- `jLlE` → vertexAttribPointer
- `qq23` → viewport
- `M7f8` → viewport

#### wasm-bindgen glue (other) (94)
- `zSsQ` → (opaque)
- `KGNM` → beginTransformFeedback
- `oZjF` → bindSampler
- `MToo` → bindTransformFeedback
- `AWJ9` → bindVertexArrayOES
- `p0XU` → clearRect
- `iQSa` → close
- `B6Be` → copyBufferSubData
- `pWDt` → copyTexSubImage3D
- `JIWR` → createSampler
- `FcWn` → createTransformFeedback
- `qj7y` → createVertexArrayOES
- `F6wB` → deleteQuery
- `pEoR` → deleteSampler
- `x33F` → deleteTransformFeedback
- `YM0Q` → deleteVertexArrayOES
- `bvWn` → (opaque)
- `SzKe` → drawArraysInstancedANGLE
- `Uwmq` → drawElementsInstancedANGLE
- `KwpP` → drawImage
- `Sb2M` → (opaque)
- `vR1p` → (opaque)
- `fEjT` → endTransformFeedback
- `Q8YU` → framebufferTextureLayer
- `XUhq` → gameCall
- `gfOj` → getActiveUniformBlockParameter
- `X7Wc` → getBufferSubData
- `kR5w` → getSyncParameter
- `GUHG` → get
- `vzUY` → (opaque)
- `gzd3` → (opaque)
- `nuRD` → has
- `Imte` → (opaque)
- `XlPA` → (opaque)
- `CxT6` → (opaque)
- `Skr9` → invalidateFramebuffer
- `FBTV` → isArray
- `sGMh` → (opaque)
- `u29U` → (opaque)
- `YIHP` → (opaque)
- `r046` → loseContext
- `Swhj` → (opaque)
- `qhkX` → multiDrawArraysWEBGL
- `tRnA` → (opaque)
- `sHpK` → new Object
- `ocP4` → new OffscreenCanvas
- `lpWD` → new Array
- `AYYz` → a, GRqS, new Promise
- `fyqS` → new URLSearchParams
- `QU8w` → preventDefault
- `EqfP` → probe
- `SarQ` → push
- `TdmU` → (opaque)
- `OTvO` → (opaque)
- `Roul` → __wrap
- `jMkg` → resolve
- `EoH0` → restoreContext
- `lN1s` → samplerParameterf
- `FcJQ` → samplerParameteri
- `y2Sp` → setTimeout
- `BFtm` → set
- `mIDM` → alpha
- `wOUU` → antialias
- `Sv1r` → depth
- `Xbf9` → height
- `K6Rf` → height
- `d91Q` → powerPreference
- `oM4X` → premultipliedAlpha
- `D9JD` → preserveDrawingBuffer
- `Rfn9` → stencil
- `vIKN` → width
- `j62G` → width
- `Ytlk` → texStorage3D
- `DHgF` → then
- `JUop` → transformFeedbackVaryings
- `BT1R` → vertexAttrib4f
- `rHfp` → vertexAttrib4f
- `ekXs` → vertexAttribDivisorANGLE
- `JynW` → vertexAttribI4i
- `Ykmy` → vertexAttribI4ui
- `NDCJ` → (opaque)
- `OJJT` → (opaque)
- `co1E` → (opaque)
- `CarE` → (opaque)
- `UfEq` → (opaque)
- `iaKg` → (opaque)
- `LxWw` → (opaque)
- `re94` → (opaque)
- `lhcn` → (opaque)
- `oPVq` → (opaque)
- `Pqsb` → (opaque)
- `t6Fc` → (opaque)
- `HiRu` → (opaque)
- `yhB5` → (opaque)

#### wasm-bindgen glue (objects, errors, type checks) (20)
- `mO7K` → (opaque)
- `Wurr` → (opaque)
- `ZAoO` → (opaque)
- `yq75` → (opaque)
- `SLrg` → (opaque)
- `bFFA` → new Error
- `ct7H` → _wbg_cb_unref
- `Q0jk` → (opaque)
- `BkRc` → (opaque)
- `IOBh` → (opaque)
- `XR4o` → (opaque)
- `pfJZ` → (opaque)
- `vG7g` → (opaque)
- `JZB7` → (opaque)
- `TjfK` → (opaque)
- `zvCW` → new Error
- `kJTq` → (opaque)
- `kjuT` → (opaque)
- `kWtC` → (opaque)
- `eDuX` → (opaque)

#### Memory / typed-array bridge (12)
- `AK78` → setInt32
- `rHxD` → setFloat64, setInt32
- `Fjf1` → setInt32
- `Ycp3` → getItem, setInt32
- `gPBT` → getPropertyValue, setInt32
- `dcop` → get, setInt32
- `uVPj` → new Uint8Array
- `kDx0` → setInt32
- `tQQE` → subarray
- `zWJ1` → subarray, new Float32Array
- `rt1Z` → subarray, new Int16Array
- `GYlS` → subarray

#### wasm-bindgen glue (invoke JS callback) (6)
- `SazF` → (opaque)
- `Jakc` → (opaque)
- `bYrS` → (opaque)
- `zASu` → (opaque)
- `H9w0` → (opaque)
- `I2Up` → (opaque)

#### DOM / canvas / input (4)
- `ry5v` → addEventListener
- `C2mx` → createElement
- `zt1k` → removeEventListener
- `z5NA` → (opaque)

#### Console (4)
- `W4go` → error
- `UJ7q` → error
- `lCfC` → info
- `K5gJ` → warn

#### Time / Math (3)
- `wsOe` → now
- `TFLd` → now
- `rF2g` → now

#### Storage (1)
- `p3Hs` → (opaque)

---

<!-- from bloxd-wasm-webgpu.md -->
## bloxd `bloxd-wasm-webgpu` chunk, decoded

Files:
- JS: `static/js/a7xjci.bloxd-wasm-webgpu.4167e924.chunk.js` (51 KB)
- WASM: `static/media/bloxd_wasm_webgpu_bg.773831a2cfaa71f3cbb3.wasm` (6.1 MB)

### Short answer
This is a **second build of the same game core**, made to draw with **WebGPU** (the newer graphics system) instead of WebGL.
Same game logic, different graphics layer. The settings call it the `lite` renderer.

### WebGPU build vs WebGL build
| | WebGPU build | WebGL build (the one we decoded before) |
|---|---|---|
| WASM size | 6.1 MB | 6.6 MB |
| Exports (what JS can call) | 180 | 181 |
| Imports (what the WASM calls out to) | 398 | 305 |
| Graphics library | **wgpu** (a popular Rust graphics library), patched by bloxd | Their own WebGL layer |
| Shader language | **WGSL** (162 vertex + 162 fragment shaders, 3 compute) | GLSL (converted) |

The exports are nearly identical, so the JS treats both builds the same way. Only the graphics calls differ.

### What the 398 imports do
| Category | Count | Examples |
|---|---|---|
| Filling in GPU settings objects | about 150 | `label`, `format`, `layout`, `usage`, `size`, `binding`, `entryPoint`, `mipLevelCount`, `sampleCount` |
| Small glue (handles, copies, type checks) | about 120 | wasm-bindgen helpers |
| Recording draw and compute work | 29 | `beginRenderPass`, `setPipeline`, `setBindGroup`, `drawIndexed`, `drawIndexedIndirect`, `dispatchWorkgroups` |
| GPU errors and debugging | 21 | `pushErrorScope`, `popErrorScope`, shader compile info |
| Memory and typed arrays | 17 | copying bytes between WASM and JS |
| Creating GPU objects | 15 | buffers, textures, bind groups, pipelines, shader modules |
| Page / canvas | 14 | `getContext("webgpu")`, `OffscreenCanvas`, canvas size |
| Start-up (adapter, device) | 13 | `requestAdapter`, `requestDevice`, features, limits, "device lost" |
| Sending work to the GPU | 8 | `writeBuffer`, `writeTexture`, `submit`, `mapAsync` |
| Console, time, storage | 7 | `console.warn`, `performance.now`, one `localStorage` read |
| **Network** | **0** | none, same as the WebGL build |

### Things that stand out
- **Uses compute shaders (3).** WebGL can't do these. They fill a 3D block of sun shadow, bake cloud cells, and measure how far each cloud cell is from an edge. All three belong to the shader pack system.
- **Indirect draws** (`drawIndexedIndirect`): the draw counts are read from GPU memory. Some graphics cards have this turned off.
- **GPU timing.** It uses timestamp queries (`timestampWrites`, `resolveQuerySet`) to measure how long each pass takes on the GPU.
- **Texture arrays** (`texture_2d_array`, 38 uses) hold block textures as one stacked texture.
- **Patched wgpu.** Source paths like `patches/wgpu/src/backend/webgpu.rs` show bloxd keeps its own modified copy of the library.
- **Careful error handling:** `wgpu_backend/error_scope.rs`, `compile_chain.rs` and `compatibility.rs` deal with browsers and GPUs that behave differently.
- **No networking** here either. The socket stays in JS (`wasmPlay`).

### How the renderers fit together
| Setting | What loads |
|---|---|
| `lite` | **This WebGPU build** |
| `webgl2` | WebGL build (`bloxd-wasm-webgl`) |
| no setting | Tries WebGPU first, then falls back to WebGL 2 if something rules it out |
| older devices | `bloxd-wasm-webgl1` |
| `babylon` | Also the WebGL 2 build now. The old name is kept |

The WGSL shaders and the shader-conversion style in the WebGL build suggest the game was **written for WebGPU first**, with WebGL made by converting it.

---

<!-- from bloxd-wasm-workers-imports.md -->
## bloxd workers WASM: what it calls

File: `bloxd_wasm_workers_bg.3e5574ac022d78f717d9.wasm` (222,745 bytes)

### Short answer
It calls almost nothing outside itself: **5 imports, all small helpers**. No network, no graphics, no storage, no input.
It is a number-crunching module that builds chunk meshes and generates the world in background threads.

### The 5 imports (module name `m6ti`)

| Name | What it does |
|---|---|
| `mNBY` | Makes a JS `Error` from a Rust message and hands it back |
| `X3Q8` | Throws a JS `Error` (Rust panic → JS) |
| `SwM6` | `console.error(message)` |
| `ourQ` | Calls a JS function it was given (callback) |
| `lzaf` | Frees a JS object it was holding |

### Exports
33 total: 30 functions, 2 globals, 1 memory.
The JS wrapper exposes two classes: an `encode` helper and a worker object with `init(...)`.

### Where it runs
Not on the main page. It is loaded inside two Web Workers:
- `meshWorkerLoader` chunk: turns block data into meshes.
- `worldgenWorker` chunk: generates terrain.

That is why the main-page hooks never captured it.

### How it talks to the game
Only through worker messages (`postMessage`):

| Message | Meaning |
|---|---|
| `started` | Worker is ready |
| `result` | A job is done: `jobId`, timing, the output bytes |
| `memory` | Memory usage stats |
| `lost` | Worker crashed or ran out of memory |

The only `fetch` in these chunks is the standard loader downloading the `.wasm` file itself.
No WebSocket, XMLHttpRequest, localStorage or IndexedDB (checked by search).

### So where is the game logic?
- Rendering: the main module (305 imports, see `bloxd-wasm-imports.md`).
- Meshing + world gen: this workers module.
- Networking: not in either WASM. It is done in the JS chunks (e.g. `wasmClientGame`, `playGameSources`).

---

<!-- from bloxd-networking.md -->
## bloxd networking: how it works

### Short answer
`wasmClientGame` has **no networking of its own**. It handles input, camera, replays and stats, and hands anything it sends to a `send` function given to it.
The real connection code is in two other files:

| File | Job |
|---|---|
| `wasmClientJoin` (10 KB) | Finding a server and joining a room |
| `wasmPlay` (246 KB) | Owns the live WebSocket and moves bytes in and out |

The **WASM core reads and writes the game messages**. JavaScript only carries the bytes.

### 1. Joining (wasmClientJoin + wasmPlay)
1. Asks the server for a seat over HTTPS:
   `https://<host>/matchmake/<method>/<room name>`
   where `<method>` is `joinOrCreate`, `join` or `reconnect`.
   Request and reply are in **msgpack**, a compact binary form of JSON.
2. The reply says which game server to use. Only the `ws` transport is accepted.
3. Opens `new WebSocket(url)` with `binaryType = "arraybuffer"`, so every message is raw bytes.
4. The room accepts or refuses. Errors seen: "the room refused the join (code N)", "the room socket closed before the join", "the core refused…".
5. If you drop, it tries to **resume** the same seat. If that fails, it releases the seat it was holding.

This looks like the Colyseus server layout (same `/matchmake/` paths). There is also a separate Colyseus-style library (`chunk 260`) that can use WebSocket or WebTransport, probably used by older or other game modes.

### 2. Receiving
```
socket "message" → bytes → net-in ring buffer (shared with WASM) → WASM core decodes them
```
- Each frame is written into a ring buffer, a shared memory area the WASM reads from.
- If a frame doesn't fit, the game crashes on purpose with "a socket frame of N bytes did not fit the net-in ring".
- JS also picks out a reconnect token from incoming frames so it can resume later.
- JS never decodes game data itself.

### 3. Sending
```
WASM core builds bytes → sendRaw(conn, bytes) → ws.send(bytes)
```
- If the socket is still connecting, bytes are queued (up to a size limit) and sent when it opens.
- If closed, the send is dropped and counted.
- JS also queues small "options" messages (e.g. an ad finished, "prevent movement") that the core folds into what it sends.

### 4. Other traffic (not gameplay)
- `wasmClientGame` sends performance stats: frame time, renderer, "device lost", "frame skipped".
- `fetch` is used for replays, downloads and the WASM files themselves.
- Worker threads talk with `postMessage` only (see `bloxd-wasm-workers-imports.md`).

### 5. Debug hook found
`wasmPlay` reads a `?ws=<url>` page parameter. If present, it attaches the game to that WebSocket address instead of the matchmade one. It is a developer testing switch.

### What is NOT visible from JS
The actual message layout (which byte means move, chat, place block…) lives inside the WASM core, compiled from Rust.
Reading it would mean disassembling the WASM, not the JS.

---

<!-- from bloxd-wasmPlay.md -->
## bloxd `wasmPlay` chunk, decoded

File: `static/js/72s1ex.wasmPlay.23827021.chunk.js`, live on 23 December 2026 (280 KB, 40 code modules, 43 classes, 323 methods).
The version decoded first (891) was 246 KB with 33 modules, 39 classes and 269 methods, counted the same way.

### Short answer
`wasmPlay` is **the hub of the game page**. It doesn't play the game itself (the WASM core does that). It:
1. picks and loads the right core (WebGL 2, WebGPU or WebGL 1),
2. connects to the server and passes bytes to the core,
3. feeds it your keyboard, mouse, touch and gamepad,
4. starts the background workers,
5. keeps the screen, sound, replays and texture packs going,
6. recovers when things break (lost connection, GPU reset, crashed worker).

### Main entry points
| Name | What it does |
|---|---|
| `startWasmPlay` / `playWasmGame` | Start a game |
| `loadGameAheadOfCode` | Start downloading the game before the player presses Play |
| `startWasmPreviews` / `prefetchWasmPreviews` | Small 3D previews (characters, worlds) on menus |
| `packForGame`, `followPageUiPack`, `setGamePackConfirm` | Pick the texture/shader pack for the game |
| `reportShaderPack…`, `reportLowDroppedToClassic` | Report shader packs that fail, or a fallback to the "classic" look |

### 1. Talking to the WASM core: four "rings"
JS and the core share memory. They pass data through four **ring buffers**: queues in shared memory that one side writes and the other reads.

| Ring | Carries |
|---|---|
| `rings.net` | Bytes from the server (WebSocket → core) |
| `rings.input` | Your key presses, mouse moves, touches |
| `rings.cmd` | Commands from the page (open menu, settings changed…) |
| `rings.worker` | Results from the mesh / world-gen workers |

In the code I read, all four carry data **into** the core.

Each ring is read at set points every frame, which keeps everything in step. There are also labelled message types: `states`, `events`, `commands`, `queries`, `lookups`.

### 2. Connection
- Matchmaking: `joinOrCreate` / `reconnect`, with `sessionId` and `reconnectionToken`.
- A **traffic code** is fetched before joining. It's a short-lived pass the page earns with the Cloudflare Turnstile check (or an app check on mobile), then caches.
- States: `connected → resumingConn → resuming → reconnectFreeze → frozen`. On a short drop it freezes the game and tries to resume the same seat.
- If the tab is hidden (`visibilitychange`, `pagehide`), it reads all waiting network data at once so it doesn't fall behind.
- Dev override: `?ws=<url>` attaches to a different server.

### 3. Input
- Mouse, keyboard, touch, stylus and gamepad (`pointerdown`, `keydown`, `touchstart`, `wheel`…).
- **Pointer lock** for mouse look, with recovery if the browser refuses (`pointerlockerror`).
- Named actions: `forward`, `backward`, `sprint`, `crouch`, `toggleFreeCam`, free-cam moves, and a full set of **replay controls** (play/pause, skip, speed, timeline zoom, keyframes, export video).
- Custom key bindings (`customBindingsChanged`).
- Avoids grabbing keys while you type in UI fields (`focusin`/`focusout`).

### 4. Screen and frame pacing
- Tries WebGPU, then WebGL 2, then WebGL 1, unless a setting forces one. Reasons are logged: `no_webgpu_api`, `no_adapter`, `software_adapter`, `win_old_chromium`, `gpu_wasm_arm`…
- Can move drawing to a separate thread with **OffscreenCanvas** (`transferControlToOffscreen`).
- Measures frame cost and screen refresh rate (`frame_cost`, `raf_rate`, `gpu_paced`), and can pace frames to the GPU.
- Handles resize, device pixel ratio, fullscreen.
- **GPU reset recovery:** on `webglcontextlost` it tries to restore (`restore_tried → restored`). Otherwise it reloads or gives up (`gave_up`, `graphicsLost`).

### 5. Workers
- Starts the **meshing workers** and the **world-gen worker**, sends each the WASM module, and watches them.
- If a worker is refused memory or crashes, it logs it, retries, and eventually gives up on that worker ("giving up on it").
- Tracks model-worker memory use.

### 6. Loading and caching
- Downloads the core and keeps it cached (`wasm_cache_fill`, `filling → filled`).
- Can **reboot the core** without reloading the page (`wasm_core_reboot`).
- Clear errors if the browser can't run it: `noWebAssembly`, `bloxdWasmDownloadFailed`.
- Built-in world types for quick starts: `classic`, `greenville`, `testGym`, `creativeFlat`, `skyGrid`.

### 7. Other jobs
- **Sound:** a queue of game sounds, started when the browser allows audio.
- **Screenshots:** `toBlob` and `sceneDownload`.
- **Replays:** recording games and clips, opening the viewer.
- **Ads:** `adStart` / `adEnd` (pauses input during an ad).
- **Debug switches** in the page address: `render`, `renderlite`, `playercount`, `renderprobe`, `chunkBorders`.

### What's new in this version
**The job and the main entry points are the same.** The file grew 14%.

#### Really new
| Part | What it does |
|---|---|
| **Ambient particles** | Small floating details in the world (see below) |
| **Lighting known before you join** | Once your place in a lobby is saved, the page reads that lobby's lighting setting and gets the right graphics ready early |
| **Instant spectator switching** | Passes your click straight to the camera (see the `wasmClientGame` section) |
| **Better notes on graphics crashes** | Records whether the tab was hidden, how long since the last picture was drawn, and the cause |
| **Join details** | Also tells the server what kind of controls you use (`inputClass`) |
| **New buttons** | The lobby promo pop-up, and playing a replay from the start |

#### Moved in from other files
| Part | What it does |
|---|---|
| **Menu loader** | Builds hidden menus bit by bit in spare moments, up to about 30 ms at a time, so the game doesn't freeze |
| **Chunk rebuild tracker** | A debug tool. Times how long a block change takes to show, and notes chunks that still show an old picture |
| **Debug file saver** | After 30 seconds of play it can save a debug file and ask you to send it to bloxd. It only runs when that debugging is turned on |

#### Removed
- The waiting steps for the old Noa engine (`noaReady`).

#### Ambient particles
The old version has no sign of these.

| Kind | Name in the code |
|---|---|
| Falling leaves | `Leaves` |
| Snow | `SnowDrop`, `SnowFlurry` |
| Ice | `Ice` |
| Fireflies | `Fireflies` |
| Water and drips | `Water`, `WaterDrip` |
| Glints on crystals and ores | `CrystalGlint`, `OreGlint` |

- Three levels: low, default and high. High goes with the High and Ultra graphics settings.
- They're **off** on phones, on the Low graphics setting, and on some older phone graphics chips.
- bloxd can switch them on or off for everyone (`ambient_particles_v1`), so you may not see them yet. Adding `?ambientParticles=1` to the address asks for them on your own screen. I haven't tested that.

### How it fits
```
React page ─► wasmPlay ─┬─► WASM core (one of 3 builds)
                        │      ▲   ▲   ▲   ▲
                        │    net input cmd worker   (ring buffers)
                        ├─► WebSocket (server)
                        ├─► mesh / world-gen workers
                        └─► sound, replays, packs, screenshots
```

### Not covered
- A short run of scrambled text near the event-listener code looks like part of the anti-tamper check. It's bigger in this version. I left it alone.

---

<!-- from bloxd-wasmClientJoin.md -->
## bloxd `wasmClientJoin` chunk, decoded

File: `static/js/72s1ex.wasmClientJoin.bc48a107.chunk.js`, live on 23 December 2026 (10 KB).

**What changed since version 891: one thing.** As soon as your seat is saved, the file now tells the page which seat it got (`seatTaken`). The page uses that to read the lobby's lighting setting and prepare the right graphics while the socket is still opening. Every other step, message and error is the same.

### Short answer
This small file **gets you into a game room**: it asks for a seat, opens the WebSocket, hands it to the WASM core, and waits until the server says you're in.
It also handles **coming back after a drop** and **giving up a seat** you no longer need.

### The three things it exports
| Name | Job |
|---|---|
| `joinRoom` | Join a new game |
| `resumeRoom` | Rejoin the same game after a short disconnect |
| `leaveHeldSeat` | Politely release a seat you were holding |

### Joining, step by step
1. **Ask for a seat** (HTTPS, sent in msgpack):
   `https://<server>/matchmake/<method>/<room name>`, where method is `joinOrCreate` or `join`.
   The reply is a **seat reservation**: which server, which room, your session ID.
2. **Early seats:** if the page already reserved a seat while you were still in menus, it uses that one (`early.take`). Otherwise it reserves now. This makes joining feel faster.
3. **New: announce the seat** (`seatTaken`), so the page can prepare the graphics early.
4. **Open the socket:** builds the `ws://` or `wss://` address from the reservation. Only the WebSocket transport is allowed ("seat reservation asks for the … transport" error otherwise). Bytes only (`arraybuffer`).
5. **Hand it to the core:** `attachSocket`. If the core can't take it: "the core could not take the room socket".
6. **Wait for the room's answer**, read by the core and passed back:
   - `Activated` → you're in.
   - `Error (code N)` → "the room refused the join (code N)".
   - Socket closed first → "the room socket closed before the join".
7. **Refused? Try once more with new options.** If the game supplies `optionsAfterRefusal` (e.g. a different team or mode), it retries the join with those.
8. Can be **cancelled** at any point (abort signal), for example if you press Back.

### Resuming after a drop
- Uses your saved **reconnection token** to ask for the same seat (`/matchmake/reconnect/...`).
- Opens a new socket, attaches it, and waits for:
  - `Resumed` → back in, same game state.
  - `ResumeRefused` / no game → "the core refused the resume: it held no game".
  - Closed first → "the room socket closed before the resume".

### Leaving a held seat
- If you reconnected somewhere else, it opens a quick socket to the **old** seat, sends one short "leave" message, then closes after a timeout. That frees the spot for someone else.
- If that fails, it only logs a warning. It's not critical.

### Its own msgpack reader/writer
It includes a small **msgpack** encoder/decoder (msgpack = compact binary JSON) for matchmaking. It's careful:
- rejects extra or missing bytes, unknown byte types, data nested too deep,
- blocks `__proto__` keys (a common JavaScript security hole),
- handles BigInt up to 64 bits.

### Server style
The `/matchmake/` paths, seat reservations, session ID + reconnection token, and the `Activated`/`Error` codes match **Colyseus**, an open-source multiplayer game server. bloxd seems to use it, or something built like it.

### How it fits
```
wasmPlay  ──joinRoom()──►  wasmClientJoin
                              │ 1. HTTPS /matchmake → seat
                              │ 2. new WebSocket(seat)
                              │ 3. core.attachSocket(ws)
                              ▼
                          WASM core reads the room's reply → Activated / Error
```

---

<!-- from bloxd-wasmClientGame.md -->
## bloxd `wasmClientGame` chunk, decoded

File: `static/js/72s1ex.wasmClientGame.f41b85c3.chunk.js`, live on 23 December 2026 (365 KB, 20 code modules, 81 classes, 870 methods).
The version decoded first (891) was 281 KB with 66 classes and 767 methods, counted the same way.

### Short answer
`wasmClientGame` is the **bridge between the game-mode code and the WASM core**.
Each game mode (`clientGame-skyblock`, `-carDash`, `-plots`…) is written in JavaScript. It can't touch the core directly, so this chunk gives it one tidy toolbox: blocks, entities, inventory, camera, sound, particles, UI, replays.
It also handles a few things itself: camera fades, sound, text drawing and touch controls.

`wasmPlay` = the page hub. `wasmClientGame` = the toolbox game modes use.

### Main entry points
| Name | Job |
|---|---|
| `loadClientGame` / `startGameHost` / `endGameHost` | Load a game mode's code, run it, shut it down |
| `wasmCameraScreen` / `clearWasmCameraScreen` | The fade/loading screen over the camera |
| `loadAudio` | Sound system |
| `rasterText`, `warmText`, `textChanged`, `drainTextRerasters` | Draws text (nametags, signs, boards) into images for the 3D world |
| `loadTextIcons` | Icons inside text |
| `followCursorAim` | Aim follows the cursor (touch / free-aim modes) |
| `watchTouchWalkKeys` | On-screen walk buttons for touch |
| `decodeMapSettings` | Reads world/map settings |
| `blockIdOf`, `creativeItemIds`, `showInCreativeInvenOf`, `enchantmentPerksOf` | Item and block lookups |
| `readBoardToEdit` | Editable boards/signs |
| `startShellAnalytics`, `startSkyFeed` | Stats and the sky (time of day) feed |

### The toolbox, by area
#### World and blocks
Look up and set blocks (`getBlockId`, `setBlockId`), name ↔ ID (`blockNameToBlockId`), block types (solid, fluid, stackable, no-drop), what you're aiming at (`getTargetedBlock`, `getActionRay`, `raycastTerrain`), whether you may edit a spot (`canModifyBlockAt`), chunk loading and versions.
A **voxel overlay** lets a mode draw extra blocks on top of the world without changing it (`setOverlay`, walk-through blocks).

#### Entities (players, mobs, items)
Add and remove events (`entityAdded`, `entityRemoved`), type, name, alive or dead, position and heading for drawing, nametag offsets, effects, cosmetics, armour worn, and whether an entity is interactable.
Entity data is read from a shared **event buffer** the core fills each frame, with corruption checks (`reportCorruption`, `throwCorruption`).

#### Local player
Movement, crouching, mining progress, in-vehicle state, held item, gun stats (recoil/inaccuracy), respawn, crosshair, zoom.
Server-granted abilities: free camera, fly moves, bunny-hop and zoom can be turned off by the server (`bhopDisabled`, `zoomDisabled`, `setClientFreeCameraGrant`).

#### Inventory, chests, crafting
Slots, free space, swap, quick-move, chests open/close, crafting view, enchanting, salvage, shops (`openShop`).

#### Camera
Position, zoom, far distance, first/third person, game-controlled cameras (`gameCamera`, cut-scenes), screen fades, turning the view.
Converts world positions to screen positions (`projectWorldPosToScreenPos`), used for markers and labels.

#### Sound
3D positional sound (`playSoundFrom`, `startSpatial`, distance to the listener), preloading, master volume, "muffle" effects (underwater, lava), freeing sounds after a game.

#### Visuals
Particles (`playParticleEffect`, presets, emitters), game-made meshes and mob/cosmetic models, instance pools, route chevrons and ground arrows (racing, guides), lava lights, block highlight.

#### Talking to the server
`sendChat`, `sendMessageToServer`, `sendCmd`, `socketAttached` / `socketLeft`, `serverOptions`, `gameMessage`.
Events coming back from the core: `shotDamage`, `localHurt`, `attackHit`, `gunHit`, `inventoryEvent`, `heldItemChanged`, `changeBlockFail`, `uiEvent`.
Messages are queued and sent with a rate limit (`canSend`, `sendNow`, `dropIfExpired`).

#### UI hooks
Custom buttons and key bindings (`bindCustomButtonKeys`, `pressCustomButton`), prompts, HUD hide/show, public lobby info, code blocks for custom worlds (`clickCodeBlock`).

#### Replays
Playback speed, camera modes, keyframes (add/move/delete), marks, the recorder controls, export.

#### Stats
Frame and render census (`readDrawCensus`), per-frame performance numbers sent to the server's stats endpoint.

### What's new in this version
**The job is the same.** The file grew 30%, but most of that is code **moved in** from other files. The main entry points are all the same.

#### Really new
| Part | What it does |
|---|---|
| **Instant spectator switching** | When you click to the next or previous player, the camera moves **straight away** instead of waiting for the server. Each click gets a number. When the server's answer catches up, the server's choice wins. A guess with no answer is dropped after 1.5 seconds |
| **Sky image queue** | Sky pictures are unpacked one at a time. A newer request for the same picture replaces the older one, and a stuck one is given up on so it can't block the rest |
| **See-through level** | Game modes can set how see-through an attached item is (`setOpacity`), and read the level the server gave a player (`getServerOpacity`). The cosmetics code uses this so a pet can fade with its owner |
| **Recorder loads early** | The replay recorder can load before you first need it, so the first clip opens faster. It's behind a switch |
| **Work done in spare moments** | Building and sending the stats report is cut into small steps that run when the browser is idle. If it has waited half a second, it runs anyway |
| **Terrain worker stats** | Reports how busy the terrain builders are, tasks per minute, and how many results were kept or replaced |

#### Moved in from other files
| Part | What it does |
|---|---|
| **Vehicle settings** | How every vehicle handles (below) |
| **Sound limiter** | At most **24** of these sounds at once, and **6** of one kind. When full, the quietest and most finished one is stopped |
| **Sound muffling** | Two effects: `underground` (dull with echo) and `cabin` (dull, no echo, for inside a vehicle) |
| **Slow-down detective** | Works out why frames are slow: the page is too busy, the graphics card is behind, or the browser is limiting it |
| **Screen speed check** | Works out your screen's refresh rate from the timing between frames |
| **Two-part blocks** | Which pieces make up doors, beds, tall grass, vending machines, solar panels and similar |

### Vehicle settings
These sit in the file as a plain table. The numbers I checked match the old version. I didn't find this file using the table to drive anything itself, so it probably came along with other shared code.

| Vehicle | Speed setting | Notes |
|---|---|---|
| Boat | 40 on water | Very slow on land (0.25) |
| Speedboat | 60 on water | Skips across water above speed 11 |
| Kart | 12 | Sharpest turning, bounces off walls |
| Car | 11 | 40% slower on dirt, grass, sand and snow |
| Off Roader | 10 | Bounces, and shakes the camera on hard landings |
| Armored Car | 9 | Heavy, slow turning |
| Hovercraft | 9 | Works on land and water |
| Mining drills | 4 to 7 | Iron 4, Gold 5, Diamond 6, Moonstone 7 |
| Glider | top speed 13, 17, 21 or 25 | Wood, Iron, Gold, Diamond |
| Balloon | — | Floats for 16 seconds, then falls slowly |
| Riding a mob | 2.25 | |

The settings aren't all measured the same way, so only compare similar vehicles.

### Game modes it can load
26: Bedwars, Bridge Battle, Build a Factory 2, Car Dash, Classic, Classic SMP 2, Clutch, Containment Breach, Cooking, Defusal, Frontline, Goal Rush, Greenville, Hide and Seek, Lucky Bedwars, Murder Mystery, 99 Nights, One Block, Plots, PvP Civ, Secret Santa, Shooting, Sky Islands, Skyblock, Snowball Forts and Tsunami.

### How it fits
```
clientGame-<mode>.js  ──uses──►  wasmClientGame (toolbox)  ──►  WASM core
                                         │                         ▲
                                         └──► sound, text, camera fades, touch
wasmPlay (hub) loads both and connects them to the server.
```

### Takeaways
- Game modes are **JS on top of a Rust core**. The core does physics, world and drawing. Modes add rules and UI through this toolbox.
- Spectating is the one new place where the browser **guesses first** and the server corrects it.
- The server stays in charge. Abilities like fly, free-cam, zoom and bunny-hop are **granted by the server**, and the client only follows.

---

<!-- from bloxd-remaining-wasm.md -->
## The rest of the WASM pieces

### `wasmClientLoad` (4 KB)
**Gets the game ready before you press Play**, so joining is fast.

| Export | Job |
|---|---|
| `startLoadAheadOfJoin` | While you're in menus, starts downloading **and compiling** the game core (`wasm_compile_ahead`) |
| `prefetchWasmClient` | Pre-downloads every JS file a join will need, listed in `wasmJoinFiles.json` (about 40 files: `wasmPlay`, `wasmClientJoin`, `wasmClientGame`, workers, `modelCatalogue`…). Uses `<link rel="prefetch">` |
| `probeWebgl2AheadOfJoin` | Tests the graphics card early so the right core build is picked |
| `startJoinLoad` | At join time, takes over whatever was pre-loaded |

When it skips loading ahead: `no_wasm` (browser can't run WASM), `ios_low_memory` (older iPhones), `no_build`.
Every step can fail safely: "the join loads the client itself" just means it falls back to loading normally.
It records timings (`start`, `finish`, `recorded`) to measure load speed.

---

### Small WASM modules

Each is a separate Rust module, loaded only when needed. All have about 5 tiny imports (errors, console, callbacks). **None touch the network.**

#### `bloxd_wasm_anim` (429 KB) + `bloxd-wasm-anim` chunk
- **Compiles animation packs** (how characters and mobs move) from JSON into a fast internal form.
- Rust files: `clip/compile.rs`, `binding/compile.rs`, `invert.rs` (matrix maths), `json.rs`.
- Export: `compileAnimationPackInWasm`.

#### `bloxd_wasm_models` (480 KB) + `modelWorkerLoader` / `modelPool`
- **Unpacks 3D models** that are compressed with **Draco** (Google's 3D-model compression, crate `draco-core 2.5.0`).
- Uses Edgebreaker mesh compression, rANS number coding, and prediction of normals and texture coordinates.
- Runs in a **pool of model workers**. If workers keep failing ("every model worker went 6 times with no file built"), the pool stops.

#### `bloxd_wasm_recorder` (194 KB) + `wasmRecorder`
- **Records replays.** Writes rows of game state, "seals" each block, and compresses with **Deflate** (`miniz_oxide`, the same compression as zip files) plus RLE (run-length encoding: "50 air blocks" instead of 50 separate entries).
- Rust files: `rec/rows.rs`, `rec/seal.rs`, `rec/write.rs`, `container.rs`.
- Can be loaded and unloaded to save memory.

#### `bloxd_wasm_replay` (361 KB) + `wasmReplay`, `wasmClientReplayViewer`, `wasmReplayVideoExport`
- **Plays replays back.** Inflates (unzips) the recording and feeds it to the core as if it were live.
- The viewer adds a timeline, keyframes and camera modes.
- **Video export** plays the replay and records it with sound (Howler audio library + AudioContext).
- Friendly messages: "Recording saved", "This game turned off recording", "Clip buffer is empty".

#### `bloxd_wasm_shader_pack` (355 KB)
Missed in the first version of this document. It was already there.
- **Checks and builds shader packs** (custom looks written by players) before they reach the graphics card.
- Packs fill in named "hooks". There are three each for **terrain, liquids and models** (shape, surface, light), plus clouds, sky and fog.
- It gives packs safe helpers: sun direction, shadows, time, noise and textures by name.
- It refuses anything that belongs to the engine: names starting with `bloxd`, entry points, bindings and most `#` lines. Its error messages are in plain English.

#### `bloxd_wasm_textures` (228 KB)
Also missed the first time.
- **Turns a texture pack's PNG files into the sheets the game draws from**, in a background worker.
- Checks picture sizes, and works out the colours of the bits that fly off when you break a block.

#### `bloxd_wasm_bg` (397 KB, 159 exports): the base engine for the **old path**
- **Removed in the December 2026 version.** Was loaded by `procGenWorker` and the old JS client (chunk 313), **not** by the new core.
- Contains the voxel engine pieces as a library:
  - **Meshing** (`p2d/greedy.rs`: greedy meshing merges neighbouring block faces into big rectangles; `vertex_light.rs`, `vis_graph.rs` visibility graph).
  - **Physics bindings** (`physics_bindings/engine.rs`).
  - **World store** (`world_bindings/store.rs`, `edit.rs`, `pick.rs`).
  - Chunk compression (`rle.rs`, `compact.rs`), sky light, incremental updates.

#### `bloxd_wasm_workers` (223 KB)
Meshing and world gen in worker threads (see the workers section).

---

### Other `wasm*` JS chunks
| Chunk | Job |
|---|---|
| `wasmClientPreviews` (42 KB) | Small 3D previews on menus (characters, worlds) using a lightweight core instance. Reports if WebGL/WebGPU fail "at home" |
| `wasmClientTextIcons` (16 KB) | Loads one packed file of block textures and item icons, and checks its header size |
| `wasmZstdDecoder` (10 KB) | Worker that unzips **zstd**-compressed downloads (e.g. the models file) |
| `wasmMatchmaking` | Lobby: `matchmakeAndPlay`, `matchmakeForAhead` (reserve early), leaderboard, character customisation |
| `wasmMatchmakingCore`, `wasmInGameUi` | Tiny glue (in-game UI evaluation) |
| `procGenWorker` (1.1 MB) | `WorldGenerator`: procedural terrain using ndarray grids and an LRU cache, plus the base WASM |

### Safety check found in every loader
"`… has no release digest, so this build refuses it`": each WASM file must match a **known fingerprint** for the build, or it won't load. This stops mismatched or tampered files.

---

<!-- from bloxd-wasm-messages.md -->
## bloxd WASM core: what the message bytes look like

File: `bloxd_wasm_webgl_bg.98451426165f8bc5efdc.wasm` (6.6 MB, Rust)

### Short answer
The function names are stripped, but the file still contains its **Rust file names and error messages**. They show how messages are built and checked.
They don't give a byte-by-byte table (which byte means "move", "chat" and so on). That would mean disassembling about 6 MB of compiled code by hand.

### Rust files that handle network data
| File | What it most likely does |
|---|---|
| `p10/net/queue.rs` | Outgoing message queue |
| `p1/legacy/wire.rs` | Reads and writes the binary message format ("legacy" = shared with the older JS client's format) |
| `p1o/schema/decoder.rs` | Decodes data using a **schema**: a fixed list of named fields |
| `p1o/schema/types.rs` | The field types that schema uses |
| `px/prediction.rs` | Client-side movement prediction (moves you before the server confirms) |
| `p1/controller/actions.rs` | Turns your key presses into actions to send |

### How a message is checked
These error names are stored together as one string. **Guess:** they belong to the message decoder. They could belong to another one.
`Truncated · TooLong · Unaligned · Version · BadField · ErrorUnset`

If so, each message:
- has a **version** check,
- must not end early (**Truncated**) or run too long (**TooLong**),
- has data that must sit on proper byte boundaries (**Unaligned**),
- is made of **fields**, each checked for a valid value (**BadField**).

That would make it a strict binary format with a fixed list of fields. msgpack is confirmed only for the join step.

### What the server sends: game settings
The settings list appears in the core next to the text "schema23". I don't know what the 23 means. bloxd's own scripting manual confirms the server sends these to you when they change ("Client Options"). These include:
`walkingSpeed, runningSpeed, jumpAmount, airJumpCount, flySpeedMultiplier, canClimbWalls, canCrouch, blockReach, playerZoom, fogChunkDistanceOverride, dealingDamageMultiplier, dealingDamageHeadMultiplier, canSeeNametagsThroughWalls, numClosestPlayersVisible, canPickUpItems, useInventory, cameraTint, lighting overrides, canEditCode, canRecordReplays` and more.

These are **set by the server**. I couldn't see how the server checks them, because its code never reaches the browser.

### Per-frame work labels
The core times its main jobs each frame:
`netRead → movementTick → blockEdits → chunkIngest → chunkHash → meshLight → lightCompute → netSend → coreFrame`
**Guess at the order:** read the server's bytes, move, apply block edits, load chunks, then send your updates.

### How bytes flow (from the JS side, see `bloxd-networking.md`)
- **In:** WebSocket → shared ring buffer → `netRead` → `schema/decoder.rs`
- **Out:** `controller/actions.rs` → `net/queue.rs` → `netSend` → JS `ws.send`

### Limits
- I didn't map individual message IDs or byte layouts. They exist only as compiled code, and the names are removed.
- The `p1`, `p10`, `p1o` folder names are scrambled, so the folder names above are guesses from the file names.

---

<!-- from bloxd-memory-overview.md -->
## How bloxd's game memory is organised

Source: `module0_mem0.bin`, a 45 MiB snapshot of the WASM core's memory, taken on the My World page.
This is an overview of what kinds of data live in memory and why. It doesn't give exact addresses for player or entity data.

### Big picture
The whole game (except networking and page UI) runs inside **one block of memory** the WASM owns. Rust divides it up as it runs.
- **83% of it is empty.** The game reserves a lot up front (the JS even logs "memory reserve") so it doesn't have to grow mid-game, which would cause stutter.
- The used parts fall into a few clear zones.

### The zones (roughly, by MiB)
**These are guesses**, based on how much text, zero or decimal data sits in each part. None were traced in code.

| Where | What's there | How I can tell |
|---|---|---|
| 0 | Almost empty: Rust's stack area | 98% zeros |
| 1–2 | **Built-in data**: shader source code, block and item names, sound names, Rust error text | Readable text: about 4,300 shader lines, plus block and item names |
| 3–6 | **Lookup tables and small objects**: settings, registries, slot lists | Mostly zeros, with scattered numbers and short labels |
| 7 | **3D model and shader data**: car parts ("FrontRightWheel…"), more shaders | Model part names next to shader code |
| 8–11 | Reserved, unused | 100% zeros |
| 12–16 | **World and block data**: block ID lists, packed chunk data | Long runs of numbers such as 12204 and 12198, dense binary with no words. Those are above the highest block ID (8,832), so they may not be plain block IDs |
| 17–19 | Reserved, unused | 100% zeros |
| 20–31 | **Live 3D data**: positions, mesh and lighting numbers ready for the graphics card | Up to 45% of values are normal decimal numbers (floats) |
| 32–45 | Spare room for growth | 100% zeros |

### How the parts work together
1. **Start-up:** the text and tables in zones 1–7 are unpacked: shaders, block registry, item list, sounds, car models.
2. **The world arrives:** chunks come in over the network. They're stored as compact block lists (possibly zones 12–16).
3. **Meshing:** worker threads (the workers WASM) turn chunk blocks into triangles. The results probably land in the float-heavy zone (20–31).
4. **Every frame:** the core reads the network, updates movement, applies block edits, rebuilds changed chunks, then sends draw calls to WebGL (161 of its 305 imports are WebGL).
5. **Shaders** are kept as text and compiled by the graphics card when the game starts. About 4,000+ lines of shader code are in memory.

### Things that stand out
- **Shaders are converted, not used as written.** Names like `_e59`, `_e67` in shader code are the style of a shader-conversion tool. The shaders are written for WebGPU, then converted for WebGL.
- **Blocks are numbers.** The world doesn't store "Stone" per block. It stores IDs, and one shared table maps IDs to names and textures.
- **Memory is reserved ahead.** Big empty ranges are on purpose, for smooth play.
- **Cars are real 3D models** with separate wheel parts and a "blur" version of each wheel for speed.

### Not covered here
- Exact addresses of the player, other players, or entities.
- Byte-by-byte layouts of game objects.

---

<!-- from bloxd-babylon-backend.md -->
## bloxd `babylon-backend` chunk, decoded

File: `static/js/a7xjci.babylon-backend.8a911885.chunk.js` (43 KB)

### Short answer
This is **not** the Babylon.js library. It's bloxd's **add-on code for the old Babylon + Noa renderer**: particles, lights, terrain drawing and scene setup.
The Babylon library and Noa live in other chunks this file loads. Games no longer use it: even the old "babylon" setting now starts the Rust WebGL 2 core. One shared chunk (226) can still load it, and I didn't find what triggers that.

### What it exports
| Name | What it does |
|---|---|
| `default` | Sets up the old renderer's scene |
| `addBabylonLights` | Adds the scene lights (diffuse, specular, intensity) |
| `createSceneParticleSystem` | Makes particle effects (explosions, smoke, etc.) |

### Main parts
#### 1. GPU particles (most of the file)
- Bloxd's own particle system that runs **on the graphics card**, faster than Babylon's built-in one.
- It writes its own shader code on the fly (`gpuParticleSystem[...]`, colour/velocity gradients, ramps).
- Particle data is packed into a texture ("records texture") that the GPU reads each frame.
- Limit: more than 16 colour stops are cut down to the first 2 and last 14.
- If GPU particles can't compile on your device, it falls back to Babylon's normal particles ("new particle systems are Babylon's").

#### 2. Terrain drawing tweaks
- Hooks into Babylon's internals (`_markSubMeshesAsDirty`, `resetDrawCache`, `getActiveMeshCandidates`) to control how terrain chunks are drawn.
- Uses a material named `noa_terrain_material_override`, **so Noa is still underneath this path**.
- Does its own **culling**: it skips drawing chunks outside the camera view (`frustumPlanes`, `IsInFrustum`) and chunks hidden behind others.
- Expects every mesh to carry `metadata` ("Mesh should have mesh.metadata property").

#### 3. Scene setup
- Fog (mode, start, end, colour), clear colour, ambient colour.
- Draw order by rendering groups and depth clearing between them.
- `preserveDrawingBuffer`, `high-performance` GPU request.
- Turns off picking on mouse move (`skipPointerMovePicking`) for speed.
- Camera setup with a `camHolder` object (the camera sits on a holder that follows the player).

#### 4. Error handling
- Handles "context lost" (GPU reset) and shaders that don't compile or link, with clear messages and fallbacks.

### How it fits the whole game
| Renderer setting | What runs |
|---|---|
| `lite` | WebGPU core |
| `webgl2` or `babylon` | WebGL 2 core |
| none | WebGPU if allowed, then WebGL 2, then WebGL 1 |

So Babylon and Noa are **still shipped, but not used to run games**.

---

<!-- from bloxd-renderer-capture.md -->
## bloxd renderer capture, decoded

Source: `bloxd-renderer-dump.zip`, a capture of 2 real frames on bloxd.io/play/worlds (Dec 20). 512 WebGL calls, 82 draws, 11 shader programs, the GLSL source of each, texture and buffer creation, and call stacks.

### Short answer
- It confirms the WebGL 2 core is what draws the game. No Babylon or Noa is used.
- **A new build has shipped:** the WASM is now `bloxd_wasm_webgl_bg.2549ccc4…` (6.6 MB, **183 exports, 307 imports**). The one I decoded before had 181 / 305. Same design, small changes.
- A whole frame takes **only about 41 draw calls**, because the game **packs each block face into 3 small numbers** and draws thousands of faces in one go.

### What happens in one frame
Each frame has three parts, in this order:

| Step | Screen area | Draws | What |
|---|---|---|---|
| 1 | 424×353 | 2 | **Character preview** (your skin in the menu), then a fix-up pass for see-through edges (`preview-alpha`) |
| 2 | 228×367 | 2 | A second, smaller **character preview** |
| 3 | 1912×914 (full) | 37 | **The world** |

The world pass, in draw order:
| Program | Draws | Each draw | What it draws |
|---|---|---|---|
| `terrain-…-packed-rest-inst` | 19 | 1 quad × **1,828 copies** | **Terrain**: about 35,000 block faces |
| `mesh-300400b0073` | 7 | 24 indices × 231 copies | Small repeated objects (likely dropped items or plants) |
| `mesh-000680b0073` | 3 | 180 × 9 | Medium models |
| `mesh-3004000007f` | 1 | 480 × 17 | Larger models |
| `mesh-…-l3`, `mesh-…-l1` | 3 | | Models with folding/limb parts (characters) |
| `earth-sky` | 1 | 36 vertices | **The sky** (a cube around you) |
| `mesh-000000c0042` | 1 | 6 | A single flat quad (UI or overlay) |
| `mesh-general-entity` | 2 | 90 × 8 | **Players and mobs**: the biggest shader (1,900 lines) |

Every frame ends with `invalidateFramebuffer` (a hint that the GPU can throw away depth data, which saves memory bandwidth) and a `fenceSync` (to check when the GPU has caught up).

### How terrain is drawn: one quad, many copies
The key trick: the game never sends the triangles for each block face.
It sends **one square** (6 indices) and tells the GPU "draw it 1,828 times". Each copy reads **its own record**: 3 numbers (96 bits) describing one face.

The shader unpacks each face record like this:

**Number 1: where and how big**
| Bits | Meaning |
|---|---|
| 0–5 | x inside the chunk (0–63) |
| 6–11 | y inside the chunk |
| 12–17 | z inside the chunk |
| 18–23 | width − 1 (1–64 blocks) |
| 24–29 | height − 1 (1–64 blocks) |

Width and height mean **greedy meshing**: a wall of 20 identical stone blocks is one face record, not 20.

**Number 2: which texture**
| Bits | Meaning |
|---|---|
| 0–15 | Texture index in the atlas (up to 65,536 textures) |

**Number 3: direction, shading, fluids**
| Bits | Meaning |
|---|---|
| 0–2 | Which way the face points (6 directions) |
| 3–10 | **Ambient occlusion**: corner shadows, 2 bits per corner |
| 11 | Flip the square's diagonal (stops shadow artefacts) |
| 12+ | Fluid info: water/lava level, flow direction, "connected" textures (glass etc.) |

Chunk positions sit in a separate per-chunk table (`translation`, `visibility`, `faceEnd`, `faceCount`). World chunks are **32 blocks** on a side. The record has room for 64 (6 bits per axis). An earlier version wrongly said chunks were 64.

So a face is 12 bytes, and the whole visible world here was about 35,000 faces ≈ **420 KB**. That's very compact.

### Lighting and effects in the terrain shader
- **Sky light + block light** per face (`aPackedLightLevels`), plus a **held light** (a torch in your hand lights things near you).
- Up to **4 directional lights** and **8 lava lights**.
- **Fog** (distance + colour), ambient light.
- **Animated textures** (water, lava, fire) using a frame table, with fluid scrolling every 2 seconds and animation ticks every 100 ms.
- `centroid` sampling to stop texture edges bleeding at block seams.

### Shaders are converted, not hand-written
Names like `naga_clip_y`, `_group_2_binding_12_vs` and `_vs2fs_location3` come from **naga**, the shader translator in the Rust `wgpu` library.
So the shaders are written once in WGSL (WebGPU's language) and **auto-converted to GLSL** for WebGL. This confirms what the WASM strings suggested.

Shader **names are codes for features**: `mesh-400044d000053-l7` = the mesh shader with a set of features switched on (hex flags). The `-l7` ending may mean 7 lights, but that's a guess. The game builds one program per combination it needs.

### Resources
- **93 textures** created since load (89 2D, 4 array/3D). The first is a 2048×8 float texture: the terrain data table the shader reads with `texelFetch`.
- **137 buffers**, 10.7 MB in total: vertex data, index data, and uniform buffers (camera, fog, lights) updated each frame with `bufferSubData`.
- Uniform buffers are bound in slices (`bindBufferRange`, 74 per frame): one big buffer, a different window into it per draw.

### Your device (from the capture)
- WebGL 2 through ANGLE on an **AMD Radeon HD 6750M** (OpenGL 4.1, likely an older Mac).
- 4× anti-aliasing, 24-bit depth, max texture 16384, timer queries available.

### Where this fits
```
WASM core (Rust) ─ builds face records & uniforms ─► bloxd-wasm-webgl glue ─► WebGL 2
   one draw = 1 quad × N copies; each copy unpacks a 12-byte face record in the shader
```

---

<!-- from bloxd-network-capture.md -->
## bloxd network capture, decoded

Source: `bloxd-network-dump.zip`: 61 seconds of listen-only traffic on bloxd.io/play/worlds (Dec 20), joining a **classic** world. 1 WebSocket, 253 HTTP requests, no WebRTC or WebTransport.

### Short answer
- **The game server speaks Colyseus.** The first byte of every WebSocket message is a Colyseus message code, so the game's whole traffic now has names.
- The server sends **world state as small "patches" about 20 times a second** (Colyseus Schema). That matches the core's `schema/decoder.rs`.
- The client sends **its own update about 30 times a second** as raw bytes (your movement and actions).
- Everything else (friends, lobbies, analytics) goes over normal HTTPS to `social19.bloxd.io`.

### The WebSocket
`wss://game-server-<id>.bloxd.io/<process>/<room>?sessionId=…`, opened by `wasmClientJoin`, raw bytes (`arraybuffer`).

| | Messages | Bytes | Rate |
|---|---|---|---|
| Server → you | 1,049 | 125 KB | 26 / s, about 3 KB/s |
| You → server | 1,211 | 179 KB | 30 / s, about 4.4 KB/s |

So a game uses only about **7.5 KB/s** both ways. That's very light.

#### What the first byte means (Colyseus codes)
| Byte | Colyseus name | Direction | Count | Typical size | How often |
|---|---|---|---|---|---|
| `0x0A` (10) | JOIN_ROOM | both | 1 + 1 | 1 KB in | once, at the start |
| `0x0E` (14) | ROOM_STATE | in | 1 | | once: the **full** world state |
| `0x0F` (15) | ROOM_STATE_PATCH | in | about 780 | median 49 B (3–235) | **every 50 ms** (20 per second) |
| `0x0D` (13) | ROOM_DATA | in / out | about 265 / 10 | small to 7 KB | events and messages (chat, game events, chunks) |
| `0x11` (17) | ROOM_DATA_BYTES | out (+1 in) | about 1,200 | median 149 B (5–1,548) | **every 33 ms** (30 per second) |

What that means:
1. **Join:** you send JOIN_ROOM, the server answers with your session info and then **one full copy of the room state**.
2. **Server tick: 20 per second.** After that, the server only sends **what changed** (STATE_PATCH), usually under 50 bytes: positions, health and so on.
3. **Your updates: 30 per second.** The client sends a byte message each frame step: your inputs and predicted movement. The core's `net/queue.rs` and `prediction.rs` build these.
4. **Events** (ROOM_DATA) arrive in quick bursts (median gap 1.8 ms), e.g. several game messages or chunk data at once. The largest message in was 6.9 KB.

The capture tool only labelled these by first byte. Their contents are binary and weren't decoded field by field.

### HTTP traffic (253 requests)
| Host | Count | What |
|---|---|---|
| `static6.bloxd.io` | 176 | Game files: textures, models (`.glb`), sounds |
| `bloxd.io` | 32 | More assets: block textures, `Player_Atlas.png`, `Sheep_Model.glb`, animations (`builtInAnimations.anim.gz`), the zstd-packed models WASM, sun and moon textures |
| `social19.bloxd.io` | 11 | **Social service**: `get-social-information`, `get-favourite-lobbies`, `get-open-custom-lobbies`, `lobby-known-players`, `get-game-ccus` (players online per game), `bloxd-matchmake`, `analytics/report-events` (4×) |
| `game-server-….bloxd.io` | 4 | `matchmake/joinOrCreate/classic` (the seat), `persisted/keep-alive` (2×), a texture |
| Ads / tracking | 3 | Google ads conversion, ad-fraud check (`adtrafficquality`) |
| `web-platform.bytebrew.io` | 1 | Game-analytics logs (ByteBrew) |

Notes:
- **Two servers:** gameplay talks to a per-game `game-server-…`. Friends, lobbies and stats go to a separate social server.
- `persisted/keep-alive` keeps your seat or world session alive outside the socket.
- Assets are loaded on demand: the sheep model and textures only loaded because sheep were nearby.

### Things it doesn't show
- Traffic from inside Web Workers (the hooks can't see it, but the workers have no networking anyway).
- Message contents field by field.

### How it fits
```
HTTPS  social19.bloxd.io ── friends, lobbies, analytics
HTTPS  game-server-X/matchmake/joinOrCreate/classic ── seat
WSS    game-server-X/<process>/<room>?sessionId ── Colyseus:
        in : JOIN → full STATE → PATCH every 50 ms + DATA events
        out: JOIN → DATA_BYTES every 33 ms (your inputs)
```

---

<!-- from tools/ -->
## Extracted tables

Generated by the scripts in `tools/` from the build live on 23 December 2026 (main file `6adffc56`). See the README to rerun them.
**[Confirmed]** = produced directly from the files.

| File | What's in it |
|---|---|
| `data/block-ids.tsv` | **[Confirmed]** All 11,223 block IDs (0 = Air to 11,222) with names. Read from the game's own block registry; every name maps back to the same ID |
| `data/script-api.md` | **[Confirmed]** Signatures for 261 `GameApi` members, 87 callbacks, 136 `ClientOptions`, 19 `OtherEntitySettings` and 66 `MobSettings` fields |
| `data/wasm.md`, `data/wasm.json` | **[Confirmed]** For all 10 WASM modules: size, SHA-256, function count, imports, exports, Rust source paths and crate versions |
| `data/routes.txt` | **[Confirmed]** 173 `/index/`, `/social/` and `/matchmake/` path strings. Some are prefixes that the code adds to |
| `data/versioned-names.txt` | **[Confirmed]** 86 names ending in `_v1`, `_v2`… in the main file, thumbnails left out. **[Guess]** Most are feature switches or experiments |

### What this adds to the sections above
- **[Confirmed]** The WebGL 1 and WebGL 2 cores use the `glow` crate (0.17.0) for WebGL calls.
- **[Confirmed]** The texture module uses `png` 0.18.1 and `fdeflate` 0.3.7.
- **[Confirmed]** The type definitions list 87 callbacks and 136 client options. The scripting section above gives 86 and 135, from an earlier count.
- **[Confirmed]** There are 10 WASM files. The "everything" section counts 9.

### Not done
Message byte layouts and player or entity memory layouts are still unmapped. Section 19 covers the WASM function bodies.

---

<!-- from tools/funcmap.py -->
## Functions and block properties

Same build as section 18.

### WASM functions
**[Confirmed]** The 10 modules hold 12,253 functions. `data/functions/` has one row for each: export name, size, how many functions it calls and is called by, the Rust file and line numbers it refers to, and readable messages.

- **[Confirmed]** 2,237 functions refer to a source location. The other 10,016 have none.
- A listed file means the function contains a crash-report location from that file. Compiled code often merges small functions into bigger ones, so one function can list several files.
- "Calls" counts direct calls only. Calls through a table aren't followed, so "called by 0" doesn't mean unused.
- `tools/funcmap.py` also writes pseudocode for every module to `site/decompiled/`. It's about 380 MB of bloxd's own code, so it isn't committed. The names in it are numbers, not the originals.

### Block properties
**[Confirmed]** `data/block-properties.tsv` lists, for block IDs 1 to 11,222: break time (`ttb`), tool type, tool level, drops, model, solidity and walking speed multiplier. Section 23 lists the other columns. An empty cell means bloxd's table doesn't set it, not that it's zero or false.

---

<!-- from tools/glue.js -->
## What the scrambled names do

Same build. The JavaScript glue beside each module says what its short names are for.

- **[Confirmed]** `data/imports.tsv` covers every function import of all 10 modules, with the browser names its JavaScript body reaches. `(none named)` means the body only passes values or handles around.
- **[Confirmed]** `data/exports.tsv` covers every function export, with the JavaScript functions that call it.
- **[Confirmed]** Some method names survive scrambling. The replay module has `open`, `play`, `pause`, `seek`, `step`, `stage`, `crop` and `save`. The game core has `frame`, `attach`, `detach`, `resize`, `orbit`, `craft` and `salvage`. The shader pack module has `hooks`, `features` and `variantFlags`.
- A name is the JavaScript caller's name. It tells you what the page uses the export for, not what the Rust function was called. Names such as `XI.pLI` are still scrambled.

### New columns in `data/functions/`
| Column | Meaning |
|---|---|
| `js_callers` | **[Confirmed]** For exports, the JavaScript functions that call it |
| `browser_calls` | **[Confirmed]** Browser names reached by the imports this function calls directly |
| `only_caller_file` | **[Guess]** For a function with no location of its own: every direct caller belongs to this one file, either by its own location or by an earlier hint, so hints follow call chains. 614 functions. Calls through a table aren't counted |

---

<!-- from tools/shaders.py -->
## Shader declarations

Same build. The render modules hold their shaders as plain text in the WASM data section.

- **[Confirmed]** `data/shaders.tsv` lists 709 declarations: entry points, bindings, uniforms, attributes, varyings and struct fields.
- **[Confirmed]** WebGPU carries WGSL. The two WebGL builds carry GLSL; names such as `_group_1_binding_4_vs` follow the WGSL group and binding numbers.
- The shader text itself is written to `site/shaders/` and isn't committed.
- **[Unknown]** Which shaders run in a given scene. This is a static read, so a declaration can also be unused.

---

<!-- from tools/vtables.py -->
## Trait tables

Same build. Rust calls trait methods through a table in the data section: `[drop, size, align, method, ...]`, with functions stored as indices into the WASM table.

- **[Guess]** `data/vtables.tsv` lists 509 places that fit this layout and whose address the code loads. The match is a heuristic: two tables that sit together can be read as one long one, and ordinary data can look like a table.
- `methods` are function indices, the same ones `data/functions/` uses.
- `method_source_files` names the files from any method's panic locations, standard library left out. 72 tables have one. It hints at which type a table belongs to.

---

<!-- from tools/extract.js -->
## Items, guns and more block fields

Same build. These come from running bloxd's own registries in an offline page.

- **[Confirmed]** `data/items.tsv` lists 1,572 items, IDs 11,223 to 12,794, straight after the blocks. Types: 880 `Item`, 283 `Chargeable`, 147 `Tool`, 95 `Armour`, 80 `GrayscaleArmour`, 39 `FullAuto`, 36 `Gun`, 12 `Directional`. Columns that only control drawing are left out.
- **[Confirmed]** `data/guns.tsv` lists the stats of 18 guns: damage, fire rate, reload time, clip size, spread and recoil.
- **[Confirmed]** `data/block-properties.tsv` now also has the parent block (`rootName`), special tool drops, stacking, sounds, surface speed, climbing, aura and damage.
- These are the defaults in the page's files. A custom game or the server can change them.
- **[Unknown]** The main game's crafting recipes. No fixed recipe table turned up in the downloaded files.

---

<!-- from tools/factory.js -->
## Factory machines and recipes

Same build. The Factory game mode keeps its machines and recipes as plain tables in its bundle.

- **[Confirmed]** `data/factory-machines.tsv` lists 18 machines: input and output slots, the fuel slot, time per operation, power and fluid. Their recipes are in `data/factory-recipes.tsv`, 62 rows in all, with a `source` column.
- `source` is `machine` for recipes set on the machine itself, and `machine_table` for the separate per-machine recipe table. Both are in the bundle.
- **[Unknown]** Condenser, Centrifuge, Synthesizer and Coolant Mixer. They are defined in another bundle that the tool doesn't read yet, so they're missing.
- **[Unknown]** Machines with no recipe rows, such as Electric Drill, Assembler and Sky Tap. Their recipes may come from the other bundle too.
- **[Unknown]** The Shatter Mill's extra recipes come from a list in another module, and the Mob Farm's extra machines do too. Neither is included.
- **[Confirmed]** The tables are read with the TypeScript parser and evaluated with no bloxd code run.
