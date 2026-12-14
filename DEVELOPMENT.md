# Building Backyard Kingdom

[Game and controls](README.md) · [Test results](QA.md)

## Cartridge and browser

The release uses GB Studio 4.3.2. Open [project.gbsproj](project.gbsproj) and export the Game Boy Color ROM. Keep the project’s local engine plugin enabled. The one start scene calls [Play Backyard Kingdom](plugins/yard/events/eventYard.js), which runs the eight yards, both bonus rounds and the ending.

For the scripts below, place the export at `build/Backyard Kingdom.gbc`. To test the published ROM without recompiling, download [BackyardKingdom.gbc](https://github.com/bradwilde/backyard-kingdom/releases/latest/download/BackyardKingdom.gbc) and save it under that same local name.

Use Python 3.13 and a virtual environment. Run these commands from the project root.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r tools/requirements.txt
```

For the local player, export a GB Studio web build to `build/single-screen/` with `index.html` directly inside it. Run `python tools/portable.py` to generate `build/Play Backyard Kingdom.html`. This embeds the cartridge ROM and the browser runtime, including the emulator notice. The [offline player](https://github.com/bradwilde/backyard-kingdom/releases/latest/download/Play-Backyard-Kingdom.html) in the release already contains both.

To serve the separate web export on your computer, run `python tools/serve_preview.py` and visit the local address it prints. The browser uses local storage for high scores when available.

## Art and sound

- [Yard layouts](tools/yards.py) describe the platforms, ladders, pickups, stars and gaps used by both drawing and collision detection.
- [Landscapes](tools/landscapes.py) and [platforms](tools/platforms.py) draw the eight backgrounds. [Family poses](tools/cast.py), [props](tools/action.py), [portraits](art/portraits.png) and [title art](tools/splash.py) supply the cast and menus.
- [Music and effects](plugins/yard/engine/src/core/yard_audio.c) drive the handheld sound channels. The bass uses the wave channel. The similarly named [yard_wave.c](plugins/yard/engine/src/core/yard_wave.c) animates the gorilla.
- The generated C files are included. After changing the art or layouts, run `python tools/art.py` before rebuilding. Check [the contact sheet](art/family.png) and the board images in [art](art).

## Controller tests

```sh
python tools/playtest.py
python tools/audit.py
python tools/stress.py
python tools/stress.py --seed 9
sh tools/checks/run.sh
```

The controller tests use PyBoy and disposable saves. The stress test identifies the 1.0.0 and 1.1.0 ROMs by SHA-256 and uses the matching address for the yard state. For another build, export debug symbols and put the matching file at `build/Backyard Kingdom.gbc.debug/symbols.noi`. The last command requires Clang and a POSIX shell. It tests the C movement and collision code with stub sound and scoring.

## Compare Family and Arcade

With the current source build, run `python tools/compare_modes.py` from the project root to record the mode selector and first jump in each mode. The script saves a [side-by-side comparison](design/previews/Game-modes.gif) with the original timing.

## Recreate the 1.1 demo

Install FFmpeg with H.264 and AAC support. The release video used FFmpeg 7.1. Allow about 2.5 GB of temporary disk space.

```sh
python tools/demo.py
```

The script plays from the title to the win screen once per family member using controller input. It cuts together 30 seconds of footage with the matching game audio and adds a pixel-art panel alongside the complete playfield. It writes `build/Backyard-Kingdom-Demo.mp4`, regenerates [the previews](design/previews) and decodes the video to check all 1,800 playfield frames and every second of sound. The edit points are specific to the 1.1.0 ROM. If you change movement or scene timing, review the shots before sharing a new capture.
