# Pokemon Colosseum

This private gcnllr title targets the U.S. GameCube game disc (GC6E01, revision 0). Select your original game image in the launcher and press Play. The bonus disc is a different program.

Use a GameCube controller in port 1. No handheld files are needed to play the story.

## GBA link

To register a party, save at a Pokemon Center in the GBA game. In the launcher's **Player 2** card, set **Type** to **Game Boy Advance** and choose the original English game (.gba or a ZIP with one .gba) and its 128 KiB battery save (.sav or .srm). Ruby and Sapphire revisions 1 and 2, Emerald and FireRed revision 0, and LeafGreen revisions 0 and 1 are recognized.

Start Battle Mode with Player 1 and choose GBA registration. The game asks for socket 2 and the handheld connects automatically. The handheld window opens after the download. Registration checks the party against the battle rules.

Player 1 starts with the GameCube controller and can select a GBA for multiplayer. Players 2 through 4 can select Off or Game Boy Advance. Assign an input device to each handheld you want to control. Each player has an independent working copy under the profile's 'gba' folder. Reusing the same game and imported save on that port resumes that copy. Keep the original as a backup.

The launcher looks for optional local artwork beside the executable. Place disc cover art in `artwork/GC6E01/` and full cartridge front images in `artwork/gba/cartridges/`, named after the game (for example, `Pokemon FireRed.png`).

On a fresh profile, **Mods** starts with **Widescreen** set to **Fit to screen**, **Frame interpolation** at **60 fps** and **Internal resolution** at **2×**. Widen the window to see more of the scene. Each setting can be changed independently. Turn all three off for the original 4:3 view, frame rate and resolution.

## Developer build

Initialize submodules recursively and use the [engine toolchain](gcnllr/README.md). Keep build outputs, game inputs and saves outside this repository. Set GCNLLR_GBA_ROM to an original supported English Emerald, FireRed or LeafGreen cartridge for the second link program. Ruby and Sapphire use the program on the GameCube disc. From the title root, with DISC, WORK and CACHE set to absolute paths, run the following in PowerShell.

```powershell
python gcnllr/tools/title.py --title title.json build --quality release --disc "$env:DISC" --work-root "$env:WORK" --cache "$env:CACHE"
```

The build checks the original disc, extracts the declared FSYS modules and checks the main executable and 25 modules against [pinned annotations](https://github.com/dougchansan/pkmn-colosseum/tree/276ea9505643b7b392638811e1c09edae06c1a8f/config/GC6E01). The retail image supplies the program and game data. The map covers a subset of the game's modules. The engine retains its counted fallback for uncovered code.

See [third-party notices](THIRD_PARTY_NOTICES.md) and [engine licensing](gcnllr/THIRD_PARTY.md). The MIT license applies to original title integration work only.
