import pygame
import os
import time
import random
pygame.font.init()
pygame.mixer.init()

WIDTH, HEIGHT = 750, 750
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Lunar legends")

pygame.mixer.music.load(os.path.join("assets", "z-battle-227609.mp3"))
pygame.mixer.music.set_volume(0.5)  
pygame.mixer.music.play(loops=-1, start=0.0)  


red = pygame.image.load(os.path.join("assets", "RmRqI8F911SXYUQI4Itx3hmwNSm3e185i5r9UGWn-removebg-preview (2).png"))
green = pygame.image.load(os.path.join("assets", "RmRqI8F911SXYUQI4Itx3hmwNSm3e185i5r9UGWn-removebg-preview.png"))
blue = pygame.image.load(os.path.join("assets", "Screenshot_2024-10-03_102101-removebg-preview.png"))
USER_SPACE_SHIP = pygame.image.load(os.path.join("assets", "download__1_-removebg-preview.png"))

explosion_img = pygame.image.load(os.path.join("assets", "explosion.png"))
explosion_img = pygame.transform.scale(explosion_img, (50, 50))  

red_laser = pygame.image.load(os.path.join("assets", "pixel_laser_red.png"))
green_laser = pygame.image.load(os.path.join("assets", "pixel_laser_green.png"))
blue_laser = pygame.image.load(os.path.join("assets", "pixel_laser_blue.png"))
USER_LASER = pygame.image.load(os.path.join("assets", "download-removebg-preview.png"))

MENU_BG = pygame.image.load(os.path.join("assets", "menu_bg.png"))

BG = pygame.transform.scale(pygame.image.load(os.path.join("assets", "462707-universe-galaxy-space-stars.jpg")), (WIDTH, HEIGHT))

class Laser:
    def __init__(self, x, y, img):
        self.x = x
        self.y = y
        self.img = img
        self.mask = pygame.mask.from_surface(self.img)

    def draw(self, window):
        window.blit(self.img, (self.x, self.y))

    def move(self, vel):
        self.y += vel

    def off_screen(self, height):
        return not(self.y <= height and self.y >= 0)

    def collision(self, obj):
        return collide(self, obj)


class Ship:
    COOLDOWN = 30

    def __init__(self, x, y, health=100):
        self.x = x
        self.y = y
        self.health = health
        self.ship_img = None
        self.laser_img = None
        self.lasers = []
        self.cool_down_counter = 0

    def draw(self, window):
        window.blit(self.ship_img, (self.x, self.y))
        for laser in self.lasers:
            laser.draw(window)

    def move_lasers(self, vel, obj, explosions):
        self.cooldown()
        for laser in self.lasers:
            laser.move(vel)
            if laser.off_screen(HEIGHT):
                self.lasers.remove(laser)
            elif laser.collision(obj):
                explosions.append((laser.x, laser.y, pygame.time.get_ticks()))  # Add explosion position and start time
                obj.health -= 10
                self.lasers.remove(laser)

    def cooldown(self):
        if self.cool_down_counter >= self.COOLDOWN:
            self.cool_down_counter = 0
        elif self.cool_down_counter > 0:
            self.cool_down_counter += 1

    def shoot(self):
        if self.cool_down_counter == 0:
            laser = Laser(self.x, self.y, self.laser_img)
            self.lasers.append(laser)
            self.cool_down_counter = 1
            
    def shoot(self):
        if self.cool_down_counter == 0:
            laser_left = Laser(self.x + 5, self.y, self.laser_img)
            laser_right = Laser(self.x + self.get_width() - 45, self.y, self.laser_img)
            self.lasers.append(laser_left)
            self.lasers.append(laser_right)
            self.cool_down_counter = 1


    def get_width(self):
        return self.ship_img.get_width()

    def get_height(self):
        return self.ship_img.get_height()


class Player(Ship):
    def __init__(self, x, y, health=100):
        super().__init__(x, y, health)
        self.ship_img = USER_SPACE_SHIP
        self.laser_img = USER_LASER
        self.mask = pygame.mask.from_surface(self.ship_img)
        self.max_health = health

    def move_lasers(self, vel, objs, explosions):
        self.cooldown()
        for laser in self.lasers:
            laser.move(vel)
            if laser.off_screen(HEIGHT):
                self.lasers.remove(laser)
            else:
                for obj in objs:
                    if laser.collision(obj):
                        explosions.append((obj.x,obj.y,pygame.time.get_ticks()))
                        objs.remove(obj)
                        if laser in self.lasers:
                            self.lasers.remove(laser)

    def draw(self, window):
        super().draw(window)
        self.healthbar(window)

    def healthbar(self, window):
        pygame.draw.rect(window,(255,0,0),(self.x, self.y + self.ship_img.get_height() + 10, self.ship_img.get_width(), 10))
        pygame.draw.rect(window,(0,255,0),(self.x, self.y + self.ship_img.get_height() + 10, self.ship_img.get_width() * (self.health/self.max_health), 10))


class Enemy(Ship):
    # Modify the COLOR_MAP to include the enemy lasers
    COLOR_MAP = {
                "red": (red, red_laser),
                "green": (green, green_laser),
                "blue": (blue, blue_laser)
                }

    def __init__(self, x, y, color, health=100):
        super().__init__(x, y, health)
        self.ship_img, self.laser_img = self.COLOR_MAP[color]
        self.mask = pygame.mask.from_surface(self.ship_img)

    def move(self, vel):
        self.y += vel

    def shoot(self):
        if self.cool_down_counter == 0:
            laser = Laser(self.x-20, self.y, self.laser_img)
            self.lasers.append(laser)
            self.cool_down_counter = 1


def collide(obj1, obj2):
    offset_x = obj2.x - obj1.x
    offset_y = obj2.y - obj1.y
    return obj1.mask.overlap(obj2.mask, (offset_x, offset_y)) != None
def pause_menu():
    """
    Displays the pause menu and waits for user input to resume or quit.
    """
    paused = True
    title_font = pygame.font.SysFont("comicsans", 70)

    while paused:
        WIN.blit(BG, (0, 0))
        title_label = title_font.render("Game Paused", 1, (255, 255, 255))
        WIN.blit(title_label, (WIDTH / 2 - title_label.get_width() / 2, 200))

        # Button dimensions and colors
        button_width, button_height = 200, 50
        resume_button_color = (0, 128, 0)
        resume_hover_color = (0, 255, 0)
        quit_button_color = (128, 0, 0)
        quit_hover_color = (255, 0, 0)
        text_color = (255, 255, 255)

        # Draw "Resume" button
        if draw_button(WIN, "Resume", WIDTH / 2 - button_width / 2, 300, button_width, button_height, resume_button_color, resume_hover_color, text_color):
            paused = False  

        # Draw "Quit" button
        if draw_button(WIN, "Quit", WIDTH / 2 - button_width / 2, 400, button_width, button_height, quit_button_color, quit_hover_color, text_color):
            pygame.quit()
            quit()

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()


def main():
    run = True
    FPS = 60
    level = 0
    lives = 5
    main_font = pygame.font.SysFont("comicsans", 50)
    lost_font = pygame.font.SysFont("comicsans", 60)
    explosions=[]
    enemies = []
    wave_length = 5
    enemy_vel = 1

    player_vel = 5
    laser_vel = 5

    player = Player(300, 630)

    clock = pygame.time.Clock()

    lost = False
    lost_count = 0

    def redraw_window():
        WIN.blit(BG, (0, 0))

        lives_label = main_font.render(f"Lives: {lives}", 1, (255, 255, 255))
        level_label = main_font.render(f"Level: {level}", 1, (255, 255, 255))

        WIN.blit(lives_label, (10, 10))
        WIN.blit(level_label, (WIDTH - level_label.get_width() - 10, 10))

        for enemy in enemies:
            enemy.draw(WIN)
        player.draw(WIN)

        # Handle explosions
        current_time = pygame.time.get_ticks()
        for explosion in explosions[:]:
            explosion_x,explosion_y,explosion_time=explosion
            if current_time - explosion_time > 300:  # Explosion lasts for 0.3 second (300 ms)
                explosions.remove(explosion)  # Remove expired explosions
            else:
                WIN.blit(explosion_img, (explosion_x, explosion_y))  # Draw explosion

        if lost:
            lost_label = lost_font.render("You Lost!!", 1, (255, 0, 0))
            WIN.blit(lost_label, (WIDTH / 2 - lost_label.get_width() / 2, 350))

        pygame.display.update()

    while run:
        clock.tick(FPS)
        redraw_window()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:  # Press "P" to pause
                    pause_menu()

        if lives <= 0 or player.health <= 0:
            lost = True
            lost_count += 1

        if lost:
            if lost_count > FPS * 3:
                run = False
            else:
                continue

        if len(enemies) == 0:
            level += 1
            wave_length += 10
            for i in range(wave_length):
                enemy = Enemy(random.randrange(50, WIDTH - 100), random.randrange(-1500, -100), random.choice(["red", "blue", "green"]))
                enemies.append(enemy)
                player.health = player.max_health

        keys = pygame.key.get_pressed()
        if keys[pygame.K_a] and player.x - player_vel > 0:  # left
            player.x -= player_vel
        if keys[pygame.K_d] and player.x + player_vel + player.get_width() < WIDTH:  # right
            player.x += player_vel
        if keys[pygame.K_w] and player.y - player_vel > 0:  # up
            player.y -= player_vel
        if keys[pygame.K_s] and player.y + player_vel + player.get_height() + 15 < HEIGHT:  # down
            player.y += player_vel
        if keys[pygame.K_SPACE]:
            player.shoot()

        
        for enemy in enemies[:]:
            enemy.move(enemy_vel)
            enemy.move_lasers(laser_vel, player,explosions)

            if random.randrange(0, 2 * 60) == 1:
                enemy.shoot()

            if collide(enemy, player):
                player.health -= 10
                enemies.remove(enemy)
            elif enemy.y + enemy.get_height() > HEIGHT:
                lives -= 1
                enemies.remove(enemy)

        player.move_lasers(-laser_vel, enemies,explosions)



def draw_button(window, text, x, y, width, height, base_color, hover_color, text_color):
    """
    Draws a button with hover effect.
    """
    mouse_pos = pygame.mouse.get_pos()
    click = pygame.mouse.get_pressed()

    # Change button color on hover
    if x < mouse_pos[0] < x + width and y < mouse_pos[1] < y + height:
        pygame.draw.rect(window, hover_color, (x, y, width, height))
        if click[0]:  
            return True
    else:
        pygame.draw.rect(window, base_color, (x, y, width, height))

    # Add text to the button
    font = pygame.font.SysFont("comicsans", 30)
    label = font.render(text, 1, text_color)
    window.blit(label, (x + (width - label.get_width()) / 2, y + (height - label.get_height()) / 2))

    return False


def main_menu():
    title_font = pygame.font.SysFont("comicsans", 70)
    run = True
    
    pygame.mixer.music.play(-1)  # Loop the music indefinitely
    
    # Load and scale the menu background image
    MENU_BG = pygame.image.load(os.path.join("assets", "menu_bg.png"))
    MENU_BG = pygame.transform.scale(MENU_BG, (WIDTH, HEIGHT))  

    while run:
        # Draw the menu background image
        WIN.blit(MENU_BG, (0, 0)) 

        # Title
        title_label = title_font.render("Lunar Legends", 1, (255, 255, 255))
        WIN.blit(title_label, (WIDTH / 2 - title_label.get_width() / 2, 100))

        # Button dimensions and colors
        button_width, button_height = 200, 50
        play_button_color = (0, 128, 0)
        play_hover_color = (0, 255, 0)
        options_button_color = (0, 0, 128)
        options_hover_color = (0, 0, 0)
        exit_button_color = (0, 0, 0)
        exit_hover_color = (0, 0, 0)
        text_color = (255, 255, 255)

        # Draw "Play" button
        if draw_button(WIN, "Play", WIDTH / 2 - button_width / 2, 250, button_width, button_height, play_button_color, play_hover_color, text_color):
            main()  

        # Draw "Options" button
        if draw_button(WIN, "Help", WIDTH / 2 - button_width / 2, 350, button_width, button_height, options_button_color, options_hover_color, text_color):
            options_menu()  

        # Draw "Exit" button
        if draw_button(WIN, "Exit", WIDTH / 2 - button_width / 2, 450, button_width, button_height, exit_button_color, exit_hover_color, text_color):
            run = False  

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

    pygame.quit()


def options_menu():
    """
    Displays the options menu with instructions on how to move the ship and shoot the laser.
    """
    options_font = pygame.font.SysFont("comicsans", 50)
    instruction_font = pygame.font.SysFont("comicsans", 30)
    run = True

    # Load and scale the options menu background
    MENU_BG = pygame.image.load(os.path.join("assets", "menu_bg.png"))
    MENU_BG = pygame.transform.scale(MENU_BG, (WIDTH, HEIGHT))  

    while run:
        # Draw the options menu background
        WIN.blit(MENU_BG, (0, 0))  

        # Title
        options_label = options_font.render("HELP", 1, (255, 215, 0))
        WIN.blit(options_label, (WIDTH / 2 - options_label.get_width() / 2, 50))

        # Instructions for movement and shooting
        move_label = instruction_font.render("Move Ship: W (Up), A (Left), S (Down), D (Right)", 1, (255, 215, 0))
        shoot_label = instruction_font.render("Shoot Laser: SPACEBAR", 1, (255, 215, 0))
        pause_label=instruction_font.render("pause: click (p)",1,(255, 215, 0))

        WIN.blit(move_label, (WIDTH / 2 - move_label.get_width() / 2, 200))
        WIN.blit(shoot_label, (WIDTH / 2 - shoot_label.get_width() / 2, 250))
        WIN.blit(pause_label,(WIDTH / 2 - pause_label.get_width() / 2, 300))

        # Draw "Back" button
        button_width, button_height = 200, 50
        back_button_color = (128, 0, 0)
        back_hover_color = (255, 0, 0)
        text_color = (255, 255, 255)

        if draw_button(WIN, "Back", WIDTH / 2 - button_width / 2, 500, button_width, button_height, back_button_color, back_hover_color, text_color):
            return  

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()


def pause_menu():
    """
    Displays the pause menu and waits for user input to resume or quit.
    """
    paused = True
    title_font = pygame.font.SysFont("comicsans", 70)

    while paused:
        # Draw the pause menu background image

        title_label = title_font.render("GAME PAUSED", 1, (255, 255, 255))
        WIN.blit(title_label, (WIDTH / 2 - title_label.get_width() / 2, 200))

        # Button dimensions and colors
        button_width, button_height = 200, 50
        resume_button_color = (0, 128, 0)
        resume_hover_color = (0, 255, 0)
        quit_button_color = (128, 0, 0)  
        quit_hover_color = (255, 0, 0)
        text_color = (255, 255, 255)

        # Draw "Resume" button
        if draw_button(WIN, "Resume", WIDTH / 2 - button_width / 2, 300, button_width, button_height, resume_button_color, resume_hover_color, text_color):
            paused = False  

        # Draw "Quit" button
        if draw_button(WIN, "Quit", WIDTH / 2 - button_width / 2, 400, button_width, button_height, quit_button_color, quit_hover_color, text_color):
            pygame.quit()
            quit()

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                quit()

main_menu()