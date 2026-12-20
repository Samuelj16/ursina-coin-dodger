import random
from ursina import *
from macos_fix import install_macos_shaders, fix_macos_window

install_macos_shaders()

# Create the game window and 3D engine
app = Ursina(borderless=False, fullscreen=False)
fix_macos_window()

# Ground plane (our road): wide on X, long on Z
ground = Entity(
    model='plane',
    scale=(10, 1, 40),
    color=color.gray,
)

# Player cube sitting right on top of the ground
player = Entity(
    model='cube',
    color=color.azure,
    position=(0, 0.5, -6),
    collider='box',
)
# Translucent cyan shield bubble wrapped around the player (hidden until active)
shield_bubble = Entity(parent=player, model='sphere', scale=1.9, color=color.rgba(0, 1, 1, 0.35), enabled=False)

# How fast the player moves left and right (units per second)
player_speed = 7
# Invisible guardrails (road width is 10, so edges are at -5 and +5)
road_limit = 4.2
# How fast coins and obstacles travel toward the player
base_item_speed = 9
item_speed = base_item_speed
# Jump and gravity settings
ground_y = 0.5
y_velocity = 0
jump_strength = 10
gravity = 22


def reset_item(item):
    # Move a coin to a random lane and random distance ahead on the road
    item.x = random.uniform(-road_limit, road_limit)
    item.z = random.uniform(16, 28)


# Dictionary of obstacle presets: name -> settings for that obstacle type
OBSTACLE_TYPES = {
    'pillar': {'color': color.red, 'scale': (1.1, 4.0, 1.1), 'y': 2.0, 'centered': False},
    'bar': {'color': color.orange, 'scale': (9.5, 0.8, 0.8), 'y': 0.4, 'centered': True},
    'cube': {'color': color.magenta, 'scale': (2.0, 2.0, 2.0), 'y': 1.0, 'centered': False},
}


def reset_obstacle(obstacle):
    # Pick a random obstacle name, then look up its settings in OBSTACLE_TYPES
    kind = random.choice(list(OBSTACLE_TYPES.keys()))
    preset = OBSTACLE_TYPES[kind]
    obstacle.color = preset['color']
    obstacle.scale = preset['scale']
    obstacle.y = preset['y']
    if preset['centered']:
        obstacle.x = 0
    else:
        obstacle.x = random.uniform(-road_limit, road_limit)
    obstacle.z = random.uniform(16, 30)


def reset_shield():
    # Spawn the cyan Shield power-up farther back so it feels like a rare bonus
    shield_pickup.x = random.uniform(-road_limit, road_limit)
    shield_pickup.z = random.uniform(35, 55)


# Spawn 4 golden coins and store them in a list
coins = []
for i in range(4):
    coin = Entity(model='sphere', color=color.gold, y=0.5, scale=(0.8, 0.8, 0.25), collider='box')
    reset_item(coin)
    coins.append(coin)

# Spawn 3 obstacles (each becomes a tall pillar, low bar, or big cube)
obstacles = []
for i in range(3):
    obstacle = Entity(model='cube', collider='box')
    reset_obstacle(obstacle)
    obstacles.append(obstacle)

# Spawn 1 glowing cyan Shield power-up pickup
shield_pickup = Entity(model='sphere', color=color.cyan, y=0.6, scale=0.85, collider='box')
reset_shield()

# Place the camera behind and above the player, tilted down
camera.position = (0, 6, -16)
camera.rotation_x = 18

# Game state variables: track score, high score, remaining lives, and game end
score = 0
high_score = 0
try:
    with open('highscore.txt', 'r') as file:
        high_score = int(file.read().strip())
except (FileNotFoundError, ValueError):
    # First run or empty/corrupted file: start safely at 0
    pass
lives = 3
game_over = False
# Shield countdown timer (0 means no active shield)
shield_duration = 5.0
shield_timer = 0.0

# On-screen UI text (top-left HUD and centered Game Over banner)
hud_text = Text(text='', position=(-0.76, 0.45), scale=1.5)
status_text = Text(text='', origin=(0, 0), scale=2, color=color.yellow)


def update_hud():
    hud_text.text = f'Score: {score}   Best: {high_score}   Lives: {lives}'
    if shield_timer > 0:
        hud_text.text += f'   Shield: {shield_timer:.1f}s'


update_hud()


def update():
    global score, high_score, lives, game_over, y_velocity, item_speed, shield_timer
    if game_over:
        return

    # Count down the active shield timer every frame
    if shield_timer > 0:
        shield_timer -= time.dt
        if shield_timer <= 0:
            shield_timer = 0
            shield_bubble.enabled = False
        update_hud()

    # Check both A/D and Left/Right arrow keys (1 if held, 0 if not)
    move_right = max(held_keys['d'], held_keys['right arrow'])
    move_left = max(held_keys['a'], held_keys['left arrow'])
    direction = move_right - move_left

    # Slide the player smoothly left or right
    player.x += direction * player_speed * time.dt

    # Guardrails: keep the player inside the road edges
    if player.x < -road_limit:
        player.x = -road_limit
    elif player.x > road_limit:
        player.x = road_limit

    # Update every coin in our coins list
    for coin in coins:
        coin.z -= item_speed * time.dt
        coin.rotation_y += 120 * time.dt
        if player.intersects(coin).hit:
            score += 1
            if score > high_score:
                high_score = score
                with open('highscore.txt', 'w') as file:
                    file.write(str(high_score))
            item_speed += 0.3
            update_hud()
            player.blink(color.gold, duration=0.2)
            reset_item(coin)
        elif coin.z < -10:
            reset_item(coin)

    # Update every obstacle in our obstacles list
    for obstacle in obstacles:
        obstacle.z -= item_speed * time.dt
        if player.intersects(obstacle).hit:
            if shield_timer > 0:
                # Shield absorbs the hit and breaks instead of costing a life
                shield_timer = 0
                shield_bubble.enabled = False
                player.blink(color.cyan, duration=0.3)
            else:
                lives -= 1
                player.blink(color.red, duration=0.3)
                if lives <= 0:
                    game_over = True
                    status_text.text = 'Game Over! Press R to Restart'
            update_hud()
            reset_obstacle(obstacle)
        elif obstacle.z < -10:
            reset_obstacle(obstacle)

    # Move the cyan Shield power-up toward the player
    shield_pickup.z -= item_speed * time.dt
    if player.intersects(shield_pickup).hit:
        shield_timer = shield_duration
        shield_bubble.enabled = True
        update_hud()
        reset_shield()
    elif shield_pickup.z < -10:
        reset_shield()

    # Apply gravity and move the player vertically
    y_velocity -= gravity * time.dt
    player.y += y_velocity * time.dt

    # Land cleanly back on the road instead of falling through it
    if player.y <= ground_y:
        player.y = ground_y
        y_velocity = 0

    # Gentle spin so you can see update() running every frame
    player.rotation_y += 45 * time.dt


def input(key):
    # Runs once whenever a key is pressed (great for jumping and restarting)
    global score, lives, game_over, y_velocity, item_speed, shield_timer
    if key == 'space' and not game_over and player.y == ground_y:
        y_velocity = jump_strength
    if key == 'r' and game_over:
        score = 0
        lives = 3
        game_over = False
        item_speed = base_item_speed
        shield_timer = 0
        shield_bubble.enabled = False
        player.x = 0
        player.y = ground_y
        y_velocity = 0
        update_hud()
        status_text.text = ''
        for coin in coins:
            reset_item(coin)
        for obstacle in obstacles:
            reset_obstacle(obstacle)
        reset_shield()


# Keep the game window open and running
app.run()
