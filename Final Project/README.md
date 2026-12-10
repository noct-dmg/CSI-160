# Legend of Arhke: Noct to the Past

A small top-down adventure game made with Python and Pygame for my CSI-160 final project.

Noct wakes up in the village of Mosslight, far from home. Talk to the villagers, collect glowing coins, shop at Bram's Curios, and bring the right items to the Moon Guardian to wake the moonstone and travel to the past.

**Features:** walkable village and shop interior · collision and depth sorting · four NPCs with dialogue · working shop with gold and inventory · quest with an ending · title screen and "play again"

---

## Requirements

- **Python 3.9 or newer** ([python.org/downloads](https://www.python.org/downloads/))
- **Git** ([git-scm.com](https://git-scm.com/downloads))
- About 5 minutes to play start to finish

---

## Quick start (download only the game)

This repository has all my coursework. These commands download **only the `Final Project` folder** (about 260 KB), not the rest of the repo.

### macOS / Linux (Terminal)

```bash
git clone --depth 1 --filter=blob:none --sparse https://github.com/noct-dmg/CSI-160.git noct-game
cd noct-game
git sparse-checkout set "Final Project"
cd "Final Project"
python3 -m venv .venv
.venv/bin/python -m pip install pygame-ce
.venv/bin/python noct-to-the-past.py
```

### Windows (PowerShell or Command Prompt)

```powershell
git clone --depth 1 --filter=blob:none --sparse https://github.com/noct-dmg/CSI-160.git noct-game
cd noct-game
git sparse-checkout set "Final Project"
cd "Final Project"
py -m venv .venv
.venv\Scripts\python -m pip install pygame-ce
.venv\Scripts\python noct-to-the-past.py
```

A 700×700 window opens on the title screen. Press **Enter** to start.

> **Note:** The folder name has a space in it, so keep the quotes in `"Final Project"`.
> Two small files from the repo root (`test.py`, `testing.py`) also download; they are not part of the game and can be ignored.

### Playing it again later

You only need to set things up once. Afterwards, from inside the `Final Project` folder:

| OS | Command |
|---|---|
| macOS / Linux | `.venv/bin/python noct-to-the-past.py` |
| Windows | `.venv\Scripts\python noct-to-the-past.py` |

### No Git? Download a ZIP instead

1. Go to [github.com/noct-dmg/CSI-160](https://github.com/noct-dmg/CSI-160).
2. Click **Code → Download ZIP** and unzip it. This downloads the whole repo.
3. Open a terminal in the unzipped `Final Project` folder and run the last three commands for your OS from above.

---

## Controls

| Key | Action |
|---|---|
| **W A S D** / **Arrow keys** | Move (also choose items in the shop) |
| **E** | Talk to a nearby character |
| **E** / **Enter** / **Space** | Next dialogue page, buy the highlighted item |
| **I** or **Tab** | Open / close your bag |
| **Esc** | Close a menu (quits the game during normal play) |
| **F3** | Show collision boxes (debug view) |

The box in the top-right corner always tells you what to do next.

<details>
<summary><b>Walkthrough (spoilers)</b></summary>

1. Talk to **Wren** by the hut for 10 gold.
2. Collect the 10 glowing coins around the village (3 gold each).
3. Walk onto the shop's front step to go inside. Buy a **Healing Herb** from **Bram**.
4. Give the herb to **Tamsin** on the pond dock for 15 gold.
5. Talk to the **Moon Guardian** beside the moonstone.
6. Buy **Lantern Oil** and the **Moon Lantern** from Bram.
7. Bring both to the Guardian to reach the ending.

</details>

---

## How the code is organized

| File | What it does |
|---|---|
| `noct-to-the-past.py` | **Start here.** The game loop, the `Player` class, and overworld collision |
| `scene_manager.py` | Switches between the village and the shop, door fades, coins |
| `game_ui.py` | Title screen, HUD, dialogue box, shop menu, bag, ending |
| `story.py` | All dialogue and quest logic |
| `commerce.py` | `buy_one()`, the only function that spends gold |
| `game_data.py` | Item names, prices, and coin locations |
| `npcs.py` | NPC characters and their idle animation |
| `shop.py` | Builds the shop interior and its furniture |
| `coins.py` | Collectible coins and their glow |
| `noct_visual.py` | Noct's walking and idle animation |
| `scenery_depth.py` | Draws scenery in front of Noct when he walks behind it |
| `assets/` | Sprites and backgrounds |

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `pip install pygame` fails with "Failed to build wheels" | Use **`pygame-ce`** as shown above. The original `pygame` package has no builds for the newest Python versions; `pygame-ce` is a drop-in replacement. Don't install both. |
| `python3` or `py` is not recognized | Install Python from [python.org](https://www.python.org/downloads/). On Windows, tick **"Add python.exe to PATH"** during setup. Try `python` instead of `py` or `python3`. |
| `git` is not recognized | Install Git, or use the **Download ZIP** option. |
| `cd: no such file or directory: Final` | Put quotes around the folder name: `cd "Final Project"`. |
| macOS: the window opens behind other windows | Click the Python icon in the Dock. |
| `ModuleNotFoundError: No module named 'pygame'` | You ran plain `python` instead of the one in `.venv`. Use the exact commands above. |

---

## Credits

- Village, shop and character art: [Ninja Adventure](https://pixel-boy.itch.io/ninja-adventure-asset-pack) by Pixel-boy and AAA (CC0). See `assets/ninja/CREDITS.txt`.
- Noct character sprite: Mystic Woods asset pack.
- Overworld background: Mosslight asset set.
- Code, story and design: [noct-dmg](https://github.com/noct-dmg), CSI-160 Final Project, 2026.
