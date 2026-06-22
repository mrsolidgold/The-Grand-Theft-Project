from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController
import random

app = Ursina()

# Settings
window.fps_counter.enabled = False
window.exit_button.enabled = False
fps_text = Text(text="FPS: 0", position=(-0.85, 0.45), scale=1)

is_wasted = False
game_started = False

# ---------------------------------------------------------
# ENVIRONMENT
# ---------------------------------------------------------
ground = Entity(model='plane', scale=(150, 1, 150), position=(0, 0, 0), color=color.lime, collider='box')
Sky()
road = Entity(model='cube', scale=(150, 0.1, 15), position=(0, 0.1, -10), color=color.dark_gray, collider='box')

# Background Buildings & Trees
for i in range(-50, 50, 25):
    Entity(model='cube', scale=(15, 12, 10), position=(i, 6, -40), color=color.gray, collider='box')
for i in range(15):
    pos = Vec3(random.uniform(-70, 70), 0, random.uniform(20, 60))
    Entity(model='cube', scale=(1, 5, 1), position=pos, color=color.brown, collider='box')
    Entity(model='cube', scale=(4, 4, 4), position=pos + Vec3(0, 4, 0), color=color.green, collider='box')

# 7-11 Building
Entity(model='cube', scale=(20, 0.2, 15), position=(0, 0.1, 8), color=color.light_gray, collider='box')
Entity(model='cube', scale=(20, 8, 1), position=(0, 4, 15.5), color=color.white, collider='box') 
Entity(model='cube', scale=(1, 8, 15), position=(-10, 4, 8), color=color.white, collider='box') 
Entity(model='cube', scale=(1, 8, 15), position=(10, 4, 8), color=color.white, collider='box') 
Entity(model='cube', scale=(8, 8, 1), position=(-6, 4, 0.5), color=color.white, collider='box') 
Entity(model='cube', scale=(8, 8, 1), position=(6, 4, 0.5), color=color.white, collider='box') 
Entity(model='cube', scale=(20, 1, 15), position=(0, 8, 8), color=color.white, collider='box') 

# Sign & Stripes
Entity(model='cube', scale=(20, 0.6, 1.2), position=(0, 7.2, 0.4), color=color.orange)
Entity(model='cube', scale=(20, 0.6, 1.2), position=(0, 6.6, 0.4), color=color.red)
Entity(model='cube', scale=(20, 0.6, 1.2), position=(0, 6.0, 0.4), color=color.green)
sign_base = Entity(model='cube', scale=(6, 2, 0.3), position=(0, 8.8, 0), color=color.black)
Text(text="7-11", parent=sign_base, scale=8, position=(0,0,-0.6), color=color.white, origin=(0,0))
for i in range(-5, 6, 4):
    Entity(model='cube', scale=(1, 4, 2), position=(i, 2, 8), color=color.gray, collider='box')

# ---------------------------------------------------------
# PLAYER & WEAPON
# ---------------------------------------------------------
player = FirstPersonController(position=(0, 3, -25))
pistol = Entity(model='cube', parent=camera, scale=(0.1, 0.1, 0.3), position=(0.3, -0.2, 0.5), color=color.gray)
flash = Entity(model='sphere', parent=pistol, position=(0, 0, 1), scale=2, color=color.yellow, enabled=False)

def shoot():
    flash.enabled = True
    invoke(setattr, flash, 'enabled', False, delay=0.1)

def input(key):
    if key == 'left mouse down' and player.enabled:
        shoot()
    if key == 'escape':
        set_pause(not application.paused)

# ---------------------------------------------------------
# MENUS
# ---------------------------------------------------------
pause_text = Text(text="PAUSED", origin=(0,0), scale=3, enabled=False)
resume_btn = Button(text="Resume", scale=(0.2, 0.05), color=color.gray, enabled=False, y=0.0)
exit_btn = Button(text="Exit", scale=(0.2, 0.05), color=color.red, enabled=False, y=-0.1)

def set_pause(val):
    application.paused = val
    pause_text.enabled = val
    resume_btn.enabled = val
    exit_btn.enabled = val
    player.enabled = not val
    mouse.locked = not val

resume_btn.on_click = lambda: set_pause(False)
exit_btn.on_click = application.quit

# ---------------------------------------------------------
# TRAFFIC & GAME LOGIC
# ---------------------------------------------------------
class Car(Entity):
    def __init__(self, z_pos):
        super().__init__(model='cube', scale=(4.5, 1.5, 2), position=(-75, 1, z_pos), color=color.random_color())
        self.speed = random.uniform(15, 25)
    def update(self):
        if not game_started or is_wasted: return
        self.x += self.speed * time.dt
        if distance(self, player) < 3.5: trigger_wasted()
        if self.x > 80: destroy(self)

def spawn():
    if not is_wasted and game_started:
        Car(z_pos=random.choice([-7, -13]))
        invoke(spawn, delay=random.uniform(1, 3))

def trigger_wasted():
    global is_wasted
    is_wasted = True
    player.enabled = False
    mouse.locked = False
    wasted_text.enabled = True
    respawn_btn.enabled = True
    pistol.enabled = False

def respawn():
    global is_wasted
    is_wasted = False
    wasted_text.enabled = False
    respawn_btn.enabled = False
    player.position = (0, 3, -25)
    player.enabled = True
    pistol.enabled = True
    mouse.locked = True
    invoke(spawn, delay=1)

wasted_text = Text(text="WASTED", origin=(0, 0), scale=5, color=color.red, enabled=False)
respawn_btn = Button(text="Respawn", scale=(0.2, 0.05), color=color.gray, enabled=False, y=-0.1)
respawn_btn.on_click = respawn

def update():
    fps_text.text = f"FPS: {int(1/time.dt)}" if time.dt > 0 else "FPS: 0"

invoke(lambda: globals().update({'game_started': True}), delay=2)
invoke(spawn, delay=2)

app.run()