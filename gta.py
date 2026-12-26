import pygame
import random
import math

pygame.init()

W, H = 1000, 700
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Mini GTA — Python")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 18, bold=True)
big_font = pygame.font.SysFont("Arial", 28, bold=True)

# ============ КАРТА ============
ROAD_W = 120
roads_h = [200, 480]
roads_v = [300, 700]

# ============ ИГРОК ============
player = {
    "x": 150, "y": 350, "r": 12,
    "speed": 3.2, "hp": 100, "max_hp": 100,
    "in_car": None, "wanted": 0, "weapon": "fists",
    "shoot_cd": 0, "hurt_flash": 0
}

# ============ МАШИНЫ ============
cars = []
for i in range(8):
    cars.append({
        "x": random.choice([150, 500, 850]),
        "y": random.choice([200, 480]),
        "w": 46, "h": 26,
        "vx": random.choice([-2, 2]),
        "vy": random.choice([-2, 2]),
        "color": random.choice([(200,60,60),(60,120,200),(240,200,60),(100,200,120),(220,220,220)]),
        "stolen": False
    })

# ============ ПЕШЕХОДЫ ============
peds = []
for i in range(10):
    peds.append({
        "x": random.randint(50, W-50),
        "y": random.randint(50, H-50),
        "vx": random.choice([-1, 1]),
        "vy": random.choice([-1, 1]),
        "color": random.choice([(255,180,150),(180,150,255),(150,255,180)])
    })

# ============ КОПЫ ============
cops = []

# ============ ПУЛИ ИГРОКА ============
bullets = []

# ============ ПУЛИ КОПОВ ============
cop_bullets = []

def add_wanted(n):
    player["wanted"] = min(5, player["wanted"] + n)
    spawn_cops()

def spawn_cops():
    need = player["wanted"] * 2
    while len(cops) < need:
        cops.append({
            "x": random.randint(50, W-50),
            "y": random.randint(50, H-50),
            "hp": 30,
            "attack_cd": 0,
            "shoot_cd": 0
        })

def dist(a, b):
    return math.hypot(a["x"] - b["x"], a["y"] - b["y"])

def draw_map():
    screen.fill((40, 120, 60))
    for y in roads_h:
        pygame.draw.rect(screen, (60, 60, 60), (0, y - ROAD_W//2, W, ROAD_W))
        for x in range(0, W, 60):
            pygame.draw.rect(screen, (230, 230, 230), (x, y - 3, 30, 6))
    for x in roads_v:
        pygame.draw.rect(screen, (60, 60, 60), (x - ROAD_W//2, 0, ROAD_W, H))
        for y in range(0, H, 60):
            pygame.draw.rect(screen, (230, 230, 230), (x - 3, y, 6, 30))

def draw_hud():
    # HP
    hp_text = font.render(f"HP: {player['hp']}", True, (255, 255, 255))
    screen.blit(hp_text, (W - 130, 20))
    # оружие
    wpn = font.render(f"Оружие: {player['weapon']}", True, (255, 255, 255))
    screen.blit(wpn, (W - 190, 48))
    # звёзды
    stars = "★" * player["wanted"] + "☆" * (5 - player["wanted"])
    st = big_font.render(stars, True, (255, 215, 0))
    screen.blit(st, (W - 180, 76))

running = True
while running:
    dt = clock.tick(60) / 1000
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            running = False

        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_1:
                player["weapon"] = "fists"
            if e.key == pygame.K_2:
                player["weapon"] = "pistol"
            if e.key == pygame.K_e:
                # угон машины
                for c in cars:
                    if dist(player, {"x": c["x"], "y": c["y"]}) < 50 and not c["stolen"]:
                        player["in_car"] = c
                        c["stolen"] = True
                        add_wanted(1)
                        break
                else:
                    if player["in_car"]:
                        player["in_car"] = None
            if e.key == pygame.K_SPACE and player["weapon"] == "pistol" and player["shoot_cd"] <= 0:
                player["shoot_cd"] = 0.25
                bullets.append({"x": player["x"], "y": player["y"], "vx": 0, "vy": 0, "life": 0.8})

    keys = pygame.key.get_pressed()
    dx = dy = 0
    if keys[pygame.K_a] or keys[pygame.K_LEFT]:  dx -= 1
    if keys[pygame.K_d] or keys[pygame.K_RIGHT]: dx += 1
    if keys[pygame.K_w] or keys[pygame.K_UP]:    dy -= 1
    if keys[pygame.K_s] or keys[pygame.K_DOWN]:  dy += 1

    if dx or dy:
        length = math.hypot(dx, dy)
        dx /= length; dy /= length

    if player["in_car"]:
        car = player["in_car"]
        car["x"] += dx * 5
        car["y"] += dy * 5
        player["x"], player["y"] = car["x"], car["y"]
    else:
        player["x"] += dx * player["speed"]
        player["y"] += dy * player["speed"]

    player["x"] = max(20, min(W-20, player["x"]))
    player["y"] = max(20, min(H-20, player["y"]))

    if player["shoot_cd"] > 0:
        player["shoot_cd"] -= dt
    if player["hurt_flash"] > 0:
        player["hurt_flash"] -= dt

    # машины ездят
    for c in cars:
        if not c["stolen"] and player["in_car"] is not c:
            c["x"] += c["vx"]
            c["y"] += c["vy"]
            if c["x"] < 40 or c["x"] > W-80: c["vx"] *= -1
            if c["y"] < 40 or c["y"] > H-60: c["vy"] *= -1

    # пешеходы
    for p in peds:
        p["x"] += p["vx"]
        p["y"] += p["vy"]
        if p["x"] < 20 or p["x"] > W-20: p["vx"] *= -1
        if p["y"] < 20 or p["y"] > H-20: p["vy"] *= -1

    # копы: бегут, бьют дубинкой вблизи, стреляют с дистанции
    for cop in cops:
        d = dist(cop, player)
        cop["attack_cd"] = cop.get("attack_cd", 0) - dt
        cop["shoot_cd"] = cop.get("shoot_cd", 0) - dt

        if d > 30:
            cop["x"] += (player["x"] - cop["x"]) / d * 2
            cop["y"] += (player["y"] - cop["y"]) / d * 2
        else:
            # вблизи — дубинка (урон раз в 1.2 сек)
            if cop["attack_cd"] <= 0:
                player["hp"] -= 10
                player["hurt_flash"] = 0.25
                cop["attack_cd"] = 1.2

        # с дистанции 120–250 — стрельба
        if 120 < d < 250 and cop["shoot_cd"] <= 0:
            cop["shoot_cd"] = 1.5
            ang = math.atan2(player["y"] - cop["y"], player["x"] - cop["x"])
            cop_bullets.append({
                "x": cop["x"], "y": cop["y"],
                "vx": math.cos(ang) * 320,
                "vy": math.sin(ang) * 320,
                "life": 1.2
            })

    # пули игрока
    for b in bullets:
        b["x"] += b["vx"]
        b["y"] += b["vy"]
        b["life"] -= dt
        for cop in cops:
            if dist(b, cop) < 20:
                cop["hp"] -= 25
                b["life"] = 0
        for c in cars:
            if not c["stolen"] and math.hypot(b["x"]-c["x"], b["y"]-c["y"]) < 30:
                b["life"] = 0
                add_wanted(1)
    bullets = [b for b in bullets if b["life"] > 0]

    # пули копов
    for b in cop_bullets:
        b["x"] += b["vx"] * dt
        b["y"] += b["vy"] * dt
        b["life"] -= dt
        if dist(b, player) < 16:
            player["hp"] -= 8
            player["hurt_flash"] = 0.25
            b["life"] = 0
    cop_bullets = [b for b in cop_bullets if b["life"] > 0]

    cops = [c for c in cops if c["hp"] > 0]

    if player["hp"] <= 0:
        player["hp"] = 0
        running = False

    # ============ РИСУЕМ ============
    draw_map()

    for p in peds:
        pygame.draw.circle(screen, p["color"], (int(p["x"]), int(p["y"])), 8)

    for c in cars:
        pygame.draw.rect(screen, c["color"], (int(c["x"]), int(c["y"]), c["w"], c["h"]))
        if c["stolen"]:
            pygame.draw.rect(screen, (255, 255, 255), (int(c["x"]), int(c["y"]), c["w"], c["h"]), 2)

    for cop in cops:
        pygame.draw.circle(screen, (40, 80, 255), (int(cop["x"]), int(cop["y"])), 11)

    for b in bullets:
        pygame.draw.circle(screen, (255, 230, 0), (int(b["x"]), int(b["y"])), 4)
    for b in cop_bullets:
        pygame.draw.circle(screen, (255, 80, 80), (int(b["x"]), int(b["y"])), 4)

    # вспышка урона
    if player["hurt_flash"] > 0:
        overlay = pygame.Surface((W, H), pygame.SRCALPHA)
        overlay.fill((255, 0, 0, 60))
        screen.blit(overlay, (0, 0))

    pygame.draw.circle(screen, (255, 220, 180), (int(player["x"]), int(player["y"])), player["r"])
    pygame.draw.circle(screen, (255, 255, 255), (int(player["x"]), int(player["y"])), player["r"], 2)

    draw_hud()
    pygame.display.flip()

pygame.quit()