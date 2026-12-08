from board import boards
import pygame
import random
import math
import copy
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSET_DIR = os.path.join(BASE_DIR, '..', 'assets')

pygame.init()
pygame.mixer.music.load(os.path.join(ASSET_DIR, 'audio', 'bgm_chase.mp3'))
pygame.mixer.music.set_volume(0.1)
thunder = pygame.mixer.Sound(os.path.join(ASSET_DIR, 'audio', 'sfx_thunder.mp3'))
thunder.set_volume(0.5)
collect = pygame.mixer.Sound(os.path.join(ASSET_DIR, 'audio', 'sfx_collect.mp3'))
collect.set_volume(0.5)

WIDTH = 600
HEIGHT = 650
TILE_WIDTH = WIDTH // 30
TILE_HEIGHT = (HEIGHT - 50) // 32
screen = pygame.display.set_mode([WIDTH, HEIGHT])
timer = pygame.time.Clock()
fps = 60
level = copy.deepcopy(boards)
board_color = 'brown'
PI = math.pi
player_images = []
for i in range(1, 5):
    image_path = os.path.join(ASSET_DIR, 'player_images', f'{i}.png')
    player_images.append(pygame.transform.scale(pygame.image.load(image_path), (30, 30)))
enemy_img = pygame.transform.scale(pygame.image.load(os.path.join(ASSET_DIR, 'enemy_images', 'enemy.png')), (30, 30))
visible_img = pygame.transform.scale(pygame.image.load(os.path.join(ASSET_DIR, 'enemy_images', 'visible.png')), (30, 30))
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
enemy_speed = 0.4
startup_counter = 0
visible_counter = 660
lives = 3
game_started = False
game_over = False
font_path = os.path.join(BASE_DIR, 'freesansbold.ttf')
font = pygame.font.Font(font_path, 20)
title_font = pygame.font.Font(font_path, 50)
message_font = pygame.font.Font(font_path, 25)

def is_walkable(row, col):
    if row < 0 or row >= len(level):
        return False
    if col < 0 or col >= len(level[row]):
        return False
    if level[row][col] < 3:
        return True
    return False

class Enemy:
    def __init__(self, x_coord, y_coord, speed, img, direct):
        self.x_pos = float(x_coord)
        self.y_pos = float(y_coord)
        self.center_x = self.x_pos + 15
        self.center_y = self.y_pos + 15
        self.speed = speed
        self.img = img
        self.direct = direct
        self.target = (0, 0)
        self.last_tile = None
        self.rect = self.draw()

    def draw(self):
        if visible:
            screen.blit(visible_img, (self.x_pos, self.y_pos))
        else:
            screen.blit(self.img, (self.x_pos, self.y_pos))
        enemy_rect = pygame.Rect(self.center_x - 12, self.center_y - 12, 24, 24)
        return enemy_rect

    def get_tile(self, x, y):
        col = round((x - TILE_WIDTH / 2) / TILE_WIDTH)
        row = round((y - TILE_HEIGHT / 2) / TILE_HEIGHT)
        return row, col

    def get_target(self, player_x, player_y, player_direction):
        player_row, player_col = self.get_tile(player_x, player_y)
        tiles_ahead = 4
        if player_direction == 0:
            player_col += tiles_ahead
        elif player_direction == 1:
            player_col -= tiles_ahead
        elif player_direction == 2:
            player_row -= tiles_ahead
        elif player_direction == 3:
            player_row += tiles_ahead
        return player_row, player_col

    def check_position(self):
        turns = [False, False, False, False]
        row, col = self.get_tile(self.center_x, self.center_y)
        if is_walkable(row, col + 1):
            turns[0] = True
        if is_walkable(row, col - 1):
            turns[1] = True
        if is_walkable(row - 1, col):
            turns[2] = True
        if is_walkable(row + 1, col):
            turns[3] = True
        return turns

    def choose_direction(self, player_x, player_y, player_direction):
        self.target = self.get_target(player_x, player_y, player_direction)
        row, col = self.get_tile(self.center_x, self.center_y)
        turns = self.check_position()
        possible_directions = []

        for i in range(4):
            if turns[i]:
                possible_directions.append(i)

        # do not reverse direction unless there is no alternative
        reverse = {0: 1, 1: 0, 2: 3, 3: 2}
        if len(possible_directions) > 1:
            reverse_direction = reverse[self.direct]
            if reverse_direction in possible_directions:
                possible_directions.remove(reverse_direction)
        if not possible_directions:
            return

        target_row, target_col = self.target
        best_direction = None
        best_distance = float("inf")

        for direction in possible_directions:
            row_change = [0, 0, -1, 1][direction]
            col_change = [1, -1, 0, 0][direction]
            next_row = row + row_change
            next_col = col + col_change
            distance = math.sqrt((target_row - next_row) ** 2 + (target_col - next_col) ** 2)
            if distance < best_distance:
                best_distance = distance
                best_direction = direction

        if best_direction is not None:
            self.direct = best_direction

    def move(self, player_x, player_y, player_direction):
        self.center_x = self.x_pos + 15
        self.center_y = self.y_pos + 15
        current_tile = self.get_tile(self.center_x, self.center_y)

        #check whether the enemy is aligned with the tile center
        row, col = current_tile

        tile_center_x = col * TILE_WIDTH + TILE_WIDTH / 2
        tile_center_y = row * TILE_HEIGHT + TILE_HEIGHT / 2

        aligned = (abs(self.center_x - tile_center_x) <= max(self.speed, 0.5) and
        abs(self.center_y - tile_center_y) <= max(self.speed, 0.5)
        )

        # only choose a new direction once upon entering a tile
        if aligned and current_tile != self.last_tile:
            self.last_tile = current_tile
            self.choose_direction(player_x, player_y, player_direction)

        if self.direct == 0:
            self.x_pos += self.speed
        elif self.direct == 1:
            self.x_pos -= self.speed
        elif self.direct == 2:
            self.y_pos -= self.speed
        elif self.direct == 3:
            self.y_pos += self.speed

        self.center_x = self.x_pos + 15
        self.center_y = self.y_pos + 15

        self.rect = self.draw()

def get_enemy_distance():
    player_center_x = player_x + 15
    player_center_y = player_y + 15
    distance_x = enemy.center_x - player_center_x
    distance_y = enemy.center_y - player_center_y
    distance = math.sqrt(distance_x ** 2 + distance_y ** 2)
    return distance

def check_enemy_collision():
    global lives, player_x, player_y
    global direction, direction_command
    global startup_counter, moving
    global turns_allowed, board_color, visible

    if player_circle.colliderect(enemy.rect):
        board_color = 'white'
        visible = True
        thunder.play()

        screen.fill('black')
        draw_board()
        draw_player()
        enemy.rect = enemy.draw()
        pygame.display.flip()
        pygame.time.delay(500)

        lives -= 1
        player_x = 295
        player_y = 426
        direction = 0
        direction_command = 0
        turns_allowed = [False, False, False, False]

        enemy.x_pos = 295
        enemy.y_pos = 210
        enemy.direct = 0
        enemy.last_tile = None

        enemy.center_x = enemy.x_pos + 15
        enemy.center_y = enemy.y_pos + 15
        enemy.rect = enemy.draw()

        startup_counter = 0
        moving = False

        if lives <= 0:
            return False
    return True

def draw_start_screen():
    screen.fill('black')
    title_text = title_font.render('INVISIGHOUL', True, 'white')
    start_text = message_font.render('Press SPACE to start', True, 'white')
    title_rect = title_text.get_rect(center=(WIDTH // 2, 290))
    start_rect = start_text.get_rect(center=(WIDTH // 2, 400))
    screen.blit(title_text, title_rect)
    screen.blit(start_text, start_rect)


def draw_game_over_screen():
    screen.fill('black')
    gameover_text = title_font.render('GAME OVER', True, 'red')
    score_text = message_font.render(f'Final Score: {score}', True, 'white')
    restart_text = message_font.render('Press SPACE to restart', True, 'white')
    gameover_rect = gameover_text.get_rect(center=(WIDTH // 2, 265))
    score_rect = score_text.get_rect(center=(WIDTH // 2, 350))
    restart_rect = restart_text.get_rect(center=(WIDTH // 2, 435))
    screen.blit(gameover_text, gameover_rect)
    screen.blit(score_text, score_rect)
    screen.blit(restart_text, restart_rect)

def draw_player_info():
    score_text = font.render(f'Score: {score}', True, 'white')
    screen.blit(score_text, (10, 620))
    for i in range(lives):
        screen.blit(pygame.transform.scale(player_images[0], (30, 30)), (475 + i * 40, 615))
    distance = get_enemy_distance()
    if distance > 250:
        emf_level = 1
        emf_color = (0, 255, 0)
    elif distance > 200:
        emf_level = 2
        emf_color = (150, 255, 0)
    elif distance > 150:
        emf_level = 3
        emf_color = (255, 255, 0)
    elif distance > 100:
        emf_level = 4
        emf_color = (255, 150, 0)
    else:
        emf_level = 5
        emf_color = (255, 0, 0)
    distance_text = font.render(f'EMF LEVEL: {emf_level}', True, emf_color)
    screen.blit(distance_text, (225, 620))

def update_music_volume():
    distance = get_enemy_distance()
    max_distance = 250
    proximity = max(0, 1 - distance / max_distance)
    volume = proximity ** 2
    pygame.mixer.music.set_volume(volume)

def check_collisions(scor):
    num1 = (HEIGHT - 50) // 32
    num2 = WIDTH // 30
    row = center_y // num1
    col = center_x // num2
    if 0 <= row < len(level) and 0 <= col < len(level[row]):
        if level[row][col] == 2:
            level[row][col] = 1
            scor += 1
            collect.play()
    return scor

def spawn_collectible():
    available = []
    player_row = int((player_y + 15) // TILE_HEIGHT)
    player_col = int((player_x + 15) // TILE_WIDTH)
    for row in range(len(level)):
        for col in range(len(level[row])):
            if level[row][col] == 1 and (row, col) != (player_row, player_col):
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
                pygame.draw.circle(screen, 'yellow', (j * num2 + (0.5 * num2), i * num1 + (0.5 * num1)), 8)
            if level[i][j] == 3:
                pygame.draw.line(screen, board_color, (j * num2 + (0.5 * num2), i * num1),
                                 (j * num2 + (0.5 * num2), i * num1 + num1), 3)
            if level[i][j] == 4 or level[i][j] == 9:
                pygame.draw.line(screen, board_color, (j * num2, i * num1 + (0.5 * num1)),
                                 (j * num2 + num2, i * num1 + (0.5 * num1)), 3)
            if level[i][j] == 5:
                pygame.draw.arc(screen, board_color, [(j * num2 - (num2 * 0.4)) - 2, (i * num1 + (0.5 * num1)), num2, num1],
                                0, PI / 2, 3)
            if level[i][j] == 6:
                pygame.draw.arc(screen, board_color,
                                [(j * num2 + (num2 * 0.5)), (i * num1 + (0.5 * num1)), num2, num1], PI / 2, PI, 3)
            if level[i][j] == 7:
                pygame.draw.arc(screen, board_color, [(j * num2 + (num2 * 0.5)), (i * num1 - (0.4 * num1)), num2, num1], PI,
                                3 * PI / 2, 3)
            if level[i][j] == 8:
                pygame.draw.arc(screen, board_color,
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

def reset_game():
    global level, score, lives
    global player_x, player_y, direction, direction_command
    global startup_counter, visible_counter, visible
    global moving, board_color, counter, turns_allowed
    global game_over
    level = copy.deepcopy(boards)
    score = 0
    lives = 3
    player_x = 295
    player_y = 426
    direction = 0
    direction_command = 0
    enemy.x_pos = 295
    enemy.y_pos = 210
    enemy.speed = 0.4
    enemy.direct = 0
    enemy.last_tile = None
    enemy.center_x = enemy.x_pos + 15
    enemy.center_y = enemy.y_pos + 15
    enemy.rect = enemy.draw()
    startup_counter = 0
    visible_counter = 660
    visible = True
    moving = False
    board_color = 'brown'
    counter = 0
    turns_allowed = [False, False, False, False]
    game_over = False
    spawn_collectible()

def main():
    global game_started, game_over
    global direction, direction_command
    global player_x, player_y
    global score, counter
    global startup_counter, moving
    global visible_counter, visible, board_color
    global turns_allowed
    global center_x, center_y, player_circle
    global enemy

    spawn_collectible()
    enemy = Enemy(enemy_x, enemy_y, enemy_speed, enemy_img, enemy_direction)
    run = True
    while run:
        timer.tick(fps)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if not game_started:
                        game_started = True
                        pygame.mixer.music.play(-1)
                        collect.play()
                    elif game_over:
                        reset_game()
                        collect.play()
                if game_started and not game_over:
                    if event.key == pygame.K_RIGHT:
                        direction_command = 0
                    if event.key == pygame.K_LEFT:
                        direction_command = 1
                    if event.key == pygame.K_UP:
                        direction_command = 2
                    if event.key == pygame.K_DOWN:
                        direction_command = 3
            if event.type == pygame.KEYUP:
                if game_started and not game_over:
                    if event.key == pygame.K_RIGHT and direction_command == 0:
                        direction_command = direction
                    if event.key == pygame.K_LEFT and direction_command == 1:
                        direction_command = direction
                    if event.key == pygame.K_UP and direction_command == 2:
                        direction_command = direction
                    if event.key == pygame.K_DOWN and direction_command == 3:
                        direction_command = direction
        if not game_started:
            draw_start_screen()
            pygame.display.flip()
            continue
        if game_over:
            draw_game_over_screen()
            pygame.display.flip()
            continue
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
            board_color = 'brown'
        elif visible_counter <= 660:
            visible = True
            if visible_counter == 601:
                board_color = 'white'
                thunder.play()
        else:
            visible_counter = 0
            visible = False
        screen.fill('black')
        draw_board()
        draw_player()
        draw_player_info()
        #pygame.draw.rect(screen, 'red', (player_x, player_y, 30, 30), 1)
        center_x = player_x + 15
        center_y = player_y + 15
        #pygame.draw.circle(screen, 'white', (center_x, center_y), 2)
        turns_allowed = check_position(center_x, center_y)
        if moving:
            player_x, player_y = move_player(player_x, player_y)
            center_x = player_x + 15
            center_y = player_y + 15
            enemy.speed = min(0.4 + score * 0.2, 2.2)
            enemy.move(player_x + 15, player_y + 15, direction)
            player_circle = pygame.Rect(center_x - 12, center_y - 12, 24, 24)
            if not check_enemy_collision():
                game_over = True
                moving = False
                startup_counter = 0
        else:
            enemy.rect = enemy.draw()
        old_score = score
        score = check_collisions(score)

        if score > old_score:
            spawn_collectible()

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
        update_music_volume()
        pygame.display.flip()
    pygame.quit()

if __name__ == "__main__":
    main()