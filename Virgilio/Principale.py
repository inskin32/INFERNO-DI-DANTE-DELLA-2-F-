import math
import pygame

class Virgilio:
    def __init__(self, x, y, speed=3.2, stop_distance=55):
        self.x = float(x)
        self.y = float(y)
        self.base_speed = speed
        self.stop_distance = stop_distance
        self.teleport_distance = 500  # Si teletrasporta se rimane troppo indietro
        
        # Stato e direzione (utili per animazioni o sprite)
        self.state = "idle"           # "idle", "walking", "running"
        self.facing = "right"         # "left", "right", "up", "down"

    def update(self, target_x, target_y):
        dx = target_x - self.x
        dy = target_y - self.y
        distance = math.hypot(dx, dy)

        # 1. Teletrasporto di sicurezza se Dante va troppo lontano
        if distance > self.teleport_distance:
            self.x = target_x - self.stop_distance
            self.y = target_y
            self.state = "idle"
            return

        # 2. Aggiorna la direzione verso cui guarda
        if abs(dx) > abs(dy):
            self.facing = "right" if dx > 0 else "left"
        else:
            self.facing = "down" if dy > 0 else "up"

        # 3. Logica di inseguimento
        if distance > self.stop_distance:
            # Accelera se Dante è distante
            if distance > 180:
                current_speed = self.base_speed * 1.5
                self.state = "running"
            else:
                current_speed = self.base_speed
                self.state = "walking"

            self.x += (dx / distance) * current_speed
            self.y += (dy / distance) * current_speed
        else:
            self.state = "idle"

    def is_near(self, target_x, target_y, radius=80):
        """Restituisce True se Dante è abbastanza vicino per parlargli."""
        return math.hypot(target_x - self.x, target_y - self.y) <= radius

    def draw(self, surface):
        """Segnaposto grafico: sostituisci questa parte con il tuo sprite."""
        pygame.draw.circle(surface, (220, 210, 180), (int(self.x), int(self.y)), 14)
