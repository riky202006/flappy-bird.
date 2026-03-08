import pygame
from pygame.locals import *
import random
pygame.init()
pygame.mixer.init()

clock = pygame.time.Clock()
fps = 60

screen_width = 864
screen_height = 936

screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption("Flappy Bird")

# Fonts
font = pygame.font.SysFont("Bauhaus 93", 60)
white = (255, 255, 255)

# Game variables
ground_scroll = 0
scroll_speed = 4
flying = False
game_over = False
pipe_gap = 150
pipe_frequency = 1500
last_pipe = pygame.time.get_ticks() - pipe_frequency
score = 0
pass_pipe = False

# Load images
bg = pygame.image.load(r"C:\Users\rikyn\PycharmProjects\flappy bird\img\bg.png")
ground_img = pygame.image.load(r"C:\Users\rikyn\PycharmProjects\flappy bird\img\ground.png")
button_img = pygame.image.load(r"C:\Users\rikyn\PycharmProjects\flappy bird\img\restart.png")
pipe_img = pygame.image.load(r"C:\Users\rikyn\PycharmProjects\flappy bird\img\pipe.png")

# Load Sounds (WAV recommended)
wing_sound = pygame.mixer.Sound(r"C:\Users\rikyn\PycharmProjects\flappy bird\sound\flappy bird wing.wav")
point_sound = pygame.mixer.Sound(r"C:\Users\rikyn\PycharmProjects\flappy bird\sound\point.wav")
hit_sound = pygame.mixer.Sound(r"C:\Users\rikyn\PycharmProjects\flappy bird\sound\reset sound.wav")

wing_sound.set_volume(0.6)
point_sound.set_volume(0.6)
hit_sound.set_volume(0.6)


def draw_text(text, font, text_col, x, y):
    img = font.render(text, True, text_col)
    screen.blit(img, (x, y))


def reset_game():
    global flying, pass_pipe, ground_scroll, last_pipe

    pipe_group.empty()
    flappy.rect.x = 100
    flappy.rect.y = int(screen_height / 2)
    flappy.vel = 0

    flying = False
    pass_pipe = False
    ground_scroll = 0
    last_pipe = pygame.time.get_ticks() - pipe_frequency

    hit_sound.stop()  # 🔥 stop reset sound immediately

    return 0


class Bird(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.images = []
        self.index = 0
        self.counter = 0

        for num in range(1, 4):
            img = pygame.image.load(
                rf"C:\self made game\Flappy bird\img\bird{num}.png"
            )
            self.images.append(img)

        self.image = self.images[self.index]
        self.rect = self.image.get_rect()
        self.rect.center = [x, y]

        self.vel = 0
        self.clicked = False

    def update(self):
        global flying, game_over

        if flying:
            self.vel += 0.5
            if self.vel > 8:
                self.vel = 8
            if self.rect.bottom < 768:
                self.rect.y += int(self.vel)

        if not game_over:

            if pygame.mouse.get_pressed()[0] == 1 and not self.clicked:
                self.clicked = True
                self.vel = -10
                wing_sound.play()

            if pygame.mouse.get_pressed()[0] == 0:
                self.clicked = False

            self.counter += 1
            flap_cooldown = 5

            if self.counter > flap_cooldown:
                self.counter = 0
                self.index += 1
                if self.index >= len(self.images):
                    self.index = 0

            self.image = pygame.transform.rotate(
                self.images[self.index], self.vel * -2
            )
        else:
            self.image = pygame.transform.rotate(
                self.images[self.index], -90)


class Pipe(pygame.sprite.Sprite):
    def __init__(self, x, y, position):
        super().__init__()
        self.image = pipe_img
        self.rect = self.image.get_rect()

        if position == 1:
            self.image = pygame.transform.flip(self.image, False, True)
            self.rect.bottomleft = [x, y - int(pipe_gap / 2)]

        if position == -1:
            self.rect.topleft = [x, y + int(pipe_gap / 2)]

    def update(self):
        self.rect.x -= scroll_speed
        if self.rect.right < 0:
            self.kill()


class Button():
    def __init__(self, x, y, image):
        self.image = image
        self.rect = self.image.get_rect()
        self.rect.topleft = [x, y]

    def draw(self):
        action = False
        pos = pygame.mouse.get_pos()

        if self.rect.collidepoint(pos):
            if pygame.mouse.get_pressed()[0] == 1:
                action = True

        screen.blit(self.image, (self.rect.x, self.rect.y))
        return action


bird_group = pygame.sprite.Group()
pipe_group = pygame.sprite.Group()

flappy = Bird(100, int(screen_height / 2))
bird_group.add(flappy)

button = Button(screen_width // 2 - 50, screen_height // 2 - 100, button_img)

running = True
while running:
    clock.tick(fps)

    screen.blit(bg, (0, 0))

    bird_group.update()
    bird_group.draw(screen)
    pipe_group.draw(screen)

    screen.blit(ground_img, (ground_scroll, 768))

    # Score system
    if len(pipe_group) > 0:
        if bird_group.sprites()[0].rect.left > pipe_group.sprites()[0].rect.left \
                and bird_group.sprites()[0].rect.right < pipe_group.sprites()[0].rect.right \
                and not pass_pipe:
            pass_pipe = True

        if pass_pipe:
            if bird_group.sprites()[0].rect.left > pipe_group.sprites()[0].rect.right:
                score += 1
                point_sound.play()
                pass_pipe = False

    draw_text(str(score), font, white, int(screen_width / 2), 50)

    # Pipe collision
    if pygame.sprite.groupcollide(bird_group, pipe_group, False, False) or flappy.rect.top < 0:
        if not game_over:
            hit_sound.play()
        game_over = True

    # Ground collision
    if flappy.rect.bottom >= 768:
        if not game_over:
            hit_sound.play()
        game_over = True
        flying = False

    if not game_over and flying:

        time_now = pygame.time.get_ticks()
        if time_now - last_pipe > pipe_frequency:
            pipe_height = random.randint(-100, 100)

            btm_pipe = Pipe(screen_width, int(screen_height / 2) + pipe_height, -1)
            top_pipe = Pipe(screen_width, int(screen_height / 2) + pipe_height, 1)

            pipe_group.add(btm_pipe)
            pipe_group.add(top_pipe)
            last_pipe = time_now

        ground_scroll -= scroll_speed
        if abs(ground_scroll) > 35:
            ground_scroll = 0

        pipe_group.update()

    # Auto reset when touching ground
    if game_over and flappy.rect.bottom >= 768:
        pygame.time.delay(800)
        score = reset_game()
        game_over = False

    # Restart button for pipe collision
    elif game_over:
        if button.draw():
            score = reset_game()
            game_over = False

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN and not flying and not game_over:
            flying = True

    pygame.display.update()

pygame.quit()