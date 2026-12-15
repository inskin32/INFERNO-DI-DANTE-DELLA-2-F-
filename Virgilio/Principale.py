import pygame
import math
from collections import deque

class Virgilio:
    def __init__(self, x, y, immagine="virgilio.png", dimensione=(54, 54), ritardo_passi=25):
        # Carica e ridimensiona virgilio.png
        img_originale = pygame.image.load(immagine).convert_alpha()
        self.sprite_destra = pygame.transform.scale(img_originale, dimensione)
        self.sprite_sinistra = pygame.transform.flip(self.sprite_destra, True, False)
        
        self.rect = self.sprite_destra.get_rect(center=(x, y))
        self.facing = "right"
        self.is_moving = False
        
        # Memoria dei passi di Dante (stile Zelda)
        self.scia = deque(maxlen=ritardo_passi)

    def update(self, dante_x, dante_y, dante_facing):
        """Aggiorna la posizione di Virgilio in base ai movimenti di Dante."""
        if not self.scia or (dante_x, dante_y) != (self.scia[-1][0], self.scia[-1][1]):
            self.scia.append((dante_x, dante_y, dante_facing))
            
            if len(self.scia) == self.scia.maxlen:
                target_x, target_y, target_facing = self.scia[0]
                self.rect.center = (target_x, target_y)
                self.facing = target_facing
                self.is_moving = True
        else:
            self.is_moving = False

    def is_near(self, dante_x, dante_y, raggio=80):
        """Restituisce True se Dante è abbastanza vicino per parlargli."""
        return math.hypot(dante_x - self.rect.centerx, dante_y - self.rect.centery) <= raggio

    def draw(self, surface):
        """Disegna Virgilio orientato nella direzione giusta."""
        sprite_attuale = self.sprite_sinistra if self.facing == "left" else self.sprite_destra
        surface.blit(sprite_attuale, self.rect)
