# map_view_window.py
import pygame
import math
import random

class MapViewWindow:
    def __init__(self, width, height, player):
        self.width, self.height = width, height
        self.surface = pygame.Surface((width, height))
        self.player = player
        
        self.WORLD_SIZE = 160
        self.DRAW_TILE = 8
        self.TOWN_CENTER = (80, 80)
        self.PROTECTION_RADIUS = 19
        
        self.world = [[random.choice([0,1,2,3,4,5,6,7]) for _ in range(self.WORLD_SIZE)] for _ in range(self.WORLD_SIZE)]
        self.COLORS = {0:(18,12,12), 1:(26,45,24), 2:(22,14,16), 3:(70,100,70), 4:(40,15,25), 5:(70,50,40), 6:(235,235,250), 7:(25,10,15)}

        pygame.font.init()
        self.title_font = pygame.font.SysFont("Courier New", 22, bold=True)
        self.font = pygame.font.SysFont("Consolas", 16)
        
        self.view_offset_x = self.view_offset_y = 0
        self.is_dragging = False
        self.day_time = 0.0
        self.center_on_player()

    def center_on_player(self):
        self.view_offset_x = (self.width // 2) - (self.player.x * self.DRAW_TILE) - 150
        self.view_offset_y = (self.height // 2) - (self.player.y * self.DRAW_TILE)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.is_dragging, self.drag_start_pos, self.drag_view_start = True, event.pos, (self.view_offset_x, self.view_offset_y)
            return True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.is_dragging = False; return True
        elif event.type == pygame.MOUSEMOTION and self.is_dragging:
            self.view_offset_x = self.drag_view_start[0] + (event.pos[0] - self.drag_start_pos[0])
            self.view_offset_y = self.drag_view_start[1] + (event.pos[1] - self.drag_start_pos[1])
            return True
        return False

    def update(self, dt):
        self.day_time = (self.day_time + dt / 120.0) % 1.0
        d = math.hypot(self.player.x - self.TOWN_CENTER[0], self.player.y - self.TOWN_CENTER[1])
        self.player.inSanctuary = d <= self.PROTECTION_RADIUS
        if self.player.inSanctuary and 'Poison' in self.player.ailments:
            self.player.ailments = ['Poison'] # Mock logic mapping

    def draw(self, screen):
        self.surface.fill((8, 5, 7))
        start_x, start_y = max(0, int(-self.view_offset_x // self.DRAW_TILE)), max(0, int(-self.view_offset_y // self.DRAW_TILE))
        end_x, end_y = min(self.WORLD_SIZE, start_x + int(self.width // self.DRAW_TILE) + 2), min(self.WORLD_SIZE, start_y + int(self.height // self.DRAW_TILE) + 2)

        for y in range(start_y, end_y):
            for x in range(start_x, end_x):
                pygame.draw.rect(self.surface, self.COLORS[self.world[y][x]], (x*self.DRAW_TILE + self.view_offset_x, y*self.DRAW_TILE + self.view_offset_y, self.DRAW_TILE, self.DRAW_TILE))

        cx, cy = int(self.TOWN_CENTER[0]*self.DRAW_TILE + self.view_offset_x), int(self.TOWN_CENTER[1]*self.DRAW_TILE + self.view_offset_y)
        pygame.draw.circle(self.surface, (95, 223, 131), (cx, cy), self.PROTECTION_RADIUS * self.DRAW_TILE, max(1, self.DRAW_TILE // 4))

        px, py = int(self.player.x * self.DRAW_TILE + self.view_offset_x), int(self.player.y * self.DRAW_TILE + self.view_offset_y)
        if self.player.inSanctuary:
            halo = int(self.DRAW_TILE * 1.6 + math.sin(pygame.time.get_ticks() * 0.005) * (self.DRAW_TILE * 0.4))
            pygame.draw.circle(self.surface, (95, 223, 131), (px, py), halo, 2)
        pygame.draw.circle(self.surface, (244, 239, 232), (px, py), int(self.DRAW_TILE * 0.8))

        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        opacity = int(150 * (1 - abs(self.day_time - 0.5)*2))
        overlay.fill((0, 0, 0, opacity))
        self.surface.blit(overlay, (0, 0))

        # Dossier Rendering
        panel = pygame.Rect(self.width - 360, 20, 340, self.height - 40)
        pygame.draw.rect(self.surface, (18, 12, 12), panel, border_radius=18)
        pygame.draw.rect(self.surface, (20, 160, 20), panel, 2, border_radius=18)
        self.surface.blit(self.title_font.render("PILGRIM DOSSIER", True, (20, 160, 20)), (panel.x + 20, panel.y + 20))
        
        hp_pct = max(0, min(1, self.player.hp / self.player.max_hp))
        pygame.draw.rect(self.surface, (32, 125, 45), (panel.x + 20, panel.y + 80, int(300 * hp_pct), 24))
        pygame.draw.rect(self.surface, (20, 160, 20), (panel.x + 20, panel.y + 80, 300, 24), 2)
        self.surface.blit(self.font.render(f"HP: {int(self.player.hp)}/{self.player.max_hp}", True, (255,255,255)), (panel.x + 30, panel.y + 82))

        screen.blit(self.surface, (0, 0))
