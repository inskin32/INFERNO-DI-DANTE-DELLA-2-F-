import pygame
import sys

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Inferno 2D - Solo Dante")
clock = pygame.time.Clock()

# Caricamento dante.png
img_dante = pygame.image.load("dante.png").convert_alpha()
sprite_dante_dx = pygame.transform.scale(img_dante, (54, 54))
sprite_dante_sx = pygame.transform.flip(sprite_dante_dx, True, False)

# Dati di Dante
dante = sprite_dante_dx.get_rect(center=(400, 300))
dante_speed = 4
dante_facing = "right"

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    # Input e Movimento (Frecce o WASD)
    keys = pygame.key.get_pressed()
    dx, dy = 0, 0
    if keys[pygame.K_UP] or keys[pygame.K_w]:
        dy = -dante_speed
    elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
        dy = dante_speed
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        dx = -dante_speed
        dante_facing = "left"
    elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        dx = dante_speed
        dante_facing = "right"

    # Normalizza la velocità in diagonale
    if dx != 0 and dy != 0:
        dx *= 0.7071
        dy *= 0.7071

    dante.x += dx
    dante.y += dy
    dante.clamp_ip(screen.get_rect())  # Impedisce di uscire dallo schermo

    # Disegno dello schermo vuoto e di Dante
    screen.fill((45, 25, 22))
    sprite_attuale = sprite_dante_sx if dante_facing == "left" else sprite_dante_dx
    screen.blit(sprite_attuale, dante)

    pygame.display.flip()
    clock.tick(60)
