# Pokemon Colosseum

This private gcnllr title targets the U.S. GameCube game disc (GC6E01, revision 0). Select your original game image in the launcher and press Play. The bonus disc is a different program.

Use a GameCube controller in port 1. No handheld files are needed to play the story.

## GBA link

To register a party, open **Player 2** in the launcher. Choose **Game Boy Advance**, then select the original English game (.gba or a ZIP with one .gba) and its 128 KiB battery save (.sav or .srm). Ruby and Sapphire revisions 1 and 2, Emerald and FireRed revision 0, and LeafGreen revisions 0 and 1 are recognized. Pick an input device if you need to operate the handheld. Start Battle Mode with Player 1 and choose the GBA registration option. At the power prompt, press **Z + D-pad Right** on Player 1. The handheld window opens after the download.

Each player has an independent working copy under the profile's `gba` folder. Selecting the same game and imported save on the same port reuses that progress. Keep the original save as a backup. To play without a handheld, change Type back to **GameCube controller**.

For a multiplayer battle, configure the other players' cartridges first. When Player 1 has a cartridge selected, that port starts as a GameCube controller. Use Player 1's **Z + D-pad** to switch a cartridge on or off when prompted. Up controls socket 1, Right controls 2, Down controls 3 and Left controls 4. Powering off resets the handheld. Wait for saving to finish first.

On a fresh profile, **Mods** starts with **Widescreen** set to **Fit to screen**, **Frame interpolation** at **60 fps** and **Internal resolution** at **2×**. Widen the window to see more of the scene. Each setting can be changed independently. Turn all three off for the original 4:3 view, frame rate and resolution.

## Developer build

Initialize submodules recursively and use the [engine toolchain](gcnllr/README.md). Keep build outputs, game inputs and saves outside this repository. Set GCNLLR_GBA_ROM to an original supported English Emerald, FireRed or LeafGreen cartridge for the second link program. Ruby and Sapphire use the program on the GameCube disc. From the title root, with DISC, WORK and CACHE set to absolute paths, run the following in PowerShell.

```powershell
python gcnllr/tools/title.py --title title.json build --quality release --disc "$env:DISC" --work-root "$env:WORK" --cache "$env:CACHE"
```

The build checks the original disc, extracts the declared FSYS modules and checks the main executable and 25 modules against [pinned annotations](https://github.com/dougchansan/pkmn-colosseum/tree/276ea9505643b7b392638811e1c09edae06c1a8f/config/GC6E01). The retail image supplies the program and game data. The map covers a subset of the game's modules. The engine retains its counted fallback for uncovered code.

See [third-party notices](THIRD_PARTY_NOTICES.md) and [engine licensing](gcnllr/THIRD_PARTY.md). The MIT license applies to original title integration work only.
