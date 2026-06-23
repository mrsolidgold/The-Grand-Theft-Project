from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController
import random

app = Ursina()

# --- Linux/Thonny Window Initialization ---
window.title = '7-Eleven Simulator'
window.borderless = False
window.size = (1024, 768)

# --- Core Game State Variables ---
score = 0
is_wasted = False
game_started = False
current_weapon = 'pistol'
weapon_range = 40
cars = []
bystanders = []

# --- Custom Palettes ---
SKIN_TONES = [
    color.rgb(255, 224, 189), # Light
    color.rgb(241, 194, 125), # Fair
    color.rgb(224, 172, 105), # Medium
    color.rgb(198, 134, 66),  # Olive
    color.rgb(141, 85, 36),   # Brown
    color.rgb(62, 39, 35)     # Deep Dark
]

# --- UI Setup ---
score_text = Text(text="Money: $0", position=(-0.85, 0.45), scale=2, color=color.yellow)
wasted_text = Text(text="WASTED", origin=(0, 0), scale=5, color=color.red, enabled=False)
respawn_btn = Button(text="Respawn", scale=(0.2, 0.05), color=color.gray, enabled=False, y=-0.1)
pause_text = Text(text="PAUSED", origin=(0,0), scale=3, enabled=False)
resume_btn = Button(text="Resume", scale=(0.2, 0.05), color=color.gray, enabled=False, y=0.0)
exit_btn = Button(text="Exit", scale=(0.2, 0.05), color=color.red, enabled=False, y=-0.1)
buy_prompt = Text(text="", origin=(0,0), y=-0.3, scale=2, enabled=False) # Purchase Prompt UI

# --- Dynamic Game Classes ---
class Car(Entity):
    def __init__(self):
        z_lane = random.choice([-7, -12])
        super().__init__(model='cube', scale=(5, 2, 2.5), position=(-75, 1.1, z_lane), color=color.random_color(), collider='box')
        self.speed = random.uniform(15, 30)
        cars.append(self)

    def update(self):
        if is_wasted or application.paused or not game_started: return
        self.x += self.speed * time.dt
        
        if distance(self, player) < 3.5 and not is_wasted:
            trigger_wasted()
            
        if self.x > 85:
            if self in cars: cars.remove(self)
            destroy(self)

class Bystander(Entity):
    def __init__(self):
        skin_color = random.choice(SKIN_TONES)
        shirt_color = color.random_color()
        pants_color = color.random_color()
        
        # Base body (Acts as skin/head and main hit collider)
        super().__init__(model='cube', scale=(0.9, 1.8, 0.9), position=(random.choice([-70, 70]), 1.0, random.uniform(-4, -1)), color=skin_color, collider='box')
        
        # Clothing Layers over the base body
        Entity(parent=self, model='cube', scale=(1.05, 0.5, 1.05), position=(0, 0.05, 0), color=shirt_color) # Shirt
        Entity(parent=self, model='cube', scale=(1.02, 0.4, 1.02), position=(0, -0.3, 0), color=pants_color) # Pants

        self.direction = 1 if self.x < 0 else -1
        self.speed = random.uniform(3, 6) * self.direction
        bystanders.append(self)

    def update(self):
        if is_wasted or application.paused or not game_started: return
        self.x += self.speed * time.dt
        
        if abs(self.x) > 85:
            if self in bystanders: bystanders.remove(self)
            destroy(self)

# --- World Architecture Setup ---
def setup_world():
    global player, pistol, flash, clerk, game_started, shop_building
    
    # Structural Environment
    Entity(model='plane', scale=(150, 1, 150), position=(0, 0, 0), color=color.lime, collider='box')
    Sky()
    Entity(model='cube', scale=(150, 0.1, 15), position=(0, 0.1, -9.5), color=color.dark_gray, collider='box') 

    # --- INVISIBLE MAP BOUNDARIES ---
    Entity(model='cube', scale=(150, 50, 2), position=(0, 0, 75), collider='box', visible=False)
    Entity(model='cube', scale=(150, 50, 2), position=(0, 0, -75), collider='box', visible=False)
    Entity(model='cube', scale=(2, 50, 150), position=(75, 0, 0), collider='box', visible=False)
    Entity(model='cube', scale=(2, 50, 150), position=(-75, 0, 0), collider='box', visible=False)

    # Background City Blocks & Landscape
    for i in range(-60, 61, 20):
        Entity(model='cube', scale=(15, 15, 10), position=(i, 7.5, -45), color=color.gray, collider='box')
    for i in range(16):
        pos = Vec3(random.uniform(-70, 70), 0, random.uniform(20, 60))
        Entity(model='cube', scale=(1, 5, 1), position=pos, color=color.brown, collider='box')
        Entity(model='cube', scale=(4, 4, 4), position=pos + Vec3(0, 4, 0), color=color.green, collider='box')

    # 7-Eleven Structural Layout
    Entity(model='cube', scale=(20, 0.2, 15), position=(0, 0.1, 8), color=color.light_gray, collider='box')
    Entity(model='cube', scale=(20, 8, 1), position=(0, 4, 15.5), color=color.white, collider='box') 
    Entity(model='cube', scale=(1, 8, 15), position=(-10, 4, 8), color=color.white, collider='box') 
    Entity(model='cube', scale=(1, 8, 15), position=(10, 4, 8), color=color.white, collider='box') 
    Entity(model='cube', scale=(20, 0.5, 15), position=(0, 8.25, 8), color=color.white, collider='box') 

    # Front Architectural Wall Components
    Entity(model='cube', scale=(4, 8, 1), position=(-8, 4, 0.5), color=color.white, collider='box') 
    Entity(model='cube', scale=(4, 8, 1), position=(8, 4, 0.5), color=color.white, collider='box') 
    Entity(model='cube', scale=(12, 3, 1), position=(0, 6.5, 0.5), color=color.white, collider='box') 

    # Transparent Window Units
    Entity(model='cube', scale=(4, 5, 0.1), position=(-4, 2.5, 0.5), color=color.rgba(135, 206, 250, 120)) 
    Entity(model='cube', scale=(4, 5, 0.1), position=(4, 2.5, 0.5), color=color.rgba(135, 206, 250, 120))

    # Retail Merchandising Aisles
    for i in range(-5, 6, 5):
        Entity(model='cube', scale=(1.2, 3.5, 3), position=(i, 1.75, 7), color=color.gray, collider='box')

    # Store Front Multi-Stripe Branding Band
    for idx, col in enumerate([color.orange, color.red, color.green]):
        Entity(model='cube', scale=(20.2, 0.3, 1.2), position=(0, 7.5 - (idx * 0.3), 0.6), color=col)
    
    # Exterior Pylon Sign Structure
    sign = Entity(model='cube', scale=(5, 2.5, 0.4), position=(0, 10.5, 0.6), color=color.black)
    Text(text="7-11", parent=sign, scale=6, position=(-0.15, 0.1, -0.6), color=color.white, origin=(0,0))
    for idx, col in enumerate([color.orange, color.red, color.green]):
        Entity(parent=sign, model='cube', scale=(1.05, 0.1, 1.1), position=(0, 0.4 - (idx * 0.15), -0.55), color=col)

    # Checkout Counter / Desk
    desk = Entity(model='cube', scale=(4, 1.5, 1.5), position=(7, 0.85, 10.5), color=color.dark_gray, collider='box')
    Entity(parent=desk, model='cube', scale=(1.02, 0.1, 1.02), position=(0, 0.5, 0), color=color.black) 

    # Shorter Black Clerk Behind the Desk
    clerk_skin = color.rgb(62, 39, 35) 
    clerk = Entity(model='cube', scale=(1, 1.5, 1), position=(7, 1.85, 12), color=clerk_skin, collider='box')
    Entity(parent=clerk, model='cube', scale=(0.25, 1, 0.25), position=(-0.65, -0.4, 0), color=clerk_skin) 
    Entity(parent=clerk, model='cube', scale=(0.25, 1, 0.25), position=(0.65, -0.4, 0), color=clerk_skin) 
    Entity(parent=clerk, model='cube', scale=(0.3, 1.1, 0.3), position=(-0.3, -1.5, 0), color=color.blue) 
    Entity(parent=clerk, model='cube', scale=(0.3, 1.1, 0.3), position=(0.3, -1.5, 0), color=color.blue) 
    shirt = Entity(parent=clerk, model='cube', scale=(1.02, 0.7, 1.02), position=(0, 0.05, 0), color=color.white)
    for idx, col in enumerate([color.orange, color.red, color.green]):
        Entity(parent=shirt, model='cube', scale=(1.05, 0.1, 1.05), position=(0, 0.2 - (idx * 0.15), 0), color=col)

    # --- 180 DEGREE ROTATED GUN SHOP & DECORATIONS ---
    shop_building = Entity(model='cube', scale=(6, 5, 6), position=(-15, 2.5, -25), color=color.rgb(45, 45, 45), collider='box', rotation_y=180)
    
    # Gun Display on Shop Wall
    Entity(parent=shop_building, model='cube', scale=(0.6, 0.1, 0.05), position=(0, 0.1, -0.52), color=color.black) 
    Entity(parent=shop_building, model='cube', scale=(0.15, 0.1, 0.05), position=(-0.25, 0.05, -0.52), color=color.brown) 
    
    # Shop Awning
    Entity(parent=shop_building, model='cube', scale=(1.1, 0.1, 0.3), position=(0, 0.5, -0.6), color=color.rgb(100, 100, 100), rotation_x=-15)
    
    # Shop Text Signage
    Text(text="GUN SHOP\nRIFLE = $1000", parent=shop_building, scale=4, position=(0, 0.45, -0.51), origin=(0,0), color=color.yellow)
    
    # Wooden Decor Crates Outside
    Entity(model='cube', scale=(1.5, 1.5, 1.5), position=(-17.5, 0.75, -21.5), color=color.brown, collider='box')
    Entity(model='cube', scale=(1.5, 1.5, 1.5), position=(-17.5, 2.25, -21.5), color=color.brown, collider='box')
    Entity(model='cube', scale=(1.5, 1.5, 1.5), position=(-15.8, 0.75, -21.5), color=color.brown, collider='box')

    # Main Player Setup
    player = FirstPersonController(position=(0, 3, -25))
    pistol = Entity(model='cube', parent=camera, scale=(0.1, 0.1, 0.3), position=(0.3, -0.2, 0.5), color=color.gray)
    flash = Entity(model='sphere', parent=pistol, position=(0, 0, 0.6), scale=1.5, color=color.yellow, enabled=False)
    
    game_started = True
    spawn_traffic_loop()
    spawn_bystander_loop()

# --- Engine Runtime & Spawning Subroutines ---
def spawn_traffic_loop():
    if not is_wasted and game_started and not application.paused:
        Car()
    invoke(spawn_traffic_loop, delay=random.uniform(1.5, 3.5))

def spawn_bystander_loop():
    if not is_wasted and game_started and not application.paused:
        if len(bystanders) < 8: 
            Bystander()
    invoke(spawn_bystander_loop, delay=random.uniform(2.0, 5.0))

# --- Global Frame Update Method ---
def update():
    if not game_started or is_wasted or application.paused: return
    
    # Controls proximity detection for the Gun Shop
    if current_weapon == 'pistol':
        if distance(player.position, shop_building.position) < 7:
            buy_prompt.enabled = True
            if score >= 1000:
                buy_prompt.text = "Press 'E' to Buy Rifle ($1000)"
                buy_prompt.color = color.green
            else:
                buy_prompt.text = "Need $1000 for Rifle"
                buy_prompt.color = color.red
        else:
            buy_prompt.enabled = False
    else:
        buy_prompt.enabled = False

# --- Interactive Mechanics & Menu Triggers ---
def trigger_wasted():
    global is_wasted
    is_wasted = True
    player.enabled = False
    mouse.locked = False
    wasted_text.enabled = True
    respawn_btn.enabled = True
    buy_prompt.enabled = False

def respawn_player():
    global is_wasted
    is_wasted = False
    wasted_text.enabled = False
    respawn_btn.enabled = False
    player.position = (0, 3, -25)
    player.enabled = True
    mouse.locked = True

respawn_btn.on_click = respawn_player

def set_pause(val):
    application.paused = val
    pause_text.enabled = val
    resume_btn.enabled = val
    exit_btn.enabled = val
    player.enabled = not val
    mouse.locked = not val
    if val: buy_prompt.enabled = False

resume_btn.on_click = lambda: set_pause(False)
exit_btn.on_click = application.quit

def input(key):
    global score, current_weapon, weapon_range
    if key == 'escape' and game_started and not is_wasted:
        set_pause(not application.paused)
        
    # Firing Mechanic
    if key == 'left mouse down' and game_started and player.enabled and not application.paused:
        flash.enabled = True
        invoke(setattr, flash, 'enabled', False, delay=0.08)
        
        hit = raycast(camera.world_position, camera.forward, distance=weapon_range)
        if hit.hit:
            if hit.entity in bystanders:
                bystanders.remove(hit.entity)
                destroy(hit.entity)
                score += 50
                score_text.text = f"Money: ${score}"
            elif hit.entity == clerk:
                destroy(clerk)
                score += 500 
                score_text.text = f"Money: ${score}"

    # Purchasing Mechanic
    if key == 'e' and game_started and player.enabled and not application.paused:
        if buy_prompt.enabled and current_weapon == 'pistol' and score >= 1000:
            score -= 1000
            score_text.text = f"Money: ${score}"
            current_weapon = 'rifle'
            weapon_range = 150 
            
            # Weapon Upgrade Visuals
            pistol.scale = (0.1, 0.15, 0.8) 
            pistol.color = color.black
            pistol.position = (0.3, -0.2, 0.8) 
            
            buy_prompt.enabled = False
            buy_txt = Text(text="RIFLE PURCHASED!", origin=(0, 0), scale=3, color=color.green, y=-0.2)
            destroy(buy_txt, delay=2)

# FIX APPLIED HERE: Call setup_world immediately instead of using invoke()
setup_world()
app.run()