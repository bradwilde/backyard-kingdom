# Backyard Kingdom 1.1

**[Download BackyardKingdom.gbc](https://github.com/bradwilde/backyard-kingdom/releases/latest/download/BackyardKingdom.gbc)** · **[Watch the 30-second demo](#gameplay-demo)** · **[Get the offline player](https://github.com/bradwilde/backyard-kingdom/releases/latest/download/Play-Backyard-Kingdom.html)**

[![The family and the gorilla wave under the backyard lights on the animated Press Start screen](design/previews/Backyard-Kingdom-Title.gif)](#gameplay-demo)

A gorilla is waiting at the top of the yard for a high five. Can you get there before the next apple rolls down? Climb, jump and ride lifts through **eight single-screen yards** on ModRetro Chromatic or Game Boy Color. Play solo or pass one handheld back and forth.

**New in 1.1** · [Family mode](#choosing-a-mode) gives you more time to jump. The first apple now takes about 3½ seconds to reach a standing player. Both modes are visible as soon as you press **Start**.

## Gameplay demo

[![Thirty seconds of Backyard Kingdom, from player selection through the eight yards, star catch and fireworks](design/previews/Backyard-Kingdom-Demo.gif)](https://github.com/bradwilde/backyard-kingdom/releases/latest/download/Backyard-Kingdom-Demo.mp4)

[**Get the full video with sound**](https://github.com/bradwilde/backyard-kingdom/releases/latest/download/Backyard-Kingdom-Demo.mp4) · 30 seconds · 1080p · 60 fps

The clips come from four fresh runs of the release ROM. Listen for each yard’s tune, the chime when you catch a star and the victory music at the top.

## Choosing a mode

Press **Up** for **Family** or **Down** for **Arcade**. The bright row and arrow above the portraits show your choice. Family is selected when you first start the game. Both players share the same mode.

![Real-time comparison of the two mode choices and the opening apples](design/previews/Game-modes.gif)

## Play your first yard

1. Press **Start**. Pick **Kaia, Max, Mom or Dad** with Left and Right. Leave **Family** selected and press **A**.
2. Walk right to the first ladder and hold **Up**. At the top, walk left to the next full ladder.
3. Climb again, run right and take the ladder near the end. Run over to the gorilla. If an apple rolls toward you, tap **A** or **B** when it’s about one character away.

You can finish even when the clock reaches zero. Stars are optional until the last yard.

| Family | Arcade |
| --- | --- |
| Slower rolls and unlimited tries. A bump puts you back on the same floor. If you fall through a gap, climb back up and the game helps you clear it on the next try. | Faster obstacles and three hearts. Out of hearts? Press **A** to retry the same yard with your score from the start of that yard. |

**Two players** · On the player screen, press **Select**. Pick the first hero and press **A**. Pick the second and press **Start**. Both players get a turn in each yard. Pass the handheld when the other name appears.

## Play in your browser

[Download the offline player](https://github.com/bradwilde/backyard-kingdom/releases/latest/download/Play-Backyard-Kingdom.html) and open the saved HTML file in a browser. The game is inside the file. Press **Enter**, use **← →** to pick a hero, then press **Z** to start.

| Action | Chromatic / GBC | Offline player |
| --- | --- | --- |
| Start, pause or resume | Start | Enter |
| Move or choose a hero | ← → | ← → |
| Climb or change modes on the player screen | ↑ ↓ | ↑ ↓ |
| Jump | A or B | Z or X |
| Confirm | A | Z |
| Back, or records from the title | B | X |
| Switch solo / two players on the player screen | Select | Shift |

To leave a run, pause and press **B**. Press **A** to confirm or **B** to cancel. In a bonus round, pressing **B** while paused skips only that round.

## Eight yards

Pick a screenshot to see it full size. The [family play guide](GUIDE.md) has routes, pickup tips, scoring and high scores.

| 01 · Backyard | 02 · Treehouse | 03 · Driveway | 04 · Winter Yard |
| :---: | :---: | :---: | :---: |
| [![Kaia on the moonlit platforms](design/previews/Yard-01.png)](design/previews/Yard-01.png) | [![Max clearing a swinging acorn](design/previews/Yard-02.png)](design/previews/Yard-02.png) | [![Dad riding the lift](design/previews/Yard-03.png)](design/previews/Yard-03.png) | [![Max jumping the snowy gap](design/previews/Yard-04.png)](design/previews/Yard-04.png) |
| Find the shield. | Jump the acorn. | Ride the lift. | Clear the gap. |

| 05 · Playground | 06 · Construction Fort | 07 · Rooftops | 08 · Gorilla Kingdom |
| :---: | :---: | :---: | :---: |
| [![Mom bouncing on a spring](design/previews/Yard-05.png)](design/previews/Yard-05.png) | [![Dad avoiding apples near the bridge](design/previews/Yard-06.png)](design/previews/Yard-06.png) | [![Max reaching for the hanging ladder](design/previews/Yard-07.png)](design/previews/Yard-07.png) | [![Kaia collecting the last stars](design/previews/Yard-08.png)](design/previews/Yard-08.png) |
| Bounce up a floor. | Watch the bridge. | Hold Up and jump. | Get all three stars. |

After the Driveway and the Fort, [catch six falling stars](design/previews/Bonus.png). Move left and right under each one for 300 points. Catching all six adds 1,800 points to your score.

## Project and tests

Open [project.gbsproj](project.gbsproj) with **GB Studio 4.3.2**. Choose **Play** to run it or **Export → Export ROM** to build the game. The start scene calls the [arcade engine](plugins/yard/engine/src/core). Each yard fits a 160 × 144 screen, including the eight-pixel status bar.

- [Build and capture instructions](DEVELOPMENT.md) cover the artwork, ROM, browser export, demo and repeatable tests.
- [Playability audit](QA.md) covers the 24 emulator finishes, both bonus rounds, record recovery and 153,600 stress-test frames.
- [Release checksums](https://github.com/bradwilde/backyard-kingdom/releases/latest/download/SHA256SUMS.txt) identify the 256 KiB cartridge ROM, offline player and MP4.

## Credits

Built with GB Studio and the ModRetro Chromatic tools. See the [GB Studio license](LICENSE) and [third-party notices](licenses) for the starter assets, engine and browser emulator.
