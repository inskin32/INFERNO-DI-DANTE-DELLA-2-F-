import pygame
import math
import sys
from collections import deque

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Inferno 2D - Cerchio dei Lussuriosi: Paolo e Francesca")
clock = pygame.time.Clock()

font_nome = pygame.font.SysFont("georgia", 17, bold=True)
font_testo = pygame.font.SysFont("georgia", 16)
font_hint = pygame.font.SysFont("arial", 13, bold=True)

# Colori
GROUND_COLOR = (45, 25, 22)

# Caricamento sprite (tutti minuscoli nella stessa cartella)
def carica_sprite(nome_file, dim=(54, 54)):
    img = pygame.image.load(nome_file).convert_alpha()
    return pygame.transform.scale(img, dim)

sprite_dante_dx = carica_sprite("dante.png", (52, 52))
sprite_dante_sx = pygame.transform.flip(sprite_dante_dx, True, False)

sprite_virgilio_dx = carica_sprite("virgilio.png", (52, 52))
sprite_virgilio_sx = pygame.transform.flip(sprite_virgilio_dx, True, False)

# Caricamento paolofrancesca.png (più largo perché li contiene entrambi)
sprite_amanti = carica_sprite("paolofrancesca.png", (96, 64))
amanti_rect = sprite_amanti.get_rect(center=(540, 300))
zona_interazione = amanti_rect.inflate(60, 60)

# Dati di Dante
dante = sprite_dante_dx.get_rect(center=(150, 300))
dante_speed = 4
dante_dir = "right"

# Dati di Virgilio
virgilio = sprite_virgilio_dx.get_rect(center=(100, 300))
virgilio_dir = "right"
scia_passi = deque(maxlen=24)

# La loro storia divisa in battute
dialoghi = [
    ("Francesca", "«O animal grazioso e benigno, che visitando vai per l'aere perso noi che tignemmo il mondo di sanguigno...»"),
    ("Francesca", "«Amor, ch'al cor gentil ratto s'apprende, prese costui de la bella persona che mi fu tolta; e 'l modo ancor m'offende.»"),
    ("Paolo", "«Leggevamo un giorno per diletto di Lancialotto come amor lo strinse; soli eravamo e sanza alcun sospetto...»"),
    ("Francesca", "«Quando leggemmo il disïato riso esser basciato da cotanto amante, questi, che mai da me non fia diviso...»"),
    ("Francesca", "«...la bocca mi basciò tutto tremante. Galeotto fu 'l libro e chi lo scrisse: quel giorno più non vi leggemmo avante.»")
]

in_dialogo = False
indice_dialogo = 0
timer_freccia = 0.0

def disegna_freccetta(surf, cx, top_y, t):
    """Disegna la freccetta dorata fluttuante sopra i due amanti."""
    oscillazione = math.sin(t) * 5
    y = top_y - 12 + oscillazione
    punti = [
        (cx - 10, y - 12),
        (cx + 10, y - 12),
        (cx, y)
    ]
    pygame.draw.polygon(surf, (255, 215, 80), punti)
    pygame.draw.polygon(surf, (40, 25, 10), punti, 2)
    
    hint = font_hint.render("[E]", True, (255, 230, 140))
    surf.blit(hint, (cx - hint.get_width() // 2, y - 30))

def disegna_box_dialogo(surf, chi_parla, testo):
    """Disegna la finestra del racconto in basso sullo schermo."""
    box = pygame.Rect(60, HEIGHT - 135, WIDTH - 120, 110)
    pygame.draw.rect(surf, (18, 12, 16), box, border_radius=10)
    pygame.draw.rect(surf, (220, 185, 110), box, 2, border_radius=10)

    nome_surf = font_nome.render(chi_parla, True, (255, 215, 100))
    surf.blit(nome_surf, (box.x + 20, box.y + 12))

    parole = testo.split(" ")
    righe = []
    riga_corrente = ""
    for p in parole:
        test = riga_corrente + p + " "
        if font_testo.size(test)[0] < box.width - 40:
            riga_corrente = test
        else:
            righe.append(riga_corrente)
            riga_corrente = p + " "
    righe.append(riga_corrente)

    for i, r in enumerate(righe):
        riga_surf = font_testo.render(r, True, (240, 235, 225))
        surf.blit(riga_surf, (box.x + 20, box.y + 40 + i * 22))

    avanti = font_hint.render("Premi [E] o [SPAZIO] per continuare...", True, (180, 170, 150))
    surf.blit(avanti, (box.right - avanti.get_width() - 18, box.bottom - 22))

while True:
    timer_freccia += 0.1
    vicino_amanti = dante.colliderect(zona_interazione)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_e, pygame.K_SPACE):
                if vicino_amanti and not in_dialogo:
                    in_dialogo = True
                    indice_dialogo = 0
                elif in_dialogo:
                    indice_dialogo += 1
                    if indice_dialogo >= len(dialoghi):
                        in_dialogo = False
                        indice_dialogo = 0

    # 1. Movimento Dante (bloccato mentre ascolta la storia)
    if not in_dialogo:
        keys = pygame.key.get_pressed()
        dx, dy = 0, 0
        if keys[pygame.K_UP] or keys[pygame.K_w]: dy = -dante_speed
        elif keys[pygame.K_DOWN] or keys[pygame.K_s]: dy = dante_speed
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx = -dante_speed
            dante_dir = "left"
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx = dante_speed
            dante_dir = "right"

        if dx != 0 and dy != 0:
            dx *= 0.7071
            dy *= 0.7071

        vecchia_pos = dante.topleft
        dante.x += dx
        dante.y += dy
        dante.clamp_ip(screen.get_rect())

        # Aggiorna scia Virgilio
        if dante.topleft != vecchia_pos:
            scia_passi.append((dante.centerx, dante.centery, dante_dir))
        if len(scia_passi) == scia_passi.maxlen:
            virgilio.center = (scia_passi[0][0], scia_passi[0][1])
            virgilio_dir = scia_passi[0][2]

    # 2. Disegno della scena
    screen.fill(GROUND_COLOR)

    # Disegna paolofrancesca.png
    screen.blit(sprite_amanti, amanti_rect)

    # Mostra la freccetta quando Dante si avvicina
    if vicino_amanti and not in_dialogo:
        disegna_freccetta(screen, amanti_rect.centerx, amanti_rect.top, timer_freccia)

    # Disegna Virgilio e Dante
    img_v = sprite_virgilio_sx if virgilio_dir == "left" else sprite_virgilio_dx
    screen.blit(img_v, virgilio)

    img_d = sprite_dante_sx if dante_dir == "left" else sprite_dante_dx
    screen.blit(img_d, dante)

    # Mostra il dialogo se attivo
    if in_dialogo:
        chi, frase = dialoghi[indice_dialogo]
        disegna_box_dialogo(screen, chi, frase)

    pygame.display.flip()
    clock.tick(60)
