# Backyard Kingdom Arcade playability audit

December 13, 2026 · Game Boy Color · 256 KiB

[Play guide](GUIDE.md) · [Cartridge ROM](https://github.com/bradwilde/backyard-kingdom-arcade/releases/latest/download/BackyardKingdom.gbc) · [Title screen](design/previews/Backyard-Kingdom-Title.gif) · [Player picker](design/previews/Selection.png)

## How to start

Press Start at the family title card. Left and Right choose the character. Up and Down choose Family or Arcade. Select toggles two players. Press A or Start to begin. B takes you back to the title, where B opens the records.

## What changed after testing

| Problem observed | Change |
| --- | --- |
| A new player could start a run before picking a character. Player 2 saw prompts that only worked for Player 1. | A dedicated animated title opens the picker on a fresh press. The picker waits for the player and gives separate prompts for both turns. The demo returns to the title. |
| A single B press while paused discarded the entire run. Start in the bonus game skipped it. | B asks before quitting. B again cancels, A confirms and Start resumes. In a bonus round Start pauses and B while paused skips the round. A six-star meter shows the catches. |
| Holding Up while turning could pull the player onto a broken ladder. Diagonal movement could leave the player stuck there. | A new press enters the refuge when walking diagonally. A down arrow and sideways exit help the player get back on the deck. |
| A lift could grab someone mid-jump. The long playground ladder made turning around and dismounting confusing. | The lift accepts grounded riders and lets them step off near the base. The tall ladder supports both directions and a middle exit. |
| Wind moved Max past the hanging ladder even as he tried to grab it. | Family mode shows the Up and A hint. Holding Up without steering braces the character and the grabbing distance is more generous. Arcade keeps the tighter timing. |
| A jump just after leaving a ledge could be silent. A buffered jump could give a second takeoff in the middle of a gap. | Late takeoffs work close to the edge, play the jump cue and reset jump bonuses. Opposed directions cancel. |
| Jumping as the acorn arrived could still cause a hit. A frozen obstacle or a heart pickup could immediately cost a heart. | Check the swing after movement. Add brief protection at thaw and on heart recovery. Timed items blink before ending. |
| A beetle could walk over a missing roof tile. The final yard could stop spawning obstacles. The final star could coincide with damage. | Beetles fall through missing tiles. A roller can reverse only once on a deck. The last star clears hazards immediately. Arrows show the return route for missed stars. |
| Score popups omitted bonus points and a spring could push them off screen. Two-player ties looked like a Player 1 win. | Floating scores include multipliers and close calls, with bounds on their position. Initials and results distinguish the players and a tie. |

## Final evidence

| Check | Result |
| --- | --- |
| [Cartridge](tests/results/Playtest.txt) and [web export](tests/results/WebPlaytest.txt) driven through PyBoy | Each reached 24 endings from 20 fresh starts and four faster replays. All heroes, both modes, solo, alternating turns, two routes, eight yards and both bonus rounds were covered. Each suite caught 336 bonus stars. |
| [Slower playthrough and sound](tests/results/Audit.txt) | Max reached the ending at zero time with 19,800 points. The run includes backtracking, bumps, falls, a canceled quit, six catches and a skipped bonus. The button sequence is in [max-route.txt](tools/checks/max-route.txt). Pause silenced and resume restored sampled sound on every yard. |
| [Stress run 1](tests/results/Stress.txt) and [stress run 2](tests/results/Stress9.txt) | 153,600 active frames across eight yards and both modes, about 43 minutes of simulated play. The runs included 35,563 input changes, 775 pauses and 44 Arcade retries. No freeze, player outside the tested range or overrun of the ten-sprite scanline budget was observed. The title reaches exactly ten. |
| [Isolated engine checks](tests/results/Logic.txt) | 12,288 ladder or lift entries and 9,472 descents passed. Separate host simulations covered 76.8 million hazard updates and 38.4 million randomized movement and collision updates. These use stub audio and scoring functions. |
| Record recovery | Custom initials persisted after an emulator restart. A partial write or damaged newest copy fell back to the older copy. Two invalid copies yielded an empty table. Tests used disposable saves. |
| Official Chromatic browser player | Verified the final exported ROM fingerprint in the player, clicked the on-screen Start button, checked the picker and returned to the animated title with B. Full runs used the emulator. |

## Reproduction

Follow the [setup instructions](DEVELOPMENT.md) to place the ROM and install the test dependencies. For a different build, supply the matching debug symbols. The two stress tests read the named game state to check progress. They use buttons to play. The tests never change gameplay memory.

```sh
python3 tools/playtest.py
python3 tools/stress.py
python3 tools/stress.py --seed 9
python3 tools/audit.py
sh tools/checks/run.sh
```

The cartridge and web builds differ in six bytes in the build signature and checksum. Their SHA-256 fingerprints are recorded in the linked test logs. The offline HTML embeds the cartridge build.

## Remaining limits

The score caps at 65,535 and the clock is for bonus points. Only records persist on the cartridge. The compiler emitted an optimizer warning at the bridge and roof warning icon and a Node deprecation notice. Both builds completed. Test display brightness, controls, audio levels and high-score retention on real hardware. This audit did not involve children or write to a cartridge.
