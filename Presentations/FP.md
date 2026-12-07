# Team TBD/Hey Dude

Tetris, the game

---

## Schedule 

- Our schedule went as smooth as it possibly could
- Everything was on time, no pushbacks
- Not to plan:  Planned meetings

---

## Final Weekly update

- Completed the remaining Sprint 2 gameplay and presentation work
- Verified the final integration of menus, gameplay, and system state
- Completed final polish and prepared the prototype for submission and review

---

## Retrospective: S1P vs. S2P

- **Team Goal:** Sprint 1 focused on a small, complete MVP; Sprint 2 focused on expanding the game with levels, power-ups, polished menus, sound, and integrated systems.
- **Objective:** Sprint 1 established the core gameplay loop and win/game-over behavior; Sprint 2 expanded and finalized the game around that loop.
- **Scope:** Sprint 1 delivered the essential must-have mechanics; Sprint 2 added ghost pieces, power-ups, high scores, difficulty progression, and final UI polish.
- **Team Contributions:** Sprint 1 split work among UI and next-piece preview, audio and pause controls, and level and control improvements; Sprint 2 shifted toward menu and settings, global state and high scores, and power-ups and ghost-piece gameplay.
- **Code Totals:** Sprint 1 contained approximately 1,600 lines of code; Sprint 2 added 1,910 lines, for a combined implementation of approximately 3,510 lines.
- **What We Did:** Sprint 1 prioritized required gameplay and complete MVP play sessions; Sprint 2 prioritized feature expansion, integration, visual, and system polish.
- **Completion:** Both sprints met 100% of their planned features and requirements: 9/9 requirements in Sprint 1 and 18/18 requirements across Sprint 2.

---

## Basil Wazwaz

- Accomplished: Completed level building and gameplay setup (powerups and ghost piece func)
- Lines of code: 620
- Features met: 2/2
- Requirements completed: 6/6

---

## Design Principles

- **Single Responsibility:** The ghost-piece calculation and power-up behavior remain separate from unrelated rendering and menu logic.
- **Clear State Communication:** The power-up charge meter and ghost target give players visible, predictable feedback about when and where actions can occur.
- **Separation of Concerns:** Gameplay logic determines piece placement and power-up effects, while drawing functions are responsible only for presenting them.
- **Defensive Game Logic:** Power-ups can only be activated when they are ready, preventing invalid actions and keeping the gameplay rules consistent.

---

## Ghost Piece 

<a href="https://youtu.be/8-d4kwsqUPQ" target="_blank">Watch the Ghost Piece demonstration on YouTube</a>

---

## Powerups 

<a href="https://youtu.be/wLifPrgxDOY" target="_blank">Watch the Powerup demonstration on YouTube</a>

---

## Bebba Elmane

- Accomplished: Finalized global state management and integrated systems, sound implementation
- Lines of code: 700
- Features met: 2/2
- Requirements completed: 6/6

---

## Design Principles

- **Encapsulation:** Game state is changed through methods rather than direct access to internal fields, protecting score, line, level, and screen-state values.
- **Single Responsibility:** `GameState` manages gameplay state, while `HighScore` is responsible only for loading, submitting, and saving the best score.
- **Dependency Inversion:** The high-score file path is passed into `HighScore`, allowing the same implementation to work with real and test storage.
- **Graceful Degradation:** Invalid game states and unavailable or corrupted high-score files are handled safely so the game can continue running.

---

## High Score

<img src="../pics/trophy.webp" alt="Trophy for high score" width="600">

---

## High-Score Tab

<img src="../pics/Best.webp" alt="Trophy for high score" width="600">

---

## Austin Shelton (Team Leader)

- Accomplished: Completed the main menu/settings and finished the final UI update
- Lines of code: 590
- Features met: 2/2
- Requirements completed: 6/6

---

## Design Principles

- **Consistency:** Start, settings, and navigation controls use a shared visual style and common button-drawing behavior.
- **Separation of Concerns:** Menu and settings screens display interface elements and collect input while `GameState` manages the underlying application state.
- **Multiple Interaction Paths:** The interface supports mouse selection and keyboard controls, giving players clear and accessible ways to navigate.
- **Immediate Feedback:** Hover states, sound settings, and navigation responses make the current menu and available actions easy to understand.

---

## Start Menu

<img src="../pics/start-menu.png" alt="Tetris start menu" width="600">

---

## Setting Menu

<img src="../pics/settings-menu.png" alt="Tetris setting menu" width="600">

---

## Total Planned Features

- Lines of code: 1910
- Planned features: 6/6
- Percentage: 100%
- Planned requirements: 18/18
- Percentage: 100%

## Gameplay

<a href="https://youtu.be/AfAVI2FLV2c" target="_blank">Watch the Gameplay demonstration on YouTube</a>

---