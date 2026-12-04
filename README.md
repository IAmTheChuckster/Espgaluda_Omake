# Espgaluda Omake

A patch for Espgaluda (2003/10/15 Master Ver, IGS PGM).<br>
This repository holds only source, tools and notes. **No ROM data is included**; you patch your own legally owned dump.

## About

Why did I make this? Because it's fun and for my own personal research to see the capabilities of Claude.<br>
While Claude was used I put effort in making sure there are balanced gameplay.<br>
I did all the testing and planning.

## Change Notes

### Build 10 — 2026-12-04

- Omake: gold counter goes up to 9999 (was 1000)
- Omake: switching Kakusei off no longer takes extra gems

### Build 9 — 2026-12-04

- Omake: mid-bosses now fire the fan of four too (main bosses unchanged)

### Build 8 — 2026-12-04

- Removed the flashing "press start" line from the mode menu screen

### Build 7 — 2026-12-04

- Mode menu after inserting a coin: **Original Arcade** (no gameplay changes) or **Omake** (default). Up/Down selects, Start or A confirms and goes to character select
- Title screen: "SALE BY AMI" now reads "NOT FOR SALE"

### Build 6 — 2026-12-04

- Each green gem picked up refills the shield gauge by 10 units (of 4000)
- Patched program ROM renamed to `omake.u38`; MRA renamed to `Espgaluda Omake.mra`

### Build 5 — 2026-12-04

- Each enemy shot is now a fan of four, about 11 degrees apart (bosses and mid-bosses unchanged)

### Build 4 — 2026-12-03

- Enemies fire a second bullet beside each one, except while a boss or mid-boss health bar is on screen
- The first 64 (was 32) cancelled bullets spread the chain

### Build 3 — 2026-12-03

- Bullet cancel widened: 48 pixels from the destroyed enemy, then a 24 pixel chain

### Build 2 — 2026-12-03

- Normal mode: destroying an enemy turns enemy bullets within 24 pixels into gold, chaining to bullets within 10 pixels of each cancelled one (the first 32 spread the chain)

### Build 1 — 2026-12-03

- Warning screen replaced with an unofficial-project notice
- Warning screen footer and MRA name show the build date and number

## Patching the game

Open the **[Web Patcher](https://iamthechuckster.github.io/Espgaluda_Omake/)** (`index.html`) and choose your `espgal.zip`, or put it in `roms/` and run `python patch.py` (output: `work/espgalomake.zip`). Both produce identical bytes.

## Testing

This patch was tested with MAME 0.289 and Mister FPGA.<br>
It may even work on a PCB but do so on your own risk.

## Credits

- [IAmTheChuckster](https://github.com/IAmTheChuckster) — project, testing
- [Claude](https://claude.ai) (Anthropic) — reverse engineering and web patcher code

## Disclaimer

This repository contains a fan-made patch for research and technical analysis. The repository does not intentionally distribute the original game ROM, executable, or game assets. Users must obtain their own copy of the original game. This project is unofficial and is not affiliated with, endorsed by, or authorized by **CAVE**. All rights to the original game and its associated intellectual property remain with their respective rights holders. No license to third-party copyrighted material is granted by this repository.
