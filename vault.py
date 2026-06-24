# vault.py
import pygame
from constants import *
from items import InventorySlot

class VaultWindow:
    def __init__(self, game):
        self.game = game
        self.width, self.height = 420, 500
        self.rect = pygame.Rect((SCREEN_WIDTH - self.width)//2, (SCREEN_HEIGHT - self.height)//2, self.width, self.height)
        self.active = False
        self.pages = [[InventorySlot() for _ in range(200)] for _ in range(10)]
        self.current_page = 0
        
        self.font = pygame.font.SysFont("Arial", 14, bold=True)
        self.slot_size = 32
        self.padding = 4
        self.cols = 10
        self.rows = 20
        
        self.scroll_offset = 0
        self.max_scroll = max(0, (self.rows * (self.slot_size + self.padding)) - 350)
        
        self.btn_next = pygame.Rect(self.rect.right - 80, self.rect.y + 30, 60, 25)
        self.btn_prev = pygame.Rect(self.rect.x + 20, self.rect.y + 30, 60, 25)
        self.btn_sort_type = pygame.Rect(self.rect.x + 100, self.rect.y + 30, 80, 25)
        self.btn_sort_val = pygame.Rect(self.rect.x + 190, self.rect.y + 30, 80, 25)
        self.btn_asc_desc = pygame.Rect(self.rect.x + 280, self.rect.y + 30, 40, 25)
        self.btn_close = pygame.Rect(self.rect.right - 30, self.rect.y + 5, 20, 20)
        
        self.sort_desc = True

    def toggle(self):
        self.active = not self.active

    def sort_page(self, key_func):
        items = [s for s in self.pages[self.current_page] if s.item]
        items.sort(key=key_func, reverse=self.sort_desc)
        
        new_page = [InventorySlot() for _ in range(200)]
        for i, slot in enumerate(items):
            new_page[i] = slot
        self.pages[self.current_page] = new_page

    def handle_event(self, event):
        if not self.active: return False
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if self.btn_close.collidepoint(event.pos): self.active = False; return True
                if self.btn_next.collidepoint(event.pos): self.current_page = min(9, self.current_page + 1); self.scroll_offset = 0; return True
                if self.btn_prev.collidepoint(event.pos): self.current_page = max(0, self.current_page - 1); self.scroll_offset = 0; return True
                if self.btn_asc_desc.collidepoint(event.pos): self.sort_desc = not self.sort_desc; return True
                if self.btn_sort_type.collidepoint(event.pos): self.sort_page(lambda s: s.item.item_type); return True
                if self.btn_sort_val.collidepoint(event.pos): self.sort_page(lambda s: s.item.price); return True
                
                # Vault Grid Click
                mx, my = event.pos
                rel_y = my - (self.rect.y + 70) + self.scroll_offset
                rel_x = mx - (self.rect.x + 20)
                if 0 <= rel_x < self.cols * (self.slot_size + self.padding) and 0 <= my - (self.rect.y + 70) < 400:
                    col = rel_x // (self.slot_size + self.padding)
                    row = rel_y // (self.slot_size + self.padding)
                    idx = row * self.cols + col
                    if 0 <= idx < 200:
                        self.game.handle_inventory_click(idx, container_type="vault", page=self.current_page)
                return True
                
            elif event.button == 3: # Right click transfer
                mx, my = event.pos
                rel_y = my - (self.rect.y + 70) + self.scroll_offset
                rel_x = mx - (self.rect.x + 20)
                if 0 <= rel_x < self.cols * (self.slot_size + self.padding) and 0 <= my - (self.rect.y + 70) < 400:
                    col = rel_x // (self.slot_size + self.padding)
                    row = rel_y // (self.slot_size + self.padding)
                    idx = row * self.cols + col
                    if 0 <= idx < 200:
                        self.game.handle_inventory_right_click(idx, container_type="vault", page=self.current_page)
                return True
                
        elif event.type == pygame.MOUSEWHEEL:
            if self.rect.collidepoint(pygame.mouse.get_pos()):
                self.scroll_offset = max(0, min(self.max_scroll, self.scroll_offset - event.y * 20))
                return True
        return True

    def draw(self, surface):
        if not self.active: return
        pygame.draw.rect(surface, COLOR_UI_BG, self.rect, border_radius=8)
        pygame.draw.rect(surface, COLOR_UI_BORDER, self.rect, 2, border_radius=8)
        
        # Header & Buttons
        surface.blit(self.font.render(f"Central Vault - Page {self.current_page + 1}/10", True, (255,215,0)), (self.rect.x + 20, self.rect.y + 10))
        pygame.draw.rect(surface, (200,50,50), self.btn_close, border_radius=4)
        
        for btn, label in [(self.btn_prev, "< Prev"), (self.btn_next, "Next >"), (self.btn_sort_type, "Sort: Type"), (self.btn_sort_val, "Sort: Value"), (self.btn_asc_desc, "Desc" if self.sort_desc else "Asc")]:
            pygame.draw.rect(surface, (60,60,80), btn, border_radius=4)
            surface.blit(self.font.render(label, True, (255,255,255)), (btn.x + 5, btn.y + 4))

        # Content Area with clipping
        content_rect = pygame.Rect(self.rect.x + 20, self.rect.y + 70, self.width - 40, 400)
        pygame.draw.rect(surface, (30,30,40), content_rect)
        
        surf_clip = surface.subsurface(content_rect)
        page = self.pages[self.current_page]
        
        for i, slot in enumerate(page):
            row, col = i // self.cols, i % self.cols
            sx = col * (self.slot_size + self.padding)
            sy = row * (self.slot_size + self.padding) - self.scroll_offset
            
            if -self.slot_size <= sy <= content_rect.height:
                pygame.draw.rect(surf_clip, (20,20,25), (sx, sy, self.slot_size, self.slot_size), 1)
                if slot and slot.item:
                    pygame.draw.rect(surf_clip, slot.item.color, (sx + 1, sy + 1, self.slot_size - 2, self.slot_size - 2))
                    if slot.item.stackable and slot.count > 1:
                        txt = self.font.render(str(slot.count), True, (255,255,255))
                        surf_clip.blit(txt, (sx + 2, sy + 16))

        # Scrollbar
        if self.max_scroll > 0:
            sb_h = max(20, int(400 * (400 / (self.rows * (self.slot_size + self.padding)))))
            sb_y = content_rect.y + int(self.scroll_offset / self.max_scroll * (400 - sb_h))
            pygame.draw.rect(surface, COLOR_SCROLLBAR_BG, (content_rect.right + 2, content_rect.y, 10, 400))
            pygame.draw.rect(surface, COLOR_SCROLLBAR_THUMB, (content_rect.right + 2, sb_y, 10, sb_h), border_radius=4)
