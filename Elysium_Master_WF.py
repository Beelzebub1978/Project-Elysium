# elysium_master_wf.py
import pygame
import sys
import importlib

import constants
import pathfinding
import items
import entities
import ui
import vault
import automation

class GameManagerWF:
    def __init__(self):
        pygame.init()
        self.SCREEN_WIDTH, self.SCREEN_HEIGHT = constants.SCREEN_WIDTH, constants.SCREEN_HEIGHT
        self.screen = pygame.display.set_mode((self.SCREEN_WIDTH, self.SCREEN_HEIGHT))
        pygame.display.set_caption("Project Elysium - Ultimate Iteration Build")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("Consolas", 14)
        
        self.camera_x, self.camera_y = 0, 0
        self.logs = []
        
        # Drag & Drop State
        self.dragged_item = None
        self.dragged_from = None # dict {"type": "inventory", "idx": 0}
        
        self.init_modules()

    def log(self, message):
        print(f"[Game Log] {message}")
        self.logs.append(message)
        if len(self.logs) > 6: self.logs.pop(0)

    def is_tile_blocked(self, x, y, ignore=None, entity_type=""): return False
    def build_path_obstacles(self, ignore_entities=[], block_safezone=False): return set()

    def attack(self, attacker, defender, atk_type="melee"):
        dmg = attacker.atk
        defender.hp -= dmg
        self.log(f"{attacker.name} hit {defender.name} for {dmg}!")
        if defender.hp <= 0 and defender in self.monsters:
            self.monsters.remove(defender)
            self.log(f"{defender.name} defeated!")

    def add_item_obj_to_inventory(self, obj, count=1):
        for i in range(12): # Limit to 12 slots for default backpack
            if self.player.inventory[i] is None:
                self.player.inventory[i] = items.InventorySlot(obj, count)
                self.log(f"Acquired: {obj.name} x{count}")
                return
        self.log("Inventory full!")

    def handle_inventory_click(self, idx, container_type="inventory", page=0):
        # Left click logic
        if container_type == "inventory":
            slot = self.player.inventory[idx]
            if self.dragged_item is None:
                if slot:
                    self.dragged_item = slot
                    self.dragged_from = {"type": "inventory", "idx": idx}
                    self.player.inventory[idx] = None
            else:
                self.player.inventory[self.dragged_from["idx"]] = slot
                self.player.inventory[idx] = self.dragged_item
                self.dragged_item = None
                
        elif container_type == "vault":
            slot = self.vault_window.pages[page][idx]
            if self.dragged_item is None:
                if slot and slot.item:
                    self.dragged_item = slot
                    self.dragged_from = {"type": "vault", "idx": idx, "page": page}
                    self.vault_window.pages[page][idx] = items.InventorySlot()
            else:
                # Vault Drop
                self.vault_window.pages[page][idx] = self.dragged_item
                self.dragged_item = None

    def handle_inventory_right_click(self, idx, container_type="inventory", page=0):
        # Trigger popup for stackables or auto-transfer
        if container_type == "inventory":
            slot = self.player.inventory[idx]
            if slot and slot.item:
                if slot.item.stackable and self.vault_window.active:
                    def transfer_cb(amount):
                        # Logic to split and move to vault
                        self.log(f"Transferred {amount} to vault.")
                        slot.count -= amount
                        if slot.count <= 0: self.player.inventory[idx] = None
                    
                    self.popups.append(ui.StackQuantityPopup(slot.item.name, slot.count, 0, transfer_cb))
                elif slot.item.category == "Consumable":
                    self.log(f"Used {slot.item.name}")
                    slot.count -= 1
                    if slot.count <= 0: self.player.inventory[idx] = None

    def init_modules(self, reinit=False):
        if reinit:
            importlib.reload(constants)
            importlib.reload(items)
            importlib.reload(entities)
            importlib.reload(ui)
            importlib.reload(automation)
            importlib.reload(vault)
            
        self.player = entities.Player(80, 80, "Hero", constants.COLOR_PLAYER) 
        self.monsters = [
            entities.Monster(75, 75, entities.AscensionLevelSystem(), {"name": "Goblin", "color": (200,50,50), "speed": 4, "dmg": 5}),
            entities.Monster(85, 82, entities.AscensionLevelSystem(), {"name": "Orc", "color": (150,100,50), "speed": 3, "dmg": 12})
        ]
        self.chests = [entities.Chest(78, 78)]
        
        # Give player a starting item
        self.player.inventory[0] = items.InventorySlot(items.ItemObj("Rusty Sword"), 1)
        self.player.inventory[1] = items.InventorySlot(items.ItemObj("SM-HP"), 15)
        
        self.automation = automation.AFKManager(self)
        self.vault_window = vault.VaultWindow(self)
        
        self.ui_windows = [
            ui.StatusAFKPanel(self),
            ui.InventoryWindow(self, 10, 520),
            ui.BattleViewWindow(self, self.SCREEN_WIDTH - 220, 10, 200, 300)
        ]
        self.combat_dropdown = ui.CombatStyleDropdown(280, 10, self)
        self.popups = [] # Stack split, confirm popups
        
        self.sys_popup = ui.ConfirmationPopup(self)

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            
            # Global Drop Drag Cancel
            if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.dragged_item:
                # If dropped outside valid UI, return to original slot
                if self.dragged_from["type"] == "inventory":
                    self.player.inventory[self.dragged_from["idx"]] = self.dragged_item
                self.dragged_item = None
            
            if self.sys_popup.active:
                self.sys_popup.handle_event(event); continue

            # Handle Popups (highest z-order)
            popup_handled = False
            for p in self.popups[:]:
                if p.handle_event(event, self.player.gold):
                    popup_handled = True
                if not p.active: self.popups.remove(p)
            if popup_handled: continue

            if self.combat_dropdown.handle_event(event): continue

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F5: self.init_modules(reinit=True)
                if event.key == pygame.K_F10: self.sys_popup.active = True
                if event.key == pygame.K_v: self.vault_window.toggle()
                if event.key == pygame.K_e:
                    for c in self.chests:
                        if pathfinding.get_dist((self.player.x, self.player.y), (c.x, c.y)) < 2:
                            self.ui_windows.append(ui.ChestWindow(self, c))

            if self.vault_window.handle_event(event): continue

            for window in self.ui_windows[:]:
                ret = window.handle_event(event)
                if ret == "close": self.ui_windows.remove(window)

        # Manual Move
        if not self.sys_popup.active and not self.automation.afk_enabled:
            keys = pygame.key.get_pressed()
            mx, my = 0, 0
            if keys[pygame.K_w] or keys[pygame.K_UP]: my = -1
            if keys[pygame.K_s] or keys[pygame.K_DOWN]: my = 1
            if keys[pygame.K_a] or keys[pygame.K_LEFT]: mx = -1
            if keys[pygame.K_d] or keys[pygame.K_RIGHT]: mx = 1
            self.player.x += mx * 8 * (1/60.0)
            self.player.y += my * 8 * (1/60.0)

    def update(self, dt):
        if self.sys_popup.active: return
        self.player.update_stats()
        self.automation.update(dt)
        for m in self.monsters: m.update_ai(dt, self)

    def draw(self):
        self.screen.fill(constants.COLOR_BG)
        
        # World
        for c in self.chests: pygame.draw.rect(self.screen, c.color, (int(c.x*32), int(c.y*32), 32, 32))
        for m in self.monsters: pygame.draw.rect(self.screen, m.color, (int(m.x*32), int(m.y*32), 32, 32))
        pygame.draw.rect(self.screen, self.player.color, (int(self.player.x*32), int(self.player.y*32), 32, 32))

        # UI
        for window in self.ui_windows: window.draw(self.screen)
        if self.vault_window.active: self.vault_window.draw(self.screen)
        self.combat_dropdown.draw(self.screen)

        # Draw dragged item at mouse
        if self.dragged_item and self.dragged_item.item:
            mx, my = pygame.mouse.get_pos()
            pygame.draw.rect(self.screen, self.dragged_item.item.color, (mx-16, my-16, 32, 32))

        for p in self.popups: p.draw(self.screen, self.player.gold)

        for i, msg in enumerate(self.logs):
            self.screen.blit(self.font.render(msg, True, (200,200,200)), (280, self.SCREEN_HEIGHT - 120 + (i*15)))

        self.screen.blit(self.font.render(f"FPS: {int(self.clock.get_fps())} | V=Vault | E=Loot | F10=Menu", True, (255, 255, 255)), (10, 10))
        
        if self.sys_popup.active: self.sys_popup.draw(self.screen)
        pygame.display.flip()

    def run(self):
        while True:
            dt = self.clock.tick(constants.FPS) / 1000.0
            self.handle_events()
            self.update(dt)
            self.draw()

if __name__ == "__main__":
    app = GameManagerWF()
    app.run()
