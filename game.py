import pygame
import sys
import random

pygame.init()

info = pygame.display.Info()
WIDTH = info.current_w
HEIGHT = info.current_h
game_state = "PLAYING"
pygame.mixer.music.load("bgm.wav")
pygame.mixer.music.play(-1)
pygame.mixer.music.set_volume(0.5)
selected_skills = []


CENTER_X, CENTER_Y = WIDTH // 2, HEIGHT // 2
TILE_SIZE = 192

WHITE = (255, 255, 255)

screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
font = pygame.font.SysFont("Arial", 24, bold = True)


class Entity:
    def __init__(self, x, y, image_path, hp, dmg):
        self.pos = pygame.Vector2(x, y)
        self.hp = hp
        self.dmg = dmg
        try:
            self.image = pygame.image.load(image_path).convert_alpha()
            # self.image = pygame.transform.scale(self.image, (80,80))
        except:
            self.image = pygame.Surface((50, 50))
            self.image.fill((255, 0, 0))

        self.rect = self.image.get_rect(center=(self.pos.x,self.pos.y))
        self.speed = 5

    def draw(self, surface, camera_x, camera_y):
        screen_x = self.pos.x - camera_x
        screen_y = self.pos.y - camera_y
        surface.blit(self.image, (screen_x, screen_y))


class Player(Entity):
    def __init__(self, x, y, image_path):
        super().__init__(x, y, image_path, hp = 30, dmg = 10)
        self.max_hp = 30
        self.bullets = []
        self.shoot_timer = 0
        self.cooldown = 40
        self.xp = 0
        self.level = 1
        self.xp_to_level_up = 50
        self.armor = 0
        self.dmg_cd = 120
        
    def check_level_up(self):
        global game_state, selected_skills
        if self.xp >= self.xp_to_level_up:
            self.level += 1
            self.xp -= self.xp_to_level_up
            self.xp_to_level_up = int(self.xp_to_level_up * 1.1)
            self.hp = self.max_hp
            selected_skills = random.sample(all_skills, 3)
            game_state = "LEVEL_UP"

    def draw_ui(self,surface):
   
        xpfont = pygame.font.SysFont("Arial", 16)

        fill_xp = (self.xp / self.xp_to_level_up) * WIDTH
        pygame.draw.rect(surface, (37, 0, 37, 180), (0, HEIGHT - 20, WIDTH, 20))
        pygame.draw.rect(surface, (230, 140, 0), (0, HEIGHT - 20, fill_xp, 20))
        
        BAR_WIDTH = 300
        fill_hp = (self.hp / self.max_hp) * BAR_WIDTH
        pygame.draw.rect(surface, (255, 0, 0), (20, 30, BAR_WIDTH, 20))
        pygame.draw.rect(surface, (0, 255, 0), (20, 30, max(0, fill_hp), 20))
        pygame.draw.rect(surface, (0, 0, 0), (20, 30, BAR_WIDTH, 20), 2)
        
        Score_ui = font.render(f"{minutes:02}:{seconds:02}", True, WHITE )
        Score_ui_rect = Score_ui.get_rect(center=(WIDTH // 2, 20))
        screen.blit(Score_ui, Score_ui_rect)
        
        
        hp_ui = font.render(f"HP :{int(player.hp)} / {int(player.max_hp)}", True, WHITE )
        level_ui = font.render(f"Level : {self.level}", True, WHITE )
        xp_ui = xpfont.render(f"{int(self.xp)} / {int(self.xp_to_level_up)}", True, WHITE )
        screen.blit(hp_ui, (20, 0))
        screen.blit(level_ui, (20, 50))
        screen.blit(xp_ui, (WIDTH // 2, HEIGHT - 18))


    def shoot(self, target_pos):
        if self.shoot_timer <= 0:
            new_bullet = Bullet(self.pos.x, self.pos.y, target_pos, self.dmg)
            self.bullets.append(new_bullet)
            sound_effect = pygame.mixer.Sound("laserShoot.wav")
            sound_effect.play()
            self.shoot_timer = self.cooldown
        else:
            self.shoot_timer -= 1

    def move(self, keys):
        direction = pygame.Vector2(0, 0)
        if keys[pygame.K_a]:
            direction.x -= 1
        if keys[pygame.K_d]:
            direction.x += 1
        if keys[pygame.K_w]:
            direction.y -= 1
        if keys[pygame.K_s]:
            direction.y += 1

        if direction.length() > 0:
            direction = direction.normalize() * self.speed
            self.pos += direction


try:
    tile_img = pygame.image.load("map.png").convert()
    tile_img = pygame.transform.scale(tile_img, (TILE_SIZE, TILE_SIZE))
except:
    tile_img = pygame.Surface((TILE_SIZE, TILE_SIZE))
    tile_img.fill((34, 139, 34))



class Bullet(Entity):
    def __init__(self, x, y, target_pos, dmg_pow):
        super().__init__(x, y, "bullet.png", hp=1, dmg = dmg_pow)
        self.speed = 10
        self.pos = pygame.Vector2(x,y)

        start_pos = pygame.Vector2(x,y)
        end_pos = pygame.Vector2(target_pos)
        
        direction_vec = end_pos - start_pos
        if direction_vec.length() > 0:
            self.direction = direction_vec.normalize()
        else:
            self.direction = pygame.Vector2(1, 0)

    def update(self):
        self.pos += self.direction * self.speed

        self.rect.center = (self.pos.x, self.pos.y)

class Skill:
    def __init__(self,name,description,image_path):
        self.name = name
        self.description = description
        self.level = 0
        self.image = pygame.image.load(image_path).convert_alpha()
        self.image = pygame.transform.scale(self.image, (80,80))
        
    def apply(self, player):
        self.level += 1
        
class SpeedBoots(Skill):
    def __init__(self):
        super().__init__("Speed Boots", "+5% Move Speed", "SpeedBoots.png")

        
    def apply(self,player):
        super().apply(player)
        player.speed = player.speed + (player.speed * 5 / 100)
        
class RapidFire(Skill):
    def __init__(self):
        super().__init__("Rapid Fire", "-10% Bullet Cooldown", "RapidFire.png")
        
    def apply(self, player):
        super().apply(player)
        player.cooldown = player.cooldown - (player.cooldown  * 10/ 100)

class PowerShot(Skill):
    def __init__(self):
        super().__init__("Power Shot", "+3% Bullet Damage", "PowerShot.png")
        
    def apply(self, player):
        super().apply(player)
        player.dmg = player.dmg + (player.dmg  * 3 / 100)

class Vitality(Skill):
    def __init__(self):
        super().__init__("Vitality", "+10% Health", "Vitality.png")
        
    def apply(self, player):
        super().apply(player)
        player.max_hp = player.max_hp + (player.max_hp  * 10/ 100)

class IronArmor(Skill):
    def __init__(self):
        super().__init__("Iron Armor", "+2 Armor", "IronArmor.png")
        
    def apply(self, player):
        super().apply(player)
        player.armor += 2
    
all_skills = [SpeedBoots(), RapidFire(), PowerShot(), Vitality(), IronArmor()]        
        
class Enemy(Entity):
    def __init__(self, x, y, image_path, hp, dmg):
        super().__init__(x, y, image_path, hp, dmg)
        self.speed = 2

    def update(self, player_pos, other_enemies):
        direction = player_pos - self.pos

        if direction.length() > 0:
            direction = direction.normalize()
            self.pos += direction * self.speed
            
        for other in other_enemies:
            if other is not self:
                dist = self.pos.distance_to(other.pos)
                if dist < 64: # Sesuaikan angka ini dengan lebar sprite musuhmu
                    push_vector = self.pos - other.pos
                    if push_vector.length() > 0:
                        self.pos += push_vector.normalize() * 1.2 # Kekuatan dorong

        self.rect.topleft = (self.pos.x, self.pos.y)

player = Player(0, 0, "PlayerSprite.png")
clock = pygame.time.Clock()
enemies = []
enemy_sprites = ["EnemySprite.png", "EnemySprite2.png"]
spawn_timer = 0
# spawn_cooldown = 120
TimeScore = 0
last_print = -1


overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
overlay.fill((0, 0, 0, 150))

pause = pygame.image.load("pause_ui.png").convert_alpha()
pause_rect = pause.get_rect()
pause_rect.topright = (WIDTH - 20, 20)

resume = pygame.image.load("resume_ui.png").convert_alpha()
resume_rect = resume.get_rect()
resume_rect.center = (CENTER_X, CENTER_Y)

retry = pygame.image.load("Retry.png").convert_alpha()
retry_rect = retry.get_rect()
retry_rect.center = (CENTER_X, CENTER_Y)

quit_ui = pygame.image.load("Quit.png").convert_alpha()
quit_ui_rect = quit_ui.get_rect()
quit_ui_rect.center = (CENTER_X, CENTER_Y + 96)

def draw_skill_menu():
    screen.blit(overlay, (0,0))

    for i, skill in enumerate(selected_skills):
        rect = pygame.Rect(CENTER_X - 200, 200 + (i * 120), 400 , 100 )
        pygame.draw.rect(screen, (50, 50, 50), rect, border_radius=10)
        pygame.draw.rect(screen, (50, 50, 50), rect, 3, border_radius=10)
        
        txt = font.render(f"{skill.name} (Lv.{skill.level})", True, WHITE )
        desc = font.render(f"{skill.description}", True, (200,200,200))
        img = skill.image

        
        screen.blit(img, (rect.x + 10, rect.y + 10))
        screen.blit(txt, (rect.x + 100, rect.y + 20))
        screen.blit(desc, (rect.x + 100, rect.y + 50))
        
def reset_game():
    global player, enemies, spawn_timer, TimeScore, Score, game_state
    player = Player(CENTER_X, CENTER_Y, "PlayerSprite.png")
    enemies = []
    player.bullets = [] # Jangan lupa bersihin peluru lama juga
    spawn_timer = 0
    TimeScore = 0
    Score = 360
    game_state = "PLAYING"
    
running = True
reset_game()
while running:
    
    screen.fill(WHITE)
    
    
    mouse_pos = pygame.mouse.get_pos()
    
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE and game_state == "PLAYING":
                game_state = "PAUSED"
            elif game_state == "PAUSED" and event.key == pygame.K_ESCAPE:
                game_state = "PLAYING"
                
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if pause_rect.collidepoint(event.pos) and game_state == "PLAYING":
                    game_state = "PAUSED"
                elif resume_rect.collidepoint(event.pos) and game_state == "PAUSED":
                    game_state = "PLAYING"
                elif retry_rect.collidepoint(event.pos) and game_state == "GAME_OVER" :
                    reset_game()
                elif quit_ui_rect.collidepoint(event.pos) and (game_state == "PAUSED" or game_state == "GAME_OVER") :
                    running = False
        
        if game_state == "LEVEL_UP" and event.type == pygame.MOUSEBUTTONDOWN:
            for i in range(len(selected_skills)):
                rect = pygame.Rect(CENTER_X - 200, 200 + (i * 120), 500, 100)
                if rect.collidepoint(mouse_pos):
                    selected_skills[i].apply(player)
                    game_state = "PLAYING"
                    
    if game_state == "PLAYING":
        keys = pygame.key.get_pressed()
        player.move(keys)
        player.check_level_up()
        player.rect.topleft = (player.pos.x, player.pos.y)
        spawn_timer += 1
        TimeScore += 1
        Score = TimeScore // 60
        minutes = Score // 60
        seconds = Score % 60
        player.dmg_cd -= 1
        
        difficulty_scale = minutes ** 1.3
        
        current_enemy_hp = int(50 + difficulty_scale)
        current_enemy_dmg = int(5 + difficulty_scale)
        current_enemy_xp = int(20 + difficulty_scale)

        current_spawn_cooldown = max(30, 120 - difficulty_scale)
        camera_x = player.pos.x - CENTER_X
        camera_y = player.pos.y - CENTER_Y
        
        world_mouse_pos = (mouse_pos[0] + camera_x, mouse_pos[1] +camera_y)
        player.shoot(world_mouse_pos)
        player.shoot_timer -= 1 // 60

        if spawn_timer >= current_spawn_cooldown:
            angle = random.uniform(0, 360)
            spawn_offset = pygame.Vector2(WIDTH // 1.2, 0).rotate(angle)
            spawn_pos = player.pos + spawn_offset

            random_image = random.choice(enemy_sprites)

            new_enemy = Enemy(spawn_pos.x, spawn_pos.y, random_image, hp=current_enemy_hp, dmg=current_enemy_dmg)
            new_enemy.current_enemy_xp = current_enemy_xp
            enemies.append(new_enemy)
            spawn_timer = 0

        for b in player.bullets[:]:
            b.update()
            if b.pos.distance_to(player.pos) > WIDTH :player.bullets.remove(b)

            for e in enemies[:]:
                if b.rect.colliderect(e.rect):
                    e.hp -= b.dmg
                    if b in player.bullets:
                        player.bullets.remove(b)
                    if e.hp <= 0:
                        enemies.remove(e)
                        player.xp += current_enemy_xp
                        
        for e in enemies[:]:
            e.update(player.pos, enemies)

            if e.rect.colliderect(player.rect):
                if player.dmg_cd <= 0:
                    player.hp -= max(1, e.dmg - player.armor * .6)
                    player.dmg_cd = 60
       
        if minutes > last_print :
            print(f"minutes :  {minutes}")
            print("HP" ,current_enemy_hp)
            print("dmg", current_enemy_dmg)
            print("xp", current_enemy_xp)
            print("cd", current_spawn_cooldown)
            
            last_print = minutes

    offset_tile_x = -(camera_x % TILE_SIZE)
    offset_tile_y = -(camera_y % TILE_SIZE)
  
    for x in range(-1, (WIDTH // TILE_SIZE) + 2):
        for y in range(-1, (HEIGHT // TILE_SIZE) + 2):
            draw_x = offset_tile_x + (x * TILE_SIZE)
            draw_y = offset_tile_y + (y * TILE_SIZE)
            screen.blit(tile_img, (draw_x, draw_y))
            
    for b in player.bullets: b.draw(screen, camera_x, camera_y)
    for e in enemies: e.draw(screen, camera_x, camera_y)
    player.draw(screen, camera_x, camera_y)
    player.draw_ui(screen)

    if game_state == "GAME_OVER":
        screen.blit(overlay, (0,0))
        pygame.mixer.music.set_volume(0.2)
        pause_font = pygame.font.SysFont("Arial", 128)
        text_surf = pause_font.render("Game Over", True, WHITE)
        
        text_rect = text_surf.get_rect(center =(WIDTH // 2, HEIGHT // 2 - 96))
        
        ui_bg_rect = pygame.Surface((250, 64), pygame.SRCALPHA)
        pygame.draw.rect(ui_bg_rect, (0,0,0, 100), (0, 0, 250, 64), border_radius = 10 )

        screen.blit(text_surf,text_rect )
        screen.blit(ui_bg_rect, (CENTER_X - 125,CENTER_Y - 32))
        screen.blit(retry, retry_rect)
        screen.blit(text_surf,text_rect )
        screen.blit(ui_bg_rect, (CENTER_X - 125,CENTER_Y + 64))
        screen.blit(quit_ui, quit_ui_rect)

    
    if game_state == "PLAYING":
        screen.blit(pause, pause_rect)

    if game_state == "LEVEL_UP":
        draw_skill_menu()
        
    if game_state == "PAUSED":
        screen.blit(overlay, (0,0))
        pygame.mixer.music.set_volume(0.2)
        pause_font = pygame.font.SysFont("Arial", 64)
        text_surf = pause_font.render("Game Paused", True, WHITE)
        
        text_rect = text_surf.get_rect(center =(WIDTH // 2, HEIGHT // 2 - 128))
        
        ui_bg_rect = pygame.Surface((250, 64), pygame.SRCALPHA)
        pygame.draw.rect(ui_bg_rect, (0,0,0, 100), (0, 0, 250, 64), border_radius = 10 )
        
        screen.blit(text_surf,text_rect )
        screen.blit(ui_bg_rect, (CENTER_X - 125,CENTER_Y - 32))
        screen.blit(resume, resume_rect)
        screen.blit(ui_bg_rect, (CENTER_X - 125,CENTER_Y + 64))
        screen.blit(quit_ui, quit_ui_rect)
        
    if player.hp <= 0:
        player.hp = 0
        game_state = "GAME_OVER"

    pygame.display.update()
    clock.tick(60)

pygame.quit()
sys.exit()
