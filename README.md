# Pokémon Colosseum

> [!WARNING]
> **Early preview — playtesters wanted**
>
> This game boots and appears to run well, but hasn’t been tested from start to finish.
>
> We’re sharing the source to show what [gcnllr](https://github.com/mstan/gcnllr) can do and find early playtesters. Build from source or [join RAID](https://discord.gg/Ad9BwSzctP) to request a playtest build.

Select the U.S. GameCube disc image (GC6E01, revision 0) in the launcher and press **Play**. For Story Mode, use a GameCube controller in port 1. You can play the story without a GBA. The bonus disc is a separate game image.

## Gameplay

In **Mods**, **Widescreen** defaults to **Fit to screen**. These views of the same spot in Phenac City show how widening the window reveals more of the Pokemon Center on the left and the fountain on the right.

<p align="center">
  <strong>4:3</strong><br>
  <img src="docs/screenshots/phenac-4x3.png" width="480" alt="Wes and Rui beside the fountain in Phenac City at 4:3">
</p>
<p align="center">
  <strong>16:9</strong><br>
  <img src="docs/screenshots/phenac-16x9.png" width="640" alt="The same view at 16:9 with the Pokemon Center sign and more of the fountain visible">
</p>
<p align="center">
  <strong>21:9</strong><br>
  <img src="docs/screenshots/phenac-21x9.png" width="840" alt="The same view at 21:9 showing the full sign and the fountain jets">
</p>

New profiles also start with **Frame interpolation** at **60 fps** and **Internal resolution** at **2×**. Change these settings independently or turn all three off for the original aspect ratio, frame rate and resolution.

## GBA link

### Set up a cartridge

Save at a Pokemon Center in the GBA game first. To register a party, leave **Player 1** on the GameCube controller. Open **Player 2**, set **Type** to **Game Boy Advance**, then select the game and its matching battery save.

![Player 2 set to Game Boy Advance with FireRed and a Pokemon Center save ready](docs/screenshots/gba-launcher.png)

- **Game** — Use an English `.gba` file or a ZIP containing one `.gba` file.
- **Save** — Choose a 128 KiB `.sav` or `.srm` file. Each port keeps a separate working copy in the profile’s `gba` folder. Selecting the same game and save on that port resumes the working copy.
- **Supported revisions** — Ruby and Sapphire 1 or 2, Emerald and FireRed 0, and LeafGreen 0 or 1.

### Register a party

In **Battle Mode**, choose **Colosseum Battle → Solo Battle → Register Pokemon → GBA Pokemon**. The handheld connects automatically when the game checks socket 2. Its window opens after the download. Check your party before confirming registration.

| 1. Choose Register Pokemon | 2. Choose GBA Pokemon |
| --- | --- |
| ![Solo Battle menu with Register Pokemon at the upper right](docs/screenshots/gba-register.png) | ![Choice of Colosseum or GBA Pokemon](docs/screenshots/gba-source.png) |
| **3. Wait for socket 2 to connect** | **4. Review the party** |
| ![Link cable active between socket 2 and FireRed](docs/screenshots/gba-connection.png) | ![Six FireRed party members and the registration prompt](docs/screenshots/gba-party.png) |

### Link multiple players

Choose **Gang Battle** for multiplayer. Player 1 can keep the GameCube controller or switch to a GBA. Set players 2 through 4 to **Game Boy Advance** or **Off**. Assign an input device to each handheld you want to control.

| Four GBAs connected | One GameCube controller and three GBAs |
| --- | --- |
| ![All four handhelds showing OK after socket 1 connects last](docs/screenshots/gba-four-ports.png) | ![Trainer confirmation with Wes on port 1 and FireRed, Ruby and FireRed on ports 2 through 4](docs/screenshots/gba-trainers.png) |

The launcher looks for optional artwork beside the executable. Place disc cover art in `artwork/GC6E01/` and full cartridge front images in `artwork/gba/cartridges/`, named after the game (for example, `Pokemon FireRed.png`).

## Developer build

Initialize submodules recursively and use the [engine toolchain](gcnllr/README.md). Keep build outputs, game inputs and saves outside this repository. Set GCNLLR_GBA_ROM to an original supported English Emerald, FireRed or LeafGreen cartridge for the second link program. Ruby and Sapphire use the program on the GameCube disc. From the title root, with DISC, WORK and CACHE set to absolute paths, run the following in PowerShell.

```powershell
python gcnllr/tools/title.py --title title.json build --quality release --disc "$env:DISC" --work-root "$env:WORK" --cache "$env:CACHE"
```

The build checks the original disc, extracts the declared FSYS modules and checks the main executable and 25 modules against [pinned annotations](https://github.com/dougchansan/pkmn-colosseum/tree/276ea9505643b7b392638811e1c09edae06c1a8f/config/GC6E01). The retail image supplies the program and game data. The map covers a subset of the game's modules. The engine retains its counted fallback for uncovered code.

See [third-party notices](THIRD_PARTY_NOTICES.md) and [engine licensing](gcnllr/THIRD_PARTY.md). The MIT license applies to original title integration work only.

---

<p align="center">
  <sub><b>R.A.I.D. — Retro AI Development</b> · a Discord for AI-assisted retro reverse-engineering, decomp &amp; recomp</sub>
</p>

<p align="center">
  <a href="https://discord.gg/Ad9BwSzctP"><img src=".github/raid-discord.png" alt="Join the Retro AI Development (R.A.I.D.) Discord" width="200"></a>
</p>
