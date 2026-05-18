# -*- coding: utf-8 -*-
import pygame
import random
import json
import os
import asyncio
from settings import *
from sprites import Player, Assistant, Enemy, Loot, Nut, Explosion, Boss, House, Decoration, Rock 

# Ініціалізація
pygame.init()
pygame.mixer.init()
ENEMY_SPAWN = pygame.USEREVENT + 1
screen = pygame.display.set_mode((WIDTH, HEIGHT))

grass_img = pygame.image.load(ASSETS["grass"]).convert()
grass_img = pygame.transform.scale(grass_img, GRASS_TILE_SIZE)
ground_img = pygame.image.load(ASSETS["ground"]).convert()
ground_img = pygame.transform.scale(ground_img, GROUND_TILE_SIZE)
menu_grass_tile = pygame.image.load(ASSETS["grass"]).convert_alpha()
menu_ryzhko_img = pygame.image.load(ASSETS["player_win"][0]).convert_alpha()
menu_ryzhko_img = pygame.transform.scale(menu_ryzhko_img, MENU_RYZHKO_BIG)

menu_ryzhko_extra = pygame.image.load(ASSETS["player_win"][1]).convert_alpha()
menu_ryzhko_extra = pygame.transform.scale(menu_ryzhko_extra, MENU_RYZHKO_SMALL)

# Фонова музика
pygame.mixer.music.load(ASSETS["gameplay_music"])
pygame.mixer.music.set_volume(0.3)

bark_sound = pygame.mixer.Sound(ASSETS["ryzhko_bark"])
bark_sound.set_volume(0.6)
pygame.display.set_caption("Дачний Дозор: Пес Рижко")
clock = pygame.time.Clock()

# --- СТАНИ ГРИ ---
MAIN_MENU, LEVEL_SELECT, GAMEPLAY, GUIDE, SETTINGS = "menu", "levels", "game", "guide", "settings"
current_state = MAIN_MENU
current_lang = "UA" 
volume_music = 0.3
collected_loot = 0

class Button:
    def __init__(self, text, x, y, width, height, color, hover_color):
        self.text = text
        self.rect = pygame.Rect(x - width//2, y, width, height)
        self.color = color
        self.hover_color = hover_color

    def draw(self, surf):
        mouse_pos = pygame.mouse.get_pos()
        current_color = self.hover_color if self.rect.collidepoint(mouse_pos) else self.color
        pygame.draw.rect(surf, current_color, self.rect, 0, 10)
        pygame.draw.rect(surf, WHITE, self.rect, 2, 10)
        font = pygame.font.SysFont("Arial", 22, bold=True)
        text_surf = font.render(self.text, True, WHITE)
        surf.blit(text_surf, text_surf.get_rect(center=self.rect.center))

    def is_clicked(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.rect.collidepoint(event.pos)
        return False
    
class Slider:
    def __init__(self, x, y, w, h, min_val, max_val, start_val):
        self.rect = pygame.Rect(x, y, w, h)
        self.min_val = min_val
        self.max_val = max_val
        self.val = start_val
        self.grabbed = False
        # Розраховуємо позицію ручки повзунка
        self.handle_rect = pygame.Rect(x + (start_val - min_val) / (max_val - min_val) * w - 10, y - 5, 20, h + 10)

    def draw(self, surf):

        pygame.draw.rect(surf, WHITE, self.rect, 2, 5)

        pygame.draw.rect(surf, RYZHKO_ORANGE, self.handle_rect, 0, 5)
        percent = int((self.val - self.min_val) / (self.max_val - self.min_val) * 100)
        draw_text(surf, f"{percent}%", 20, self.rect.right + 40, self.rect.centery, WHITE)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.handle_rect.collidepoint(event.pos):
                self.grabbed = True
        if event.type == pygame.MOUSEBUTTONUP:
            self.grabbed = False
        if event.type == pygame.MOUSEMOTION and self.grabbed:
            mouse_x = max(self.rect.left, min(event.pos[0], self.rect.right))
            self.handle_rect.centerx = mouse_x
            self.val = self.min_val + (mouse_x - self.rect.left) / self.rect.width * (self.max_val - self.min_val)
            return True 
        return False

def draw_grass_background(surf):
    if current_level in [3, 5]:

        tile_w = ground_img.get_width()
        tile_h = ground_img.get_height()
        
        for x in range(0, WIDTH, tile_w):
            for y in range(0, HEIGHT, tile_h):
                surf.blit(ground_img, (x, y))
        
        light_overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        light_overlay.fill((20, 20, 60, 60)) 
        surf.blit(light_overlay, (0, 0))
    else:
        tile_w = grass_img.get_width()
        tile_h = grass_img.get_height()
        for x in range(0, WIDTH, tile_w):
            for y in range(0, HEIGHT, tile_h):
                surf.blit(grass_img, (x, y))

def draw_night_effect(surf, pos, radius):
    fog = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    fog.fill((0, 0, 0, 255))

    pygame.draw.circle(fog, (0, 0, 0, 0), pos, radius)
    
    for r in range(radius, radius + 50, 10):
        alpha = int(240 * (r - radius) / 50)
        pygame.draw.circle(fog, (0, 0, 0, alpha), pos, r, 5)
        
    surf.blit(fog, (0, 0))

def draw_enhanced_background(surf, blurred=False):
    # Спочатку малюємо звичайну плитку трави
    for x in range(0, WIDTH, menu_grass_tile.get_width()):
        for y in range(0, HEIGHT, menu_grass_tile.get_height()):
            surf.blit(menu_grass_tile, (x, y))
    
    if blurred:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((10, 35, 10, 165)) 
        surf.blit(overlay, (0, 0))

def save_game(loot, player_obj, unlocked):
    data = {
        "loot": loot, 
        "unlocked_levels": unlocked,
        "max_hp": player_obj.max_hp, 
        "speed": player_obj.speed,
        "beam_damage": player_obj.beam_damage, 
        "magnet_range": player_obj.magnet_range,
        "beam_range": player_obj.beam_range, 
        "ult_unlocked": player_obj.ult_unlocked,
        "light_radius": player_obj.light_radius,
        "lvls": player_obj.lvls,
        "music_volume": volume_music 
    }
    with open("save_data.json", "w") as f: json.dump(data, f)

def load_game():
    if os.path.exists("save_data.json"):
        try:
            with open("save_data.json", "r") as f:
                data = json.load(f)
                
                # Завантажуємо гучність
                global volume_music
                volume_music = data.get("music_volume", 0.3)
                pygame.mixer.music.set_volume(volume_music)
                if "lvls" in data:
                    # Перевіряємо, чи є там light. Якщо немає — додаємо 0
                    if "light" not in data["lvls"]:
                        data["lvls"]["light"] = 0
                return data
        except:
            return None
    return None

def draw_text(surf, text, size, x, y, color, align="center"):
    font = pygame.font.SysFont("Arial", size, bold=True)
    text_surface = font.render(text, True, color)
    rect = text_surface.get_rect()
    if align == "center": rect.center = (x, y)
    elif align == "left": rect.topleft = (x, y)
    surf.blit(text_surface, rect)

def spawn_loot_from_enemy(enemy_rect):
    chance = random.random() * 100
    if chance < 5:  
        amount = 3
    elif chance < 28:
        amount = 2
    else:   
        amount = 1

    in_house = house.rect.collidepoint(enemy_rect.center) if house else False

    if in_house:
        global collected_loot
        collected_loot += amount
    else:
        for i in range(amount):
            off_x = random.randint(-25, 25) + (i - (amount-1)/2)*18
            off_y = random.randint(-18, 22)
            l = Loot(enemy_rect.centerx + off_x, enemy_rect.centery + off_y)
            all_sprites.add(l)
            loot_group.add(l)

def draw_ui(hp, max_hp, loot, time_val, player_obj, house=None):
    # ХП Рижка
    bones_txt = TRANSLATIONS[current_lang]["bones"]
    time_txt = TRANSLATIONS[current_lang]["time"]
    hp_house_txt = TRANSLATIONS[current_lang]["hp_house"]
    pygame.draw.rect(screen, UI_DARK_GREEN, (20, 20, 200, 20))
    pygame.draw.rect(screen, HEALTH_GREEN if hp > max_hp*0.3 else HEALTH_RED, (20, 20, max(0, int((hp/max_hp)*200)), 20))
    pygame.draw.rect(screen, WHITE, (20, 20, 200, 20), 2)
    
    if house and current_level == 4:
        hp_left_percent = int((house.hp / house.max_hp) * 100)
        color = HEALTH_GREEN if hp_left_percent > 50 else HEALTH_RED
        draw_text(screen, f"{hp_house_txt}: {hp_left_percent}%", 26, WIDTH - 150, 40, color)

    # Ульта
    if player_obj.ult_unlocked:
        u_color = YELLOW if player_obj.ult_ready else ROBBER_GREY
        pygame.draw.rect(screen, u_color, (20, 90, 200, 10))
        if not player_obj.ult_ready:
            pygame.draw.rect(screen, WHITE, (20, 90, int((player_obj.ult_cooldown/player_obj.max_ult_cooldown)*200), 10))

        draw_text(screen, "[Q] Ульта", 20, 70, 115, u_color)

    # === РЕМОНТ БУДИНКУ (завжди на 4 рівні) ===
    if current_level == 4 and house:
        can_repair = loot >= REPAIR_COST and house.hp < house.max_hp
        r_color = (0, 255, 255) if can_repair else (80, 80, 80)
        
        draw_text(screen, TRANSLATIONS[current_lang]["repair"], 20, 140, 145, r_color)
    
    draw_text(screen, f"{bones_txt}: {loot}", 22, 100, 60, BONE_WHITE)
    draw_text(screen, f"{time_txt}: {max(0, int(time_val))}s", 28, WIDTH // 2, 40, WHITE)
    
collected_loot = 0
total_paused_time = 0
pause_start_tick = 0
is_paused = False
game_over = False

def start_level(level_num, data):
    global current_level, player, enemies_killed, enemies_spawned, house
    global level_msg_timer
    global enemies_to_kill, total_allowed_time, all_sprites, enemies, loot_group
    global fireballs, boss_group, assistants, start_ticks, game_over, win
    global boss_spawned, is_paused, boss_msg_timer, current_state, collected_loot
    global level_ending_triggered, decor_group 
    
    try:
        all_sprites.empty()
        enemies.empty()
        loot_group.empty()
        fireballs.empty()
        boss_group.empty()
        assistants.empty()
        decor_group.empty()
    except NameError:
        pass

    level_ending_triggered = False
    current_level = level_num

    player = Player(data.get("max_hp", 1.0))

    if "lvls" in data and isinstance(data["lvls"], dict):
        player.lvls = data["lvls"]
        if "light" not in player.lvls:
            player.lvls["light"] = 0
    else:
        player.lvls = {"speed": 0, "beam": 0, "range": 0, "magnet": 0, "hp": 0, "light": 0}

    player.speed = PLAYER_SPEED + (player.lvls.get("speed", 0) * 0.5)
    player.beam_damage = BEAM_DAMAGE + (player.lvls.get("beam", 0) * 0.2)
    player.beam_range = BEAM_RANGE + (player.lvls.get("range", 0) * 30)
    
    if player.lvls.get("magnet", 0) > 0:
        player.magnet_range = 70 + (player.lvls.get("magnet", 0) - 1) * 40
    else:
        player.magnet_range = 0

    player.max_hp = 1.0 + player.lvls.get("hp", 0)
    player.hp = player.max_hp
    player.light_radius = RADIUS_BASE_LIGHT + (player.lvls.get("light", 0) * LIGHT_UPGRADE_STEP)

    for attr in ["dash_damage_unlocked", "ult_unlocked"]:
        if attr in data:
            setattr(player, attr, data[attr])
    if "charge_mult" in data:
        player.charge_level_mult = data["charge_mult"]

    enemies_killed, enemies_spawned = 0, 0
    level_msg_timer = 120 
    levels_cfg = {1: (10, 30), 2: (20, 50), 3: (12, 80), 4: (60, 60), 5: (20, 120)}
    enemies_to_kill, total_allowed_time = levels_cfg[current_level]
    
    all_sprites = pygame.sprite.Group()
    enemies = pygame.sprite.Group()
    loot_group = pygame.sprite.Group()
    fireballs = pygame.sprite.Group()
    boss_group = pygame.sprite.Group()
    assistants = pygame.sprite.Group()
    decor_group = pygame.sprite.Group() 

    if current_level in [3, 5]:
        current_assets = [ASSETS["rock"]] 
        target_count = ROCKS_COUNT
        d_size = ROCK_SIZE 
    else:
        current_assets = ASSETS["flowers"]
        target_count = FLOWERS_COUNT
        d_size = FLOWER_SIZE 

    attempts = 0
    while len(decor_group) < target_count and attempts < 100:
        d_pos = (random.randint(40, WIDTH-40), random.randint(40, HEIGHT-40))
        d_img = random.choice(current_assets)
        item = Decoration(d_pos, d_img, d_size)
        
        if not pygame.sprite.spritecollideany(item, decor_group):
            decor_group.add(item)
            all_sprites.add(item)
        attempts += 1

    house = House() if current_level == 4 else None
    if house: all_sprites.add(house)

    all_sprites.add(player)
    
    if current_level == 4: spawn_speed = LEVEL_4_SPAWN  
    else: spawn_speed = ENEMY_SPAWN_TIME - (current_level * 150)
    pygame.time.set_timer(ENEMY_SPAWN, max(400, spawn_speed))
    start_ticks = pygame.time.get_ticks()
    game_over, win, boss_spawned, is_paused, boss_msg_timer = False, False, False, False, 0
    current_state = GAMEPLAY
    pygame.mixer.music.stop()
    pygame.mixer.music.play(-1, fade_ms=1000) 
    pygame.mixer.music.set_volume(volume_music)

async def main(): 
    global collected_loot, unlocked, volume_music, running, current_state
    global current_lang, current_level, game_over, is_paused, win
    global start_ticks, total_paused_time, enemies_killed, enemies_spawned
    global boss_spawned, level_ending_triggered, level_msg_timer
    save_data = load_game() or {"loot": 0, "unlocked_levels": 1}
    collected_loot = save_data.get("loot", 0) 
    unlocked = save_data.get("unlocked_levels", 1) 
    volume_music = save_data.get("music_volume", 0.3)
    # ГОЛОВНИЙ ЦИКЛ 
    running = True
    while running:
        events = pygame.event.get()
        
        if current_state == MAIN_MENU:
            draw_enhanced_background(screen, blurred=False)
            
            title_text = TRANSLATIONS[current_lang]["title"]
            title_font_size = 55 if current_lang == "EN" else 65 
            title_x, title_y = WIDTH // 2, 100
            
            for dx in range(-2, 3):
                for dy in range(-2, 3):
                    if dx != 0 or dy != 0:
                        draw_text(screen, title_text, title_font_size, title_x + dx, title_y + dy, BLACK)
            draw_text(screen, title_text, title_font_size, title_x, title_y, RYZHKO_ORANGE)

            big_x, big_y = 120, HEIGHT - 450
            shadow_big = pygame.Surface((240, 40), pygame.SRCALPHA)
            pygame.draw.ellipse(shadow_big, (0, 0, 0, 100), (0, 0, 240, 40))
            screen.blit(shadow_big, (big_x + 50, big_y + 300)) 
            screen.blit(menu_ryzhko_img, (big_x, big_y))

            # Малий Рижко
            small_x, small_y = 480, HEIGHT // 2 - 160
            shadow_small = pygame.Surface((140, 30), pygame.SRCALPHA)
            pygame.draw.ellipse(shadow_small, (0, 0, 0, 80), (0, 0, 140, 30))
            screen.blit(shadow_small, (small_x + 40, small_y + 190)) 
            screen.blit(menu_ryzhko_extra, (small_x, small_y))

            menu_x, start_y, gap, btn_h = 900, 290, 80, 60
            has_save = load_game() is not None
            main_color, hover_color = UI_DARK_GREEN, RYZHKO_ORANGE
            
            if not has_save:
                btn_new = Button(TRANSLATIONS[current_lang]["new_game"], menu_x, start_y, 300, btn_h, main_color, hover_color)
                btn_sets = Button(TRANSLATIONS[current_lang]["settings"], menu_x, start_y + gap, 300, btn_h, main_color, hover_color)
                btn_guide = Button(TRANSLATIONS[current_lang]["guide"], menu_x, start_y + gap * 2, 300, btn_h, main_color, hover_color)
                btn_exit = Button(TRANSLATIONS[current_lang]["exit"], menu_x, start_y + gap * 3, 300, btn_h, HEALTH_RED, hover_color)
                active_buttons = [btn_new, btn_sets, btn_guide, btn_exit]
                btn_cont = None
            else:
                btn_new = Button(TRANSLATIONS[current_lang]["new_game"], menu_x, start_y - gap, 300, btn_h, main_color, hover_color)
                btn_cont = Button(TRANSLATIONS[current_lang]["continue"], menu_x, start_y, 300, btn_h, main_color, hover_color)
                btn_sets = Button(TRANSLATIONS[current_lang]["settings"], menu_x, start_y + gap, 300, btn_h, main_color, hover_color)
                btn_guide = Button(TRANSLATIONS[current_lang]["guide"], menu_x, start_y + gap * 2, 300, btn_h, main_color, hover_color)
                btn_exit = Button(TRANSLATIONS[current_lang]["exit"], menu_x, start_y + gap * 3, 300, btn_h, HEALTH_RED, hover_color)
                active_buttons = [btn_new, btn_cont, btn_sets, btn_guide, btn_exit]

            for b in active_buttons:
                b.draw(screen)
            # Обробка подій
            for event in events:
                if event.type == pygame.QUIT: running = False
                if btn_new.is_clicked(event): start_level(1, {"loot": 0, "unlocked_levels": 1})
                if btn_cont and btn_cont.is_clicked(event): current_state = LEVEL_SELECT
                if btn_sets.is_clicked(event): current_state = SETTINGS
                if btn_guide.is_clicked(event): current_state = GUIDE
                if btn_exit.is_clicked(event): running = False

        elif current_state == GUIDE:
            draw_enhanced_background(screen, blurred=True)
            draw_text(screen, TRANSLATIONS[current_lang]["guide"], 55, WIDTH//2, 100, RYZHKO_ORANGE)
            
            if current_lang == "UA":
                controls = ["WASD - Біг", "SPACE - Ривок", "Q - Ульта", "P - Пауза", "R - Ремонт будинку", "Мишка - Вибір"]
            else:
                controls = ["WASD - Run", "SPACE - Dash", "Q - Ultimate", "P - Pause", "R - Repair House", "Mouse - UI"]
                
            y = 190
            for i, txt in enumerate(controls): 
                draw_text(screen, txt, 30, WIDTH//2, 200 + i*50, WHITE)
                
            btn_back = Button(TRANSLATIONS[current_lang]["back"], WIDTH//2, 550, 200, 50, HEALTH_RED, RYZHKO_ORANGE)
            btn_back.draw(screen)
            for event in events:
                if btn_back.is_clicked(event): current_state = MAIN_MENU

        elif current_state == SETTINGS:
            draw_enhanced_background(screen, blurred=True)
            draw_text(screen, TRANSLATIONS[current_lang]["settings"], 50, WIDTH//2, 100, RYZHKO_ORANGE)
            draw_text(screen, f"{TRANSLATIONS[current_lang]['vol']}:", 30, WIDTH//2, 210, WHITE)
            
            if 'vol_slider' not in locals():
                vol_slider = Slider(WIDTH//2 - 125, 250, 250, 10, 0.0, 1.0, volume_music)
            vol_slider.draw(screen)
            
            # Кнопки мови
            draw_text(screen, TRANSLATIONS[current_lang]["lang"], 30, WIDTH//2, 330, WHITE)
            btn_ua = Button("UA", WIDTH//2 - 70, 380, 100, 50, RYZHKO_ORANGE if current_lang == "UA" else UI_DARK_GREEN, YELLOW)
            btn_en = Button("EN", WIDTH//2 + 70, 380, 100, 50, RYZHKO_ORANGE if current_lang == "EN" else UI_DARK_GREEN, YELLOW)
            
            btn_back = Button(TRANSLATIONS[current_lang]["back"], WIDTH//2, 530, 200, 50, HEALTH_RED, RYZHKO_ORANGE)
            
            for b in [btn_ua, btn_en, btn_back]: b.draw(screen)
            
            for event in events:
                if vol_slider.handle_event(event):
                    volume_music = vol_slider.val
                    pygame.mixer.music.set_volume(volume_music)
                    save_data["music_volume"] = volume_music
                if btn_ua.is_clicked(event): current_lang = "UA"
                if btn_en.is_clicked(event): current_lang = "EN"
                if btn_back.is_clicked(event): 
                    save_game(collected_loot, player, unlocked)
                    current_state = MAIN_MENU

        elif current_state == LEVEL_SELECT:
            draw_enhanced_background(screen, blurred=True)
            draw_text(screen, TRANSLATIONS[current_lang]["level"], 50, WIDTH//2, 100, RYZHKO_ORANGE)
            lvl_btns = []
            for i in range(1, 6):
                txt = str(i) if i <= unlocked else "х"
                b = Button(txt, WIDTH//2-330+i*110, 300, 90, 90, RYZHKO_ORANGE if i <= unlocked else ROBBER_GREY, YELLOW)
                b.draw(screen); lvl_btns.append((b, i))
            
            btn_back = Button(TRANSLATIONS[current_lang]["back"], WIDTH//2, 550, 200, 50, HEALTH_RED, RYZHKO_ORANGE)
            btn_back.draw(screen)
            for event in events:
                if btn_back.is_clicked(event): current_state = MAIN_MENU
                for b, n in lvl_btns:
                    if b.is_clicked(event) and n <= unlocked: 
                        fresh_data = load_game() or save_data # Читаємо файл перед стартом
                        start_level(n, fresh_data)

        elif current_state == GAMEPLAY:
            draw_grass_background(screen) 
            
            if not game_over and not is_paused:
                current_ticks = pygame.time.get_ticks()
                passed_seconds = (current_ticks - start_ticks - total_paused_time) // 1000
                time_left = total_allowed_time - passed_seconds
                
                if current_level in [3, 5]:
                    is_win_condition = (enemies_killed >= enemies_to_kill) and (boss_spawned and not boss_group)
                    is_lose_condition = (time_left <= 0 or player.hp <= 0)
                elif current_level == 4:
                    # Перемога: вижив до кінця часу
                    is_win_condition = (time_left <= 0) 
                    is_lose_condition = (house.hp <= 0 or player.hp <= 0) 
                else:
                    # Рівні 1 та 2: просто по мобах
                    is_win_condition = (enemies_killed >= enemies_to_kill)
                    is_lose_condition = (time_left <= 0 or player.hp <= 0)

                # --- СПАВН БОСА ---
                if current_level in [3, 5] and enemies_killed >= (enemies_to_kill // 2) and not boss_spawned:
                    boss = Boss(player)
                    all_sprites.add(boss)
                    enemies.add(boss)
                    boss_group.add(boss)
                    boss_spawned = True

                if (is_win_condition or is_lose_condition) and not level_ending_triggered:
                    level_ending_triggered = True 
                    game_over = True
                    win = is_win_condition
                    if win:
                        for enemy in enemies.copy():
                            if enemy.alive():
                                all_sprites.add(Explosion(*enemy.rect.center))
                                enemy.kill()
                    new_unlocked = unlocked
                    if win and current_level == unlocked:
                        new_unlocked = min(5, unlocked + 1)
                    
                    save_game(collected_loot, player, new_unlocked)
                    pygame.mixer.music.fadeout(2000)
                    if win:
                        bark_sound.set_volume(1.0)
                        bark_sound.play()
                        pygame.time.set_timer(pygame.USEREVENT + 3, 1000)
                
                all_sprites.update(); assistants.update(); loot_group.update(player.rect.center, player.magnet_range); fireballs.update()
                
                target = None; closest = player.beam_range
                for e in enemies:
                    res = e.update() 
                    if res:
                        all_sprites.add(res)
                        if isinstance(res, Nut):
                            fireballs.add(res)
                    
                    d = pygame.math.Vector2(player.rect.center).distance_to(e.rect.center)
                    if d < closest: closest, target = d, e
                
                if target:
                    pygame.draw.line(screen, LASER_RED, player.rect.center, target.rect.center, 2)
                    target.hp -= player.beam_damage
                    if target.hp <= 0:
                        enemies_killed += 1
                        all_sprites.add(Explosion(*target.rect.center))
                        spawn_loot_from_enemy(target.rect)
                        in_house = house.rect.collidepoint(target.rect.center) if house else False
                        target.kill()

                if pygame.sprite.spritecollide(player, fireballs, True, pygame.sprite.collide_rect_ratio(0.6)): 
                    player.hp -= 0.5
                hits = pygame.sprite.spritecollide(player, enemies, False, pygame.sprite.collide_rect_ratio(0.5))
                for e in hits:
                    if player.is_dashing and player.dash_damage_unlocked: 
                        e.hp -= 10
                    elif not player.is_dashing: 
                        dmg = 0.1 if isinstance(e, Boss) else 0.05
                        player.hp -= dmg

                for l in pygame.sprite.spritecollide(player, loot_group, True): 
                    collected_loot += l.amount
                
            all_sprites.draw(screen)
            decor_group.draw(screen)
            if house: 
                screen.blit(house.image, house.rect)

                if current_level == 4:
                    d_percent = house.get_destroyed_percent() 
                    if d_percent > 0:
                        overlay = house.image.copy()
                        alpha = int((d_percent / 100) * 190) 
                        overlay.fill((0, 0, 0, alpha), special_flags=pygame.BLEND_RGBA_MULT)
                        screen.blit(overlay, house.rect)
            for sprite in all_sprites:
                if sprite not in decor_group and sprite != house:
                    screen.blit(sprite.image, sprite.rect)

            enemies.draw(screen)
            for e in enemies: e.draw_hp(screen)
            if current_level == 5:
                draw_night_effect(screen, player.rect.center, player.light_radius)
            if level_msg_timer > 0:
                overlay = pygame.Surface((400, 100), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 150)) 
                screen.blit(overlay, (WIDTH//2 - 200, HEIGHT//2 - 100))
                
                lvl_text = TRANSLATIONS[current_lang]["level"]
                draw_text(screen, f"{lvl_text} {current_level}", 60, WIDTH//2, HEIGHT//2 - 50, RYZHKO_ORANGE)
                level_msg_timer -= 1
            draw_ui(player.hp, player.max_hp, collected_loot, time_left if not game_over else 0, player, house)

            if is_paused:
                overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 150))
                screen.blit(overlay, (0, 0))
                
                pause_txt = f"{TRANSLATIONS[current_lang]['pause']}"
                draw_text(screen, pause_txt, 50, WIDTH // 2, HEIGHT // 2, RYZHKO_ORANGE)

            if game_over:
                overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 200))
                screen.blit(overlay, (0, 0))
                
                res_txt = TRANSLATIONS[current_lang]["success"] if win else TRANSLATIONS[current_lang]["fail"]
                draw_text(screen, res_txt, 45, WIDTH//2, 50, HEALTH_GREEN if win else HEALTH_RED)
                draw_text(screen, f"{TRANSLATIONS[current_lang]['bones']}: {collected_loot}", 28, WIDTH//2, 100, BONE_WHITE)

                stats_line = (
                    f"{TRANSLATIONS[current_lang]['hp']}: {round(player.max_hp, 1)}  |  "
                    f"{TRANSLATIONS[current_lang]['speed']}: {round(player.speed, 1)}  |  "
                    f"{TRANSLATIONS[current_lang]['beam']}: {round(player.beam_damage, 1)}  |  "
                    f"{TRANSLATIONS[current_lang]['range']}: {player.beam_range}  |  "
                    f"{TRANSLATIONS[current_lang]['magnet']}: {player.magnet_range}"
                )
                if current_level == 5:
                    stats_line += f"  |  {TRANSLATIONS[current_lang]['light']}: {player.light_radius}"
                draw_text(screen, stats_line, 20, WIDTH//2, 145, YELLOW)

                upgrade_prices = {
                    "speed": PRICE_BASE_SPEED + (player.lvls.get("speed", 0) * PRICE_STEP_SPEED),
                    "beam": PRICE_BASE_BEAM + (player.lvls.get("beam", 0) * PRICE_STEP_BEAM),
                    "range": PRICE_BASE_RANGE + (player.lvls.get("range", 0) * PRICE_STEP_RANGE),
                    "magnet": PRICE_BASE_MAGNET + (player.lvls.get("magnet", 0) * PRICE_STEP_MAGNET),
                    "hp": PRICE_BASE_HP + (player.lvls.get("hp", 0) * PRICE_STEP_HP),
                    "light": PRICE_BASE_LIGHT + (player.lvls.get("light", 0) * PRICE_STEP_LIGHT)
                }

                shop_start_y, gap = 220, 48
                upgrades = [
                    (Button(f"{TRANSLATIONS[current_lang]['speed']} - {upgrade_prices['speed']}", WIDTH//2, shop_start_y, 420, 38, UI_DARK_GREEN, RYZHKO_ORANGE), "speed", upgrade_prices['speed']),
                    (Button(f"{TRANSLATIONS[current_lang]['beam']} - {upgrade_prices['beam']}", WIDTH//2, shop_start_y + gap, 420, 38, UI_DARK_GREEN, RYZHKO_ORANGE), "beam", upgrade_prices['beam']),
                    (Button(f"{TRANSLATIONS[current_lang]['range']} - {upgrade_prices['range']}", WIDTH//2, shop_start_y + gap*2, 420, 38, UI_DARK_GREEN, RYZHKO_ORANGE), "range", upgrade_prices['range']),
                    (Button(f"{TRANSLATIONS[current_lang]['magnet']} - {upgrade_prices['magnet']}", WIDTH//2, shop_start_y + gap*3, 420, 38, UI_DARK_GREEN, RYZHKO_ORANGE), "magnet", upgrade_prices['magnet']),
                    (Button(f"{TRANSLATIONS[current_lang]['hp']} - {upgrade_prices['hp']}", WIDTH//2, shop_start_y + gap*4, 420, 38, UI_DARK_GREEN, RYZHKO_ORANGE), "hp", upgrade_prices['hp'])
                ]
                extra_slots = 0
                if not player.ult_unlocked:
                    upgrades.append((Button(f"{TRANSLATIONS[current_lang]['ult']} - {COST_ULT}", WIDTH//2, shop_start_y + gap*5, 420, 38, UI_DARK_GREEN, RYZHKO_ORANGE), "ult", COST_ULT))
                    extra_slots += 1
                if current_level == 5:
                    price_l = upgrade_prices["light"]
                    btn_txt = f"{TRANSLATIONS[current_lang]['light']} - {price_l}"
                    upgrades.append((Button(btn_txt, WIDTH//2, shop_start_y + gap*(5 + extra_slots), 420, 38, UI_DARK_GREEN, RYZHKO_ORANGE), "light", price_l))
                for b, _, _ in upgrades: b.draw(screen)

                btn_retry = Button(TRANSLATIONS[current_lang]["retry"], WIDTH//2 - 130, 620, 240, 55, RYZHKO_ORANGE, YELLOW)
                btn_menu = Button(TRANSLATIONS[current_lang]["menu"], WIDTH//2 + 130, 620, 240, 55, RYZHKO_ORANGE, YELLOW)
                btn_retry.draw(screen); btn_menu.draw(screen)

                btn_next = None
                if win and current_level < 5:
                    btn_next = Button(TRANSLATIONS[current_lang]["next"], WIDTH//2, 710, 260, 50, HEALTH_GREEN, YELLOW)
                    btn_next.draw(screen)

                for event in events:
                    if btn_retry.is_clicked(event): 
                        current_data = {
                            "loot": collected_loot,
                            "lvls": player.lvls, # Передаємо словник рівнів!
                            "max_hp": player.max_hp,
                            "ult_unlocked": player.ult_unlocked
                        }
                        start_level(current_level, current_data)
                    elif btn_menu.is_clicked(event): 
                        save_game(collected_loot, player, unlocked)
                        current_state = MAIN_MENU
                    elif btn_next and btn_next.is_clicked(event):
                        current_data = {
                            "loot": collected_loot,
                            "lvls": player.lvls, # І тут теж!
                            "max_hp": player.max_hp,
                            "ult_unlocked": player.ult_unlocked
                        }
                        start_level(current_level + 1, current_data)
                    
                    for b, utype, cost in upgrades:
                        if b.is_clicked(event) and collected_loot >= cost:
                            if utype == "speed": player.speed += 0.5; player.lvls["speed"] += 1
                            elif utype == "range": player.beam_range += 30; player.lvls["range"] += 1
                            elif utype == "beam": player.beam_damage += 0.2; player.lvls["beam"] += 1
                            elif utype == "magnet": 
                                player.magnet_range = 70 if player.magnet_range == 0 else player.magnet_range + 40
                                player.lvls["magnet"] += 1
                            elif utype == "hp": player.max_hp += 1; player.hp = player.max_hp; player.lvls["hp"] += 1
                            elif utype == "ult": player.ult_unlocked = True
                            elif utype == "light":
                                player.light_radius += LIGHT_UPGRADE_STEP
                                player.lvls["light"] += 1
                            
                            collected_loot -= cost
                            save_game(collected_loot, player, unlocked) 

            for event in events:
                if event.type == pygame.QUIT: running = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:  
                        if current_level == 4 and collected_loot >= REPAIR_COST and house.hp < house.max_hp:
                            collected_loot -= REPAIR_COST
                            house.hp += REPAIR_AMOUNT
                            repair_feedback_timer = 30 
                    if event.key == pygame.K_p:
                        is_paused = not is_paused
                        if is_paused: pause_start_tick = pygame.time.get_ticks(); pygame.mixer.music.pause()
                        else:
                            paused_duration = pygame.time.get_ticks() - pause_start_tick
                            total_paused_time += paused_duration
                            pygame.mixer.music.unpause()
                    if event.key == pygame.K_q and player.ult_unlocked and player.ult_ready and not is_paused:
                        bark_sound.play()
                        def iris_kill_callback(enemy_obj): 
                            global enemies_killed
                            enemies_killed += 1
                            spawn_loot_from_enemy(enemy_obj.rect)
                        all_sprites.add(Assistant(player, enemies, loot_group, iris_kill_callback))
                        player.ult_ready, player.ult_cooldown = False, player.max_ult_cooldown
                if event.type == ENEMY_SPAWN and not game_over and not is_paused:
                    stop_boss_minions = (current_level in [3, 5] and enemies_killed >= enemies_to_kill)
                    
                    if not stop_boss_minions:
                        if len(enemies) < MAX_ENEMIES_ON_MAP and enemies_spawned < enemies_to_kill * 2:  
                            etype = "mole" if current_level == 1 else random.choice(["mole", "crow"])
                            new_enemy = Enemy(player, etype)
                            
                            if current_level == 3: new_enemy.speed *= LEVEL_4_ENEMY_SPEED 
                            if current_level == 4: new_enemy.speed *= LEVEL_4_ENEMY_SPEED  
                            if house: new_enemy.target_house = house
                            
                            if current_level >= 3:
                                extra_hp = current_level - 2
                                new_enemy.hp += extra_hp
                                new_enemy.max_hp += extra_hp
                                
                            all_sprites.add(new_enemy)
                            enemies.add(new_enemy)
                            enemies_spawned += 1
                        
        pygame.display.flip()
        clock.tick(FPS)
        await asyncio.sleep(0)

pygame.quit()

if __name__ == "__main__":
    asyncio.run(main())