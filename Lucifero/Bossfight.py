import pygame
import math
import random
import sys
from collections import deque

pygame.init()
WIDTH, HEIGHT = 900, 680
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Inferno - Cocito (Lucifero)")
clock = pygame.time.Clock()
font_ui = pygame.font.SysFont("arial", 18, bold=True)
font_dlg = pygame.font.SysFont("georgia", 16, italic=True)

# Funzione caricamento immagini
def carica_img(nome, dim):
    img = pygame.image.load(nome).convert_alpha()
    return pygame.transform.scale(img, dim)

# Asset grafici (tutti minuscoli nella stessa cartella)
sfondo_arena = carica_img("arena.png", (WIDTH, HEIGHT))
sprite_dante_dx = carica_img("dante.png", (52, 52))
sprite_dante_sx = pygame.transform.flip(sprite_dante_dx, True, False)
sprite_virgilio_dx = carica_img("virgilio.png", (52, 52))
sprite_virgilio_sx = pygame.transform.flip(sprite_virgilio_dx, True, False)
sprite_lucifero = carica_img("lucifero.png", (150, 150))

class Proiettile:
    def __init__(self, x, y, angle, speed, tipo="fuoco"):
        self.x, self.y = float(x), float(y)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.radius = 8 if tipo == "fuoco" else 11
        self.color = (255, 80, 20) if tipo == "fuoco" else (120, 220, 255)

    def update(self):
        self.x += self.vx
        self.y += self.vy

    def draw(self, surf):
        pygame.draw.circle(surf, self.color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(surf, (255, 255, 255), (int(self.x), int(self.y)), self.radius // 2)

def reset_gioco():
    return {
        "dante": sprite_dante_dx.get_rect(center=(WIDTH // 2, HEIGHT - 90)),
        "dante_hp": 6,
        "dante_dir": "right",
        "invuln": 0,
        "attacco": 0,
        "dash_cd": 0,
        "virgilio": sprite_virgilio_dx.get_rect(center=(WIDTH // 2 - 50, HEIGHT - 90)),
        "virgilio_dir": "right",
        "scia": deque(maxlen=24),
        "heal_timer": 0,
        "frase": "«Ecco Lucifero... premi [E] solo se osi sfidarlo.»",
        "lucifero_rect": sprite_lucifero.get_rect(center=(WIDTH // 2, 150)),
        "boss_hp": 150,
        "boss_max_hp": 150,
        "boss_attivo": False,
        "boss_sconfitto": False,
        "boss_hit": 0,
        "boss_cd": 0,
        "proiettili": []
    }

s = reset_gioco()

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            if s["dante_hp"] <= 0 and event.key == pygame.K_r:
                s = reset_gioco()

            # Avvia la sfida opzionale con E
            dist_boss = math.hypot(s["dante"].centerx - s["lucifero_rect"].centerx,
                                   s["dante"].centery - s["lucifero_rect"].centery)
            if event.key == pygame.K_e and not s["boss_attivo"] and not s["boss_sconfitto"] and dist_boss < 250:
                s["boss_attivo"] = True
                s["frase"] = "«Fatti coraggio, Dante! Schiva il suo gelo e il suo fuoco!»"

            # Attacco ravvicinato con SPAZIO
            if event.key == pygame.K_SPACE and s["attacco"] == 0 and s["dante_hp"] > 0:
                s["attacco"] = 14
                if s["boss_attivo"] and dist_boss < 145:
                    s["boss_hp"] = max(0, s["boss_hp"] - 12)
                    s["boss_hit"] = 8
                    if s["boss_hp"] == 0:
                        s["boss_sconfitto"] = True
                        s["boss_attivo"] = False
                        s["proiettili"].clear()
                        s["frase"] = "«L'imperador del doloroso regno è vinto!»"

    if s["dante_hp"] > 0:
        # 1. Movimento Dante (WASD / Frecce + SHIFT per scatto)
        keys = pygame.key.get_pressed()
        speed = 6.5 if (keys[pygame.K_LSHIFT] and s["dash_cd"] == 0) else 4.2
        if keys[pygame.K_LSHIFT] and s["dash_cd"] == 0: s["dash_cd"] = 45
        if s["dash_cd"] > 0: s["dash_cd"] -= 1

        dx, dy = 0, 0
        if keys[pygame.K_UP] or keys[pygame.K_w]: dy = -speed
        elif keys[pygame.K_DOWN] or keys[pygame.K_s]: dy = speed
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx = -speed
            s["dante_dir"] = "left"
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx = speed
            s["dante_dir"] = "right"

        if dx != 0 and dy != 0:
            dx *= 0.7071
            dy *= 0.7071

        vecchia_pos = s["dante"].topleft
        s["dante"].x += dx
        s["dante"].y += dy
        s["dante"].clamp_ip(screen.get_rect())

        # 2. Virgilio segue la scia e cura periodicamente
        if s["dante"].topleft != vecchia_pos:
            s["scia"].append((s["dante"].centerx, s["dante"].centery, s["dante_dir"]))
        if len(s["scia"]) == s["scia"].maxlen:
            s["virgilio"].center = (s["scia"][0][0], s["scia"][0][1])
            s["virgilio_dir"] = s["scia"][0][2]

        if s["boss_attivo"] and s["dante_hp"] < 6:
            s["heal_timer"] += 1
            if s["heal_timer"] >= 720:  # Cura 1 cuore ogni 12 secondi
                s["heal_timer"] = 0
                s["dante_hp"] += 1
                s["frase"] = "«La mia guida ti ridà forza, resisti!»"

        # 3. Attacchi di Lucifero (diventa più rapido sotto metà vita)
        if s["boss_hit"] > 0: s["boss_hit"] -= 1
        if s["invuln"] > 0: s["invuln"] -= 1
        if s["attacco"] > 0: s["attacco"] -= 1

        if s["boss_attivo"]:
            s["boss_cd"] += 1
            fase2 = s["boss_hp"] <= s["boss_max_hp"] // 2
            if s["boss_cd"] >= (42 if fase2 else 70):
                s["boss_cd"] = 0
                ang = math.atan2(s["dante"].centery - s["lucifero_rect"].centery,
                                 s["dante"].centerx - s["lucifero_rect"].centerx)
                tipo = random.choice(["ventaglio", "cerchio", "mirato"])

                if tipo == "ventaglio":
                    for off in (-0.32, 0, 0.32):
                        s["proiettili"].append(Proiettile(s["lucifero_rect"].centerx, s["lucifero_rect"].centery, ang + off, 5.0, "fuoco"))
                elif tipo == "cerchio":
                    n = 10 if fase2 else 7
                    for i in range(n):
                        s["proiettili"].append(Proiettile(s["lucifero_rect"].centerx, s["lucifero_rect"].centery, (math.pi * 2 / n) * i, 3.5, "gelo"))
                else:
                    s["proiettili"].append(Proiettile(s["lucifero_rect"].centerx, s["lucifero_rect"].centery, ang, 7.0, "fuoco"))

        # Aggiorna proiettili e collisioni con Dante
        for p in s["proiettili"][:]:
            p.update()
            p_rect = pygame.Rect(p.x - p.radius, p.y - p.radius, p.radius * 2, p.radius * 2)
            if p_rect.colliderect(s["dante"]):
                s["proiettili"].remove(p)
                if s["invuln"] == 0:
                    s["dante_hp"] -= 1
                    s["invuln"] = 60
            elif not screen.get_rect().collidepoint(p.x, p.y):
                s["proiettili"].remove(p)

    # --- DISEGNO ---
    screen.blit(sfondo_arena, (0, 0))

    # Lucifero (lampeggia se colpito, diventa semitrasparente se sconfitto)
    img_boss = sprite_lucifero.copy()
    if s["boss_hit"] > 0:
        img_boss.fill((255, 255, 255, 180), special_flags=pygame.BLEND_RGBA_ADD)
    elif s["boss_sconfitto"]:
        img_boss.set_alpha(110)
    screen.blit(img_boss, s["lucifero_rect"])

    # Proiettili
    for p in s["proiettili"]:
        p.draw(screen)

    # Virgilio e Dante
    img_v = sprite_virgilio_sx if s["virgilio_dir"] == "left" else sprite_virgilio_dx
    screen.blit(img_v, s["virgilio"])

    if s["dante_hp"] > 0 and s["invuln"] % 6 < 3:
        img_d = sprite_dante_sx if s["dante_dir"] == "left" else sprite_dante_dx
        screen.blit(img_d, s["dante"])

    if s["attacco"] > 0:
        pygame.draw.circle(screen, (255, 240, 180), s["dante"].center, 60, 3)

    # HUD e Dialoghi
    cuori = "♥ " * s["dante_hp"] + "♡ " * (6 - s["dante_hp"])
    screen.blit(font_ui.render(f"Dante: {cuori}", True, (255, 90, 90)), (20, 15))

    if s["boss_attivo"]:
        bw = 360
        bx = WIDTH // 2 - bw // 2
        pygame.draw.rect(screen, (20, 10, 15), (bx - 2, 15, bw + 4, 20), border_radius=4)
        pygame.draw.rect(screen, (210, 35, 45), (bx, 17, int((s["boss_hp"] / s["boss_max_hp"]) * bw), 16), border_radius=3)

    # Box Virgilio
    box = pygame.Rect(140, HEIGHT - 42, WIDTH - 280, 32)
    pygame.draw.rect(screen, (15, 20, 30), box, border_radius=6)
    screen.blit(font_dlg.render(f"Virgilio: {s['frase']}", True, (235, 225, 195)), (box.x + 15, box.y + 6))

    if s["dante_hp"] <= 0:
        msg = font_ui.render("SEI STATO SCONFITTO - Premi [R] per riprovare", True, (255, 80, 80))
        screen.blit(msg, (WIDTH // 2 - msg.get_width() // 2, HEIGHT // 2))

    pygame.display.flip()
    clock.tick(60)
