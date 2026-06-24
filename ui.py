import math
import sys
import pygame
from constants import *
from pathfinding import get_dist


class UIWindow:
    def __init__(
        self,
        x,
        y,
        width,
        height,
        min_height=100,
        max_height=600,
        title="Window",
        collapsible=False,
        resizable=True,
        scrollable=True
    ):
        self.rect = pygame.Rect(x, y, width, height)
        self.min_height = min_height
        self.max_height = max_height
        self.title = title
        self.collapsible = collapsible
        self.collapsed = False
        self.resizable = resizable
        self.scrollable = scrollable

        self.content_height = height
        self.scroll_offset = 0

        self.resize_bar_height = 6 if resizable else 0
        self.is_resizing = False
        self.resize_start_y = 0
        self.start_height = height

        self.scrollbar_width = 12 if scrollable else 0
        self.scrollbar_rect = pygame.Rect(0, 0, 0, 0)
        self.scroll_thumb_rect = pygame.Rect(0, 0, 0, 0)
        self.dragging_scroll_thumb = False
        self.drag_offset_y = 0

        self.font = pygame.font.SysFont("Arial", 14, bold=True)

        self.toggle_button_rect = pygame.Rect(0, 0, 0, 0)
        self.resize_bar_rect = pygame.Rect(0, 0, 0, 0)
        self.update_resize_bar()
        self.update_scrollbar()

    def update_resize_bar(self):
        if self.resizable:
            self.resize_bar_rect = pygame.Rect(
                self.rect.x,
                self.rect.bottom - self.resize_bar_height,
                self.rect.width,
                self.resize_bar_height
            )
        else:
            self.resize_bar_rect = pygame.Rect(0, 0, 0, 0)

        self.toggle_button_rect = pygame.Rect(
            self.rect.right - 24,
            self.rect.y + 2,
            20,
            16
        )

    def update_scrollbar(self):
        if not self.scrollable:
            self.scrollbar_rect = pygame.Rect(0, 0, 0, 0)
            self.scroll_thumb_rect = pygame.Rect(0, 0, 0, 0)
            self.scroll_offset = 0
            return

        visible_h = self.rect.height - 20 - self.resize_bar_height
        self.scrollbar_rect = pygame.Rect(
            self.rect.right - self.scrollbar_width,
            self.rect.y + 20,
            self.scrollbar_width,
            visible_h
        )

        if self.content_height <= visible_h or visible_h <= 0:
            self.scroll_thumb_rect = pygame.Rect(0, 0, 0, 0)
            self.scroll_offset = 0
            return

        thumb_height = max(
            30,
            int(self.scrollbar_rect.height * visible_h / max(1, self.content_height))
        )
        max_scroll = max(1, self.content_height - visible_h)
        thumb_y = self.scrollbar_rect.y + int(
            self.scroll_offset * (self.scrollbar_rect.height - thumb_height) / max_scroll
        )
        thumb_y = max(self.scrollbar_rect.y, min(thumb_y, self.scrollbar_rect.bottom - thumb_height))
        self.scroll_thumb_rect = pygame.Rect(
            self.scrollbar_rect.x,
            thumb_y,
            self.scrollbar_width,
            thumb_height
        )

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.collapsible and self.toggle_button_rect.collidepoint(event.pos):
                self.collapsed = not self.collapsed
                self.update_resize_bar()
                self.update_scrollbar()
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
                        new_thumb_y = max(
                            self.scrollbar_rect.y,
                            min(
                                event.pos[1] - self.scroll_thumb_rect.height // 2,
                                self.scrollbar_rect.bottom - self.scroll_thumb_rect.height
                            )
                        )
                        self.scroll_thumb_rect.y = new_thumb_y
                        max_scroll = max(
                            1,
                            self.content_height - (self.rect.height - 20 - self.resize_bar_height)
                        )
                        self.scroll_offset = int(
                            (new_thumb_y - self.scrollbar_rect.y)
                            * max_scroll
                            / max(1, self.scrollbar_rect.height - self.scroll_thumb_rect.height)
                        )
                        return True

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.is_resizing = False
            self.dragging_scroll_thumb = False

        elif event.type == pygame.MOUSEMOTION:
            if self.is_resizing and self.resizable:
                self.rect.height = max(
                    self.min_height,
                    min(self.max_height, self.start_height + (event.pos[1] - self.resize_start_y))
                )
                self.update_resize_bar()
                self.update_scrollbar()
                return True

            if self.dragging_scroll_thumb and self.scrollable:
                new_thumb_y = max(
                    self.scrollbar_rect.y,
                    min(
                        event.pos[1] - self.drag_offset_y,
                        self.scrollbar_rect.bottom - self.scroll_thumb_rect.height
                    )
                )
                self.scroll_thumb_rect.y = new_thumb_y
                max_scroll = max(
                    1,
                    self.content_height - (self.rect.height - 20 - self.resize_bar_height)
                )
                self.scroll_offset = int(
                    (new_thumb_y - self.scrollbar_rect.y)
                    * max_scroll
                    / max(1, self.scrollbar_rect.height - self.scroll_thumb_rect.height)
                )
                return True

        elif event.type == pygame.MOUSEWHEEL and self.scrollable and not self.collapsed:
            if self.rect.collidepoint(pygame.mouse.get_pos()):
                max_scroll = max(
                    0,
                    self.content_height - (self.rect.height - 20 - self.resize_bar_height)
                )
                self.scroll_offset = max(0, min(max_scroll, self.scroll_offset - event.y * 30))
                self.update_scrollbar()
                return True

        return False

    def draw(self, surface, draw_content_func):
        pygame.draw.rect(surface, COLOR_UI_BG, self.rect, border_radius=6)
        pygame.draw.rect(surface, COLOR_UI_BORDER, self.rect, 2, border_radius=6)

        header = pygame.Rect(self.rect.x, self.rect.y, self.rect.width, 20)
        pygame.draw.rect(surface, COLOR_UI_HEADER, header, border_radius=6)
        surface.blit(self.font.render(self.title, True, (200, 200, 200)), (self.rect.x + 8, self.rect.y + 2))

        if self.collapsible:
            btn_surf = self.font.render("-" if not self.collapsed else "+", True, (200, 200, 200))
            pygame.draw.rect(surface, (60, 60, 80), self.toggle_button_rect, border_radius=4)
            surface.blit(btn_surf, btn_surf.get_rect(center=self.toggle_button_rect.center))

        visible_h = self.rect.height - 20 - self.resize_bar_height
        content_w = self.rect.width - self.scrollbar_width if self.scrollable and not self.collapsed else self.rect.width
        content_h = max(self.content_height, visible_h) if not self.collapsed else 20

        content_surface = pygame.Surface((max(1, content_w), max(1, content_h)))
        content_surface.fill(COLOR_UI_BG)
        draw_content_func(content_surface)

        if not self.collapsed:
            surface.blit(
                content_surface,
                (self.rect.x, self.rect.y + 20),
                pygame.Rect(0, self.scroll_offset, content_w, visible_h)
            )
            if self.scrollable and self.scroll_thumb_rect.height > 0:
                pygame.draw.rect(surface, COLOR_SCROLLBAR_BG, self.scrollbar_rect, border_radius=6)
                pygame.draw.rect(surface, COLOR_SCROLLBAR_THUMB, self.scroll_thumb_rect, border_radius=6)
        else:
            surface.blit(content_surface, (self.rect.x, self.rect.y + 20), pygame.Rect(0, 0, content_w, 20))

        if self.resizable and not self.collapsed:
            pygame.draw.rect(surface, COLOR_UI_BORDER, self.resize_bar_rect, border_radius=3)
class ChestWindow(UIWindow):
    def __init__(self, game, chest):
        super().__init__(100, 100, 400, 300, title="Loot Chest", resizable=False, scrollable=True)
        self.game = game
        self.chest = chest
        self.font = pygame.font.SysFont("Arial", 16, bold=True)
        self.btn_loot_gold = pygame.Rect(self.rect.x + 10, self.rect.bottom - 40, 180, 30)
        self.btn_loot_all = pygame.Rect(self.btn_loot_gold.right + 10, self.rect.bottom - 40, 180, 30)
        self.active = True

    def handle_event(self, event):
        if super().handle_event(event):
            return True

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.active = False
            return "close"

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.btn_loot_gold.collidepoint(event.pos):
                self.loot_gold()
                return "close"
            if self.btn_loot_all.collidepoint(event.pos):
                self.loot_all()
                return "close"

        return False

    def loot_gold(self):
        self.game.player.gold += self.chest.gold
        self.game.log(f"Looted {self.chest.gold} gold.")
        self.chest.gold = 0
        if not self.chest.contents:
            if self.chest in self.game.chests:
                self.game.chests.remove(self.chest)
            self.active = False

    def loot_all(self):
        self.loot_gold()
        for item_data in list(self.chest.contents):
            self.game.add_item_obj_to_inventory(item_data["item_obj"], item_data["count"])
        self.chest.contents.clear()
        if self.chest in self.game.chests:
            self.game.chests.remove(self.chest)
        self.game.log("Looted all items.")
        self.active = False

    def draw(self, surface):
        def draw_content(surf):
            y_offset = 10
            surf.blit(self.font.render(f"Gold: {self.chest.gold}", True, (255, 215, 0)), (10, y_offset))
            y_offset += 25

            for item_data in self.chest.contents:
                iobj = item_data["item_obj"]
                txt = self.font.render(f"{iobj.name} x{item_data['count']}", True, iobj.color)
                surf.blit(txt, (10, y_offset))
                y_offset += 20

            self.content_height = max(220, y_offset + 20)
            self.update_scrollbar()

        super().draw(surface, draw_content)

        pygame.draw.rect(surface, (64, 224, 208), self.btn_loot_gold, border_radius=6)
        pygame.draw.rect(surface, (64, 224, 208), self.btn_loot_all, border_radius=6)

        surface.blit(self.font.render("Loot Gold", True, (0, 0, 0)), (self.btn_loot_gold.x + 50, self.btn_loot_gold.y + 5))
        surface.blit(self.font.render("Loot All", True, (0, 0, 0)), (self.btn_loot_all.x + 55, self.btn_loot_all.y + 5))


class BattleViewWindow(UIWindow):
    def __init__(self, game, x, y, width, height):
        super().__init__(x, y, width, height, title="Battle View", collapsible=True, resizable=True, scrollable=True)
        self.game = game

    def draw(self, surface):
        def draw_content(surf):
            visible_monsters = [
                m for m in self.game.monsters
                if get_dist((m.x, m.y), (self.game.player.x, self.game.player.y)) < 15
            ]

            y = 0
            for monster in visible_monsters:
                pygame.draw.circle(surf, monster.color, (12, y + 12), 8)
                surf.blit(self.font.render(monster.name, True, (200, 200, 200)), (25, y + 4))

                ratio = 0 if monster.max_hp <= 0 else monster.hp / monster.max_hp
                pygame.draw.rect(surf, (60, 0, 0), (100, y + 8, max(10, surf.get_width() - 110), 8))
                pygame.draw.rect(surf, (255, 0, 0), (100, y + 8, int((surf.get_width() - 110) * ratio), 8))
                y += 24

            self.content_height = max(100, y + 10)
            self.update_scrollbar()

        super().draw(surface, draw_content)


class InventoryWindow(UIWindow):
    def __init__(self, game, x, y):
        super().__init__(x, y, 160, 140, min_height=50, title="Backpack", collapsible=True, resizable=False, scrollable=True)
        self.game = game
        self.slot_size = 32
        self.padding = 4
        self.cols = 4
        self.rows = 3

    def handle_event(self, event):
        if super().handle_event(event):
            return True

        if self.collapsed:
            return False

        if event.type == pygame.MOUSEBUTTONDOWN:
            mx, my = event.pos
            rel_x = mx - self.rect.x
            rel_y = my - (self.rect.y + 20) + self.scroll_offset

            grid_w = self.cols * (self.slot_size + self.padding)
            if 0 <= rel_x < grid_w and rel_y >= 0:
                col = int(rel_x // (self.slot_size + self.padding))
                row = int(rel_y // (self.slot_size + self.padding))
                idx = row * self.cols + col

                if 0 <= idx < len(self.game.player.inventory):
                    if event.button == 1:
                        self.game.handle_inventory_click(idx, container_type="inventory")
                        return True
                    if event.button == 3:
                        self.game.handle_inventory_right_click(idx, container_type="inventory")
                        return True
        return False

    def draw(self, surface):
        def draw_content(surf):
            visible_slots = 4 if self.collapsed else 12
            for i, slot in enumerate(self.game.player.inventory[:visible_slots]):
                row, col = divmod(i, self.cols)
                sx = col * (self.slot_size + self.padding) + self.padding
                sy = row * (self.slot_size + self.padding) + self.padding

                if slot and getattr(slot, "item", None):
                    pygame.draw.rect(surf, slot.item.color, (sx, sy, self.slot_size, self.slot_size))
                    if getattr(slot.item, "stackable", False) and slot.count > 1:
                        txt = self.font.render(str(slot.count), True, (255, 255, 255))
                        surf.blit(txt, (sx + 2, sy + 16))

            rows = 1 if self.collapsed else self.rows
            self.content_height = max(40, rows * (self.slot_size + self.padding) + self.padding)
            self.update_scrollbar()

        self.rect.height = 20 + self.slot_size + (self.padding * 2) if self.collapsed else 140
        self.update_resize_bar()
        super().draw(surface, draw_content)
class StackQuantityPopup:
    def __init__(self, item_name, max_qty, price_per_unit, callback):
        self.item_name = item_name
        self.max_qty = max(1, max_qty)
        self.price_per_unit = price_per_unit
        self.callback = callback
        self.amount = 1

        self.width = 300
        self.height = 180
        self.rect = pygame.Rect(
            (SCREEN_WIDTH - self.width) // 2,
            (SCREEN_HEIGHT - self.height) // 2,
            self.width,
            self.height
        )
        self.font = pygame.font.SysFont("Arial", 16, bold=True)
        self.active = True
        self.msg = ""
        self.dragging = False

        self.slider_rect = pygame.Rect(self.rect.x + 20, self.rect.y + 60, 260, 10)
        self.btn_accept = pygame.Rect(self.rect.x + 20, self.rect.bottom - 40, 100, 30)
        self.btn_cancel = pygame.Rect(self.rect.right - 120, self.rect.bottom - 40, 100, 30)

        self.btn_add_10 = pygame.Rect(self.rect.x + 20, self.rect.y + 80, 50, 25)
        self.btn_add_50 = pygame.Rect(self.rect.x + 80, self.rect.y + 80, 50, 25)
        self.btn_add_100 = pygame.Rect(self.rect.x + 140, self.rect.y + 80, 50, 25)
        self.btn_max = pygame.Rect(self.rect.x + 200, self.rect.y + 80, 50, 25)

    def handle_event(self, event, player_gold):
        if not self.active:
            return False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.btn_cancel.collidepoint(event.pos):
                self.active = False
                return True

            if self.btn_accept.collidepoint(event.pos):
                total_cost = self.amount * self.price_per_unit
                if player_gold >= total_cost or self.price_per_unit == 0:
                    self.callback(self.amount)
                    self.active = False
                else:
                    self.msg = f"Need {total_cost - player_gold} more gold! Select less."
                return True

            if self.btn_add_10.collidepoint(event.pos):
                self.amount = min(self.max_qty, self.amount + 10)
                return True
            if self.btn_add_50.collidepoint(event.pos):
                self.amount = min(self.max_qty, self.amount + 50)
                return True
            if self.btn_add_100.collidepoint(event.pos):
                self.amount = min(self.max_qty, self.amount + 100)
                return True
            if self.btn_max.collidepoint(event.pos):
                self.amount = self.max_qty
                return True

            slider_hit = self.slider_rect.collidepoint(event.pos) or pygame.Rect(
                self.slider_rect.x,
                self.slider_rect.y - 10,
                self.slider_rect.width,
                30
            ).collidepoint(event.pos)
            if slider_hit:
                self.dragging = True
                self.update_slider(event.pos[0])
                return True

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False

        elif event.type == pygame.MOUSEMOTION and self.dragging:
            self.update_slider(event.pos[0])
            return True

        return True

    def update_slider(self, mouse_x):
        rel_x = max(0, min(mouse_x - self.slider_rect.x, self.slider_rect.width))
        pct = rel_x / max(1, self.slider_rect.width)
        self.amount = max(1, int(round(pct * self.max_qty)))
        self.amount = min(self.amount, self.max_qty)

    def draw(self, surface, player_gold):
        if not self.active:
            return

        pygame.draw.rect(surface, COLOR_UI_BG, self.rect, border_radius=8)
        pygame.draw.rect(surface, COLOR_UI_BORDER, self.rect, 2, border_radius=8)

        surface.blit(self.font.render(f"Transfer: {self.item_name}", True, (255, 255, 255)), (self.rect.x + 20, self.rect.y + 10))
        surface.blit(self.font.render(f"Qty: {self.amount} / {self.max_qty}", True, (200, 200, 200)), (self.rect.x + 20, self.rect.y + 35))

        pygame.draw.rect(surface, (50, 50, 50), self.slider_rect, border_radius=5)
        thumb_x = self.slider_rect.x + int((self.amount / self.max_qty) * self.slider_rect.width)
        pygame.draw.circle(surface, (150, 150, 200), (thumb_x, self.slider_rect.centery), 8)

        for btn, txt in [
            (self.btn_add_10, "+10"),
            (self.btn_add_50, "+50"),
            (self.btn_add_100, "+100"),
            (self.btn_max, "Max")
        ]:
            pygame.draw.rect(surface, (60, 60, 80), btn, border_radius=4)
            label = self.font.render(txt, True, (255, 255, 255))
            surface.blit(label, label.get_rect(center=btn.center))

        pygame.draw.rect(surface, (50, 200, 50), self.btn_accept, border_radius=6)
        pygame.draw.rect(surface, (200, 50, 50), self.btn_cancel, border_radius=6)

        acc_txt = self.font.render("Accept", True, (0, 0, 0))
        can_txt = self.font.render("Cancel", True, (0, 0, 0))
        surface.blit(acc_txt, acc_txt.get_rect(center=self.btn_accept.center))
        surface.blit(can_txt, can_txt.get_rect(center=self.btn_cancel.center))

        if self.price_per_unit > 0:
            cost = self.amount * self.price_per_unit
            color = (255, 100, 100) if player_gold < cost else (255, 215, 0)
            surface.blit(self.font.render(f"Cost: {cost}g", True, color), (self.rect.x + 120, self.rect.bottom - 35))

        if self.msg:
            surface.blit(self.font.render(self.msg, True, (255, 50, 50)), (self.rect.x + 20, self.rect.y + 115))


class CombatStyleDropdown:
    def __init__(self, x, y, game):
        self.game = game
        self.rect = pygame.Rect(x, y, 140, 30)
        self.font = pygame.font.SysFont("Arial", 14, bold=True)
        self.expanded = False
        self.hover_idx = -1

        self.styles = [
            {
                "name": "Aggressive",
                "bg": (200, 50, 50),
                "fg": (50, 255, 50),
                "desc": "Actively hunts, attacks anything, loots chests."
            },
            {
                "name": "Strategic",
                "bg": (50, 50, 200),
                "fg": (50, 255, 50),
                "desc": "Only fights if success chance is 40%+, seeks loot."
            },
            {
                "name": "Passive",
                "bg": (60, 60, 60),
                "fg": (200, 200, 200),
                "desc": "Avoids combat, takes safer routes, evades threats."
            }
        ]
        self.menu_rects = [pygame.Rect(x, y + 30 + (i * 30), 140, 30) for i in range(3)]

    def handle_event(self, event):
        mx, my = pygame.mouse.get_pos()
        in_main = self.rect.collidepoint((mx, my))
        in_menu = any(r.collidepoint((mx, my)) for r in self.menu_rects)

        if not (in_main or in_menu):
            self.expanded = False

        if event.type == pygame.MOUSEMOTION:
            self.hover_idx = -1
            if self.expanded:
                for i, r in enumerate(self.menu_rects):
                    if r.collidepoint(event.pos):
                        self.hover_idx = i
                        break

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.expanded = not self.expanded
                return True

            if self.expanded:
                for i, r in enumerate(self.menu_rects):
                    if r.collidepoint(event.pos):
                        self.game.player.combat_style = self.styles[i]["name"]
                        self.game.log(f"Combat Style set to {self.styles[i]['name']}")
                        self.expanded = False
                        return True
        return False

    def draw(self, surface):
        pygame.draw.rect(surface, (40, 40, 50), self.rect, border_radius=4)
        txt = self.font.render(f"Style: {self.game.player.combat_style} ▼", True, (255, 255, 255))
        surface.blit(txt, (self.rect.x + 5, self.rect.y + 6))

        if self.expanded:
            for i, rect in enumerate(self.menu_rects):
                style = self.styles[i]
                pygame.draw.rect(surface, style["bg"], rect)
                pygame.draw.rect(surface, (255, 255, 255) if self.hover_idx == i else (0, 0, 0), rect, 1)
                stxt = self.font.render(style["name"], True, style["fg"])
                surface.blit(stxt, (rect.x + 5, rect.y + 6))

                if self.hover_idx == i:
                    tt_rect = pygame.Rect(rect.right + 5, rect.y, 300, 25)
                    pygame.draw.rect(surface, (20, 20, 30), tt_rect)
                    pygame.draw.rect(surface, (100, 100, 100), tt_rect, 1)
                    surface.blit(self.font.render(style["desc"], True, (200, 200, 200)), (tt_rect.x + 5, tt_rect.y + 4))


class StatusAFKPanel(UIWindow):
    def __init__(self, game):
        super().__init__(10, 100, 250, 400, title="Status & Botting", resizable=False, scrollable=True)
        self.game = game

    def handle_event(self, event):
        if super().handle_event(event):
            return True

        btn_afk = pygame.Rect(self.rect.x + 20, self.rect.y + 150, 200, 40)
        btn_emergency = pygame.Rect(self.rect.x + 20, self.rect.bottom - 50, 200, 30)

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if btn_afk.collidepoint(event.pos):
                self.game.automation.afk_enabled = not self.game.automation.afk_enabled
                return True
            if btn_emergency.collidepoint(event.pos):
                self.game.player.x = MAP_WIDTH // 2
                self.game.player.y = MAP_HEIGHT // 2
                self.game.log("Emergency Return Activated!")
                return True
        return False

    def draw(self, surface):
        def draw_content(surf):
            y = 10
            surf.blit(self.font.render(f"HP: {int(self.game.player.hp)}/{self.game.player.max_hp}", True, (50, 200, 50)), (10, y))
            surf.blit(self.font.render(f"MP: {int(self.game.player.mp)}/{self.game.player.max_mp}", True, (50, 50, 200)), (120, y))
            y += 25
            surf.blit(self.font.render(f"Lvl: {self.game.player.level_system.get_display_level()}", True, (255, 215, 0)), (10, y))
            surf.blit(self.font.render(f"Gold: {self.game.player.gold}", True, (255, 215, 0)), (120, y))
            y += 30

            style = getattr(self.game.player, "combat_style", "Aggressive")
            surf.blit(self.font.render(f"Combat Style: {style}", True, (200, 200, 200)), (10, y))
            y += 30

            afk_rect_local = pygame.Rect(20, 130, 200, 40)
            afk_color = (50, 200, 50) if self.game.automation.afk_enabled else (200, 50, 50)
            pygame.draw.rect(surf, afk_color, afk_rect_local, border_radius=6)
            txt = self.font.render(
                "AFK BOT: ON" if self.game.automation.afk_enabled else "AFK BOT: OFF",
                True,
                (0, 0, 0)
            )
            surf.blit(txt, txt.get_rect(center=afk_rect_local.center))

            emergency_rect_local = pygame.Rect(20, self.rect.height - 90, 200, 30)
            pygame.draw.rect(surf, (150, 0, 255), emergency_rect_local, border_radius=6)
            etxt = self.font.render("EMERGENCY RETURN", True, (255, 255, 255))
            surf.blit(etxt, etxt.get_rect(center=emergency_rect_local.center))

            self.content_height = max(self.rect.height, y + 120)
            self.update_scrollbar()

        super().draw(surface, draw_content)
class VaultWindow:
    def __init__(self, game):
        self.game = game
        self.width = 420
        self.height = 500
        self.rect = pygame.Rect(
            (SCREEN_WIDTH - self.width) // 2,
            (SCREEN_HEIGHT - self.height) // 2,
            self.width,
            self.height
        )
        self.active = False
        self.pages = [[None for _ in range(200)] for _ in range(10)]
        self.current_page = 0

        self.font = pygame.font.SysFont("Arial", 14, bold=True)
        self.slot_size = 32
        self.padding = 4
        self.cols = 10
        self.rows = 20

        content_total_h = self.rows * (self.slot_size + self.padding)
        self.scroll_offset = 0
        self.max_scroll = max(0, content_total_h - 400)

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
        items_only = [slot for slot in self.pages[self.current_page] if slot is not None and getattr(slot, "item", None)]
        items_only.sort(key=key_func, reverse=self.sort_desc)

        new_page = [None] * 200
        for i, slot in enumerate(items_only[:200]):
            new_page[i] = slot
        self.pages[self.current_page] = new_page

    def handle_event(self, event):
        if not self.active:
            return False

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if self.btn_close.collidepoint(event.pos):
                    self.active = False
                    return True
                if self.btn_next.collidepoint(event.pos):
                    self.current_page = min(9, self.current_page + 1)
                    self.scroll_offset = 0
                    return True
                if self.btn_prev.collidepoint(event.pos):
                    self.current_page = max(0, self.current_page - 1)
                    self.scroll_offset = 0
                    return True
                if self.btn_asc_desc.collidepoint(event.pos):
                    self.sort_desc = not self.sort_desc
                    return True
                if self.btn_sort_type.collidepoint(event.pos):
                    self.sort_page(lambda slot: getattr(slot.item, "item_type", ""))
                    return True
                if self.btn_sort_val.collidepoint(event.pos):
                    self.sort_page(lambda slot: getattr(slot.item, "price", 0))
                    return True

                mx, my = event.pos
                rel_y = my - (self.rect.y + 70) + self.scroll_offset
                rel_x = mx - (self.rect.x + 20)

                if 0 <= rel_x < self.cols * (self.slot_size + self.padding) and 0 <= my - (self.rect.y + 70) < 400:
                    col = int(rel_x // (self.slot_size + self.padding))
                    row = int(rel_y // (self.slot_size + self.padding))
                    idx = row * self.cols + col
                    if 0 <= idx < 200:
                        self.game.handle_inventory_click(idx, container_type="vault", page=self.current_page)
                    return True

            elif event.button == 3:
                mx, my = event.pos
                rel_y = my - (self.rect.y + 70) + self.scroll_offset
                rel_x = mx - (self.rect.x + 20)

                if 0 <= rel_x < self.cols * (self.slot_size + self.padding) and 0 <= my - (self.rect.y + 70) < 400:
                    col = int(rel_x // (self.slot_size + self.padding))
                    row = int(rel_y // (self.slot_size + self.padding))
                    idx = row * self.cols + col
                    if 0 <= idx < 200:
                        self.game.handle_inventory_right_click(idx, container_type="vault", page=self.current_page)
                    return True

        elif event.type == pygame.MOUSEWHEEL:
            if self.rect.collidepoint(pygame.mouse.get_pos()):
                self.scroll_offset = max(0, min(self.max_scroll, self.scroll_offset - event.y * 20))
                return True

        return False

    def draw(self, surface):
        if not self.active:
            return

        pygame.draw.rect(surface, COLOR_UI_BG, self.rect, border_radius=8)
        pygame.draw.rect(surface, COLOR_UI_BORDER, self.rect, 2, border_radius=8)

        surface.blit(
            self.font.render(f"Central Vault - Page {self.current_page + 1}/10", True, (255, 215, 0)),
            (self.rect.x + 20, self.rect.y + 10)
        )
        pygame.draw.rect(surface, (200, 50, 50), self.btn_close, border_radius=4)

        for btn, label in [
            (self.btn_prev, "< Prev"),
            (self.btn_next, "Next >"),
            (self.btn_sort_type, "Sort: Type"),
            (self.btn_sort_val, "Sort: Value"),
            (self.btn_asc_desc, "Desc" if self.sort_desc else "Asc")
        ]:
            pygame.draw.rect(surface, (60, 60, 80), btn, border_radius=4)
            surface.blit(self.font.render(label, True, (255, 255, 255)), (btn.x + 5, btn.y + 4))

        content_rect = pygame.Rect(self.rect.x + 20, self.rect.y + 70, self.width - 40, 400)
        pygame.draw.rect(surface, (30, 30, 40), content_rect)

        clip_surface = surface.subsurface(content_rect)
        page = self.pages[self.current_page]

        for i, slot in enumerate(page):
            row, col = divmod(i, self.cols)
            sx = col * (self.slot_size + self.padding)
            sy = row * (self.slot_size + self.padding) - self.scroll_offset

            if -self.slot_size <= sy <= content_rect.height:
                pygame.draw.rect(clip_surface, (20, 20, 25), (sx, sy, self.slot_size, self.slot_size), 1)
                if slot and getattr(slot, "item", None):
                    pygame.draw.rect(clip_surface, slot.item.color, (sx + 1, sy + 1, self.slot_size - 2, self.slot_size - 2))
                    if getattr(slot.item, "stackable", False) and slot.count > 1:
                        txt = self.font.render(str(slot.count), True, (255, 255, 255))
                        clip_surface.blit(txt, (sx + 2, sy + 16))

        if self.max_scroll > 0:
            sb_h = max(20, int(400 * (400 / max(1, self.rows * (self.slot_size + self.padding)))))
            sb_y = content_rect.y + int(self.scroll_offset / self.max_scroll * (400 - sb_h))
            pygame.draw.rect(surface, COLOR_SCROLLBAR_BG, (content_rect.right + 2, content_rect.y, 10, 400))
            pygame.draw.rect(surface, COLOR_SCROLLBAR_THUMB, (content_rect.right + 2, sb_y, 10, sb_h), border_radius=4)


class Tooltip:
    def __init__(self, font=None):
        self.font = font or pygame.font.SysFont("Arial", 14, bold=True)
        self.text = ""
        self.visible = False
        self.position = (0, 0)

    def show(self, text, position):
        self.text = text
        self.position = position
        self.visible = True

    def hide(self):
        self.visible = False

    def draw(self, surface):
        if not self.visible or not self.text:
            return

        txt_surf = self.font.render(self.text, True, (255, 255, 255))
        bg_rect = txt_surf.get_rect(topleft=self.position).inflate(6, 4)
        pygame.draw.rect(surface, (30, 30, 30), bg_rect, border_radius=4)
        pygame.draw.rect(surface, (100, 100, 100), bg_rect, 1, border_radius=4)
        surface.blit(txt_surf, (self.position[0] + 3, self.position[1] + 2))
class ConfirmationPopup:
    def __init__(self, game):
        self.game = game
        self.width = 430
        self.height = 190
        self.rect = pygame.Rect(
            (SCREEN_WIDTH - self.width) // 2,
            (SCREEN_HEIGHT - self.height) // 2,
            self.width,
            self.height
        )
        self.font = pygame.font.SysFont("Arial", 20, bold=True)
        self.small_font = pygame.font.SysFont("Arial", 14, bold=True)
        self.active = False

        self.btn_save_exit = pygame.Rect(self.rect.x + 35, self.rect.bottom - 75, 155, 42)
        self.btn_save_continue = pygame.Rect(self.rect.right - 190, self.rect.bottom - 75, 155, 42)

    def draw(self, surface):
        if not self.active:
            return

        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        surface.blit(overlay, (0, 0))

        pygame.draw.rect(surface, COLOR_UI_BG, self.rect, border_radius=10)
        pygame.draw.rect(surface, COLOR_UI_BORDER, self.rect, 2, border_radius=10)

        title = self.font.render("System Menu", True, (255, 255, 255))
        surface.blit(title, title.get_rect(center=(self.rect.centerx, self.rect.y + 34)))

        pygame.draw.rect(surface, (200, 50, 50), self.btn_save_exit, border_radius=6)
        pygame.draw.rect(surface, (50, 200, 50), self.btn_save_continue, border_radius=6)

        txt_exit = self.small_font.render("Save & Exit", True, (255, 255, 255))
        txt_cont = self.small_font.render("Continue", True, (255, 255, 255))
        surface.blit(txt_exit, txt_exit.get_rect(center=self.btn_save_exit.center))
        surface.blit(txt_cont, txt_cont.get_rect(center=self.btn_save_continue.center))

    def handle_event(self, event):
        if not self.active:
            return False

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.active = False
            return True

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.btn_save_exit.collidepoint(event.pos):
                pygame.quit()
                sys.exit()
            elif self.btn_save_continue.collidepoint(event.pos):
                self.active = False
                return True

        return True
