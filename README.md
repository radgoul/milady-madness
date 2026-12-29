# Milady Madness

A God's Remix themed mod of the NES game Marble Madness. You roll the smiley through six raves, one of them made of cheese, past rave socks, acid smileys and a giant mouse. New art, new enemies, light K-pop rave remixes of the old tunes, and two guests walking into the intro.

![The title screen](pictures/title.png)

![Some of the races](pictures/races.png)

## How to play

The game itself is not in here. You need your own copy of Marble Madness, and the small patch file turns that copy into Milady Madness. It takes a few minutes, once.

**You need**

1. Your own copy of **Marble Madness for the NES, the American version (1988)**, as a `.nes` file. Please don't ask for one here.
2. [`MiladyMadness.bps`](MiladyMadness.bps) from this page: open it and press the download button.
3. A free NES emulator, for example [Mesen](https://github.com/SourMesen/Mesen2).

**Do this**

1. Open [Rom Patcher JS](https://www.marcrobledo.com/RomPatcher.js/) in your browser. It works on your own device.
2. At **ROM file**, choose your Marble Madness.
3. At **Patch file**, choose `MiladyMadness.bps`.
4. Press **Apply patch**. You get a new `.nes` file.
5. Open that new file in your emulator. Press Start.

**It says the file is wrong?** Then your copy is another version, or it has a different header (a few bytes of information at the front). The patch was made for the file with these numbers:

| | |
|---|---|
| Size | 131,088 bytes |
| CRC32 | `9882DD5E` |
| SHA-256 | `1cb316770b2127666b412034a508f8209c1f1520a2bf751fea8fb300628cd91d` |

**Controls:** the arrows roll the smiley. In the menus, A means OK. Select on the title switches between one and two players. After your name, the game asks how you hold the controller: pick 90° for normal arrows.

## Shoutout to Onno

This mod exists because **[Onno took Marble Madness apart and wrote down how all of it works](https://github.com/virtualonno/marbles)**. Everything here is built on that work. Go look at it, it is wonderful.

## Build it yourself

The `source` folder has all our changes. Onno's code is not copied here; you get it from Onno's page. You need git, Python 3 and [cc65](https://github.com/cc65/cc65). Put this project and Onno's side by side, then:

```
git clone https://github.com/virtualonno/marbles
cd marbles
git checkout 52a1c3d78f36f8b3edd43ad9dca0e6e1cdbefbf4
python ../milady-madness/source/patch_src.py
ca65 -t none --cpu 6502 -I . -I include -I src --bin-include-dir . --bin-include-dir include --bin-include-dir src -D VERSION_US=1 -o mm.o link/USA.s
ld65 -D VERSION_US=1 -C link/MM.cfg -o mm.prg mm.o
```

`mm.prg` is the game without its 16-byte header. `source/mm` holds our pictures, maps and songs. `source/art-and-music` holds the scripts that painted and wrote them, for reading: they need files that are not included.

## Rights

This is an unofficial fan project. It is not made, approved or sponsored by Atari Games, Tengen, Rare, Milton Bradley, Nintendo or Remilia. Marble Madness belongs to its owners. God's Remix, Milady and the smiley come from Remilia.

Our own work is under the same licenses as Onno's: [LICENSE-VPL](LICENSE-VPL) and [LICENSE-SSL](LICENSE-SSL).

```
⠀  ⠀⣠⠶⠾⠟⠃⠀⠀⠀⠀⠀⠀⠈⠙⠳⣆
    ⣤ ⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀ ⢠ ⣶⣶
⠘⠁ ⢶⢾⣯⣍⡁⠀⠀⠀⠀  ⢰ ⣨⣿⢸⠄
⣠⢾ ⣾⣿⣿⣷⠀⠀⠀⠀     ⢠ ⣿⡿⡎
⠃⢹ ⢿⣿⡟⣹⠀⠀⠀     ⠀⠘ ⣉⣑⠁
  ⠀⠙ ⣤⠔⠋
```
