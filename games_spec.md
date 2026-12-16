# GAME_SPEC: Ryuma Run

**Genre:** 2D side-scrolling platformer / action
**Technology:** Python (desktop window, keyboard only). No game code in this document.
**Status:** Specification only.

---

## 1. Concept

You play **Ryuma**, a samurai crossing hostile lands. You run, jump, fight enemies, explore **maze-like maps** and beat a **boss** at the end of each level. Platforming is **very difficult**.

Goal of each level: explore the map, complete the required objectives, reach the boss, and defeat it.
Goal of the game: clear all levels before losing all 5 lives.

---

## 2. Controls (keyboard only)

### Default keys

| Key | Action | Available |
|---|---|---|
| Left / Right arrows | Move | From the start |
| Space | Jump (hold longer = higher) | From the start |
| Q | Sword slash (normal attack) | From the start |
| E | Throw shuriken (ranged) | From the start |
| G | Heal (spends mana) | From the start |
| Space in air, next to a wall | Wall jump | **Unlocked later** (see 3.1) |
| F | Dash | **Unlocked later** (see 3.1) |
| R | Special attack: whirlwind slash | **Unlocked later** (see 3.1) |
| Esc | Open menu | Always (fixed, cannot be rebound) |

- **Enter has no function** anywhere in the game.
- Menus are navigated with the arrow keys and selected with Space.
- Keys Q, E, R, F, G sit near WASD so the left hand handles actions while the right hand moves.
- Controls must feel responsive: no input delay, and a short "coyote time" (can still jump just after leaving a ledge).

### Controls menu (key rebinding)
- Esc opens the **main menu**: Resume, Controls, Restart level, Quit to title.
- **Controls** lists every action with its current key.
- To change one: select the action, press the new key, and it is saved.
- If the new key is already used by another action, the two actions swap keys (no action is ever left without a key).
- A **Reset to defaults** option restores the default keys.
- Key settings are saved to a file and kept between sessions.
- Locked abilities still appear in the list (marked as locked) so their keys can be set early.

---

## 3. Player

- **Lives are the health.** There is no separate HP bar.
- Maximum and starting lives: **5**.
- **Moves:** run, variable-height jump, slash, shuriken, heal. Later: wall jump, dash, whirlwind.

### 3.1 Ability unlocks (not available at the start)
Abilities are earned and kept for the rest of the run. Each one is a reward for beating a boss:

| Ability | Unlocked after |
|---|---|
| Wall jump | Level 1 boss |
| Dash (short, brief invulnerability, has a cooldown) | Level 2 boss |
| Special attacks (whirlwind: hits all around) | Level 3 boss |

- A level never requires an ability the player does not have yet.
- Later levels are designed around the abilities already unlocked.
- A short message and an on-screen hint appear when an ability is unlocked.

### 3.2 Losing lives
Each of these costs **1 life**:
1. A normal hit from an enemy or enemy projectile.
2. Touching **spikes**.
3. **Falling from too high** (the landing hurts).
4. Falling into a **pit** (the player also respawns at the last checkpoint).

After a hit (not a pit) the player is knocked back and is invulnerable for about 1 second (the sprite flashes).
Checkpoints do **not** restore lives.

### 3.3 Healing
- **Heal items** dropped by enemies or hidden along the map restore **2 lives**.
- **Mana heal:** pressing the heal key spends mana and restores **2 lives**.
- Lives never go above 5. A heal item cannot be picked up while the player has 5 lives. The heal key does nothing at 5 lives.

### 3.4 Mana
- **Normal slash hits** on enemies give mana.
- **Shuriken hits give no mana.** Special attack hits give no mana.
- Mana is spent on healing (and on the whirlwind once unlocked).
- Starting values to tune while playing: max mana 10, +1 per slash hit, heal costs 5, whirlwind costs 3.

### 3.5 Game over
- Lives reach **0**: **Game Over**. The screen shows the final score and offers restart.
- Losing a life while lives remain (from a pit or a lethal fall) respawns the player at the last checkpoint.

---

## 4. Shuriken, special stones and the shop

- Shuriken are limited. The player starts with a full set (max 5). Each throw uses 1.
- **Shuriken are recovered at checkpoints, but it costs special stones.** Touching a checkpoint refills shuriken and takes stones for each one restored (starting value: 1 stone per shuriken). If the player has too few stones, only as many shuriken as the stones allow are refilled.
- **Special stones** come from three places:
  1. Found along the map (some in hard-to-reach spots).
  2. Dropped by enemies.
  3. Bought in the **shop** with coins (starting value: 30 coins per stone).
- **Shop:** a merchant that sells special stones. It appears at the start of each level and between levels. The player buys using arrow keys and Space.
- Spending coins in the shop does not reduce the score.

---

## 5. Enemies

Enemies appear as the player approaches and leave play when far off-screen (they despawn or return to their post).

| Enemy | Type | Behavior | Hits to kill |
|---|---|---|---|
| Foot soldier | Ground, easy | Patrols and walks at the player | 1 |
| Spear guard | Ground | Short thrust attack, longer reach | 2 |
| Archer | Ground | Stands on ledges, shoots arrows | 2 |
| Bat / spirit | **Flying**, easy | Swoops in wave paths | 1 |
| Crow / kite warrior | **Flying** | Dive-bombs the player, then retreats | 2 |
| Armored brute | Ground, hard | Slow, heavy hit, blocks front attacks | 5 |

Rules:
- Some enemies fly; some stand on platforms to guard tricky jumps.
- Every enemy shows a short warning before attacking.
- **Every enemy drops coins** when killed, and may also drop a **special stone** or a **heal item** (tougher enemies drop them more often).

---

## 6. Levels

- **At least 4 levels**, each with a **different map and visual theme** (e.g. bamboo forest, mountain temple, snowy pass, burning castle).
- Levels are **much larger than the screen**. The camera follows the player with smooth scrolling, so the whole map is never visible at once.
- Maps are **maze-like**: branching paths, dead ends, hidden rooms, shortcuts and loops.
- **The player must travel the whole map.** The boss door is locked and opens only after the player completes **3 objectives** spread across the map:
  - **Fight:** beat a group of enemies in a closed room.
  - **Puzzle:** e.g. light all lanterns, step on switches in the right order, move a block to open a gate.
  - **Platform challenge:** a very hard jump sequence that ends at a key or shrine.
- Each objective gives a **key / seal**. All 3 are needed to open the boss door.
- A simple **map screen** shows visited areas and opened/unopened objectives (not the whole map up front).

---

## 7. Platforming (very difficult)

Platforming is the main challenge. It must feel hard but fair: every jump must be possible with the abilities the player has at that point.

- Normal platforms (small and narrow ones are common).
- **Moving platforms** (horizontal, vertical, circular).
- **Crumbling platforms** (fall shortly after being touched, then reappear).
- **Disappearing platforms** (timed on/off).
- **Wall-jump shafts** (only after wall jump is unlocked).
- **Dash gaps** (only after dash is unlocked).
- **Spikes** on floors, ceilings and walls.
- **Pits** and long drops with fall damage.
- Swinging blades or timed traps (later levels).
- Combined challenges: e.g. crumbling platforms while flying enemies attack.

Difficulty rises from level 1 to the last level. Level 1 teaches basic moves; later levels demand precise timing, mid-air dashes and chained wall jumps.

---

## 8. Checkpoints

- Checkpoints (e.g. a **torii gate or lantern**) are placed before hard sections, before boss doors and after objectives.
- Touching one **activates** it (visible change, sound) and **refills shuriken** for special stones (see 4).
- Respawn is at the last activated checkpoint.
- Keys collected and objectives completed **stay saved** after dying.
- Enemies in the area respawn after the player dies.

---

## 9. Boss fights

- Each level ends with a **boss** in a **small, closed arena** (the player cannot leave until the boss is dead).
- The boss has a health bar on screen and **2 or more phases** with different attacks.
- **Boss fights include weak enemies in greater numbers:** easy enemies (foot soldiers, bats) spawn repeatedly in waves, so the small arena gets crowded.
- Those weak enemies drop coins and sometimes heal items or stones, and slash hits on them give mana, so the player can recover during the fight.
- Each boss has a different theme and attack set (e.g. giant oni, shadow ninja master, dragon-spirit).
- A checkpoint sits right before the boss door.
- Defeating the boss ends the level, unlocks the next ability (see 3.1) and shows the level-complete screen.

---

## 10. Scoring

- **Coins:** every enemy drops coins. Coins found on the map also count.
- Points:
  - Coin pickup: **+10**
  - Enemy kill: easy +50, medium +100, hard +200
  - Boss kill: **+1000**
  - Objective complete: **+300**
  - Level-clear bonus: remaining lives x 200
- High score is saved between sessions (local file).

---

## 11. Screens and UI

- **Title screen:** Start, Controls, Quit.
- **HUD:** lives (5 icons), mana bar, shuriken count, special stones, coins, score, boss bar (in boss fights).
- **Esc menu:** Resume, Controls, Restart level, Quit to title.
- **Controls menu:** rebinding as in section 2.
- **Shop screen.**
- **Level complete screen:** score summary and unlocked ability.
- **Game over screen:** final score, high score, restart option.
- **Win screen:** shown after the last boss.

---

## 12. Audio and visuals

- 2D pixel art or simple shapes are fine for a first version.
- Sound effects: jump, slash, shuriken, hit, coin, stone, heal, checkpoint, death, boss.
- Background music per level (optional for first version).
- Clear visual feedback: hit flash, knockback, enemy attack warnings.

---

## 13. Technical requirements

- Language: **Python**, keyboard input only.
- Runs in a desktop window at a steady **60 FPS**.
- Fixed-step game loop so physics behave the same on every machine.
- Levels are defined in **data files** (not hardcoded), so new maps can be added without changing game logic.
- Key bindings and high score saved in local files.
- Simple, clean code structure (separate player, enemies, levels, UI, settings).

---

## 14. Acceptance criteria (test by playing)

### Controls and menu
- [ ] Arrows move, Space jumps (holding longer jumps higher), Q slashes, E throws a shuriken, G heals.
- [ ] Esc opens the menu from anywhere in a level.
- [ ] Enter does nothing in the game and in all menus.
- [ ] The Controls menu lists every action with its key.
- [ ] I can change a key, and the new key works right away in the game.
- [ ] Assigning a key already in use swaps the two actions.
- [ ] Reset to defaults restores the original keys.
- [ ] My key changes are still there after restarting the program.
- [ ] Esc cannot be rebound.

### Ability unlocks
- [ ] At the start of level 1 wall jump, dash and whirlwind do nothing.
- [ ] Wall jump works after beating the level 1 boss, and not before.
- [ ] Dash works after beating the level 2 boss, and not before.
- [ ] Whirlwind works after beating the level 3 boss, and not before.
- [ ] Unlocked abilities stay for the rest of the run.
- [ ] No level requires an ability I do not have yet.

### Lives (health) and damage
- [ ] There is no HP bar; only 5 life icons are shown.
- [ ] One enemy hit removes exactly 1 life.
- [ ] Touching spikes removes 1 life.
- [ ] A high fall removes 1 life.
- [ ] Falling into a pit removes 1 life and respawns me at the last checkpoint.
- [ ] After a hit there is knockback and about 1 second of invulnerability.
- [ ] Checkpoints do not give lives back.
- [ ] Reaching 0 lives shows Game Over with the score; restart gives 5 lives again.

### Healing and mana
- [ ] A heal item restores exactly 2 lives.
- [ ] Heal items can be found along the map and dropped by enemies.
- [ ] Lives never go above 5; a heal item is not picked up at 5 lives.
- [ ] Slash hits on enemies fill the mana bar.
- [ ] Shuriken hits do not give mana.
- [ ] Pressing G with enough mana spends it and restores 2 lives.
- [ ] Pressing G without enough mana does nothing.

### Shuriken, stones and shop
- [ ] Throwing a shuriken reduces the shuriken count by 1.
- [ ] Touching a checkpoint refills shuriken and spends special stones.
- [ ] With too few stones, only part of the shuriken are refilled.
- [ ] Special stones can be found on the map and are dropped by enemies.
- [ ] The shop sells stones for coins and the coin count goes down.
- [ ] Spending coins does not reduce the score.

### Enemies
- [ ] Enemies appear when I approach and go out of view when I move away.
- [ ] At least some enemies fly.
- [ ] Enemies show a warning before attacking.
- [ ] Every killed enemy drops coins, and sometimes a stone or a heal item.

### Levels and map
- [ ] There are at least 4 levels, each with a different map and look.
- [ ] The screen scrolls; I can never see the whole map at once.
- [ ] The map has branches, dead ends and hidden areas (maze-like).
- [ ] The boss door is locked until all 3 objectives of the level are done.
- [ ] Across the game there is at least one fight room, one puzzle and one platform challenge.
- [ ] I have to travel the whole map to finish the objectives.

### Platforming
- [ ] Platforms include moving, crumbling and disappearing ones.
- [ ] Spikes and deep pits exist, with narrow jumps that need precise timing.
- [ ] Difficulty clearly rises from level 1 to the last level.
- [ ] Every section is possible with the abilities available at that point.

### Checkpoints
- [ ] Touching a checkpoint visibly activates it.
- [ ] Dying to a pit sends me back to the last activated checkpoint.
- [ ] Collected keys and completed objectives are kept after respawning.

### Boss fights
- [ ] The boss arena is small and closed during the fight.
- [ ] A boss health bar is shown.
- [ ] Weak enemies spawn in larger numbers during the boss fight.
- [ ] The boss changes attacks in later phases.
- [ ] Killing the boss ends the level and shows the level-complete screen.

### Scoring and UI
- [ ] Coins and score increase when collecting coins and killing enemies.
- [ ] HUD shows lives, mana, shuriken, stones, coins and score.
- [ ] High score is saved and shown after restarting the program.
- [ ] Title, Esc menu, shop, level-complete, game-over and win screens all work.

### Performance
- [ ] The game runs smoothly at about 60 FPS without freezing.

---

## 15. Out of scope for the first version

- Online multiplayer
- Mouse or gamepad controls
- Level editor
- Mobile support