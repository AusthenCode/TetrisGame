import math
import pygame
import random
from game_state import GameState, MAX_LEVEL, LINES_PER_LEVEL
from high_score import HighScore

# The best score is saved here (this file is in .gitignore).
HIGH_SCORE_FILE = "Tetris/high_score.txt"

# Sound setup: inside try/except so a missing or broken audio device
# never crashes the game. Small, quiet effects only.
# Start as None so the names always exist, even if loading fails.
ClearSound = None
PauseSound = None
try:
    pygame.mixer.init()
    ClearSound = pygame.mixer.Sound("Tetris/sounds/clear_line.mp3")
    PauseSound = pygame.mixer.Sound("Tetris/sounds/pause.mp3")
    ClearSound.set_volume(0.3)
    PauseSound.set_volume(0.3)
except Exception:
    ClearSound = None
    PauseSound = None

# True only if both sounds loaded. Used by the M key and the Settings screen.
SoundReady = ClearSound is not None and PauseSound is not None

def play_sound(sound):
    # Small helper so every place that wants to play
    # goes through one safe spot instead of repeating the check.
    # Plays only if the player has not muted (M key)
    # and the sound loaded correctly (sound is not None).
    if Game.sound_on and sound is not None:
        sound.play()
    
# Global constants - it's OK as it's read only
# code smell - why list when tuple (immutable) is OK? Use immutable objects as much as possible
Colors = [
    (0, 0, 0),
    (120, 37, 179),
    (100, 179, 179),
    (80, 34, 22),
    (80, 134, 22),
    (180, 34, 22),
    (180, 34, 122),
]

# Define some colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
GOLD = (255, 200, 60)
DARK_GOLD = (120, 80, 10)
RAINBOW = (
    (255, 0, 0),
    (255, 127, 0),
    (255, 255, 0),
    (0, 200, 0),
    (0, 100, 255),
    (148, 0, 211),
)

# code smell - why use mutable list when tuple (immutable) is OK? Use immutable objects as much as possible
Figures = [
    [[1, 5, 9, 13], [4, 5, 6, 7]],
    [[4, 5, 9, 10], [2, 6, 5, 9]],
    [[6, 7, 9, 10], [1, 5, 6, 10]],
    [[1, 2, 5, 9], [0, 4, 5, 6], [1, 5, 9, 8], [4, 5, 6, 10]],
    [[1, 2, 6, 10], [5, 6, 7, 9], [2, 6, 10, 11], [3, 5, 6, 7]],
    [[1, 4, 5, 6], [1, 4, 5, 9], [4, 5, 6, 9], [1, 5, 6, 9]],
    [[1, 2, 5, 6]],
]
# Landscape window with room for the board and a controls panel.
size = (760, 620)

# Clear 5 lines per level; finish all 3 levels to win.
# MAX_LEVEL and LINES_PER_LEVEL now come from game_state.py
# CHANGED: Shorter drop delays make each new level noticeably faster.
# Level 1: 0.6 seconds, level 2: 0.4 seconds, level 3: 0.2 seconds.
FALL_TIMES = (600, 400, 200)

# Global variables (code smell - we should remove them by refactoring)
Type = 0
Color = 0
Rotation = 0
NextType = 0
NextColor = 1

Field = []

# Tetris block Height and Width
Height = 0
Width = 0
# StartX/Y position in the screen
StartX = 55
StartY = 80
# Block size
Tzoom = 25
# Shift left/right or up/down
ShiftX = 0
ShiftY = 0
# Score, Lines, Level, the game state and the sound on/off flag
# all live in the GameState object.
Game = GameState()

# Basil: ghost piece and power-ups
POWER_UP_POINTS = 4
PowerUpReadyAt = POWER_UP_POINTS
PowerUpFlash = (0, (), WHITE)

# code smell - global variable access, refactor to use
# parameters (if you use a function) or class fields (if you use a class)
def make_figure(x, y):
    global ShiftX, ShiftY, Type, Color, Rotation, NextType, NextColor
    ShiftX = x
    ShiftY = y
    Type = NextType
    Color = NextColor
    NextType = random.randint(0, len(Figures) - 1)
    NextColor = random.randint(1, len(Colors) - 1)
    Rotation = 0

def intersects(image):
    intersection = False
    # code smell - what is 4? Magic number
    for i in range(4):
        for j in range(4):
            if i * 4 + j in image:
                # out of bounds
                # code smell - confusing, why Y is related i and X is related j?
                if i + ShiftY > Height - 1 or \
                   j + ShiftX > Width - 1 or \
                   j + ShiftX < 0 or \
                   Field[i + ShiftY][j + ShiftX] > 0:
                       intersection = True
    return intersection


def landing_y(image):
    y = ShiftY
    cells = [divmod(position, 4) for position in image]
    while all(row + y + 1 < Height and Field[row + y + 1][column + ShiftX] == 0
              for row, column in cells):
        y += 1
    return y


def use_power_up(key):
    global PowerUpReadyAt, PowerUpFlash
    if Game.score < PowerUpReadyAt:
        return

    image = Figures[Type][Rotation]
    row, column = divmod(max(image), 4)
    row += landing_y(image)
    column += ShiftX

    if key == pygame.K_1:
        cells = [(y, x)
                 for y in range(max(0, row - 1), min(Height, row + 2))
                 for x in range(max(0, column - 1), min(Width, column + 2))]
        color = (255, 160, 60)
    else:
        cells = [(y, column) for y in range(Height)]
        color = (70, 220, 255)

    if not any(Field[y][x] for y, x in cells):
        return
    for y, x in cells:
        Field[y][x] = 0
    PowerUpReadyAt = Game.score + POWER_UP_POINTS
    PowerUpFlash = (pygame.time.get_ticks() + 350, cells, color)

def break_lines():
    global Field
    # CHANGED: Remove full rows and add empty ones at the top.
    # This also clears the top row correctly without copying filled rows.
    remaining_rows = [row for row in Field if 0 in row]
    cleared = Height - len(remaining_rows)
    Field = [[0] * Width for _ in range(cleared)] + remaining_rows

    # Score, lines and level are updated inside GameState.
    # It also switches the state to "won" after the last level.
    Game.add_cleared_lines(cleared)

    if cleared > 0:
        play_sound(ClearSound)

def freeze(image):
    # code smell - can you guess what it does? why there is no comments on what it does, how, and why?
    global Field
    for i in range(4):
        for j in range(4):
            if i * 4 + j in image:
                Field[i + ShiftY][j + ShiftX] = Color
    break_lines()
    if Game.state == "won": # ADDED: Do not spawn another piece after winning.
        return
    make_figure(3, 0) 
    if intersects(Figures[Type][Rotation]):
        Game.set_state("gameover")

def go_space():
    global ShiftY
    while not intersects(Figures[Type][Rotation]):
        ShiftY += 1
    ShiftY -= 1
    freeze(Figures[Type][Rotation])

def go_down():
    global ShiftY
    ShiftY += 1
    if intersects(Figures[Type][Rotation]):
        ShiftY -= 1 
        freeze(Figures[Type][Rotation])

def go_side(dx):
    global ShiftX
    old_x = ShiftX
    ShiftX += dx
    if intersects(Figures[Type][Rotation]):
        ShiftX = old_x

def rotate():
    global Rotation
    def rotate_figure():
        global Rotation
        Rotation = (Rotation + 1) % len(Figures[Type])
        
    old_rotation = Rotation
    rotate_figure()
    if intersects(Figures[Type][Rotation]):
        Rotation = old_rotation
        
def init_board():
    for i in range(Height):
        new_line = [0] * Width # polymorphism using * 
        Field.append(new_line)

def draw_board(screen, x, y, zoom):
    screen.fill(BLACK)

    for i in range(Height):
        for j in range(Width):
            pygame.draw.rect(screen, GRAY, [x + zoom * j, y + zoom * i, zoom, zoom], 1)
            if Field[i][j] > 0:
                pygame.draw.rect(screen, Colors[Field[i][j]],
                                 [x + zoom * j + 1, y + zoom * i + 1, zoom - 2, zoom - 1])

    board_width = Width * zoom
    board_height = Height * zoom
    segments = 12
    for i in range(segments):
        color = RAINBOW[i % len(RAINBOW)]
        left = x + board_width * i // segments
        right = x + board_width * (i + 1) // segments
        top = y + board_height * i // segments
        bottom = y + board_height * (i + 1) // segments
        pygame.draw.line(screen, color, (left, y - 3), (right, y - 3), 4)
        pygame.draw.line(screen, color, (left, y + board_height + 3), (right, y + board_height + 3), 4)
        pygame.draw.line(screen, color, (x - 3, top), (x - 3, bottom), 4)
        pygame.draw.line(screen, color, (x + board_width + 3, top), (x + board_width + 3, bottom), 4)

def draw_figure(screen, image, x, y, shift_x, shift_y, zoom, color):
    for i in range(4):
        for j in range(4):
            p = i * 4 + j
            if p in image:
                pygame.draw.rect(screen, Colors[color],
                                 [x + zoom * (j + shift_x) + 1,
                                  y + zoom * (i + shift_y) + 1,
                                  zoom - 2, zoom - 2])


def draw_ghost(screen, image):
    y = landing_y(image)
    if y == ShiftY:
        return
    for position in image:
        row, column = divmod(position, 4)
        pygame.draw.rect(screen, (195, 205, 220),
                         (StartX + (column + ShiftX) * Tzoom + 4,
                          StartY + (row + y) * Tzoom + 4,
                          Tzoom - 8, Tzoom - 8), 2)


def draw_power_ups(screen, font):
    points_left = PowerUpReadyAt - Game.score
    status = f"Power-ups: {points_left} pts to charge" if points_left > 0 else "Power-ups: Ready!"
    screen.blit(font.render(status, True, WHITE), (350, 480))
    screen.blit(font.render("1: Explosion    2: Laser", True, WHITE), (350, 505))
    screen.blit(font.render("Aim with the ghost's lowest right block", True, WHITE), (350, 530))

    ends_at, cells, color = PowerUpFlash
    if pygame.time.get_ticks() < ends_at:
        for row, column in cells:
            pygame.draw.rect(screen, color,
                             (StartX + column * Tzoom + 2, StartY + row * Tzoom + 2,
                              Tzoom - 4, Tzoom - 4), 3)

def draw_next_piece(screen, image, color, left, top, zoom):
    rows = [position // 4 for position in image]
    columns = [position % 4 for position in image]
    min_row, max_row = min(rows), max(rows)
    min_column, max_column = min(columns), max(columns)
    piece_width = (max_column - min_column + 1) * zoom
    piece_height = (max_row - min_row + 1) * zoom
    padding = 10
    box_width = piece_width + padding * 2
    box_height = piece_height + padding * 2
    box = pygame.Rect(left, top, box_width, box_height)
    pygame.draw.rect(screen, GRAY, box, 2)

    figure_x = box.x + padding - min_column * zoom
    figure_y = box.y + padding - min_row * zoom
    draw_figure(screen, image, figure_x, figure_y, 0, 0, zoom, color)

def draw_3d_text(screen, text, font, color, shadow_color, center, depth=4):
    # Draw the text a few times, each one moved down-right,
    # so the letters look thick like 3D.
    for step in range(depth, 0, -1):
        layer = font.render(text, True, shadow_color)
        screen.blit(layer, layer.get_rect(center=(center[0] + step, center[1] + step)))
    face = font.render(text, True, color)
    screen.blit(face, face.get_rect(center=center))

def draw_3d_panel(screen, rect, border_color):
    # Dark shadow under the panel so it looks raised off the screen.
    pygame.draw.rect(screen, (8, 8, 8), rect.move(6, 6), border_radius=12)
    # Fill: lighter at the top, darker at the bottom.
    panel = pygame.Surface(rect.size, pygame.SRCALPHA)
    for i in range(rect.height):
        shade = 70 - 45 * i // rect.height
        pygame.draw.line(panel, (shade, shade, shade + 12, 255), (0, i), (rect.width, i))
    # Cut the corners round.
    corners = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.rect(corners, (255, 255, 255, 255), corners.get_rect(), border_radius=12)
    panel.blit(corners, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    screen.blit(panel, rect)
    # Light line on top (like light hitting the edge) and a colored border.
    pygame.draw.line(screen, (150, 150, 160), (rect.left + 12, rect.top + 2), (rect.right - 12, rect.top + 2), 2)
    pygame.draw.rect(screen, border_color, rect, 3, border_radius=12)

def draw_trophy(screen, center):
    x, y = center
    pygame.draw.polygon(screen, GOLD, [(x - 13, y - 14), (x + 13, y - 14), (x + 8, y + 2), (x - 8, y + 2)])
    pygame.draw.circle(screen, GOLD, (x - 13, y - 8), 6, 3)
    pygame.draw.circle(screen, GOLD, (x + 13, y - 8), 6, 3)
    pygame.draw.rect(screen, GOLD, (x - 3, y + 2, 6, 7))
    pygame.draw.rect(screen, DARK_GOLD, (x - 11, y + 9, 22, 6), border_radius=2)
    pygame.draw.line(screen, (255, 240, 180), (x - 8, y - 11), (x - 5, y - 3), 2)

def draw_best_card(screen, font, center_x, top, best):
    # Small raised card on the start menu that shows the best score.
    card = pygame.Rect(center_x - 120, top, 240, 64)
    draw_3d_panel(screen, card, GOLD)
    draw_trophy(screen, (card.left + 38, card.centery))
    draw_3d_text(screen, f"BEST  {best}", font, GOLD, DARK_GOLD,
                 (card.centerx + 20, card.centery), depth=3)

def draw_end_screen(screen, title_font, font, help_font, best, new_best):
    # Raised 3D card on top of the board for "You Win!" or "Game Over".
    center_x = StartX + Width * Tzoom // 2
    center_y = StartY + Height * Tzoom // 2
    card = pygame.Rect(0, 0, 236, 220)
    card.center = (center_x, center_y)
    won = Game.state == "won"
    draw_3d_panel(screen, card, GOLD if won else (200, 60, 60))

    if won:
        draw_3d_text(screen, "You Win!", title_font, GOLD, DARK_GOLD, (center_x, card.top + 38))
    else:
        draw_3d_text(screen, "Game Over", title_font, (255, 90, 90), (90, 20, 20), (center_x, card.top + 38))

    score_text = font.render(f"Score: {Game.score}", True, WHITE)
    screen.blit(score_text, score_text.get_rect(center=(center_x, card.top + 86)))
    best_text = font.render(f"Best: {best}", True, GOLD)
    screen.blit(best_text, best_text.get_rect(center=(center_x, card.top + 116)))

    if new_best:
        # Gold text that softly pulses brighter and darker.
        glow = (math.sin(pygame.time.get_ticks() / 150) + 1) / 2
        pulse = (255, int(170 + 70 * glow), int(40 + 80 * glow))
        draw_trophy(screen, (card.left + 42, card.top + 152))
        draw_3d_text(screen, "NEW BEST!", font, pulse, DARK_GOLD,
                     (center_x + 14, card.top + 152), depth=3)

    prompt = help_font.render("R: restart    Esc / Q: quit", True, (200, 200, 200))
    screen.blit(prompt, prompt.get_rect(center=(center_x, card.bottom - 24)))

def draw_menu_button(screen, rect, label, font, hovered):
    fill = (65, 65, 65) if hovered else (35, 35, 35)
    border = RAINBOW[1] if hovered else WHITE
    pygame.draw.rect(screen, fill, rect, border_radius=8)
    pygame.draw.rect(screen, border, rect, 2, border_radius=8)
    text = font.render(label, True, WHITE)
    screen.blit(text, text.get_rect(center=rect.center))
            
def initialize(height, width):
    global Height, Width, Field, NextType, NextColor
    global PowerUpReadyAt, PowerUpFlash
    PowerUpReadyAt = POWER_UP_POINTS
    PowerUpFlash = (0, (), WHITE)
    Height = height
    Width = width
    Field = []
    # Reset state, score, lines and level when starting or restarting.
    Game.reset()
    NextType = random.randint(0, len(Figures) - 1)
    NextColor = random.randint(1, len(Colors) - 1)
    # code smell - why another initializion in the initalize() function?
    init_board()

def main(high_score=None):
    # The high score is passed in (dependency injection), so tests can give
    # their own. When the game runs normally, it uses the real file.
    if high_score is None:
        high_score = HighScore(HIGH_SCORE_FILE)
    score_saved = False
    new_best = False

    # Pygame related init
    pygame.init()
    screen = pygame.display.set_mode(size)
    pygame.display.set_caption("Tetris")
    clock = pygame.time.Clock()

    # CHANGED: Use milliseconds so controls and falling do not depend on FPS.
    fps = 60
    fall_timer = 0
    move_timer = 0
    font = pygame.font.SysFont('Calibri', 23, True, False)
    help_font = pygame.font.SysFont('Calibri', 20)
    title_font = pygame.font.SysFont('Calibri', 58, True)
    button_font = pygame.font.SysFont('Calibri', 30, True)
    end_title_font = pygame.font.SysFont('Calibri', 40, True)

    center_x = size[0] // 2
    start_button = pygame.Rect(center_x - 120, 330, 240, 58)
    settings_button = pygame.Rect(center_x - 120, 410, 240, 58)
    sound_button = pygame.Rect(center_x - 150, 300, 300, 58)
    back_button = pygame.Rect(center_x - 120, 390, 240, 58)

    initialize(20, 10)
    make_figure(3, 0)
    # The game opens on the start menu. Restart (R) goes straight to play.
    Game.set_state("menu")
    done = False
    while not done:
        elapsed = clock.tick(fps)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                done = True
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if Game.state == "menu":
                    if start_button.collidepoint(event.pos):
                        Game.set_state("start")
                        fall_timer = 0
                        move_timer = 0
                    elif settings_button.collidepoint(event.pos):
                        Game.set_state("settings")
                elif Game.state == "settings":
                    if sound_button.collidepoint(event.pos) and SoundReady:
                        Game.toggle_sound()
                    elif back_button.collidepoint(event.pos):
                        Game.set_state("menu")
            if event.type == pygame.KEYDOWN:
                if Game.state == "settings" and event.key == pygame.K_ESCAPE:
                    Game.set_state("menu")
                elif event.key in (pygame.K_ESCAPE, pygame.K_q):
                    done = True
                elif Game.state == "menu" and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    Game.set_state("start")
                    fall_timer = 0
                    move_timer = 0
                elif event.key == pygame.K_r and Game.state in ("gameover", "won", "paused"):
                    initialize(20, 10)
                    make_figure(3, 0)
                    fall_timer = 0
                    move_timer = 0
                    score_saved = False
                    new_best = False
                elif event.key == pygame.K_p and Game.state in ("start", "paused"):
                    Game.toggle_pause()
                    play_sound(PauseSound)
                elif event.key == pygame.K_m and SoundReady:
                    Game.toggle_sound()
                elif Game.state == "start":
                    if event.key in (pygame.K_1, pygame.K_2):
                        use_power_up(event.key)
                    if event.key == pygame.K_UP:
                        rotate()
                    if event.key == pygame.K_LEFT:
                        go_side(-1)
                        move_timer = 180
                    if event.key == pygame.K_RIGHT:
                        go_side(1)
                        move_timer = 180
                    if event.key == pygame.K_SPACE:
                        go_space()
                        fall_timer = 0
        if done:
            break

        # When the game ends, check the high score one time.
        if Game.state in ("gameover", "won") and not score_saved:
            new_best = high_score.submit(Game.score)
            score_saved = True

        if Game.state in ("menu", "settings"):
            screen.fill(BLACK)
            title = title_font.render(
                "Tetris, the GAME" if Game.state == "menu" else "Settings",
                True,
                WHITE,
            )
            screen.blit(title, title.get_rect(center=(center_x, 190)))
            for index, color in enumerate(RAINBOW):
                left = center_x - 170 + index * 340 // len(RAINBOW)
                right = center_x - 170 + (index + 1) * 340 // len(RAINBOW)
                pygame.draw.line(screen, color, (left, 245), (right, 245), 5)

            mouse_position = pygame.mouse.get_pos()
            if Game.state == "menu":
                draw_menu_button(screen, start_button, "Start", button_font,
                                 start_button.collidepoint(mouse_position))
                draw_menu_button(screen, settings_button, "Settings", button_font,
                                 settings_button.collidepoint(mouse_position))
                draw_best_card(screen, button_font, center_x, 500, high_score.best)
            else:
                sound_label = (
                    "Sound: ON" if Game.sound_on else "Sound: OFF"
                ) if SoundReady else "Sound: unavailable"
                draw_menu_button(screen, sound_button, sound_label, button_font,
                                 SoundReady and sound_button.collidepoint(mouse_position))
                draw_menu_button(screen, back_button, "Back", button_font,
                                 back_button.collidepoint(mouse_position))

            pygame.display.flip()
            continue

        if Game.state == "start":
            # Added: Hold left/ right to repeat, with a short initial delay.
            # Rotation and hard drop still happen only once per key press.
            keys = pygame.key.get_pressed()
            move_timer -= elapsed
            direction = int(keys[pygame.K_RIGHT]) - int(keys[pygame.K_LEFT])
            if direction and move_timer <= 0:
                go_side(direction)
                move_timer = 90

            # CHANGED: Hold down for controlled soft drop; levels get faster.
            fall_timer += elapsed
            fall_delay = 60 if keys[pygame.K_DOWN] else FALL_TIMES[Game.level - 1]
            if fall_timer >= fall_delay:
                go_down()
                fall_timer = 0

        draw_board(screen = screen, x = StartX, y = StartY, zoom = Tzoom)
        
        if Game.state == "start":
            draw_ghost(screen, Figures[Type][Rotation])
            draw_figure(screen = screen, image = Figures[Type][Rotation], x = StartX, y = StartY, shift_x = ShiftX, shift_y = ShiftY, zoom = Tzoom, color = Color)

        # Show the score above the board and keep controls in a side panel.
        text = font.render(f"Score: {Game.score}    Level: {Game.level}/{MAX_LEVEL}", True, WHITE)
        screen.blit(text, [15, 5])
        target = Game.level * LINES_PER_LEVEL
        text = help_font.render(f"Lines: {Game.lines}/{target} - Clear {LINES_PER_LEVEL} per level", True, WHITE)
        screen.blit(text, [15, 32])
        draw_next_piece(screen, Figures[NextType][0], NextColor, 322, 55, 20)
        controls_rect = pygame.Rect(350, 165, 240, 296)
        pygame.draw.rect(screen, GRAY, controls_rect, 2)
        screen.blit(font.render("CONTROLS", True, WHITE), [375, 190])
        instructions = (
            "Hold Left / Right: Move",
            "Up: Rotate",
            "P: Pause / resume",
            "Hold Down: Soft drop",
            "Space: Drop instantly",
            "Esc / Q: Quit",
            "Clear 15 lines to win!",
        )
        for i, instruction in enumerate(instructions):
            screen.blit(help_font.render(instruction, True, WHITE), [375, 235 + i * 31])

        draw_power_ups(screen, help_font)

        # CHANGED: Both endings stop play and offer a simple restart.
        if Game.state == "paused":
            title = font.render("Paused", True, WHITE)
            prompt = help_font.render("P: resume  R: restart  Esc/Q: quit", True, WHITE)
            title_rect = title.get_rect(center=(StartX + Width * Tzoom // 2, StartY + Height * Tzoom // 2 - 20))
            prompt_rect = prompt.get_rect(center=(StartX + Width * Tzoom // 2, StartY + Height * Tzoom // 2 + 20))
            screen.blit(title, title_rect)
            screen.blit(prompt, prompt_rect)
        elif Game.state != "start":
            draw_end_screen(screen, end_title_font, font, help_font, high_score.best, new_best)

        # refresh the screen
        pygame.display.flip()

    pygame.quit()

if __name__ == "__main__":
    main()