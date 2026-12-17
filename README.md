# Pokémon Colosseum

This private gcnllr title targets the U.S. GameCube game disc (GC6E01, revision 0). Select your original game image in the launcher and press Play. The bonus disc is a different program.

Use a GameCube controller in port 1. No handheld files are needed to play the story.

On a fresh profile, **Mods** starts with **Widescreen** set to **Fit to screen**, **Frame interpolation** at **60 fps** and **Internal resolution** at **2×**. Widen the window to see more of the scene. Each setting can be changed independently. Turn all three off for the original 4:3 view, frame rate and resolution.

## Developer build

Initialize submodules recursively and use the [engine toolchain](gcnllr/README.md). Keep build outputs, game inputs and saves outside this repository. From the title root, with DISC, WORK and CACHE set to absolute paths, run the following in PowerShell.

```powershell
python gcnllr/tools/title.py --title title.json build --quality release --disc "$env:DISC" --work-root "$env:WORK" --cache "$env:CACHE"
```

The build checks the original disc, extracts the declared FSYS modules and checks the main executable and 25 modules against [pinned annotations](https://github.com/dougchansan/pkmn-colosseum/tree/276ea9505643b7b392638811e1c09edae06c1a8f/config/GC6E01). The retail image supplies the program and game data. The map covers a subset of the game's modules. The engine retains its counted fallback for uncovered code.

See [third-party notices](THIRD_PARTY_NOTICES.md) and [engine licensing](gcnllr/THIRD_PARTY.md). The MIT license applies to original title integration work only.
