import pygame, pygame_gui, random, os, sys, sqlite3, hashlib
from string import digits
from pygame.locals import *
from pygame_gui.elements import *
from datetime import datetime

WIDTH, HEIGHT, STATE, player = 1620, 1080, 'menu', ''

try:

    def load_image(name, colorkey = None):
        if not os.path.isfile(os.path.join(name)):
            print(f"file '{fullname}' not found")
            sys.exit()
        image = pygame.image.load(name)
        if colorkey == -1:
            colorkey = image.get_at((0, 0))
            image.set_colorkey(colorkey)
        image = image.convert_alpha()
        return image
    
    def draw_text(surf, font_name, text, size, x, y, color):
        font = pygame.font.Font(font_name, size)
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        text_rect.midtop = (x, y)
        surf.blit(text_surface, text_rect)
            
    def total():
        global STATE, WIDTH, HEIGHT
        pygame.init()
        pygame.display.set_caption("Game over!")
        
        screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
        screen_rect = (0, 0, WIDTH, HEIGHT)
        pygame.display.set_icon(load_image("eel_zn1.ico"))
        background = pygame.Surface((WIDTH, HEIGHT), pygame.RESIZABLE)
        background = load_image("bg/over.png")
        background = pygame.transform.scale(background, (WIDTH, HEIGHT))
        manager = pygame_gui.UIManager((WIDTH, HEIGHT), "theme.json")
        font = pygame.font.match_font('comic-sans')
        
        menu_b = UIButton(relative_rect=pygame.Rect((0, 0), (10, 10)), text='Menu', manager=manager)
        end = UIButton(relative_rect=pygame.Rect((0, 0), (10, 10)), text='Exit', manager=manager)
        endgame_layout = {
            menu_b: (1/10,   4/5, 1/4, 1/10),
            end:    (6.5/10, 4/5, 1/4, 1/10),
        }
        def resize_endgame(width, height):
            for element, (rx, ry, rw, rh) in endgame_layout.items():
                element.set_dimensions((width * rw, height * rh))
                element.set_relative_position((width * rx, height * ry))
        resize_endgame(WIDTH, HEIGHT)
        
        clock = pygame.time.Clock()
        run = True
        
        while run:
            time_delta = clock.tick(60) / 1000.0
            menu_b.show()
            end.show()
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    run = False
                if event.type == pygame_gui.UI_BUTTON_PRESSED:
                    if event.ui_element == menu_b:
                        run = False
                        STATE = 'menu'
                        menu()
                    if event.ui_element == end:
                        run = False
                if event.type == pygame.VIDEORESIZE:
                        WIDTH, HEIGHT = screen.get_width(), screen.get_height()
                        manager.set_window_resolution((event.w, event.h))
                        background = pygame.transform.scale(background, (WIDTH, HEIGHT))
                        menu_b.hide()
                        end.hide()
                        resize_endgame(event.w, event.h)
                        menu_b.show()
                        end.show()
                manager.process_events(event)
            manager.update(time_delta)
            
            screen.blit(background, (0, 0))
            draw_text(screen, font, f'It was an amazing game, {player.name}!', 
              100, WIDTH/2, HEIGHT/8, "blue")
            draw_text(screen, font, f'Total score: {player.score}', 
              100, WIDTH/2, 1.6*HEIGHT/8, "blue")
            draw_text(screen, font, f'Max score: {player.get_max_score()}', 
              100, WIDTH/2, 2.2*HEIGHT/8, "blue")
            manager.draw_ui(screen)
            pygame.display.update()


    def game():
        global WIDTH, HEIGHT
        FPS = 60
        GRAVITY = -0.1
        
        pygame.init()
        pygame.mixer.init()
        screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
        screen_rect = (0, 0, WIDTH, HEIGHT)
        pygame.display.set_caption("Aquarium")
        pygame.display.set_icon(load_image("eel_zn1.ico"))
        clock = pygame.time.Clock()
        game_over = True
        running = True
        
        musik = ["sounds/Satisfaction.mp3", "sounds/The_road_without_you.mp3", 
            "sounds/Angie.mp3", "sounds/Gi.mp3", "sounds/ooes.mp3"]
        m_num = 0
        pygame.mixer.music.queue(os.path.join(musik[m_num]))
        pygame.mixer.music.load(os.path.join(musik[m_num]))
        pygame.mixer.music.play()
        pygame.mixer.music.pause()
        ppc = 1
        
        manager = pygame_gui.UIManager((WIDTH, HEIGHT))
        font_name = pygame.font.match_font('arial')

        def draw_text(surf, text, size, x, y, color):
            font = pygame.font.Font(font_name, size)
            text_surface = font.render(text, True, color)
            text_rect = text_surface.get_rect()
            text_rect.midtop = (x, y)
            surf.blit(text_surface, text_rect)

        background = pygame.transform.scale(load_image("bg/game.png"), (WIDTH, HEIGHT))

        class Particle(pygame.sprite.Sprite):
            fire = [load_image("sprites/bubblee.png", colorkey=-1)]
            for scale in (5, 10, 20):
                fire.append(pygame.transform.scale(fire[0], (scale, scale)))

            def __init__(self, pos, dx, dy):
                pygame.sprite.Sprite.__init__(self)
                self.image = random.choice(self.fire)
                self.rect = self.image.get_rect()
                self.velocity = [dx, dy]
                self.rect.x, self.rect.y = pos
                self.gravity = GRAVITY
                all_sprites.add(self, layer=2)

            def update(self):
                self.velocity[1] += self.gravity
                self.rect.x += self.velocity[0]
                self.rect.y += self.velocity[1]
                if not self.rect.colliderect(screen_rect):
                    self.kill()

        def create_particles(position):
            particle_count = 20
            numbers = range(-5, 6)
            for _ in range(particle_count):
                Particle(position, random.choice(numbers), random.choice(numbers))

        class Perl(pygame.sprite.Sprite):
            def __init__(self):
                pygame.sprite.Sprite.__init__(self)
                self.image = pygame.transform.scale(load_image("sprites/pearl.png"), (50, 30))
                self.rect = self.image.get_rect()
                self.mask = pygame.mask.from_surface(self.image)
                self.rect.center = (random.randint(30, WIDTH - 10), random.randint(10, HEIGHT - 50))

            def update(self):
                if pygame.sprite.collide_mask(self, player):
                    perls.remove(self)
                    all_sprites.remove(self)
                    player.score += 1
                    for _ in range(random.randint(0, 2)):
                        newperl()

        class Heart(pygame.sprite.Sprite):
            def __init__(self):
                pygame.sprite.Sprite.__init__(self)
                self.image = pygame.transform.scale(load_image("heart.png"), (60, 70))
                self.rect = self.image.get_rect()
                self.mask = pygame.mask.from_surface(self.image)
                self.rect.center = ((50 * player.live - 50 * player.live_1 - 10), 80)

            def update(self):
                if player.live_f:
                    if len(hearts) > player.live:
                        hearts.remove(self)
                        all_sprites.remove(self)
                        player.k += 1
                if player.live_f1:
                    player.live_f1 = False
                    for h in list(hearts):
                        hearts.remove(h)
                        all_sprites.remove(h)
                    for i in range(player.live):
                        player.live_1 = i
                        newheart()

        class Green_Perl(pygame.sprite.Sprite):
            def __init__(self):
                pygame.sprite.Sprite.__init__(self)
                self.image = pygame.transform.scale(load_image("sprites/green_pearl.png"), (46, 23))
                self.rect = self.image.get_rect()
                self.mask = pygame.mask.from_surface(self.image)
                self.rect.center = (random.randint(10, WIDTH - 10), random.randint(10, HEIGHT - 50))

            def update(self):
                if pygame.sprite.collide_mask(self, player):
                    perls.remove(self)
                    all_sprites.remove(self)
                    if player.live < 3:
                        player.live += 1
                        player.live_f1 = True

        class Blue_Perl(pygame.sprite.Sprite):
            def __init__(self):
                pygame.sprite.Sprite.__init__(self)
                self.image = pygame.transform.scale(load_image("sprites/blue_pearl.png"), (46, 23))
                self.rect = self.image.get_rect()
                self.mask = pygame.mask.from_surface(self.image)
                self.rect.center = (random.randint(10, WIDTH - 10), random.randint(10, HEIGHT - 50))

            def update(self):
                if pygame.sprite.collide_mask(self, player):
                    perls.remove(self)
                    all_sprites.remove(self)
                    pygame.time.set_timer(SMALLSPEED, 3000)
                    player.score += 5
                    player.speed = 3

        class Gold_Perl(pygame.sprite.Sprite):
            def __init__(self):
                pygame.sprite.Sprite.__init__(self)
                self.image = pygame.transform.scale(load_image("sprites/golden_pearl.png"), (50, 30))
                self.rect = self.image.get_rect()
                self.mask = pygame.mask.from_surface(self.image)
                self.rect.center = (random.randint(10, WIDTH - 10), random.randint(10, HEIGHT - 50))

            def update(self):
                if pygame.sprite.collide_mask(self, player):
                    perls.remove(self)
                    all_sprites.remove(self)
                    pygame.time.set_timer(BIGSPEED, 3000)
                    player.score += 10
                    player.speed = 10

        class Eel(pygame.sprite.Sprite):
            def __init__(self, from_right=True):
                pygame.sprite.Sprite.__init__(self)
                self.image = load_image("sprites/eel.png")
                if not from_right:
                    self.image = pygame.transform.flip(self.image, True, False)
                self.image = pygame.transform.scale(self.image, (300, 100))
                self.rect = self.image.get_rect()
                self.mask = pygame.mask.from_surface(self.image)
                self.from_right = from_right
                if from_right:
                    self.rect.center = (WIDTH + random.randint(100, 800), random.randrange(50, HEIGHT, 10))
                else:
                    self.rect.center = (-300 - random.randint(0, 800), random.randrange(50, HEIGHT, 10))

            def update(self):
                if self.from_right:
                    self.rect.x -= 1
                else:
                    self.rect.x += 1
                if pygame.sprite.collide_mask(self, player) and not player.el:
                    pygame.time.set_timer(EL, 2500)
                    if player.str == "r":
                        player.image = pygame.transform.flip(load_image("sprites/elfish.png"), True, False)
                    else:
                        player.image = load_image("sprites/elfish.png")
                    player.image = pygame.transform.scale(player.image, (200, 100))
                    player.score -= 10
                    player.el = True
                if (self.from_right and self.rect.x < -300) or \
                        (not self.from_right and self.rect.x > WIDTH + 300):
                    fishes.remove(self)
                    all_sprites.remove(self)

        class Urchin(pygame.sprite.Sprite):
            def __init__(self):
                pygame.sprite.Sprite.__init__(self)
                self.image = pygame.transform.scale(load_image("sprites/urchin.png"), (50, 50))
                self.rect = self.image.get_rect()
                self.mask = pygame.mask.from_surface(self.image)
                self.rect.center = (random.randint(0, WIDTH), HEIGHT - 30)
                self.speedx = -1
                self.speed_f = 1
                self.el = False

            def update(self):
                self.rect.x += self.speedx
                if pygame.sprite.collide_mask(self, player) and not self.el:
                    pygame.time.set_timer(URCHIN, 5000)
                    self.speedx = 0
                    self.el = True
                if self.rect.x >= WIDTH - 51:
                    self.speed_f = 1
                    if self.el:
                        self.speedx = -10
                    else:
                        self.speedx = -1
                elif self.rect.x <= 3:
                    self.speed_f = 0
                    if self.el:
                        self.speedx = 10
                    else:
                        self.speedx = 1

        class Fisher(pygame.sprite.Sprite):
            def __init__(self, from_right=True):
                pygame.sprite.Sprite.__init__(self)
                self.image = load_image("sprites/fisher.png")
                if not from_right:
                    self.image = pygame.transform.flip(self.image, True, False)
                self.image = pygame.transform.scale(self.image, (650, 450))
                self.rect = self.image.get_rect()
                self.from_right = from_right
                if from_right:
                    self.rect.center = (WIDTH + random.randint(100, 800), random.randrange(400, HEIGHT - 280, 100))
                else:
                    self.rect.center = (-300 - random.randint(0, 800), random.randrange(400, HEIGHT - 280, 100))
                self.speed = -2
                player.background = 2
                player.speed = 2

            def update(self):
                if self.from_right:
                    self.rect.x -= 2
                else:
                    self.rect.x += 2
                if (self.from_right and self.rect.x < -653) or \
                        (not self.from_right and self.rect.x > WIDTH + 653):
                    fishes.remove(self)
                    all_sprites.remove(self)
                    if player.background != 0:
                        player.background = 3
                    player.speed = 8

        class Shark(pygame.sprite.Sprite):
            def __init__(self, from_right=True):
                pygame.sprite.Sprite.__init__(self)
                self.image = load_image("sprites/shark.png")
                if not from_right:
                    self.image = pygame.transform.flip(self.image, True, False)
                self.image = pygame.transform.scale(self.image, (650, 450))
                self.rect = self.image.get_rect()
                self.mask = pygame.mask.from_surface(self.image)
                self.from_right = from_right
                if from_right:
                    self.rect.center = (WIDTH + random.randint(100, 800), random.randrange(400, HEIGHT - 280, 10))
                else:
                    self.rect.center = (-300 - random.randint(0, 800), random.randrange(400, HEIGHT - 280, 10))
                self.speed = -1

            def update(self):
                if self.from_right:
                    self.rect.x -= 1
                else:
                    self.rect.x += 1
                if (self.from_right and self.rect.x < -653) or \
                        (not self.from_right and self.rect.x > WIDTH + 653):
                    fishes.remove(self)
                    all_sprites.remove(self)
                if pygame.sprite.collide_mask(self, player) and not player.el_shark:
                    player.live -= 3
                    player.live_f = True
                    player.background = 0
                    player.speed = 0
                    player.el_shark = True

        class Fugu(pygame.sprite.Sprite):
            def __init__(self, from_right=True):
                pygame.sprite.Sprite.__init__(self)
                self.image = load_image("sprites/fugu.png")
                if not from_right:
                    self.image = pygame.transform.flip(self.image, True, False)
                self.image = pygame.transform.scale(self.image, (150, 80))
                self.rect = self.image.get_rect()
                self.mask = pygame.mask.from_surface(self.image)
                self.from_right = from_right
                if from_right:
                    self.rect.center = (WIDTH + random.randint(100, 800), random.randrange(50, HEIGHT - 280, 10))
                else:
                    self.rect.center = (-300 - random.randint(0, 800), random.randrange(50, HEIGHT - 280, 10))

            def update(self):
                if self.from_right:
                    self.rect.x -= 1
                else:
                    self.rect.x += 1
                if (self.from_right and self.rect.x < -273) or \
                        (not self.from_right and self.rect.x > WIDTH + 273):
                    fishes.remove(self)
                    all_sprites.remove(self)
                if pygame.sprite.collide_mask(self, player) and not player.el_fu:
                    pygame.time.set_timer(FUGU_EL, 1000)
                    self.image = load_image("sprites/puff.png")
                    if not self.from_right:
                        self.image = pygame.transform.flip(self.image, True, False)
                    self.image = pygame.transform.scale(self.image, (270, 200))
                    self.mask = pygame.mask.from_surface(self.image)
                    self.rect = self.image.get_rect(center=self.rect.center)
                    player.live -= 1
                    player.live_f = True
                    player.el_fu = True

        class Fish(pygame.sprite.Sprite):
            def __init__(self, from_right=True):
                pygame.sprite.Sprite.__init__(self)
                self.image = load_image("sprites/fish.png")
                if not from_right:
                    self.image = pygame.transform.flip(self.image, True, False)
                self.image = pygame.transform.scale(self.image, (200, 100))
                self.rect = self.image.get_rect()
                self.mask = pygame.mask.from_surface(self.image)
                self.from_right = from_right
                if from_right:
                    self.rect.center = (WIDTH + random.randint(100, 1200), random.randrange(50, HEIGHT - 50, 10))
                else:
                    self.rect.center = (-200 - random.randint(0, 1200), random.randrange(50, HEIGHT - 50, 10))

            def update(self):
                if self.from_right:
                    self.rect.x -= 1
                    if self.rect.x < -200:
                        fishes.remove(self)
                        all_sprites.remove(self)
                        for _ in range(random.randint(0, 2)):
                            newfish()
                else:
                    self.rect.x += 1
                    if self.rect.x > WIDTH + 200:
                        fishes.remove(self)
                        all_sprites.remove(self)
                        for _ in range(random.randint(1, 2)):
                            newfish()
                if pygame.sprite.collide_mask(self, player) and not player.el_f:
                    pygame.time.set_timer(FISH_EL, 1000)
                    player.score -= 1
                    player.el_f = True

        class Player(pygame.sprite.Sprite):
            def __init__(self):
                pygame.sprite.Sprite.__init__(self)
                self.score = 0
                self.live = 3
                self.live_1 = 0
                self.live_f = False
                self.live_f1 = False
                self.k = 0
                self.image = pygame.transform.flip(load_image("sprites/player.png"), True, False)
                self.image = pygame.transform.scale(self.image, (200, 100))
                self.rect = self.image.get_rect()
                self.mask = pygame.mask.from_surface(self.image)
                self.rect.center = (WIDTH / 2, HEIGHT / 2)
                self.el = False
                self.el_f = False
                self.el_fu = False
                self.el_shark = False
                self.str = "r"
                self.speed = 8
                self.background = 1

            def update(self):
                keystate = pygame.key.get_pressed()
                if keystate[pygame.K_LEFT]:
                    self.str = "l"
                    if self.el:
                        self.image = load_image("sprites/elfish.png")
                    else:
                        self.image = load_image("sprites/player.png")
                    self.image = pygame.transform.scale(self.image, (200, 100))
                    self.rect.x -= self.speed
                if keystate[pygame.K_RIGHT]:
                    self.str = "r"
                    if self.el:
                        self.image = pygame.transform.flip(load_image("sprites/elfish.png"), True, False)
                    else:
                        self.image = pygame.transform.flip(load_image("sprites/player.png"), True, False)
                    self.image = pygame.transform.scale(self.image, (200, 100))
                    self.rect.x += self.speed
                if keystate[pygame.K_UP]:
                    self.rect.y -= self.speed
                if keystate[pygame.K_DOWN]:
                    self.rect.y += self.speed
                if self.rect.x > WIDTH:
                    self.rect.x = -90
                if self.rect.x < -190:
                    self.rect.x = WIDTH
                if self.rect.y > HEIGHT:
                    self.rect.y = -90
                if self.rect.y < -90:
                    self.rect.y = HEIGHT

        def newfish():
            count = sum(1 for f in fishes if isinstance(f, Fish))
            if count < 12:
                fish = Fish(from_right=random.choice([True, False]))
                all_sprites.add(fish, layer=1)
                fishes.add(fish)

        def neweel():
            e = Eel(from_right=random.choice([True, False]))
            all_sprites.add(e, layer=1)
            fishes.add(e)

        def newshark():
            s = Shark(from_right=random.choice([True, False]))
            all_sprites.add(s, layer=1)
            fishes.add(s)

        def newfisher():
            fi = Fisher(from_right=random.choice([True, False]))
            all_sprites.add(fi, layer=1)
            fishes.add(fi)

        def newfugu():
            fu = Fugu(from_right=random.choice([True, False]))
            all_sprites.add(fu, layer=1)
            fishes.add(fu)

        def newperl():
            if len(perls) < 15:
                p = Perl()
                all_sprites.add(p, layer=0)
                perls.add(p)

        def newgoldperl():
            p = Gold_Perl()
            all_sprites.add(p, layer=0)
            perls.add(p)

        def newheart():
            h = Heart()
            all_sprites.add(h, layer=2)
            hearts.add(h)

        def newgreenperl():
            p = Green_Perl()
            all_sprites.add(p, layer=0)
            perls.add(p)

        def newblueperl():
            p = Blue_Perl()
            all_sprites.add(p, layer=0)
            perls.add(p)

        while running:
            if game_over:
                GOLGPERL = pygame.USEREVENT + 1
                pygame.time.set_timer(GOLGPERL, 30000)
                EL = pygame.USEREVENT + 2
                pygame.time.set_timer(EL, 0)
                EeL_POW = pygame.USEREVENT + 3
                pygame.time.set_timer(EeL_POW, random.randint(10000, 15000))
                BIGSPEED = pygame.USEREVENT + 4
                pygame.time.set_timer(BIGSPEED, 3000)
                SMALLSPEED = pygame.USEREVENT + 5
                pygame.time.set_timer(SMALLSPEED, 3000)
                URCHIN = pygame.USEREVENT + 6
                pygame.time.set_timer(URCHIN, 0)
                FISH_EL = pygame.USEREVENT + 7
                pygame.time.set_timer(FISH_EL, 0)
                Fugu_POW = pygame.USEREVENT + 8
                pygame.time.set_timer(Fugu_POW, random.randint(25000, 45000))
                FUGU_EL = pygame.USEREVENT + 9
                pygame.time.set_timer(FUGU_EL, 0)
                BLUEPERL = pygame.USEREVENT + 12
                pygame.time.set_timer(BLUEPERL, random.randint(25000, 70000))
                GREENPERL = pygame.USEREVENT + 13
                pygame.time.set_timer(GREENPERL, random.randint(35000, 60000))
                SHARK = pygame.USEREVENT + 14
                pygame.time.set_timer(SHARK, random.randint(200000, 250000))
                FISHER = pygame.USEREVENT + 15
                pygame.time.set_timer(FISHER, random.randint(100000, 150000))
                BLACK = pygame.USEREVENT + 16
                pygame.time.set_timer(BLACK, 0)

                game_over = False
                all_sprites = pygame.sprite.LayeredUpdates()
                fishes = pygame.sprite.Group()
                perls = pygame.sprite.Group()
                hearts = pygame.sprite.Group()
                player = Player()
                urchin = Urchin()
                all_sprites.add(urchin, layer=2)
                all_sprites.add(player, layer=2)

                for i in range(5):
                    newperl()
                for i in range(8):
                    newfish()
                for i in range(player.live):
                    player.live_1 = i
                    newheart()

            clock.tick(FPS)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.WINDOWRESIZED:
                    WIDTH, HEIGHT = screen.get_size()
                    screen_rect = (0, 0, WIDTH, HEIGHT)
                    background = pygame.transform.scale(load_image("bg/game.png"), (WIDTH, HEIGHT))
                if event.type == GOLGPERL:
                    newgoldperl()
                if event.type == BLUEPERL:
                    newblueperl()
                if event.type == GREENPERL:
                    newgreenperl()
                if event.type == SHARK:
                    pygame.time.set_timer(SHARK, random.randint(200000, 250000))
                    for _ in range(random.randint(0, 3)):
                        newshark()
                if event.type == FISHER:
                    pygame.time.set_timer(FISHER, random.randint(100000, 150000))
                    newfisher()
                if event.type == EL:
                    pygame.time.set_timer(EL, 0)
                    if player.str == "r":
                        player.image = pygame.transform.flip(load_image("sprites/player.png"), True, False)
                    else:
                        player.image = load_image("sprites/player.png")
                    player.image = pygame.transform.scale(player.image, (200, 100))
                    player.el = False
                if event.type == EeL_POW:
                    pygame.time.set_timer(EeL_POW, random.randint(15000, 40000))
                    for _ in range(random.randint(0, 2)):
                        neweel()
                if event.type == Fugu_POW:
                    pygame.time.set_timer(Fugu_POW, random.randint(20000, 40000))
                    for _ in range(random.randint(0, 2)):
                        newfugu()
                if event.type == BIGSPEED:
                    pygame.time.set_timer(BIGSPEED, 0)
                    player.speed = 8
                if event.type == BLACK:
                    pygame.time.set_timer(BLACK, 0)
                    running = False
                if event.type == SMALLSPEED:
                    pygame.time.set_timer(SMALLSPEED, 0)
                    player.speed = 8
                if event.type == URCHIN:
                    pygame.time.set_timer(URCHIN, 0)
                    if urchin.speed_f == 1:
                        urchin.speedx = -1
                    else:
                        urchin.speedx = 1
                    urchin.el = False
                if event.type == FISH_EL:
                    pygame.time.set_timer(FISH_EL, 0)
                    player.el_f = False
                if event.type == FUGU_EL:
                    pygame.time.set_timer(FUGU_EL, 0)
                    player.el_fu = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_n and ppc == 0:
                        m_num += 1
                        if m_num >= len(musik):
                            m_num = 0
                        if not os.path.isfile(os.path.join(musik[m_num])):
                            print(f"file '{fullname}' not found")
                            sys.exit()
                        pygame.mixer.music.load(os.path.join(musik[m_num]))
                        pygame.mixer.music.play()
                    if event.key == pygame.K_p:
                        if ppc == 0:
                            pygame.mixer.music.pause()
                            ppc += 1
                        elif ppc == 1:
                            pygame.mixer.music.unpause()
                            ppc -= 1
                    if event.key == K_ESCAPE:
                        running = False
                if event.type == WINDOWRESIZED:
                    WIDTH, HEIGHT = screen.get_width(), screen.get_height()
                    background = pygame.transform.scale(background, (WIDTH, HEIGHT))
                if event.type == pygame.MOUSEBUTTONDOWN:
                    create_particles(pygame.mouse.get_pos())
                if player.live <= 0:
                    player.speed = 0
                    pygame.time.set_timer(BLACK, 200)

            if player.background == 0:
                background = pygame.transform.scale(load_image("bg/blood.png"), (WIDTH, HEIGHT))
            elif player.background == 2:
                background = pygame.transform.scale(load_image("bg/black.png"), (WIDTH, HEIGHT))
            elif player.background == 3:
                background = pygame.transform.scale(load_image("bg/game.png"), (WIDTH, HEIGHT))
                player.background = 1

            current_fish_count = sum(1 for f in fishes if isinstance(f, Fish))
            if current_fish_count < 6:
                for _ in range(6 - current_fish_count):
                    newfish()

            screen.blit(background, (0, 0))
            all_sprites.update()
            all_sprites.draw(screen)
            draw_text(screen, str(player.score), 40, 30, 2, "white")
            pygame.display.flip()

        pygame.quit()
        return player.score

    STATE = 'menu'

    class Player_user:
        def __init__(self, name):
            self.name = name
            self.score = 0

        def different_in_max_score(self, new_score):
            con = sqlite3.connect('players.db')
            result = con.cursor().execute(
                "SELECT score FROM player WHERE nickname=?", (self.name,)).fetchone()
            if result[0] < new_score:
                con.cursor().execute(
                    "UPDATE player SET score=? WHERE nickname=?", (new_score, self.name))
            con.commit()
            con.close()

        def game_start(self):
            self.score = game()
            self.different_in_max_score(self.score)

        def game_overd(self):
            con = sqlite3.connect('players.db')
            result = con.cursor().execute(
                "SELECT score FROM player WHERE nickname=?", (self.name,)).fetchone()
            con.close()
            total()

        def get_max_score(self):
            con = sqlite3.connect('players.db')
            result = con.cursor().execute(
                "SELECT score FROM player WHERE nickname=?", (self.name,)).fetchone()
            con.commit()
            con.close()
            return result[0]

    class PasswordError(Exception): pass
    class LengthError(PasswordError): pass
    class DigitError(PasswordError): pass
    class LetterError(PasswordError): pass
    class IdentityError(PasswordError): pass
    class EmptyNameError(PasswordError): pass
    class NicknameError(PasswordError): pass

    def menu():
        global WIDTH, HEIGHT
        pygame.init()
        pygame.display.set_caption("Aquarium")
        screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
        screen_rect = (0, 0, WIDTH, HEIGHT)
        pygame.display.set_icon(load_image("eel_zn1.ico"))
        manager = pygame_gui.UIManager((WIDTH, HEIGHT), "theme.json")

        def main_menu():
            global STATE, WIDTH, HEIGHT
            background = pygame.Surface((WIDTH, HEIGHT), pygame.RESIZABLE)
            background = load_image("bg/black.png")
            background = pygame.transform.scale(background, (WIDTH, HEIGHT))
            
            def resize_menu(width, height):
                elements = [ (menu_t, 1.0), (sign_in, 2.4), (sign_up, 3.4), (end, 4.4) ]
                btn_width = width / 3
                btn_height = height / 10
                for element, y_mult in elements:
                    element.set_dimensions((btn_width, btn_height))
                    element.set_relative_position((0, y_mult * height / 6))
        
            menu_t = UILabel(
                relative_rect=pygame.Rect((0, HEIGHT / 6), (WIDTH / 3, HEIGHT / 10)),
                text='Main menu', manager=manager, anchors={'centerx': 'centerx'}
            )
            sign_in = UIButton(
                relative_rect=pygame.Rect((0, 2.4 * HEIGHT / 6), (WIDTH / 3, HEIGHT / 10)),
                text='Sign in', manager=manager, anchors={'centerx': 'centerx'}
            )
            sign_up = UIButton(
                relative_rect=pygame.Rect((0, 3.4 * HEIGHT / 6), (WIDTH / 3, HEIGHT / 10)),
                text='Sign up', manager=manager, anchors={'centerx': 'centerx'}
            )
            end = UIButton(
                relative_rect=pygame.Rect((0, 4.4 * HEIGHT / 6), (WIDTH / 3, HEIGHT / 10)),
                text='Exit', manager=manager, anchors={'centerx': 'centerx'}
            )
            
            clock = pygame.time.Clock()
            run = True
            while run and STATE == 'menu':
                menu_t.show()
                sign_in.show()
                sign_up.show()
                end.show()
                time_delta = clock.tick(60) / 1000.0
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        run = False
                    if event.type == pygame_gui.UI_BUTTON_PRESSED:
                        if event.ui_element == sign_in:
                            sign_in.hide()
                            sign_up.hide()
                            end.hide()
                            menu_t.hide()
                            enter()
                        if event.ui_element == sign_up:
                            sign_in.hide()
                            sign_up.hide()
                            end.hide()
                            menu_t.hide()
                            registration()
                        if event.ui_element == end:
                            run = False
                    if event.type == pygame.VIDEORESIZE:
                        WIDTH, HEIGHT = screen.get_width(), screen.get_height()
                        manager.set_window_resolution((event.w, event.h))
                        background = pygame.transform.scale(background, (WIDTH, HEIGHT))
                        menu_t.hide()
                        sign_in.hide()
                        sign_up.hide()
                        end.hide()            
                        resize_menu(event.w, event.h)
                        menu_t.show()
                        sign_in.show()
                        sign_up.show()
                        end.show()             
                    manager.process_events(event)
                manager.update(time_delta)
                screen.blit(background, (0, 0))
                manager.draw_ui(screen)
                pygame.display.update()

        def registration():
            global WIDTH, HEIGHT
            background = load_image("bg/black.png")
            background = pygame.transform.scale(background, (WIDTH, HEIGHT))
                
            placeholder = pygame.Rect((0, 0), (10, 10))
            nickname = UITextEntryLine(relative_rect = placeholder, manager = manager)
            password = UITextEntryLine(relative_rect = placeholder, manager = manager)
            password.set_text_hidden(is_hidden = True)
            repeat_password = UITextEntryLine(relative_rect = placeholder, manager = manager)
            repeat_password.set_text_hidden(is_hidden = True)
            register = UIButton(relative_rect = placeholder, text = 'Sign up', manager = manager)
            log = UIButton(relative_rect = placeholder, text = 'Sign in instead', manager = manager)
            nick_text = UILabel(relative_rect = placeholder, text = 'Nickname:', manager = manager)
            pwd_text = UILabel(relative_rect = placeholder, text = 'Password:', manager = manager)
            pwd_repeat = UILabel(relative_rect=placeholder, text='Repeat the password:', manager=manager)
            clue = UILabel(relative_rect = placeholder, text = '', manager = manager)
            
            reg_layout = {
                nickname:        (1/10, 1.1/6,  1/4,   1/10),
                password:        (1/10, 2.4/6,  1/4,   1/10),
                repeat_password: (1/10, 3.7/6,  1/4,   1/10),
                register:        (7/10, 1/5,    1/5,   1/8),
                log:             (7/10, 3/5,    1/5,   1/8),
                nick_text:       (1/10, 1/10,   1/8,   1/15),
                pwd_text:        (1/10, 3.2/10, 1/8,   1/15),
                pwd_repeat:      (1/10, 5.4/10, 1/4,   1/15),
                clue:            (1/10, 8.4/10, 1/1.5, 1/15),
            }
            
            def resize_registration(width, height):
                for element, (rx, ry, rw, rh) in reg_layout.items():
                    element.set_dimensions((width * rw, height * rh))
                    element.set_relative_position((width * rx, height * ry))
            resize_registration(WIDTH, HEIGHT)
            
            def check_password():
                con = sqlite3.connect('players.db')
                result = con.cursor().execute(f"""SELECT password 
                  FROM player WHERE nickname=?""", (nickname.text,)).fetchall()
                clue.set_text('')
                try:
                    if nickname.text == "":
                        raise EmptyNameError
                    if result:
                        raise NicknameError
                    line = password.text
                    line2 = repeat_password.text
                    if line != line2:
                        raise IdentityError
                    f = False
                    if len(line) < 9:
                        raise LengthError
                    if line.lower() == line or line.upper() == line:
                        raise LetterError
                    for i in line:
                        if i in digits:
                            f = True
                            break
                    if not f:
                        raise DigitError
                except LetterError:
                    clue.set_text("Password must contain characters of both cases")
                except LengthError:
                    clue.set_text("Password must be more than 8 characters long")
                except DigitError:
                    clue.set_text("Password must contain numbers")
                except IdentityError:
                    clue.set_text("Passwords must match")
                except EmptyNameError:
                    clue.set_text("Username cannot be empty")
                except NicknameError:
                    clue.set_text("This username is taken. Please select another one")
                else:
                    clue.set_text("Congratulations, you have successfully signed up!")
                    return True

            def sign_up():
                con = sqlite3.connect('players.db')
                con.cursor().execute(
                  'INSERT INTO player (nickname, password, score) VALUES (?, ?, ?)',
                  (nickname.text, (hashlib.md5(password.text.encode())).hexdigest(), 0))
                con.commit()
                con.close()

            clock = pygame.time.Clock()
            running = True
            while running:
                nickname.show()
                password.show()
                repeat_password.show()
                register.show()
                nick_text.show()
                pwd_text.show()
                pwd_repeat.show()
                clue.show()
                log.show()
                time_delta = clock.tick(60) / 1000.0
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        running = False
                        nickname.hide()
                        password.hide()
                        repeat_password.hide()
                        register.hide()
                        nick_text.hide()
                        pwd_text.hide()
                        pwd_repeat.hide()
                        clue.hide()
                        log.hide()
                    if event.type == pygame_gui.UI_BUTTON_PRESSED:
                        if event.ui_element == register:
                            if check_password():
                                sign_up()
                        if event.ui_element == log:
                            running = False
                            nickname.hide()
                            password.hide()
                            repeat_password.hide()
                            register.hide()
                            nick_text.hide()
                            pwd_text.hide()
                            pwd_repeat.hide()
                            clue.hide()
                            log.hide()
                            enter()
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_ESCAPE:
                            running = False
                            nickname.hide()
                            password.hide()
                            repeat_password.hide()
                            register.hide()
                            nick_text.hide()
                            pwd_text.hide()
                            pwd_repeat.hide()
                            clue.hide()
                            log.hide()
                    if event.type == pygame.VIDEORESIZE:
                        WIDTH, HEIGHT = screen.get_width(), screen.get_height()
                        manager.set_window_resolution((event.w, event.h))
                        background = pygame.transform.scale(background, (WIDTH, HEIGHT))
                        nickname.hide()
                        password.hide()
                        repeat_password.hide()
                        register.hide()
                        nick_text.hide()
                        pwd_text.hide()
                        pwd_repeat.hide()
                        clue.hide()
                        log.hide()
                        resize_registration(event.w, event.h)
                        nickname.show()
                        password.show()
                        repeat_password.show()
                        register.show()
                        nick_text.show()
                        pwd_text.show()
                        pwd_repeat.show()
                        clue.show()
                        log.show()
                    manager.process_events(event)
                manager.update(time_delta)
                screen.blit(background, (0, 0))
                manager.draw_ui(screen)
                pygame.display.update()

        def enter():
            global STATE, WIDTH, HEIGHT, player
            background = load_image("bg/black.png")
            background = pygame.transform.scale(background, (WIDTH, HEIGHT))

            placeholder = pygame.Rect((0, 0), (10, 10))
            nick = UITextEntryLine(relative_rect = placeholder, manager = manager)
            password = UITextEntryLine(relative_rect = placeholder, manager = manager)
            password.set_text_hidden(is_hidden = True)
            enter_check = UIButton(relative_rect = placeholder, text = 'Sign in', manager = manager)
            reg = UIButton(relative_rect = placeholder, text = 'Sign up instead', manager = manager)
            nick_text = UILabel(relative_rect = placeholder, text = 'Nickname:', manager = manager)
            pwd_text = UILabel(relative_rect = placeholder, text = 'Password:', manager = manager)
            clue = UILabel(relative_rect = placeholder, text = '', manager = manager)
            
            login_layout = {
                nick:        (1/10, 1.4/5,  1/4,   1/10),
                password:    (1/10, 2.8/5,  1/4,   1/10),
                enter_check: (7/10, 1/5,    1/5,   1/8),
                reg:         (7/10, 3/5,    1/5,   1/8),
                nick_text:   (1/10, 2/10,   1/8,   1/15),
                pwd_text:    (1/10, 4.8/10, 1/8,   1/15),
                clue:        (1/10, 8.4/10, 1/1.5, 1/15),
            }

            def resize_login(width, height):
                for element, (rx, ry, rw, rh) in login_layout.items():
                    element.set_dimensions((width * rw, height * rh))
                    element.set_relative_position((width * rx, height * ry))
            resize_login(WIDTH, HEIGHT)
            
            def sign_in():
                con = sqlite3.connect('players.db')
                result = con.cursor().execute(f"""SELECT password 
                  FROM player WHERE nickname=?""", (nick.text,)).fetchall()
                con.close()
                clue.set_text('')
                if result:
                    if not (hashlib.md5(password.text.encode())).hexdigest() == result[0][0]:
                        clue.set_text("You have made a username/password mistake!")
                        return False
                    else:
                        return True
                else:
                    clue.set_text("You have made a username/password mistake!")
                    return False

            clock = pygame.time.Clock()
            running = True
            
            while running:
                nick.show()
                password.show()
                enter_check.show()
                nick_text.show()
                pwd_text.show()
                clue.show()
                reg.show()
                time_delta = clock.tick(60) / 1000.0
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        nick.hide()
                        password.hide()
                        enter_check.hide()
                        nick_text.hide()
                        pwd_text.hide()
                        clue.hide()
                        reg.hide()
                        running = False
                    if event.type == pygame_gui.UI_BUTTON_PRESSED:
                        if event.ui_element == enter_check:
                            if sign_in():
                                running = False
                                STATE = 'game'
                                nick.hide()
                                password.hide()
                                enter_check.hide()
                                nick_text.hide()
                                pwd_text.hide()
                                clue.hide()
                                reg.hide()
                                player = Player_user(nick.text)
                                player.game_start()
                                player.game_overd()
                        if event.ui_element == reg:
                            running = False
                            nick.hide()
                            password.hide()
                            enter_check.hide()
                            nick_text.hide()
                            pwd_text.hide()
                            clue.hide()
                            reg.hide()
                            registration()
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_ESCAPE:
                            running = False
                            nick.hide()
                            password.hide()
                            enter_check.hide()
                            nick_text.hide()
                            pwd_text.hide()
                            clue.hide()
                            reg.hide()
                    if event.type == pygame.VIDEORESIZE:
                        WIDTH, HEIGHT = screen.get_width(), screen.get_height()
                        manager.set_window_resolution((event.w, event.h))
                        background = pygame.transform.scale(background, (WIDTH, HEIGHT))
                        nick.hide()
                        password.hide()
                        enter_check.hide()
                        nick_text.hide()
                        pwd_text.hide()
                        clue.hide()
                        reg.hide()
                        resize_login(event.w, event.h)
                        nick.show()
                        password.show()
                        enter_check.show()
                        nick_text.show()
                        pwd_text.show()
                        clue.show()
                        reg.show()
                    manager.process_events(event)
                manager.update(time_delta)
                screen.blit(background, (0, 0))
                manager.draw_ui(screen)
                pygame.display.update()

        main_menu()

    menu()

except Exception as e:
    f = open("logs/" + f"{datetime.now().strftime("%d-%m-%Y %H-%M-%S")}" + ".txt", "w")
    f.write(str(e))
    f.close()
