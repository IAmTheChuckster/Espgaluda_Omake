# Espgaluda Omake

A patch for Espgaluda (2003/10/15 Master Ver, IGS PGM).<br>
This repository holds only source, tools and notes. **No ROM data is included**; you patch your own legally owned dump.

## About

Why did I make this? Because it's fun and for my own personal research to see the capabilities of Claude.<br>
While Claude was used I put effort in making sure there are balanced gameplay.<br>
I did all the testing and planning.

## Change Notes

- Omake: x500 shows while the gem counter is full and dropping below 500 restarts the count at x1; Kakusei plays as in Build 10 (popups, no readout, no x500); the count restarts at x1 after Kakusei
- Omake: the value readout now stays on screen until a new game
- Omake: gold appears the moment a bullet is cancelled
- Omake: the per-bullet xNN popups are gone; one readout under the gold counter shows the current value, with x100 the same size as the rest
- Omake: while the green gem counter is full (500), each cancelled bullet is worth x500
- Omake: gold counter goes up to 9999 (was 1000)
- Omake: switching Kakusei off no longer takes extra gems
- Omake: mid-bosses now fire the fan of four too (main bosses unchanged)
- Mode menu after inserting a coin: **Original Arcade** (no gameplay changes) or **Omake** (default). Up/Down selects, Start or A confirms and goes to character select
- Title screen: "SALE BY AMI" now reads "NOT FOR SALE"
- Each green gem picked up refills the shield gauge by 10 units (of 4000)
- Patched program ROM renamed to `omake.u38`; MRA renamed to `Espgaluda Omake.mra`
- Each enemy shot is now a fan of four, about 11 degrees apart (bosses unchanged)
- Omake: destroying an enemy turns enemy bullets within 48 pixels into gold, chaining to bullets within 24 pixels of each cancelled one (the first 64 spread the chain)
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
