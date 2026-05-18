import pygame
import random
from settings import *

class Player(pygame.sprite.Sprite):
    def __init__(self, saved_max_hp=1.0):
        super().__init__()
        self.run_frames = [pygame.transform.scale(pygame.image.load(img).convert_alpha(), PLAYER_SIZE) 
                          for img in ASSETS["player_run"]]
        self.frame_index = 0
        self.animation_speed = 0.15
        self.facing_right = True
        self.image = self.run_frames[0]
        self.rect = self.image.get_rect(center=(WIDTH // 4, HEIGHT // 2))
        
        self.speed = PLAYER_SPEED
        self.velocity = pygame.math.Vector2(0, 0)
        self.friction = 0.85
        self.acceleration = 1.2
        
        self.beam_damage = BEAM_DAMAGE
        self.beam_range = BEAM_RANGE
        self.magnet_range = MAGNET_RANGE
        self.dash_damage_unlocked = False 
        self.charge_level_mult = 1.5 
        
        self.ult_unlocked = False
        self.ult_ready = True
        self.ult_cooldown = 0
        self.max_ult_cooldown = 1800 
        self.light_radius = RADIUS_BASE_LIGHT
        self.light_lvls = 0

        self.max_hp = saved_max_hp 
        self.hp = self.max_hp 
        self.facing = pygame.math.Vector2(1, 0) 
        self.charging, self.is_dashing = False, False
        self.charge_level = 0

        self.lvls = {"speed": 0, "beam": 0, "range": 0, "magnet": 0, "hp": 0, "light": 0}

    def animate(self):
        if self.velocity.length() > 0.5 or self.is_dashing:
            self.frame_index += self.animation_speed
            if self.frame_index >= len(self.run_frames): self.frame_index = 0
        else: self.frame_index = 0 
        img = self.run_frames[int(self.frame_index)]
        self.image = pygame.transform.flip(img, True, False) if not self.facing_right else img

    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:  self.facing_right = False
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]: self.facing_right = True

        if not self.ult_ready:
            self.ult_cooldown -= 1
            if self.ult_cooldown <= 0: self.ult_ready = True

        if not self.is_dashing:
            move_input = pygame.math.Vector2(0, 0)
            if keys[pygame.K_UP] or keys[pygame.K_w]:    move_input.y = -1
            if keys[pygame.K_DOWN] or keys[pygame.K_s]:  move_input.y = 1
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:  move_input.x = -1
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]: move_input.x = 1

            if move_input.length() > 0:
                move_input = move_input.normalize()
                self.velocity += move_input * self.acceleration
                self.facing = move_input.normalize()
            if self.velocity.length() > self.speed: self.velocity.scale_to_length(self.speed)
            self.velocity *= self.friction
            self.rect.center += self.velocity

            if keys[pygame.K_SPACE]:
                self.charging = True
                if self.charge_level < DASH_POWER_LIMIT: self.charge_level += 0.5
            elif self.charging: self.is_dashing = True
        else:
            self.rect.center += self.facing * (self.charge_level * self.charge_level_mult)
            self.charge_level -= 0.8 
            if self.charge_level <= 0: self.is_dashing, self.charging = False, False

        self.rect.clamp_ip(pygame.Rect(0, 0, WIDTH, HEIGHT))
        self.animate()


class Assistant(pygame.sprite.Sprite):
    def __init__(self, owner, enemies_group, loot_group, kill_counter_callback):
        super().__init__()
        self.owner = owner
        self.enemies = enemies_group
        self.loot_group = loot_group
        self.on_kill = kill_counter_callback
        
        self.frames = [pygame.transform.scale(pygame.image.load(path).convert_alpha(), IRISKA_SIZE) 
                      for path in ASSETS["iriska_run"]]
        self.current_frame = 0
        self.image = self.frames[self.current_frame]
        self.rect = self.image.get_rect()
        self.pos = pygame.math.Vector2(owner.rect.center)
        
        self.vel = pygame.math.Vector2(0, 0)
        self.max_speed = IRISKA_SPEED 
        self.accel = 0.4    
        self.friction = 0.9 
        self.anim_speed = 0.12 
        self.lifetime = ULT_DURATION
        self.damage = IRISKA_DAMAGE

    def update(self):
        if self.vel.length() > 0.5:
            self.current_frame += self.anim_speed
            if self.current_frame >= len(self.frames):
                self.current_frame = 0

        base_img = self.frames[int(self.current_frame)]
        self.image = pygame.transform.flip(base_img, True, False) if self.vel.x < -0.5 else base_img

        target = None
        min_dist = 500
        screen_rect = pygame.Rect(0, 0, WIDTH, HEIGHT)

        for enemy in self.enemies:
            if isinstance(enemy, Boss):
                continue
                
            if screen_rect.collidepoint(enemy.rect.center):
                dist = self.pos.distance_to(enemy.pos)
                if dist < min_dist:
                    min_dist = dist
                    target = enemy

        if target:
            direction = (target.pos - self.pos)
            if direction.length() > 5:
                desired_vel = direction.normalize() * self.max_speed
                self.vel += (desired_vel - self.vel) * self.accel

            if self.rect.colliderect(target.rect):
                target.hp -= self.damage
                if target.hp <= 0:
                    self.on_kill(target)
                    target.kill()
        else:
            player_pos = pygame.math.Vector2(self.owner.rect.center)
            if self.pos.distance_to(player_pos) > 80:
                direction = (player_pos - self.pos).normalize()
                self.vel += (direction * self.max_speed - self.vel) * self.accel
            else:
                self.vel *= self.friction

        self.pos += self.vel
        self.rect.center = (int(self.pos.x), int(self.pos.y))
        self.lifetime -= 1
        if self.lifetime <= 0:
            self.kill()


class Enemy(pygame.sprite.Sprite):
    def __init__(self, player, enemy_type="mole"):
        super().__init__()
        self.type = enemy_type
        self.player = player
        
        if self.type == "mole":
            self.image_base = pygame.image.load(ASSETS["mole"]).convert_alpha()
            self.image_base = pygame.transform.scale(self.image_base, ENEMY_SIZE)
            self.image = self.image_base
        else: # crow
            self.frames = [pygame.transform.scale(pygame.image.load(img).convert_alpha(), ENEMY_SIZE) 
                          for img in ASSETS["crow_fly"]]
            self.current_frame = 0
            self.image = self.frames[self.current_frame]
            self.last_shot = pygame.time.get_ticks()

        self.rect = self.image.get_rect()
        # Спавн поза екраном
        self.pos = pygame.math.Vector2(random.choice([-50, WIDTH+50]), random.randint(-50, HEIGHT+50))
        self.rect.center = self.pos
        self.speed = 1.2 if self.type == "crow" else 1.0
        self.hp = 170
        self.max_hp = 170

    def update(self):
        if hasattr(self, 'target_house') and self.target_house and self.target_house.hp > 0:
            target_pos = pygame.math.Vector2(self.target_house.rect.center)
        else:
            target_pos = pygame.math.Vector2(self.player.rect.center)

        direction = target_pos - self.pos
        dist_to_target = direction.length() 
        move_vec = pygame.math.Vector2(0, 0)

        if dist_to_target > 5:
            move_vec = direction.normalize()
            is_attacking_house = hasattr(self, 'target_house') and self.target_house and self.target_house.hp > 0
            
            if self.type == "crow" and dist_to_target < 250 and not is_attacking_house:
                self.pos += move_vec * (self.speed * -0.6)
            else:
                self.pos += move_vec * self.speed
        
        if dist_to_target <= 40 and hasattr(self, 'target_house') and self.target_house:
            if self.target_house.hp > 0:
                damage = 10 if self.type == "mole" else 5
                self.target_house.take_damage(damage)
                expl = Explosion(*self.rect.center)
                self.kill() 
                return expl

        self.rect.center = self.pos

        if self.type == "crow":
            self.current_frame += 0.1
            if self.current_frame >= len(self.frames): self.current_frame = 0
            img_to_use = self.frames[int(self.current_frame)]
        else:
            img_to_use = self.image_base 

        if target_pos.x < self.pos.x:
            self.image = pygame.transform.flip(img_to_use, True, False)
        else:
            self.image = img_to_use

        player_real_pos = pygame.math.Vector2(self.player.rect.center)
        if self.type == "crow" and pygame.Rect(0, 0, WIDTH, HEIGHT).collidepoint(self.pos):
            now = pygame.time.get_ticks()
            if now - self.last_shot > 1800:
                self.last_shot = now
                return Nut(self.rect.centerx, self.rect.centery, player_real_pos)
        return None

    def draw_hp(self, surf):
        if self.hp < self.max_hp:
            pygame.draw.rect(surf, HP_BAR_BG, (self.rect.x, self.rect.y - 15, self.rect.width, 8))
            hp_fill = int((max(0, self.hp) / self.max_hp) * self.rect.width)
            pygame.draw.rect(surf, HEALTH_RED, (self.rect.x, self.rect.y - 15, hp_fill, 8))


class Boss(Enemy):
    def __init__(self, player_ref):
        super().__init__(player_ref, "mole") 
        self.base_img = pygame.transform.scale(pygame.image.load(ASSETS["boss"]).convert_alpha(), BOSS_SIZE)
        self.image = self.base_img
        self.rect = self.image.get_rect(center=(WIDTH // 2, -100))
        self.pos = pygame.math.Vector2(self.rect.center)
        
        self.hp = 1700.0
        self.max_hp = 1700.0
        self.speed = 1.0      
        self.dash_speed = 5.5    
        
        self.state = "move"
        self.timer = 0
        self.attack_cooldown = 0

    def update(self):
        self.timer += 1
        self.attack_cooldown = max(0, self.attack_cooldown - 1)

        player_pos = pygame.math.Vector2(self.player.rect.center)
        direction = player_pos - self.pos
        dist = direction.length()

        if self.state == "move":
            if dist > 5:
                move_vec = direction.normalize()
                self.pos += move_vec * self.speed
                self.rect.center = self.pos

            if self.attack_cooldown <= 0 and dist < 420:
                self.state = "prepare"
                self.timer = 0
                self.attack_cooldown = 360 

        elif self.state == "prepare":
            if self.timer > 50:  
                self.state = "dash"
                self.timer = 0
                if dist > 5:
                    self.dash_target = direction.normalize() * self.dash_speed
                else:
                    self.dash_target = pygame.math.Vector2(0, 0)

        elif self.state == "dash":
            self.pos += self.dash_target
            self.rect.center = self.pos
            
            if self.rect.colliderect(self.player.rect):
                self.player.hp -= 1.5
                if self.player.rect.centerx < self.rect.centerx:
                    self.player.rect.x -= 50  # Відлітає вліво
                else:
                    self.player.rect.x += 50  # Відлітає вправо
                    
                expl = Explosion(self.player.rect.centerx, self.player.rect.centery)
                
                self.state = "move" 
                self.timer = 0
                return expl
                
            if self.timer > 25:  
                self.state = "move"
                self.timer = 0

        if direction.x < -0.1:
            self.image = pygame.transform.flip(self.base_img, True, False)
        else:
            self.image = self.base_img

        if self.state == "prepare":
            if (self.timer // 6) % 2 == 0:
                self.image = pygame.Surface(BOSS_SIZE, pygame.SRCALPHA)
            else:
                self.image = self.base_img

    def draw_hp(self, surf):
        if self.hp < self.max_hp:
            bar_width = self.rect.width
            pygame.draw.rect(surf, HP_BAR_BG, (self.rect.x, self.rect.y - 30, bar_width, 12))
            hp_fill = int((self.hp / self.max_hp) * bar_width)
            pygame.draw.rect(surf, HEALTH_RED, (self.rect.x, self.rect.y - 30, hp_fill, 12))


class Loot(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.transform.scale(pygame.image.load(ASSETS["bone"]).convert_alpha(), BONE_SIZE)
        self.rect = self.image.get_rect(center=(x, y))
        self.pos = pygame.math.Vector2(x, y)
        self.amount = random.choices([1, 2, 3], weights=[70, 20, 10])[0]

    def update(self, player_center=None, magnet_range=0):
        if player_center and magnet_range > 0:
            dist = self.pos.distance_to(player_center)
            if dist < magnet_range:
                direction = pygame.math.Vector2(player_center) - self.pos
                if direction.length() > 0:
                    self.pos += direction.normalize() * 10 
                    self.rect.center = self.pos


class Nut(pygame.sprite.Sprite):
    def __init__(self, x, y, target_pos):
        super().__init__()
        self.image = pygame.image.load(ASSETS["nut"]).convert_alpha()
        self.image = pygame.transform.scale(self.image, NUT_SIZE)
        self.rect = self.image.get_rect(center=(x, y))
        self.pos = pygame.math.Vector2(x, y)
        
        direction = pygame.math.Vector2(target_pos) - self.pos
        self.vel = direction.normalize() * 6 if direction.length() > 0 else pygame.math.Vector2(0, 5)

    def update(self):
        self.pos += self.vel
        self.rect.center = self.pos
        if not pygame.Rect(0, 0, WIDTH, HEIGHT).colliderect(self.rect):
            self.kill()


class Explosion(pygame.sprite.Sprite):
    def __init__(self, x, y, is_big=False):
        super().__init__()
        self.is_big = is_big 
        
        self.size = 100 if is_big else 60
        self.image = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=(x, y))
        
        self.timer = 0
        self.duration = 18 if is_big else 15
        self.max_radius = 45 if is_big else 25
        self.color = (255, 100, 0) if is_big else (255, 165, 0)  

    def update(self):
        self.timer += 1
        if self.timer > self.duration:
            self.kill()
            return

        self.image.fill((0, 0, 0, 0))
        
        progress = self.timer / self.duration
        current_radius = int(self.max_radius * (1 - progress * 0.3))  # трохи різкіший вибух
        
        # Основне коло
        pygame.draw.circle(self.image, self.color, 
                         (self.size // 2, self.size // 2), current_radius)
        
        if current_radius > 8:
            inner_color = (255, 255, 100) if self.is_big else (255, 255, 200)
            pygame.draw.circle(self.image, inner_color, 
                             (self.size // 2, self.size // 2), max(3, current_radius - 8))
        
        # Прозорість
        alpha = int(255 * (1 - progress))
        self.image.set_alpha(alpha)

class House(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.image.load(ASSETS["house"]).convert_alpha()
        self.image = pygame.transform.scale(self.image, HOUSE_SIZE)
        self.rect = self.image.get_rect(center=(WIDTH // 2, HEIGHT // 2))
        
        self.max_hp = HOUSE_MAX_HP
        self.hp = self.max_hp

    def take_damage(self, amount):
        self.hp -= amount
        if self.hp < 0: self.hp = 0

    def repair(self, amount):
        if self.hp < self.max_hp:
            self.hp += amount
            if self.hp > self.max_hp: self.hp = self.max_hp
            return True
        return False

    def get_destroyed_percent(self):
        # Повертає % руйнування від 0 до 100
        return int(((self.max_hp - self.hp) / self.max_hp) * 100)

class Decoration(pygame.sprite.Sprite):
    def __init__(self, pos, img_path, size=FLOWER_SIZE): # Додав вибір розміру
        super().__init__()
        if isinstance(img_path, str):
            self.image = pygame.image.load(img_path).convert_alpha()
        else:
            self.image = img_path
            
        self.image = pygame.transform.scale(self.image, size)
        self.rect = self.image.get_rect(center=pos)

class Rock(pygame.sprite.Sprite):
    def __init__(self, pos, img_path): 
        super().__init__()
        self.image = pygame.image.load(img_path).convert_alpha()
        self.image = pygame.transform.scale(self.image, ROCK_SIZE)
        self.rect = self.image.get_rect(center=pos)