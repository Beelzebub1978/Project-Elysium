# ui.py

import pygame
from constants import *

class UIWindow:
    def __init__(self, x, y, width, height, min_height=100, max_height=600, title="Window", collapsible=False, resizable=True, scrollable=True):
        self.rect = pygame.Rect(x, y, width, height)
        self.min_height = min_height
        self.max_height = max_height
        self.title = title
        self.collapsible = collapsible
        self.collapsed = False
        self.resizable = resizable
        self.scrollable = scrollable
        self.expanded_height = height

        self.content_height = height
        self.scroll_offset = 0
        self.resize_bar_height = 6 if resizable else 0
        self.is_resizing = False
        self.resize_bar_rect = pygame.Rect(x, y + height - self.resize_bar_height, width, self.resize_bar_height)

        self.scrollbar_width = 12 if scrollable else 0
        self.scrollbar_rect = pygame.Rect(x + width - self.scrollbar_width, y + 20, self.scrollbar_width, height - 20 - self.resize_bar_height)
        self.scroll_thumb_rect = pygame.Rect(self.scrollbar_rect.x, self.scrollbar_rect.y, self.scrollbar_width, 50)
        self.dragging_scroll_thumb = False
        self.drag_offset_y = 0

        self.font = pygame.font.SysFont("Arial", 14, bold=True)
        self.toggle_button_rect = pygame.Rect(self.rect.right - 24, self.rect.y + 2, 20, 16)

    def update_resize_bar(self):
        if self.resizable:
            self.resize_bar_rect = pygame.Rect(self.rect.x, self.rect.bottom - self.resize_bar_height, self.rect.width, self.resize_bar_height)
        self.toggle_button_rect = pygame.Rect(self.rect.right - 24, self.rect.y + 2, 20, 16)

    def update_scrollbar(self):
        if not self.scrollable:
            self.scroll_thumb_rect = pygame.Rect(0, 0, 0, 0)
            self.scroll_offset = 0
            return

        self.scrollbar_rect = pygame.Rect(
            self.rect.right - self.scrollbar_width,
            self.rect.y + 20,
            self.scrollbar_width,
            self.rect.height - 20 - self.resize_bar_height
        )

        visible_h = self.rect.height - 20 - self.resize_bar_height
        if self.content_height > visible_h:
            thumb_height = max(30, int(self.scrollbar_rect.height * visible_h / max(1, self.content_height)))
            max_scroll = max(1, self.content_height - visible_h)
            thumb_y = self.scrollbar_rect.y + int(self.scroll_offset * (self.scrollbar_rect.height - thumb_height) / max_scroll)
            thumb_y = max(self.scrollbar_rect.y, min(thumb_y, self.scrollbar_rect.bottom - thumb_height))
            self.scroll_thumb_rect = pygame.Rect(self.scrollbar_rect.x, thumb_y, self.scrollbar_width, thumb_height)
        else:
            self.scroll_thumb_rect = pygame.Rect(0, 0, 0, 0)
            self.scroll_offset = 0

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.collapsible and self.toggle_button_rect.collidepoint(event.pos):
                self.collapsed = not self.collapsed
                return True

            if not self.collapsed:
                if self.resizable and self.resize_bar_rect.collidepoint(event.pos):
                    self.is_resizing = True
                    self.resize_start_y = event.pos[1]
                    self.start_height = self.rect.height
                    return True

                if self.scrollable and self.scroll_thumb_rect.height > 0:
                    if self.scroll_thumb_rect.collidepoint(event.pos):
                        self.dragging_scroll_thumb = True
                        self.drag_offset_y = event.pos[1] - self.scroll_thumb_rect.y
                        return True

                    if self.scrollbar_rect.collidepoint(event.pos):
                        click_y = event.pos[1]
                        new_thumb_y = max(self.scrollbar_rect.y, min(click_y - self.scroll_thumb_rect.height // 2, self.scrollbar_rect.bottom - self.scroll_thumb_rect.height))
                        self.scroll_thumb_rect.y = new_thumb_y
                        visible_h = self.rect.height - 20 - self.resize_bar_height
                        max_scroll = max(1, self.content_height - visible_h)
                        self.scroll_offset = int((new_thumb_y - self.scrollbar_rect.y) * max_scroll / max(1, self.scrollbar_rect.height - self.scroll_thumb_rect.height))
                        return True

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.is_resizing = False
            self.dragging_scroll_thumb = False

        elif event.type == pygame.MOUSEMOTION:
            if self.is_resizing and self.resizable:
                dy = event.pos[1] - self.resize_start_y
                new_height = max(self.min_height, min(self.max_height, self.start_height + dy))
                self.rect.height = new_height
                self.update_resize_bar()
                self.update_scrollbar()
                return True

            if self.dragging_scroll_thumb and self.scrollable:
                new_thumb_y = event.pos[1] - self.drag_offset_y
                new_thumb_y = max(self.scrollbar_rect.y, min(new_thumb_y, self.scrollbar_rect.bottom - self.scroll_thumb_rect.height))
                self.scroll_thumb_rect.y = new_thumb_y
                visible_h = self.rect.height - 20 - self.resize_bar_height
                max_scroll = max(1, self.content_height - visible_h)
                self.scroll_offset = int((new_thumb_y - self.scrollbar_rect.y) * max_scroll / max(1, self.scrollbar_rect.height - self.scroll_thumb_rect.height))
                return True

        elif event.type == pygame.MOUSEWHEEL:
            mx, my = pygame.mouse.get_pos()
            if self.rect.collidepoint(mx, my) and not self.collapsed and self.scrollable:
                visible_h = self.rect.height - 20 - self.resize_bar_height
                max_scroll = max(0, self.content_height - visible_h)
                self.scroll_offset = max(0, min(max_scroll, self.scroll_offset - event.y * 30))
                self.update_scrollbar()
                return True
        return False

    def draw(self, surface, draw_content_func):
        pygame.draw.rect(surface, COLOR_UI_BG, self.rect, border_radius=6)
        pygame.draw.rect(surface, COLOR_UI_BORDER, self.rect, 2, border_radius=6)

        header = pygame.Rect(self.rect.x, self.rect.y, self.rect.width, 20)
        pygame.draw.rect(surface, COLOR_UI_HEADER, header, border_radius=6)
        title_surf = self.font.render(self.title, True, (200, 200, 200))
        surface.blit(title_surf, (self.rect.x + 8, self.rect.y + 2))

        if self.collapsible:
            txt = "-" if not self.collapsed else "+"
            btn_surf = self.font.render(txt, True, (200, 200, 200))
            pygame.draw.rect(surface, (60, 60, 80), self.toggle_button_rect, border_radius=4)
            surface.blit(btn_surf, btn_surf.get_rect(center=self.toggle_button_rect.center))

        visible_h = self.rect.height - 20 - self.resize_bar_height
        content_w = self.rect.width - self.scrollbar_width if self.scrollable and not self.collapsed else self.rect.width
        content_h = max(self.content_height, visible_h) if not self.collapsed else 20
        content_surface = pygame.Surface((content_w, content_h))
        content_surface.fill(COLOR_UI_BG)

        draw_content_func(content_surface)

        if not self.collapsed:
            visible_rect = pygame.Rect(0, self.scroll_offset, content_w, visible_h)
            surface.blit(content_surface, (self.rect.x, self.rect.y + 20), visible_rect)

            if self.scrollable and self.scroll_thumb_rect.height > 0:
                pygame.draw.rect(surface, COLOR_SCROLLBAR_BG, self.scrollbar_rect, border_radius=6)
                pygame.draw.rect(surface, COLOR_SCROLLBAR_THUMB, self.scroll_thumb_rect, border_radius=6)
        else:
            visible_rect = pygame.Rect(0, 0, content_w, 20)
            surface.blit(content_surface, (self.rect.x, self.rect.y + 20), visible_rect)

        if self.resizable and not self.collapsed:
            pygame.draw.rect(surface, COLOR_UI_BORDER, self.resize_bar_rect, border_radius=3)

class ChestLootPopup:
    def __init__(self, game, chest):
        self.game = game
        self.chest = chest
        self.width = 8 * TILE_SIZE
        self.height = 5 * TILE_SIZE
        self.rect = pygame.Rect(
            (SCREEN_WIDTH - self.width) // 2,
            (SCREEN_HEIGHT - self.height) // 2,
            self.width,
            self.height
        )
        self.content_rect = pygame.Rect(
            self.rect.x,
            self.rect.y,
            5 * TILE_SIZE,
            4 * TILE_SIZE
        )
        self.summary_rect = pygame.Rect(
            self.content_rect.right,
            self.rect.y,
            3 * TILE_SIZE,
            4 * TILE_SIZE
        )
        self.buttons_rect = pygame.Rect(
            self.rect.x,
            self.content_rect.bottom,
            8 * TILE_SIZE,
            TILE_SIZE
        )

        btn_width = (self.buttons_rect.width - 20) // 2
        btn_height = self.buttons_rect.height - 10
        self.btn_loot_gold = pygame.Rect(self.buttons_rect.x + 5, self.buttons_rect.y + 5, btn_width, btn_height)
        self.btn_loot_all = pygame.Rect(self.btn_loot_gold.right + 10, self.buttons_rect.y + 5, btn_width, btn_height)

        self.font = pygame.font.SysFont("Arial", 16, bold=True)
        self.tiny_font = pygame.font.SysFont("Arial", 12, bold=True)
        self.active = True
        self.hovered_index = None

    def draw(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.game.screen.blit(overlay, (0, 0))

        pygame.draw.rect(self.game.screen, (20, 20, 25), self.rect, border_radius=8)
        pygame.draw.rect(self.game.screen, (60, 60, 70), self.rect, 2, border_radius=8)

        pygame.draw.rect(self.game.screen, (30, 30, 35), self.content_rect, border_radius=6)
        pygame.draw.rect(self.game.screen, (25, 25, 30), self.summary_rect, border_radius=6)

        for idx, i_data in enumerate(self.chest.contents):
            x = self.content_rect.x + (idx % 5) * TILE_SIZE
            y = self.content_rect.y + (idx // 5) * TILE_SIZE
            rect = pygame.Rect(x, y, TILE_SIZE, TILE_SIZE)
            pygame.draw.rect(self.game.screen, (50, 50, 60), rect, border_radius=4)
            pygame.draw.rect(self.game.screen, (100, 100, 120), rect, 1, border_radius=4)

            pygame.draw.circle(self.game.screen, i_data["item_obj"].color, rect.center, 8)

            if i_data["count"] > 1:
                count_surf = self.tiny_font.render(str(i_data["count"]), True, (255, 255, 255))
                self.game.screen.blit(count_surf, (rect.right - count_surf.get_width() - 2, rect.bottom - count_surf.get_height() - 2))

            mx, my = pygame.mouse.get_pos()
            if rect.collidepoint(mx, my):
                self.hovered_index = idx

        gold_text = self.font.render(f"Gold: {self.chest.gold}", True, (255, 215, 0))
        self.game.screen.blit(gold_text, (self.summary_rect.x + 10, self.summary_rect.y + 10))

        y_offset = self.summary_rect.y + 40
        for i_data in self.chest.contents:
            iobj = i_data["item_obj"]
            text = f"{iobj.name} x{i_data['count']} ({iobj.sell_price * i_data['count']}g)"
            txt_surf = self.tiny_font.render(text, True, iobj.color)
            self.game.screen.blit(txt_surf, (self.summary_rect.x + 5, y_offset))
            y_offset += 16

        c_turq = (64, 224, 208)
        c_lime = (50, 205, 50)

        pygame.draw.rect(self.game.screen, c_turq, self.btn_loot_gold, border_radius=6)
        pygame.draw.rect(self.game.screen, c_turq, self.btn_loot_all, border_radius=6)

        lg_txt = self.font.render("Loot Gold", True, c_lime)
        la_txt = self.font.render("Loot All", True, c_lime)

        self.game.screen.blit(lg_txt, lg_txt.get_rect(center=self.btn_loot_gold.center))
        self.game.screen.blit(la_txt, la_txt.get_rect(center=self.btn_loot_all.center))

        if self.hovered_index is not None and self.hovered_index < len(self.chest.contents):
            iobj = self.chest.contents[self.hovered_index]["item_obj"]
            self.game._draw_item_tooltip_from_obj(iobj, pygame.mouse.get_pos())

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.active = False
            return "close"
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            if self.btn_loot_gold.collidepoint((mx, my)):
                self.loot_gold()
                self.active = False
                return "close"
            elif self.btn_loot_all.collidepoint((mx, my)):
                self.loot_all()
                self.active = False
                return "close"
        return None

    def loot_gold(self):
        self.game.player.gold += self.chest.gold
        self.game.log(f"Looted {self.chest.gold} gold.")
        self.chest.gold = 0
        if not self.chest.contents:
            self.game.chests.remove(self.chest)

    def loot_all(self):
        self.loot_gold()
        for i_data in self.chest.contents:
            self.game.add_item_obj_to_inventory(i_data["item_obj"], i_data["count"])
        self.chest.contents.clear()
        self.game.chests.remove(self.chest)
        self.game.log("Looted all items.")

class BattleViewWindow(UIWindow):
    def __init__(self, game, x, y, width, height):
        super().__init__(x, y, width, height, min_height=20, max_height=800, title="Battle View", collapsible=True, resizable=True, scrollable=True)
        self.game = game
        self.icon_size = 20

    def get_monsters_in_view(self):
        monsters = []
        min_x = self.game.camera_x // TILE_SIZE
        max_x = (self.game.camera_x + self.game.world_rect.width) // TILE_SIZE + 1
        min_y = self.game.camera_y // TILE_SIZE
        max_y = (self.game.camera_y + self.game.world_rect.height) // TILE_SIZE + 1
        
        for m in self.game.monsters:
            if min_x <= m.x <= max_x and min_y <= m.y <= max_y:
                monsters.append(m)
        return monsters

    def handle_event(self, event):
        if super().handle_event(event):
            return True

        if self.collapsed:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                header_rect = pygame.Rect(self.rect.x, self.rect.y, self.rect.width - 30, 20)
                if header_rect.collidepoint(event.pos):
                    m_list = self.get_monsters_in_view()
                    if m_list:
                        self.game.player.target = m_list[0]
                        self.game.player.manual_target = True
                        return True
            return False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            rx = event.pos[0] - self.rect.x
            ry = event.pos[1] - (self.rect.y + 20) + self.scroll_offset
            
            m_list = self.get_monsters_in_view()
            row_height = 24
            for i, m in enumerate(m_list):
                row_rect = pygame.Rect(0, i * row_height, self.rect.width - self.scrollbar_width, row_height)
                if row_rect.collidepoint(rx, ry):
                    self.game.player.target = m
                    self.game.player.manual_target = True
                    return True
        return False

    def draw_content(self, surface):
        m_list = self.get_monsters_in_view()
        surface.fill(COLOR_UI_BG)
        
        if self.collapsed:
            if m_list:
                m = m_list[0]
                color = m.color
                pygame.draw.circle(self.game.screen, color, (self.rect.x + 80, self.rect.y + 10), 6)
                
                bar_x = self.rect.x + 95
                bar_y = self.rect.y + 6
                bar_w = 100
                pygame.draw.rect(self.game.screen, (60,0,0), (bar_x, bar_y, bar_w, 8))
                r = m.hp / m.max_hp
                pygame.draw.rect(self.game.screen, (255,0,0), (bar_x, bar_y, int(bar_w * r), 8))
            self.content_height = 20
            return

        row_height = 24
        y = 0
        for m in m_list:
            pygame.draw.circle(surface, m.color, (12, y + 12), 8)
            
            txt = self.font.render(m.name, True, (200, 200, 200))
            surface.blit(txt, (25, y + 4))

            bar_x = 100
            bar_y = y + 8
            bar_w = surface.get_width() - bar_x - 10
            bar_h = 8
            
            r = m.hp / m.max_hp
            pygame.draw.rect(surface, (60, 0, 0), (bar_x, bar_y, bar_w, bar_h))
            pygame.draw.rect(surface, (255, 0, 0), (bar_x, bar_y, int(bar_w * r), bar_h))
            
            y += row_height
            
        self.content_height = max(y, 100)
        self.update_scrollbar()

class ConfirmationPopup:
    def __init__(self, game):
        self.game = game
        self.width = 430
        self.height = 190
        self.rect = pygame.Rect((SCREEN_WIDTH - self.width) // 2, (SCREEN_HEIGHT - self.height) // 2, self.width, self.height)
        self.font = pygame.font.SysFont("Arial", 20, bold=True)
        self.small_font = pygame.font.SysFont("Arial", 14, bold=True)
        self.active = False

        self.btn_save_exit = pygame.Rect(self.rect.x + 35, self.rect.bottom - 75, 155, 42)
        self.btn_save_continue = pygame.Rect(self.rect.right - 190, self.rect.bottom - 75, 155, 42)

    def draw(self, surface):
        if not self.active: return
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))

        pygame.draw.rect(surface, COLOR_UI_BG, self.rect, border_radius=10)
        pygame.draw.rect(surface, COLOR_UI_BORDER, self.rect, 2, border_radius=10)

        title = self.font.render("System Menu", True, (255, 255, 255))
        surface.blit(title, title.get_rect(center=(self.rect.centerx, self.rect.y + 34)))

        pygame.draw.rect(surface, (0, 220, 0), self.btn_save_exit, border_radius=6)
        txt1 = self.small_font.render("Save and Exit", True, COLOR_BLACK)
        surface.blit(txt1, txt1.get_rect(center=self.btn_save_exit.center))

        pygame.draw.rect(surface, TANGERINE, self.btn_save_continue, border_radius=6)
        txt2 = self.small_font.render("Save and Continue", True, COLOR_BLACK)
        surface.blit(txt2, txt2.get_rect(center=self.btn_save_continue.center))

    def handle_event(self, event):
        if not self.active: return False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.active = False
            return True
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.btn_save_exit.collidepoint(event.pos):
                self.game.save_game_to_disk()
                pygame.quit()
                sys.exit()
            elif self.btn_save_continue.collidepoint(event.pos):
                self.game.save_game_to_disk()
                self.active = False
                return True
        return False

class QuantityPopup:
    def __init__(self, game):
        self.game = game
        self.item_obj = None
        self.width = 300
        self.height = 160
        self.rect = pygame.Rect((SCREEN_WIDTH - self.width) // 2, (SCREEN_HEIGHT - self.height) // 2, self.width, self.height)
        self.font = pygame.font.SysFont("Arial", 16, bold=True)
        self.slider_rect = pygame.Rect(self.rect.x + 30, self.rect.y + 80, 240, 16)
        self.slider_pos = 1 
        self.dragging = False
        self.active = False
        self.btn_accept = pygame.Rect(self.rect.x + 30, self.rect.bottom - 45, 100, 35)
        self.btn_cancel = pygame.Rect(self.rect.right - 130, self.rect.bottom - 45, 100, 35)

    def draw(self, surface):
        if not self.active: return
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))

        pygame.draw.rect(surface, COLOR_UI_BG, self.rect, border_radius=8)
        pygame.draw.rect(surface, (100, 100, 100), self.rect, 2, border_radius=8)

        if self.item_obj:
            title = self.font.render(f"Buy {self.item_obj.name}", True, self.item_obj.color)
            surface.blit(title, (self.rect.x + 20, self.rect.y + 15))
            
            cost_text = self.font.render(f"Cost: {self.item_obj.price * self.slider_pos}g", True, (255, 215, 0))
            surface.blit(cost_text, (self.rect.x + 20, self.rect.y + 40))

        pygame.draw.rect(surface, (50, 50, 50), self.slider_rect, border_radius=4)
        fill_width = int((self.slider_pos / 100) * self.slider_rect.width)
        pygame.draw.rect(surface, (57, 255, 20), (self.slider_rect.x, self.slider_rect.y, fill_width, self.slider_rect.height), border_radius=4)
        
        qty_label = self.font.render(f"Qty: {self.slider_pos}", True, (255, 255, 255))
        surface.blit(qty_label, (self.slider_rect.right - 60, self.slider_rect.y - 22))

        knob_x = self.slider_rect.x + fill_width - 6
        pygame.draw.rect(surface, (255, 255, 255), (knob_x, self.slider_rect.y - 4, 12, self.slider_rect.height + 8), border_radius=6)

        pygame.draw.rect(surface, (34, 139, 34), self.btn_accept, border_radius=6)
        pygame.draw.rect(surface, (178, 34, 34), self.btn_cancel, border_radius=6)
        
        acc_txt = self.font.render("Accept", True, (0,0,0))
        can_txt = self.font.render("Cancel", True, (0,0,0))
        surface.blit(acc_txt, acc_txt.get_rect(center=self.btn_accept.center))
        surface.blit(can_txt, can_txt.get_rect(center=self.btn_cancel.center))

    def handle_event(self, event):
        if not self.active: return None
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.slider_rect.collidepoint(event.pos):
                self.dragging = True
                self.update_slider(event.pos[0])
            elif self.btn_accept.collidepoint(event.pos):
                if self.item_obj:
                    self.game.buy_item(self.item_obj, self.slider_pos)
                self.active = False
                return "close"
            elif self.btn_cancel.collidepoint(event.pos):
                self.active = False
                return "close"
        elif event.type == pygame.MOUSEBUTTONUP:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self.update_slider(event.pos[0])
        return None

    def update_slider(self, mouse_x):
        rel_x = mouse_x - self.slider_rect.x
        self.slider_pos = max(1, min(100, int((rel_x / self.slider_rect.width) * 100)))
