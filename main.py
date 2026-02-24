import pygame
import random
import os

pygame.init()

# Constants
WIDTH, HEIGHT = 600, 600
BLOCK = 20

WHITE = (255, 255, 255)
GREEN = (0, 200, 0)
RED = (200, 0, 0)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
BLUE = (0, 0, 255)

FONT = pygame.font.SysFont("Arial", 25)

MENU, PLAYING, PAUSED, GAME_OVER = 0, 1, 2, 3

FILE = "highscore.txt"
if not os.path.exists(FILE):
    with open(FILE, "w") as f:
        f.write("0")

def get_highscore():
    with open(FILE, "r") as f:
        return int(f.read())

def save_highscore(score):
    if score > get_highscore():
        with open(FILE, "w") as f:
            f.write(str(score))


class Snake:
    def __init__(self):
        self.body = [(WIDTH//2, HEIGHT//2)]
        self.direction = (BLOCK, 0)
        self.length = 1

    def move(self):
        x, y = self.body[-1]
        dx, dy = self.direction

        # Wrap-around mode
        new_head = ((x + dx) % WIDTH, (y + dy) % HEIGHT)

        self.body.append(new_head)
        if len(self.body) > self.length:
            self.body.pop(0)

    def grow(self):
        self.length += 1

    def check_collision(self):
        head = self.body[-1]
        return head in self.body[:-1]

    def draw(self, win):
        for segment in self.body:
            pygame.draw.rect(win, GREEN, (*segment, BLOCK, BLOCK))


class Food:
    def __init__(self):
        self.position = (0, 0)

    def respawn(self, snake_body, obstacles):
        while True:
            pos = (
                random.randrange(0, WIDTH, BLOCK),
                random.randrange(0, HEIGHT, BLOCK)
            )
            if pos not in snake_body and pos not in obstacles:
                self.position = pos
                break

    def draw(self, win):
        pygame.draw.rect(win, RED, (*self.position, BLOCK, BLOCK))


class Game:
    def __init__(self):
        self.win = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Advanced Snake Game")
        self.clock = pygame.time.Clock()
        self.state = MENU
        self.reset()

    def reset(self):
        self.snake = Snake()
        self.food = Food()
        self.food.respawn(self.snake.body, [])

        self.score = 0
        self.speed = 10
        self.level = 1

        self.obstacles = []
        for _ in range(8):
            self.obstacles.append((
                random.randrange(0, WIDTH, BLOCK),
                random.randrange(0, HEIGHT, BLOCK)
            ))

        self.power_up = None
        self.power_timer = 0

    def draw_grid(self):
        for x in range(0, WIDTH, BLOCK):
            pygame.draw.line(self.win, GRAY, (x, 0), (x, HEIGHT))
        for y in range(0, HEIGHT, BLOCK):
            pygame.draw.line(self.win, GRAY, (0, y), (WIDTH, y))

    def draw_text(self, text, x, y):
        label = FONT.render(text, True, BLACK)
        self.win.blit(label, (x, y))

    def draw_obstacles(self):
        for obs in self.obstacles:
            pygame.draw.rect(self.win, (120, 120, 120), (*obs, BLOCK, BLOCK))

    def draw_powerup(self):
        if self.power_up:
            pygame.draw.rect(self.win, BLUE, (*self.power_up, BLOCK, BLOCK))

    def handle_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

            if event.type == pygame.KEYDOWN:
                if self.state == MENU:
                    if event.key == pygame.K_RETURN:
                        self.state = PLAYING

                elif self.state == PLAYING:
                    if event.key == pygame.K_LEFT and self.snake.direction[0] == 0:
                        self.snake.direction = (-BLOCK, 0)
                    elif event.key == pygame.K_RIGHT and self.snake.direction[0] == 0:
                        self.snake.direction = (BLOCK, 0)
                    elif event.key == pygame.K_UP and self.snake.direction[1] == 0:
                        self.snake.direction = (0, -BLOCK)
                    elif event.key == pygame.K_DOWN and self.snake.direction[1] == 0:
                        self.snake.direction = (0, BLOCK)
                    elif event.key == pygame.K_p:
                        self.state = PAUSED

                elif self.state == PAUSED:
                    if event.key == pygame.K_p:
                        self.state = PLAYING

                elif self.state == GAME_OVER:
                    if event.key == pygame.K_r:
                        self.reset()
                        self.state = PLAYING
                    elif event.key == pygame.K_q:
                        pygame.quit()
                        exit()

    def update(self):
        if self.state == PLAYING:
            self.snake.move()

            head = self.snake.body[-1]

            # Food collision
            if head == self.food.position:
                self.snake.grow()
                self.food.respawn(self.snake.body, self.obstacles)
                self.score += 1
                self.speed = min(self.speed + 0.5, 20)

                # Level system
                if self.score % 5 == 0:
                    self.level += 1
                    self.obstacles.append((
                        random.randrange(0, WIDTH, BLOCK),
                        random.randrange(0, HEIGHT, BLOCK)
                    ))

            # Obstacle collision
            if head in self.obstacles:
                save_highscore(self.score)
                self.state = GAME_OVER

            # Self collision
            if self.snake.check_collision():
                save_highscore(self.score)
                self.state = GAME_OVER

            # Power-up spawn
            if random.randint(1, 100) == 1 and self.power_up is None:
                self.power_up = (
                    random.randrange(0, WIDTH, BLOCK),
                    random.randrange(0, HEIGHT, BLOCK)
                )

            # Power-up collision
            if self.power_up and head == self.power_up:
                self.power_up = None
                self.speed = max(5, self.speed - 3)
                self.power_timer = pygame.time.get_ticks()

            # Reset speed after 5 sec
            if self.power_timer and pygame.time.get_ticks() - self.power_timer > 5000:
                self.speed = 10 + self.level
                self.power_timer = 0

    def draw(self):
        self.win.fill(WHITE)

        if self.state == MENU:
            self.draw_text("Press ENTER to Start", 180, 250)

        elif self.state == PLAYING:
            self.draw_grid()
            self.snake.draw(self.win)
            self.food.draw(self.win)
            self.draw_obstacles()
            self.draw_powerup()

            self.draw_text(f"Score: {self.score}", 10, 10)
            self.draw_text(f"High: {get_highscore()}", 10, 40)
            self.draw_text(f"Level: {self.level}", 10, 70)

        elif self.state == PAUSED:
            self.draw_text("Paused - Press P", 200, 250)

        elif self.state == GAME_OVER:
            self.draw_text("Game Over", 230, 200)
            self.draw_text(f"Score: {self.score}", 230, 250)
            self.draw_text("Press R to Restart", 180, 300)
            self.draw_text("Press Q to Quit", 200, 350)

        pygame.display.update()

    def run(self):
        while True:
            self.handle_input()
            self.update()
            self.draw()
            self.clock.tick(self.speed)


if __name__ == "__main__":
    Game().run()