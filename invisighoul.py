from board import boards
import pygame
import sys
import random
import math

pygame.init()

WIDTH = 600
HEIGHT = 650
screen = pygame.display.set_mode([WIDTH, HEIGHT])
timer = pygame.time.Clock()
fps = 60
font = pygame.font.Font('freesansbold.ttf', 20)
level = boards
color = 'brown'
PI = math.pi
player_images = []
for i in range(1, 5):
    player_images.append(pygame.transform.scale(pygame.image.load(f'assets/player_images/{i}.png'), (30, 30)))
enemy_img = pygame.transform.scale(pygame.image.load(f'assets/enemy_images/enemy.png'), (30, 30))
visible_img = pygame.transform.scale(pygame.image.load(f'assets/enemy_images/visible.png'), (30, 30))
player_x = 295
player_y = 426
direction = 0
enemy_x = 295
enemy_y = 210
enemy_direction = 0
counter = 0
# right, left, up, down
turns_allowed = [False, False, False, False]
direction_command = 0
player_speed = 2
score = 0
targets = [(player_x, player_y)]
visible = True
moving = False
enemy_speed = 0.2
startup_counter = 0
visible_counter = 660
lives = 3

class Enemy:
    def __init__(self, x_coord, y_coord, target, speed, img, direct):
        self.x_pos = x_coord
        self.y_pos = y_coord
        self.center_x = self.x_pos + 15
        self.center_y = self.y_pos + 15
        self.target = target
        self.speed = speed
        self.img = img
        self.direct = direct
        self.turns = self.check_collisions()
        self.rect = self.draw()

    def draw(self):
        if (not visible):
            screen.blit(self.img, (self.x_pos, self.y_pos))
        else:
            screen.blit(visible_img, (self.x_pos, self.y_pos))
        enemy_rect = pygame.rect.Rect((self.center_x - 15, self.center_y - 15), (30, 30))
        return enemy_rect

    def check_collisions(self):
        self.turns = [False, False, False, False]
        return self.turns

def draw_misc():
    score_text = font.render(f'Score: {score}', True, 'white')
    screen.blit(score_text, (10, 620))
    for i in range(lives):
        screen.blit(pygame.transform.scale(player_images[0], (30, 30)), (400 + i * 40, 615))

def check_collisions(scor):
    num1 = (HEIGHT - 50) // 32
    num2 = WIDTH // 30
    row = center_y // num1
    col = center_x // num2
    if 0 <= row < len(level) and 0 <= col < len(level[row]):
        if level[row][col] == 2:
            level[row][col] = 1
            scor += 1
    return scor

def spawn_collectible():
    available = []
    for row in range(len(level)):
        for col in range(len(level[row])):
            if level[row][col] == 1:
                available.append((row, col))
    if not available:
        return
    row, col = random.choice(available)
    level[row][col] = 2

def draw_board():
    num1 = ((HEIGHT - 50) // 32)
    num2 = (WIDTH // 30)
    for i in range(len(level)):
        for j in range(len(level[i])):
            if level[i][j] == 2:
                pygame.draw.circle(screen, 'white', (j * num2 + (0.5 * num2), i * num1 + (0.5 * num1)), 4)
            if level[i][j] == 3:
                pygame.draw.line(screen, color, (j * num2 + (0.5 * num2), i * num1),
                                 (j * num2 + (0.5 * num2), i * num1 + num1), 3)
            if level[i][j] == 4 or level[i][j] == 9:
                pygame.draw.line(screen, color, (j * num2, i * num1 + (0.5 * num1)),
                                 (j * num2 + num2, i * num1 + (0.5 * num1)), 3)
            if level[i][j] == 5:
                pygame.draw.arc(screen, color, [(j * num2 - (num2 * 0.4)) - 2, (i * num1 + (0.5 * num1)), num2, num1],
                                0, PI / 2, 3)
            if level[i][j] == 6:
                pygame.draw.arc(screen, color,
                                [(j * num2 + (num2 * 0.5)), (i * num1 + (0.5 * num1)), num2, num1], PI / 2, PI, 3)
            if level[i][j] == 7:
                pygame.draw.arc(screen, color, [(j * num2 + (num2 * 0.5)), (i * num1 - (0.4 * num1)), num2, num1], PI,
                                3 * PI / 2, 3)
            if level[i][j] == 8:
                pygame.draw.arc(screen, color,
                                [(j * num2 - (num2 * 0.4)) - 2, (i * num1 - (0.4 * num1)), num2, num1], 3 * PI / 2,
                                2 * PI, 3)

def draw_player():
    # 0 = right, 1 = left, 2 = up, 3 = down
    if direction == 0:
        screen.blit(player_images[counter // 5], (player_x, player_y))
    elif direction == 1:
        screen.blit(pygame.transform.flip(player_images[counter // 5], True, False), (player_x, player_y))
    elif direction == 2:
        screen.blit(pygame.transform.rotate(player_images[counter // 5], 90), (player_x, player_y))
    elif direction == 3:
        screen.blit(pygame.transform.rotate(player_images[counter // 5], 270), (player_x, player_y))

def check_position(centerx, centery):
    turns = [False, False, False, False]
    num1 = (HEIGHT - 50) // 32
    num2 = (WIDTH // 30)
    num3 = 15
    # check collision based on center x and y of player +/- fudge factor to match visuals
    if centerx // num2 < len(level[0]) - 1:
        if direction == 0:
            if level[centery // num1][(centerx - num3) // num2] < 3:
                turns[1] = True
        if direction == 1:
            if level[centery // num1][(centerx + num3) // num2] < 3:
                turns[0] = True
        if direction == 2:
            if level[(centery + num3) // num1][centerx // num2] < 3:
                turns[3] = True
        if direction == 3:
            if level[(centery - num3) // num1][centerx // num2] < 3:
                turns[2] = True

        if direction == 2 or direction == 3:
            if 4 <= centerx % num2 <= 16:
                if level[(centery + num3) // num1][centerx // num2] < 3:
                    turns[3] = True
                if level[(centery - num3) // num1][centerx // num2] < 3:
                    turns[2] = True
            if 3 <= centery % num1 <= 15:
                if level[centery // num1][(centerx - num2) // num2] < 3:
                    turns[1] = True
                if level[centery // num1][(centerx + num2) // num2] < 3:
                    turns[0] = True
        if direction == 0 or direction == 1:
            if 4 <= centerx % num2 <= 16:
                if level[(centery + num1) // num1][centerx // num2] < 3:
                    turns[3] = True
                if level[(centery - num1) // num1][centerx // num2] < 3:
                    turns[2] = True
            if 3 <= centery % num1 <= 15:
                if level[centery // num1][(centerx - num3) // num2] < 3:
                    turns[1] = True
                if level[centery // num1][(centerx + num3) // num2] < 3:
                    turns[0] = True
    else:
        turns[0] = True
        turns[1] = True
    return turns

def move_player(play_x, play_y):
    # right, left, up, down
    if direction == 0 and turns_allowed[0]:
        play_x += player_speed
    elif direction == 1 and turns_allowed[1]:
        play_x -= player_speed
    if direction == 2 and turns_allowed[2]:
        play_y -= player_speed
    elif direction == 3 and turns_allowed[3]:
        play_y += player_speed
    return play_x, play_y

spawn_collectible()
run = True
while run:
    timer.tick(fps)
    if counter < 19:
        counter += 1
    else:
        counter = 0
    if startup_counter < 180:
        moving = False
        startup_counter += 1
    else:
        moving = True
        visible_counter += 1
    if visible_counter <= 600:
        visible = False
    elif visible_counter <= 660:
        visible = True
    else:
        visible_counter = 0
        visible = False
    screen.fill('black')
    draw_board()
    draw_player()
    enemy = Enemy(enemy_x, enemy_y, targets[0], enemy_speed, enemy_img, enemy_direction)
    draw_misc()
    pygame.draw.rect(screen, 'red', (player_x, player_y, 30, 30), 1)
    center_x = player_x + 15
    center_y = player_y + 15
    pygame.draw.circle(screen, 'white', (center_x, center_y), 2)
    turns_allowed = check_position(center_x, center_y)
    if moving:
        player_x, player_y = move_player(player_x, player_y)
    old_score = score
    score = check_collisions(score)

    if score > old_score:
        spawn_collectible()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RIGHT:
                direction_command = 0
            if event.key == pygame.K_LEFT:
                direction_command = 1
            if event.key == pygame.K_UP:
                direction_command = 2
            if event.key == pygame.K_DOWN:
                direction_command = 3
        if event.type == pygame.KEYUP:
            if event.key == pygame.K_RIGHT and direction_command == 0:
                direction_command = direction
            if event.key == pygame.K_LEFT and direction_command == 1:
                direction_command = direction
            if event.key == pygame.K_UP and direction_command == 2:
                direction_command = direction
            if event.key == pygame.K_DOWN and direction_command == 3:
                direction_command = direction

    for i in range(4):
        if direction_command == i and turns_allowed[i]:
            direction = i
            # snap to center of the tile
            if i == 0 or i == 1:  
                player_y = (center_y // 18) * 18 - 6
            else:                 
                player_x = (center_x // 20) * 20 - 5

    if player_x > WIDTH:
        player_x = -47
    elif player_x < -50:
        player_x = WIDTH-3

    pygame.display.flip()
pygame.quit()