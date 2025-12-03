import pygame
import random
import sys
import math

# Initialize pygame
pygame.init()
pygame.mixer.init()

# Load collision sound and background music
collision_sound = pygame.mixer.Sound('collision.wav')
respawn_sound = pygame.mixer.Sound('respawn.wav')
player_death = pygame.mixer.Sound('PlayerHit.wav')
pygame.mixer.music.load("background.mp3")  # Your music file
pygame.mixer.music.set_volume(0.5)
pygame.mixer.music.play(-1)  # Loop indefinitely

# Screen settings
WIDTH, HEIGHT = 1000, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Bullet Hell Bouncing")

clock = pygame.time.Clock()
font = pygame.font.Font(None, 36)

# Player settings
player_size = 10
player_speed = 5

# Game state variables
blocks = []
score = 0
next_block_size = 10
spawn_delay = 1000
min_spawn_delay = 200
last_spawn_time = pygame.time.get_ticks()
current_collisions = set()

player_x = WIDTH // 2 - player_size // 2
player_y = HEIGHT // 2 - player_size // 2

# --- Functions --- #

def spawn_block():
    global next_block_size, score
    side = random.randint(0, 3)
    if side == 0:  # top
        x = random.randint(0, WIDTH - next_block_size)
        y = -next_block_size
        dx = 0
        dy = 1
    elif side == 1:  # bottom
        x = random.randint(0, WIDTH - next_block_size)
        y = HEIGHT
        dx = 0
        dy = -1
    elif side == 2:  # left
        x = -next_block_size
        y = random.randint(0, HEIGHT - next_block_size)
        dx = 1
        dy = 0
    else:  # right
        x = WIDTH
        y = random.randint(0, HEIGHT - next_block_size)
        dx = -1
        dy = 0

    dx += random.uniform(-0.3, 0.3)
    dy += random.uniform(-0.3, 0.3)
    length = math.hypot(dx, dy)
    dx /= length
    dy /= length

    speed = 3 + score * 0.05
    blocks.append([x, y, dx * speed, dy * speed, next_block_size])
    next_block_size += 1

def draw_player():
    pygame.draw.rect(screen, (0, 120, 255), (player_x, player_y, player_size, player_size))

def draw_blocks():
    for b in blocks:
        pygame.draw.rect(screen, (255, 50, 50), (b[0], b[1], b[4], b[4]))

def handle_block_collisions():
    global current_collisions
    new_collisions = set()
    for i in range(len(blocks)):
        for j in range(i+1, len(blocks)):
            b1 = blocks[i]
            b2 = blocks[j]
            x1, y1, vx1, vy1, s1 = b1
            x2, y2, vx2, vy2, s2 = b2
            if x1 < x2 + s2 and x1 + s1 > x2 and y1 < y2 + s2 and y1 + s1 > y2:
                pair = (i, j)
                new_collisions.add(pair)
                if pair not in current_collisions:
                    collision_sound.play()
                # Bounce using normal
                dx = (x2 + s2/2) - (x1 + s1/2)
                dy = (y2 + s2/2) - (y1 + s1/2)
                dist = math.hypot(dx, dy)
                if dist == 0: dist = 0.01
                nx, ny = dx/dist, dy/dist
                v1_dot = b1[2]*nx + b1[3]*ny
                v2_dot = b2[2]*nx + b2[3]*ny
                b1[2] -= 2*v1_dot*nx
                b1[3] -= 2*v1_dot*ny
                b2[2] -= 2*v2_dot*nx
                b2[3] -= 2*v2_dot*ny
                overlap = (s1/2 + s2/2) - dist
                b1[0] -= nx * overlap / 2
                b1[1] -= ny * overlap / 2
                b2[0] += nx * overlap / 2
                b2[1] += ny * overlap / 2
    current_collisions = new_collisions

def game_over_screen():
    waiting = True
    while waiting:
        screen.fill((30,30,30))
        text1 = font.render("Game Over!", True, (255,0,0))
        text2 = font.render(f"Score: {score}", True, (255,255,255))
        text3 = font.render("Press R to Retry or Q to Quit", True, (200,200,200))
        screen.blit(text1, (WIDTH//2 - text1.get_width()//2, HEIGHT//2 - 60))
        screen.blit(text2, (WIDTH//2 - text2.get_width()//2, HEIGHT//2 - 20))
        screen.blit(text3, (WIDTH//2 - text3.get_width()//2, HEIGHT//2 + 20))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r: waiting = False
                if event.key == pygame.K_q: pygame.quit(); sys.exit()

def reset_game():
    respawn_sound.play()
    global blocks, score, next_block_size, spawn_delay, last_spawn_time, player_x, player_y, current_collisions
    blocks = []
    score = 0
    next_block_size = 10
    spawn_delay = 1000
    last_spawn_time = pygame.time.get_ticks()
    player_x = WIDTH//2 - player_size//2
    player_y = HEIGHT//2 - player_size//2
    current_collisions = set()

# --- Main loop --- #
respawn_sound.play()
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT: pygame.quit(); sys.exit()

    keys = pygame.key.get_pressed()
    if keys[pygame.K_LEFT] and player_x>0: player_x -= player_speed
    if keys[pygame.K_RIGHT] and player_x<WIDTH-player_size: player_x += player_speed
    if keys[pygame.K_UP] and player_y>0: player_y -= player_speed
    if keys[pygame.K_DOWN] and player_y<HEIGHT-player_size: player_y += player_speed

    # Spawn blocks
    now = pygame.time.get_ticks()
    if now - last_spawn_time > spawn_delay:
        spawn_block()
        last_spawn_time = now
        spawn_delay = max(min_spawn_delay, spawn_delay-10)

    # Move blocks
    for b in blocks[:]:
        b[0] += b[2]
        b[1] += b[3]
        if b[0] < -b[4]*2 or b[0]>WIDTH+b[4]*2 or b[1]<-b[4]*2 or b[1]>HEIGHT+b[4]*2:
            blocks.remove(b)
            score += 1

    # Handle collisions
    handle_block_collisions()

    # Player collision
    for b in blocks:
        bx, by, _, _, s = b
        if player_x < bx+s and player_x+player_size > bx and player_y<by+s and player_y+player_size>by:
            player_death.play()
            game_over_screen()
            reset_game()

    # Draw everything
    screen.fill((30,30,30))
    draw_player()
    draw_blocks()
    screen.blit(font.render(f"Score: {score}", True, (255,255,255)), (10,10))

    pygame.display.flip()
    clock.tick(60)