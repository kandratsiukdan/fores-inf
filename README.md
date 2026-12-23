# Infinite Rain Forest

An endless first-person 3D forest in the rain that runs in any modern browser — no installs, no libraries, no image or audio files. Everything (trees, grass, buildings, animals, textures and sound) is generated in code with WebGL2 and the Web Audio API.

**Live:** https://kandratsiukdan.github.io/fores-inf/

![icon](icon-512.png)

## Features

- **Endless forest** with a winding trail, hills, streams and bridges, built around you as you walk.
- **Weather:** 9 presets (Clear, Drizzle, Rain, Downpour, Storm, Dry storm, Fog, Snow, Blizzard), smooth transitions, automatic weather changes, wind strength and direction, time of day and a day/night cycle.
- **Thunderstorms:** branching lightning that lights up the whole forest, thunder that arrives from the direction of the strike.
- **Cinema:** a smooth cinematic camera, raindrops on the lens, depth of field, 2.39:1 widescreen bars, film grain, colour moods, and full-screen / 16:9 / 9:16 frame formats.
- **Walk the trail:** your character walks the trail on their own; drag to look around.
- **Buildings:** log cabins with lit windows, lanterns along the trail, streams with bridges, fences, benches, signposts, a tent with a campfire. Warm lights illuminate the grass, leaves and rain.
- **Animals:** fireflies, deer that graze and run away, birds that take off at thunder, an owl with glowing eyes at night, bats at dusk.
- **Sound (synthesised live):** layered rain (grass, leaves, close drops, distant wash), wind and rustling leaves, thunder, birds, crickets, drips, campfire crackle, owl hoots — each layer can be switched on or off, with separate volume for thunder.
- **Graphics quality:** Saver / Low / Medium / High, a frame-rate limit (24 / 30 / 60 / Max) and a one-tap **Phone recording preset** (Saver, 30 fps, cinematic camera) that keeps a phone cool for screen recording and streaming.
- **Installable app:** add it to your phone's home screen and it opens full screen, and works offline after the first visit.

## Controls

| Action | Keyboard | Touch / mouse |
| --- | --- | --- |
| Look around | ← → to turn | Drag the screen |
| Move | W S forward / back, A D sideways | — |
| Walk the trail | P | Walking-person button |
| Cinematic camera | C | Camera button |
| Lightning | L | Lightning button |
| Sound | M | Speaker button |
| Hide interface | H | Crossed-eye button; tap to bring it back |
| Full screen | F | Full-screen button or double tap |
| Pause | Space | — |

Keys work in any keyboard layout. Settings are saved in the browser.

## Install on a phone (Android / Chrome)

1. Open https://kandratsiukdan.github.io/fores-inf/ in Chrome.
2. Tap **⋮ → Install app** (or **Add to Home screen**).
3. Launch it from the new **Rain Forest** icon — it opens full screen like a regular app.

On Samsung Internet: **≡ → Add page to → Home screen**. Tap the speaker button to turn the sound on (browsers require a tap). Phones start on Low quality at 30 fps.

### Recording the screen on a phone

1. Settings → Graphics → **Phone recording preset**, then tap the crossed-eye button to hide the interface.
2. Start the phone's screen recorder with sound set to **media sounds** (on Samsung: Quick panel → Screen recorder → Sound: Media sounds).
3. Saver at 30 fps draws about five times less than Low, so the phone stays cool during long recordings.

## How it works

- **Rendering:** plain WebGL2 shaders. Trees, grass, rain and props are drawn with instancing; wind bending is computed in the vertex shader.
- **Infinity:** the world is split into cells; each cell's contents come from a hash of its coordinates, so the forest is rebuilt around the camera and is always the same in the same place.
- **Rain and snow:** up to ~38,000 particles animated entirely on the GPU.
- **Lighting:** sun/moon, sky light, lightning flashes and up to 8 nearby warm point lights.
- **Post-processing:** the scene is rendered to a multisampled framebuffer, then a pass adds lens drops, depth of field, colour grading, grain, vignette and bars.
- **Sound:** Web Audio synthesis — rain is built from thousands of pre-rendered noise impacts per second; thunder rumbles are pre-rendered buffers; a convolution reverb and a compressor tie it together.

## Files

| File | Purpose |
| --- | --- |
| `index.html` | The whole app (HTML, CSS, JavaScript, shaders) |
| `manifest.webmanifest` | App name, icon and full-screen launch for "Install app" |
| `sw.js` | Service worker for offline use |
| `icon-192.png`, `icon-512.png` | App icons |
| `tools/film.html` | A copy of the app with a frame-stepped clock, used for rendering video |
| `tools/render_video.py` | Renders a 20-second 1080×1920 video with sound from `film.html` |

### Rendering a video

Requires Python 3, [Playwright](https://playwright.dev/python/) and ffmpeg:

```bash
pip install playwright && playwright install chromium
cd tools
python3 render_video.py stills   # 5 preview frames
python3 render_video.py full     # rain_forest_9x16.mp4
```

Edit `INIT` (starting settings) and `EV` (timeline of weather changes and lightning) at the top of the script.

## Updating the site

Commit a new `index.html` to the `main` branch; GitHub Pages republishes it within a minute or two.
