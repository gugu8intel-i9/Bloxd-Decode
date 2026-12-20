# bloxd.io: full decode

Everything decoded from bloxd.io's client, in one file. Taken from the live site in December 2026 (client version 891).

## Summary
- bloxd now runs on its own **Rust engine compiled to WebAssembly**. The old **Babylon.js + Noa** engine is still shipped, but only as a backup.
- There are **3 builds of the game core**: WebGL 2 (default), WebGPU ("lite"), WebGL 1 (old devices). Each player loads one.
- **JavaScript runs the page**: menus (React), the server connection (WebSocket, Colyseus-style matchmaking), input, sound, workers. **The WASM core runs the game**: world, physics, drawing, game messages.
- JS and the core pass data through **shared ring buffers**: net, input, cmd and worker.
- Heavy jobs run in **worker threads**: meshing, world gen, model unpacking, zstd unzipping.
- **Small WASM helpers:** animations, Draco 3D models, replay recorder and player, plus the old engine's base library.
- **Server in charge:** abilities like fly, zoom and bunny-hop are granted by the server.
- **Not included:** exact memory addresses or byte layouts of player/entity data.

## Contents
1. Overview of all 723 chunks and 9 WASM files
2. Main core: what its 305 imports do
3. WebGPU build
4. Workers module
5. Networking overview
6. wasmPlay (the hub)
7. wasmClientJoin (joining rooms)
8. wasmClientGame (game-mode toolbox)
9. wasmClientLoad + the remaining WASM modules
10. Core message format
11. Memory layout
12. Old Babylon/Noa backend
13. Renderer capture (one real frame)
14. Network capture (61 seconds of traffic)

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
| `bloxd_wasm_webgl_bg` | 6.6 MB | **Main game core**, WebGL 2 (default) |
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

#### Game modes (`clientGame-*`, 27)
Each mode has its own client add-on. Biggest: **carDash** (985 KB), **buildAFactory2** (384 KB), **skyblock** (267 KB), **greenville** (180 KB), **plots** (91 KB), **secretSanta** (91 KB), **snowballForts** (55 KB), **containmentBreach** (47 KB), **frontline** (39 KB), **shooting** (34 KB), **oneBlock** (17 KB).
Ten modes (bedwars, bridgeBattle, clutch, cooking, defusal, hideseek, murderMystery, ninetyNineNights, pvpCiv, skyIslands) are **empty stubs**: they need nothing extra on the client.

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
| Group | Count | Size | What |
|---|---|---|---|
| Translations | 79 | 15.9 MB | All UI text in other languages, the biggest part of the whole site |
| React UI | 63 | 4.8 MB | Menus, popups, shop, friends, settings |
| Small helpers | 428 | 5.3 MB | Shared bits split out by the bundler |
| Game-mode rules | 36 | 1.2 MB | Shared rules: items, damage, inventory options |
| Babylon.js / Noa | 4+ | 2.5 MB | The old engine (chunks 127, 341) |
| Other | 12 | 0.5 MB | Icons, telemetry, ads, polyfills |

Notable big ones:
- **371 (3.8 MB): the TypeScript compiler.** Used by the in-game code editor for custom worlds (`canEditCode`).
- **367 (0.5 MB): a JavaScript parser** for that same editor.
- **313 (1.1 MB):** a code sandbox (acorn parser) plus chunk compression (RLE).
- **178 (3 MB): the block list.** Every block's definition, starting at "Air".
- **127 (1.3 MB) and 341 (1.1 MB):** the Babylon.js engine and Noa (old renderer).
- **128 / 153 / 119:** game-mode text and rules ("protect land", "keepInventory", server text messages).

---

### 5. The whole game in one picture
```
Home page (React)  ──►  wasmClientLoad (pre-download + GPU test)
       │
       ▼
Matchmaking (HTTPS, msgpack)  ──►  wasmClientJoin  ──►  WebSocket
       │                                                │
       ▼                                                ▼
wasmPlay (hub) ── picks one core: WebGL2 / WebGPU / WebGL1 (or old Babylon)
       │                    ▲ bytes in/out via shared ring buffer
       ├── workers: meshing, world gen, proc gen, models, zstd
       ├── wasmClientGame: input, camera, stats
       ├── clientGame-<mode>: extra code for the current game mode
       └── texture packs, models, icons, translations, telemetry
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
- **Uses compute shaders (3).** WebGL can't do these. They're likely for GPU-side culling: the GPU decides what's visible, then draws it with **indirect draws** (`drawIndexedIndirect`), without asking the CPU.
- **GPU timing.** It uses timestamp queries (`timestampWrites`, `resolveQuerySet`) to measure how long each pass takes on the GPU.
- **Texture arrays** (`texture_2d_array`, 38 uses) hold block textures as one stacked texture.
- **Patched wgpu.** Source paths like `patches/wgpu/src/backend/webgpu.rs` show bloxd keeps its own modified copy of the library.
- **Careful error handling:** `wgpu_backend/error_scope.rs`, `compile_chain.rs` and `compatibility.rs` deal with browsers and GPUs that behave differently.
- **No networking** here either. The socket stays in JS (`wasmPlay`).

### How the renderers fit together
| Setting | What loads |
|---|---|
| `lite` | **This WebGPU build** |
| default / `webgl2` | WebGL build (`bloxd-wasm-webgl`) |
| older devices | `bloxd-wasm-webgl1` |
| `babylon` | Old Babylon + Noa engine (fallback) |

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

File: `static/js/a7xjci.wasmPlay.40b086e0.chunk.js` (240 KB, 33 code modules)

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

Each ring is read at set points every frame, which keeps everything in step. There are also labelled message types: `states`, `events`, `commands`, `queries`, `lookups`.

### 2. Connection
- Matchmaking: `joinOrCreate` / `reconnect`, with `sessionId` and `reconnectionToken`.
- An **app check** token is fetched before joining ("could not get a traffic code" if it fails). This is likely where the Cloudflare check fits in.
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
- Picks WebGL 2 → WebGL → WebGPU depending on the device, with reasons logged: `no_webgpu_api`, `no_adapter`, `software_adapter`, `win_old_chromium`, `gpu_wasm_arm`…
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
- A short run of scrambled text near the event-listener code looks like part of the anti-tamper check. I didn't decode it.

---

<!-- from bloxd-wasmClientJoin.md -->
## bloxd `wasmClientJoin` chunk, decoded

File: `static/js/a7xjci.wasmClientJoin.0b9af9ad.chunk.js` (9 KB)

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
3. **Open the socket:** builds the `ws://` or `wss://` address from the reservation. Only the WebSocket transport is allowed ("seat reservation asks for the … transport" error otherwise). Bytes only (`arraybuffer`).
4. **Hand it to the core:** `attachSocket`. If the core can't take it: "the core could not take the room socket".
5. **Wait for the room's answer**, read by the core and passed back:
   - `Activated` → you're in.
   - `Error (code N)` → "the room refused the join (code N)".
   - Socket closed first → "the room socket closed before the join".
6. **Refused? Try once more with new options.** If the game supplies `optionsAfterRefusal` (e.g. a different team or mode), it retries the join with those.
7. Can be **cancelled** at any point (abort signal), for example if you press Back.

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

File: `static/js/a7xjci.wasmClientGame.4d604113.chunk.js` (274 KB, 23 code modules, 63 classes, about 460 methods)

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

### How it fits
```
clientGame-<mode>.js  ──uses──►  wasmClientGame (toolbox)  ──►  WASM core
                                         │                         ▲
                                         └──► sound, text, camera fades, touch
wasmPlay (hub) loads both and connects them to the server.
```

### Takeaways
- Game modes are **JS on top of a Rust core**. The core does physics, world and drawing. Modes add rules and UI through this toolbox.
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

#### `bloxd_wasm_bg` (397 KB, 159 exports): the base engine for the **old path**
- Loaded by `procGenWorker` and the old JS client (chunk 313), **not** by the new core.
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
The decoder's error list is stored as one string:
`Truncated · TooLong · Unaligned · Version · BadField · ErrorUnset`

So each message:
- has a **version** check,
- must not end early (**Truncated**) or run too long (**TooLong**),
- has data that must sit on proper byte boundaries (**Unaligned**),
- is made of **fields**, each checked for a valid value (**BadField**).

That is a strict, schema-driven binary format. It is not JSON or msgpack inside the game socket (msgpack is only used for the join step).

### What the server sends: game settings ("schema23")
One schema, version 23, lists the per-game settings the server pushes to you. These include:
`walkingSpeed, runningSpeed, jumpAmount, airJumpCount, flySpeedMultiplier, canClimbWalls, canCrouch, blockReach, playerZoom, fogChunkDistanceOverride, dealingDamageMultiplier, dealingDamageHeadMultiplier, canSeeNametagsThroughWalls, numClosestPlayersVisible, canPickUpItems, useInventory, cameraTint, lighting overrides, canEditCode, canRecordReplays` and more.

These are **set by the server**. The game reads them and the server checks against them. Changing them on your side won't change what the server allows.

### Per-frame work labels
The core times its main jobs each frame:
`netRead → movementTick → blockEdits → chunkIngest → chunkHash → meshLight → lightCompute → netSend → coreFrame`
So each frame: read the server's bytes, move, apply block edits, load chunks, then send your updates.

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
| Where | What's there | How I can tell |
|---|---|---|
| 0 | Almost empty: Rust's stack area | 98% zeros |
| 1–2 | **Built-in data**: shader source code, block and item names, sound names, Rust error text | Readable text: about 4,300 shader lines, plus block and item names |
| 3–6 | **Lookup tables and small objects**: settings, registries, slot lists | Mostly zeros, with scattered numbers and short labels |
| 7 | **3D model and shader data**: car parts ("FrontRightWheel…"), more shaders | Model part names next to shader code |
| 8–11 | Reserved, unused | 100% zeros |
| 12–16 | **World and block data**: block ID lists, packed chunk data | Long runs of block numbers (e.g. 12204, 12198…), dense binary with no words |
| 17–19 | Reserved, unused | 100% zeros |
| 20–31 | **Live 3D data**: positions, mesh and lighting numbers ready for the graphics card | Up to 45% of values are normal decimal numbers (floats) |
| 32–45 | Spare room for growth | 100% zeros |

### How the parts work together
1. **Start-up:** the text and tables in zones 1–7 are unpacked: shaders, block registry, item list, sounds, car models.
2. **The world arrives:** chunks come in over the network. They're stored as compact block-ID lists (zones 12–16).
3. **Meshing:** worker threads (the workers WASM) turn chunk blocks into triangles. The results land in the float-heavy zone (20–31).
4. **Every frame:** the core reads the network, updates movement, applies block edits, rebuilds changed chunks, then sends draw calls to WebGL (161 of its 305 imports are WebGL).
5. **Shaders** are kept as text and compiled by the graphics card when the game starts. About 4,000+ lines of shader code are in memory.

### Things that stand out
- **Shaders are written in Rust, then converted.** Names like `_e59`, `_e67` in shader code are the style of a shader-conversion tool. The game was likely written for WebGPU, with WebGL as a fallback.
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
The Babylon library and Noa live in other chunks this file loads. It only runs when the renderer setting is "babylon", the old path. The default is the new Rust/WASM renderer.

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
| default / `webgl2` / `lite` (WebGPU) | New Rust/WASM renderer (`bloxd-wasm-webgl`, `-webgl1`, `-webgpu`) |
| `babylon` | Old path: Babylon.js + Noa + this add-on chunk |

So Babylon and Noa still exist as a **fallback/legacy renderer**. Most players don't load them.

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

Chunk positions sit in a separate per-chunk table (`translation`, `visibility`, `faceEnd`, `faceCount`). That's why chunks are 64 blocks on a side: 6 bits per axis.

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

Shader **names are codes for features**: `mesh-400044d000053-l7` = the mesh shader with a set of features switched on (hex flags) and 7 lights. The game builds one program per combination it needs.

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
