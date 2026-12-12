
import pygame
import random
import math

pygame.init()

# Screen setup
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Wild Hunter - Forest Adventure")
clock = pygame.time.Clock()

font = pygame.font.SysFont("Arial", 28)
big_font = pygame.font.SysFont("Arial", 65)

# Colours
BG = (105, 160, 95)
DARK_GREEN = (25, 90, 40)
GREEN = (40, 150, 65)
WHITE = (255, 255, 255)
GOLD = (255, 215, 0)
RED = (230, 50, 50)
BROWN = (130, 80, 40)
BLACK = (0, 0, 0)

PLAYER_SPEED = 5
CAMERA_RANGE = 110
GAME_TIME = 60

def reset_game():
    global player, animals, score, lives, game_time
    global spawn_timer, hit_timer

    player = pygame.Rect(375, 480, 50, 50)
    animals = []
    score = 0
    lives = 3
    game_time = GAME_TIME
    spawn_timer = 0
    hit_timer = 0

# Draw text
def draw_text(text, font_type, color, x, y):
    image = font_type.render(text, True, color)
    screen.blit(image, image.get_rect(center=(x, y)))

# Forest background
def draw_forest():
    screen.fill(BG)

    for x in range(30, WIDTH, 100):
        pygame.draw.rect(screen, BROWN, (x, 40, 18, 100))
        pygame.draw.circle(screen, DARK_GREEN, (x + 9, 35), 42)
        pygame.draw.circle(screen, GREEN, (x - 10, 55), 25)

    for x in range(50, WIDTH, 150):
        pygame.draw.circle(screen, DARK_GREEN, (x, 550), 28)

# Draw player
def draw_player():
    pygame.draw.rect(screen, DARK_GREEN, player, border_radius=10)
    pygame.draw.circle(screen, (255, 220, 170),
                       (player.centerx, player.y + 12), 12)
    pygame.draw.rect(screen, WHITE,
                     (player.x + 14, player.y + 30, 22, 10),
                     border_radius=3)

# Create animals
def create_animal():
    x = random.randint(60, WIDTH - 60)
    y = random.randint(160, HEIGHT - 100)

    animals.append({
        "rect": pygame.Rect(x, y, 40, 40),
        "speed_x": random.choice([-2, -1, 1, 2]),
        "speed_y": random.choice([-1, 1]),
        "color": random.choice([
            BROWN, (210, 160, 90), (120, 100, 80)
        ])
    })

# Draw animal
def draw_animal(animal):
    rect = animal["rect"]
    color = animal["color"]

    pygame.draw.circle(screen, color, rect.center, 18)
    pygame.draw.circle(
        screen, color,
        (rect.centerx, rect.centery - 15), 12
    )
    pygame.draw.circle(
        screen, BLACK,
        (rect.centerx - 4, rect.centery - 17), 2
    )
    pygame.draw.circle(
        screen, BLACK,
        (rect.centerx + 4, rect.centery - 17), 2
    )
    pygame.draw.circle(
        screen, (255, 180, 180),
        (rect.centerx, rect.centery - 10), 4
    )

# Capture animal with camera
def capture_animal():
    global score

    nearest = None
    nearest_distance = CAMERA_RANGE

    for animal in animals:
        distance = math.hypot(
            player.centerx - animal["rect"].centerx,
            player.centery - animal["rect"].centery
        )

        if distance < nearest_distance:
            nearest = animal
            nearest_distance = distance

    if nearest:
        animals.remove(nearest)
        score += 10
        return True

    return False

# Draw forest decorations
def draw_rocks():
    rocks = [
        (150, 300), (650, 380), (400, 200)
    ]

    for x, y in rocks:
        pygame.draw.ellipse(
            screen, (100, 100, 100),
            (x, y, 45, 25)
        )

# Start game
reset_game()
state = "start"
running = True

while running:

    dt = clock.tick(60) / 1000

    # EVENTS
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_SPACE:

                if state in ("start", "game_over"):
                    reset_game()
                    state = "playing"

                elif state == "playing":
                    captured = capture_animal()

            if event.key == pygame.K_ESCAPE:
                running = False

    # UPDATE
    if state == "playing":

        game_time -= dt
        spawn_timer += dt
        hit_timer -= dt

        level = score // 50 + 1

        # Player movement
        keys = pygame.key.get_pressed()

        if keys[pygame.K_LEFT]:
            player.x -= PLAYER_SPEED

        if keys[pygame.K_RIGHT]:
            player.x += PLAYER_SPEED

        if keys[pygame.K_UP]:
            player.y -= PLAYER_SPEED

        if keys[pygame.K_DOWN]:
            player.y += PLAYER_SPEED

        player.clamp_ip(screen.get_rect())

        # Spawn animals
        spawn_delay = max(0.5, 1.5 - level * 0.1)

        if spawn_timer >= spawn_delay and len(animals) < 8:
            create_animal()
            spawn_timer = 0

        # Move animals
        for animal in animals:
            rect = animal["rect"]

            rect.x += animal["speed_x"] * level
            rect.y += animal["speed_y"] * level

            if rect.left < 0 or rect.right > WIDTH:
                animal["speed_x"] *= -1

            if rect.top < 120 or rect.bottom > HEIGHT:
                animal["speed_y"] *= -1

        # Rocks and collision
        rocks = [
            pygame.Rect(150, 300, 45, 25),
            pygame.Rect(650, 380, 45, 25),
            pygame.Rect(400, 200, 45, 25)
        ]

        if hit_timer <= 0:
            if any(player.colliderect(rock) for rock in rocks):
                lives -= 1
                hit_timer = 1.5
                player.x = 375
                player.y = 480

        # Game over
        if lives <= 0 or game_time <= 0:
            state = "game_over"

    # DRAW
    draw_forest()

    if state == "start":

        draw_text("WILD HUNTER", big_font, GOLD, 400, 200)
        draw_text("FOREST ADVENTURE", font, WHITE, 400, 270)
        draw_text("Arrow Keys - Move Player", font, WHITE, 400, 340)
        draw_text("SPACE - Capture Animals", font, WHITE, 400, 385)
        draw_text("Avoid the rocks!", font, WHITE, 400, 430)
        draw_text("Press SPACE to Start", font, GOLD, 400, 500)

    elif state == "playing":

        draw_rocks()

        # Animals
        for animal in animals:
            draw_animal(animal)

        # Player
        draw_player()

        # Camera range indicator
        pygame.draw.circle(
            screen, (220, 255, 220),
            player.center, CAMERA_RANGE, 1
        )

        # HUD
        level = score // 50 + 1

        screen.blit(
            font.render(f"Score: {score}", True, WHITE),
            (15, 10)
        )

        screen.blit(
            font.render(f"Lives: {lives}", True, WHITE),
            (15, 45)
        )

        screen.blit(
            font.render(f"Level: {level}", True, GOLD),
            (15, 80)
        )

        screen.blit(
            font.render(f"Time: {max(0, int(game_time))}", True, WHITE),
            (650, 10)
        )

        screen.blit(
            font.render("SPACE: Take Photo", True, WHITE),
            (290, 560)
        )

    elif state == "game_over":

        draw_text("GAME OVER", big_font, RED, 400, 220)
        draw_text(f"Final Score: {score}", font, WHITE, 400, 310)
        draw_text("Thanks for playing!", font, GOLD, 400, 370)
        draw_text("Press SPACE to Restart", font, WHITE, 400, 440)
        draw_text("ESC to Exit", font, WHITE, 400, 490)

    pygame.display.flip()

pygame.quit()
