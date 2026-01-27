from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *

import random
import math

import time
try:
    DEFAULT_FONT = GLUT_BITMAP_HELVETICA_18
except NameError:
    DEFAULT_FONT = GLUT_BITMAP_8_BY_13



window_width = 1000
window_height = 800

GRACE_MAX = 120   
TARGET_FPS = 60
MIN_FRAME_TIME = 1.0 / TARGET_FPS
last_frame_time = 0.0
remaining_grace_frames = GRACE_MAX
# FPS camera controls (arrow keys in first-person)
firstperson_yaw = 0.0         # left/right look offset
firstperson_height = 120.0    # camera height in first-person
#  First-Person Camera Tuning 
firstperson_EYE_FORWARD = 25.0        # move camera forward (in front of head)
firstperson_LOOK_DISTANCE = 400.0     # how far camera looks
#  FPS gun placement 
firstperson_GUN_FORWARD = 60.0        # gun in front of camera
firstperson_GUN_DOWN = 35.0           # gun lower so it appears at bottom
firstperson_GUN_RIGHT = 18.0          # little to right side

GRID_LENGTH = 600
TILE_SIZE = 60
WALL_HEIGHT = 200
WALL_THICKNESS = 20

fovY = 120

# Game State

player_x = 0.0
player_y = 0.0
player_z = 0.0

gun_angle = 0.0
MOVE_SPEED = 10.0
ROTATE_SPEED = 6.0

cheat_aiming = 6.0  # degrees (how accurate the auto-aim must be)
LIFE_MAX = 5
player_life = LIFE_MAX
game_score = 0
bullets_missed = 0
GAME_OVER_MISS = 10
game_over = False
# Modes
cheat_mode = False
cheat_vision = False
first_person = False
# Bullets
bullets = []
BULLET_SPEED = 25.0
BULLET_SIZE = 12.0
bullet_cooldown = 0
# Enemies
ENEMY_COUNT = 5
enemies = []
ENEMY_SPEED = 0.3
ENEMY_BASE_RADIUS = 25.0
enemy_pulse = 1.0
enemy_pulse_dir = 1

# Camera State (Third Person)

camera_theta = 45.0
camera_radius = 900.0
camera_height = 500.0
camera_pos = (0.0, camera_radius, camera_height)


# Helpers func

def clamp(v, lo, hi):
    if v < lo:
        return lo
    if v > hi:
        return hi
    return v

def angle_to_dir(angle_deg):
    rad = math.radians(angle_deg)
    dx = math.sin(rad)
    dy = math.cos(rad)
    return dx, dy

def normalize_angle_diff(a):
    while a > 180:
        a -= 360
    while a < -180:
        a += 360
    return a

def random_enemy_position():
    while True:
        x = random.uniform(-GRID_LENGTH + 100, GRID_LENGTH - 100)
        y = random.uniform(-GRID_LENGTH + 100, GRID_LENGTH - 100)
        if math.hypot(x - player_x, y - player_y) > 400:
            return x, y


def reset_game():
    global player_x, player_y, gun_angle
    global player_life, game_score, bullets_missed, game_over
    global bullets, enemies
    global cheat_mode, cheat_vision, first_person
    global bullet_cooldown
    global enemy_pulse, enemy_pulse_dir
    global remaining_grace_frames, firstperson_yaw, firstperson_height
    global last_frame_time

    player_x = 0.0
    player_y = 0.0
    gun_angle = 0.0

    player_life = LIFE_MAX
    game_score = 0
    bullets_missed = 0
    game_over = False

    cheat_mode = False
    cheat_vision = False
    first_person = False

    bullet_cooldown = 0
    bullets = []

    enemies = []
    for _ in range(ENEMY_COUNT):
        ex, ey = random_enemy_position()
        enemies.append({"x": ex, "y": ey})

    enemy_pulse = 1.0
    enemy_pulse_dir = 1

    # important resets
    remaining_grace_frames = GRACE_MAX
    firstperson_yaw = 0.0
    firstperson_height = 120.0
    last_frame_time = time.perf_counter()

def draw_text(x, y, text, font=None):
    if font is None:
        font = DEFAULT_FONT

    glColor3f(1, 1, 1)

    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, window_width, 0, window_height)

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


# Drawing Functions# 
def draw_grid_floor():
    start = -GRID_LENGTH
    end = GRID_LENGTH

    glBegin(GL_QUADS)
    y = start
    row = 0
    while y < end:
        x = start
        col = 0
        while x < end:
            if (row + col) % 2 == 0:
                glColor3f(1.0, 1.0, 1.0)
            else:
                glColor3f(0.7, 0.5, 0.95)

            glVertex3f(x, y, 0)
            glVertex3f(x + TILE_SIZE, y, 0)
            glVertex3f(x + TILE_SIZE, y + TILE_SIZE, 0)
            glVertex3f(x, y + TILE_SIZE, 0)

            x += TILE_SIZE
            col += 1

        y += TILE_SIZE
        row += 1
    glEnd()

def draw_cuboid(center_x, center_y, center_z, size_x, size_y, size_z, r, g, b):
    glPushMatrix()
    glColor3f(r, g, b)
    glTranslatef(center_x, center_y, center_z)
    glScalef(size_x / 10.0, size_y / 10.0, size_z / 10.0)
    glutSolidCube(10)
    glPopMatrix()

def draw_boundary_walls():
    h = WALL_HEIGHT
    t = WALL_THICKNESS
    L = GRID_LENGTH

    draw_cuboid(-L - t/2, 0, h/2, t, 2*L + 2*t, h, 0.0, 0.0, 1.0)
    draw_cuboid(L + t/2, 0, h/2, t, 2*L + 2*t, h, 0.0, 1.0, 0.0)
    draw_cuboid(0, -L - t/2, h/2, 2*L + 2*t, t, h, 0.0, 1.0, 1.0)
    draw_cuboid(0, L + t/2, h/2, 2*L + 2*t, t, h, 0.4, 0.6, 1.0)

def draw_player():
    glPushMatrix()
    glTranslatef(player_x, player_y, 0)

    if game_over:
        glRotatef(90, 1, 0, 0)
    else:
        glRotatef(gun_angle, 0, 0, 1)

    glPushMatrix()
    glTranslatef(0, 0, 55)
    glScalef(4.5, 2.8, 6.0)
    glColor3f(0.3, 0.55, 0.25)
    glutSolidCube(10)
    glPopMatrix()

    glPushMatrix()
    glColor3f(0.95, 0.85, 0.7)
    glTranslatef(0, 0, 110)
    gluSphere(gluNewQuadric(), 18, 10, 10)
    glPopMatrix()

    draw_cuboid(-12, 0, 25, 18, 18, 50, 0.0, 0.0, 1.0)
    draw_cuboid(12, 0, 25, 18, 18, 50, 0.0, 0.0, 1.0)

    glPushMatrix()
    glColor3f(0.95, 0.85, 0.7)
    glTranslatef(-28, 18, 78)
    glRotatef(-90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), 5, 5, 30, 10, 10)
    glPopMatrix()

    glPushMatrix()
    glColor3f(0.95, 0.85, 0.7)
    glTranslatef(28, 18, 78)
    glRotatef(-90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), 5, 5, 30, 10, 10)
    glPopMatrix()

    draw_cuboid(0, 35, 78, 20, 45, 15, 0.2, 0.2, 0.2)

    glPushMatrix()
    glColor3f(0.1, 0.1, 0.1)
    glTranslatef(0, 60, 78)
    glRotatef(-90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), 4, 4, 70, 10, 10)
    glPopMatrix()

    glPopMatrix()

def draw_enemy(enemy):
    glPushMatrix()
    glTranslatef(enemy["x"], enemy["y"], 25)

    glScalef(enemy_pulse, enemy_pulse, enemy_pulse)

    glColor3f(1.0, 0.0, 0.0)
    gluSphere(gluNewQuadric(), ENEMY_BASE_RADIUS, 10, 10)

    glTranslatef(0, 0, ENEMY_BASE_RADIUS * 0.6)
    glColor3f(0.0, 0.0, 0.0)
    gluSphere(gluNewQuadric(), ENEMY_BASE_RADIUS * 0.45, 10, 10)

    glPopMatrix()

def draw_bullet(b):
    glPushMatrix()
    glColor3f(1.0, 1.0, 0.0)
    glTranslatef(b["x"], b["y"], 30)
    glutSolidCube(BULLET_SIZE)
    glPopMatrix()


# FPS gun/hands + crosshair# 
def draw_firstperson_gun_hands():
    #  used view angle (gun + firstperson_yaw) so the gun matches camera
    view_angle = gun_angle + firstperson_yaw
    dx, dy = angle_to_dir(view_angle)

    eye_x = player_x + dx * firstperson_EYE_FORWARD
    eye_y = player_y + dy * firstperson_EYE_FORWARD
    eye_z = firstperson_height

    rx = dy
    ry = -dx

    gun_x = eye_x + dx * firstperson_GUN_FORWARD + rx * firstperson_GUN_RIGHT
    gun_y = eye_y + dy * firstperson_GUN_FORWARD + ry * firstperson_GUN_RIGHT
    gun_z = eye_z - firstperson_GUN_DOWN

    glPushMatrix()
    glTranslatef(gun_x, gun_y, gun_z)
    glRotatef(view_angle, 0, 0, 1)

    draw_cuboid(-18, 20, -5, 22, 18, 18, 0.95, 0.85, 0.7)
    draw_cuboid(18, 20, -5, 22, 18, 18, 0.95, 0.85, 0.7)

    draw_cuboid(0, 35, 0, 22, 55, 18, 0.2, 0.2, 0.2)

    glPushMatrix()
    glColor3f(0.1, 0.1, 0.1)
    glTranslatef(0, 70, 0)
    glRotatef(-90, 1, 0, 0)
    gluCylinder(gluNewQuadric(), 4, 4, 70, 10, 10)
    glPopMatrix()

    glPopMatrix()


def draw_firstperson_gun_overlay():

    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, window_width, 0, window_height)

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    cx = window_width / 2.0
    cy = window_height / 2.0

    # Putting the gun lower than the crosshair (typical FPS look)
    glTranslatef(cx, cy - 140.0, 0)

    def quad(x1, y1, x2, y2):
        #  rectangle with GL_QUADS
        glVertex3f(x1, y1, 0)
        glVertex3f(x2, y1, 0)
        glVertex3f(x2, y2, 0)
        glVertex3f(x1, y2, 0)

    
    # Hands (skin color)
    
    glColor3f(0.95, 0.85, 0.7)
    glBegin(GL_QUADS)
    quad(-70, -40, -20, 20)   # left hand
    quad(20, -40, 70, 20)     # right hand
    glEnd()

    
    # Gun 
    
    glColor3f(0.2, 0.2, 0.2)
    glBegin(GL_QUADS)
    quad(-35, 10, 35, 90)     # gun body
    quad(-18, 90, 18, 120)    # top piece
    glEnd()

    # Barrel (aligned with center)
    glColor3f(0.1, 0.1, 0.1)
    glBegin(GL_QUADS)
    quad(-8, 120, 8, 175)
    glEnd()

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


def draw_crosshair():

    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, window_width, 0, window_height)

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    glColor3f(1, 1, 1)

    cx = window_width / 2.0
    cy = window_height / 2.0

    size = 12.0     # length of each arm
    thick = 2.0     # thickness (a small rectangle)

    # We draw two thin rectangles (horizontal + vertical) using GL_QUADS.
    glBegin(GL_QUADS)

    # horizontal bar
    glVertex3f(cx - size, cy - thick, 0)
    glVertex3f(cx + size, cy - thick, 0)
    glVertex3f(cx + size, cy + thick, 0)
    glVertex3f(cx - size, cy + thick, 0)

    # vertical bar
    glVertex3f(cx - thick, cy - size, 0)
    glVertex3f(cx + thick, cy - size, 0)
    glVertex3f(cx + thick, cy + size, 0)
    glVertex3f(cx - thick, cy + size, 0)

    glEnd()

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


# Input Listeners# 
def keyboardListener(key, x, y):
    global player_x, player_y, gun_angle
    global cheat_mode, cheat_vision, game_over

    if key == b'r':
        reset_game()
        return

    if game_over:
        return

    if key == b'w':
        dx, dy = angle_to_dir(gun_angle)
        player_x += dx * MOVE_SPEED
        player_y += dy * MOVE_SPEED

    if key == b's':
        dx, dy = angle_to_dir(gun_angle)
        player_x -= dx * MOVE_SPEED
        player_y -= dy * MOVE_SPEED

    margin = 60
    player_x = clamp(player_x, -GRID_LENGTH + margin, GRID_LENGTH - margin)
    player_y = clamp(player_y, -GRID_LENGTH + margin, GRID_LENGTH - margin)

    if key == b'a':
        gun_angle += ROTATE_SPEED
    if key == b'd':
        gun_angle -= ROTATE_SPEED

    gun_angle %= 360

    if key == b'c':
        cheat_mode = not cheat_mode

    if key == b'v':
        cheat_vision = not cheat_vision

def specialKeyListener(key, x, y):
    global camera_theta, camera_height, camera_pos
    global firstperson_yaw, firstperson_height

    if first_person:
        if key == GLUT_KEY_LEFT:
            firstperson_yaw -= 3.0
        if key == GLUT_KEY_RIGHT:
            firstperson_yaw += 3.0
        if key == GLUT_KEY_UP:
            firstperson_height += 10.0
        if key == GLUT_KEY_DOWN:
            firstperson_height -= 10.0

        firstperson_height = clamp(firstperson_height, 60.0, 250.0)
        return

    if key == GLUT_KEY_LEFT:
        camera_theta -= 2.0
    if key == GLUT_KEY_RIGHT:
        camera_theta += 2.0
    if key == GLUT_KEY_UP:
        camera_height += 15.0
    if key == GLUT_KEY_DOWN:
        camera_height -= 15.0

    camera_height = clamp(camera_height, 150.0, 1000.0)

    rad = math.radians(camera_theta)
    cx = camera_radius * math.cos(rad)
    cy = camera_radius * math.sin(rad)
    camera_pos = (cx, cy, camera_height)

def mouseListener(button, state, x, y):
    global first_person
    if state != GLUT_DOWN:
        return

    if button == GLUT_LEFT_BUTTON:
        fire_bullet()

    if button == GLUT_RIGHT_BUTTON:
        first_person = not first_person


# Game Actions# 
def fire_bullet(target_index=None):
    global bullets, bullet_cooldown

    if game_over:
        return
    if bullet_cooldown > 0:
        return

    #  in first-person, used view_angle so bullets match crosshair
    if first_person:
        shoot_angle = gun_angle + firstperson_yaw
    else:
        shoot_angle = gun_angle

    dx, dy = angle_to_dir(shoot_angle)
    # In first-person, start from the camera/eye area (so it lines up with crosshair)
    if first_person:
        eye_x = player_x + dx * firstperson_EYE_FORWARD
        eye_y = player_y + dy * firstperson_EYE_FORWARD
        start_x = eye_x + dx * 70
        start_y = eye_y + dy * 70
    else:
        start_x = player_x + dx * 80
        start_y = player_y + dy * 80

    bullets.append({
        "x": start_x,
        "y": start_y,
        "angle": shoot_angle,
        "target": target_index
    })

    bullet_cooldown = 6


# Camera Setup# 
def setupCamera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fovY, 1.25, 0.1, 1500)

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    if first_person:
        # view angle = gun_angle + firstperson_yaw (arrow keys change firstperson_yaw)
        view_angle = gun_angle + firstperson_yaw
        dx, dy = angle_to_dir(view_angle)

        eye_x = player_x + dx * firstperson_EYE_FORWARD
        eye_y = player_y + dy * firstperson_EYE_FORWARD
        eye_z = firstperson_height

        # cheat vision: fixed forward (+Y) but still allow firstperson_yaw
        if cheat_mode and (not cheat_vision):
            fixed_dx, fixed_dy = angle_to_dir(firstperson_yaw)  # forward with yaw only
            center_x = eye_x + fixed_dx * firstperson_LOOK_DISTANCE
            center_y = eye_y + fixed_dy * firstperson_LOOK_DISTANCE
            center_z = eye_z - 20
        else:
            center_x = eye_x + dx * firstperson_LOOK_DISTANCE
            center_y = eye_y + dy * firstperson_LOOK_DISTANCE
            center_z = eye_z - 20

        gluLookAt(eye_x, eye_y, eye_z,
                  center_x, center_y, center_z,
                  0, 0, 1)
    else:
        x, y, z = camera_pos
        gluLookAt(x, y, z, player_x, player_y, 60, 0, 0, 1)


# Game Update Loop# 
def update_enemy_pulse():
    global enemy_pulse, enemy_pulse_dir

    if enemy_pulse_dir == 1:
        enemy_pulse += 0.01
        if enemy_pulse > 1.3:
            enemy_pulse_dir = -1
    else:
        enemy_pulse -= 0.01
        if enemy_pulse < 0.7:
            enemy_pulse_dir = 1

def update_enemies():
    global player_life, remaining_grace_frames

    # Grace time: enemies don't move at the start
    if remaining_grace_frames > 0:
        remaining_grace_frames -= 1
        return

    for enemy in enemies:
        dx = player_x - enemy["x"]
        dy = player_y - enemy["y"]
        dist = math.hypot(dx, dy)

        if dist > 0:
            enemy["x"] += (dx / dist) * ENEMY_SPEED
            enemy["y"] += (dy / dist) * ENEMY_SPEED

        if dist < 55:
            player_life -= 1
            enemy["x"], enemy["y"] = random_enemy_position()

def update_bullets():
    global bullets, bullets_missed, game_score

    new_bullets = []
    for b in bullets:
        # CHEAT BULLET 
        if b.get("target") is not None:
            ti = b["target"]
            if ti < 0 or ti >= len(enemies):
                continue

            tx = enemies[ti]["x"]
            ty = enemies[ti]["y"]
            dx = tx - b["x"]
            dy = ty - b["y"]
            dist = math.hypot(dx, dy)

            if dist > 0:
                b["x"] += (dx / dist) * BULLET_SPEED
                b["y"] += (dy / dist) * BULLET_SPEED

            if dist < ENEMY_BASE_RADIUS * 1.2:
                game_score += 1
                enemies[ti]["x"], enemies[ti]["y"] = random_enemy_position()
                continue

            new_bullets.append(b)
            continue

        # NORMAL BULLET
        dx, dy = angle_to_dir(b["angle"])
        b["x"] += dx * BULLET_SPEED
        b["y"] += dy * BULLET_SPEED

        out = (    
            b["x"] < -GRID_LENGTH or b["x"] > GRID_LENGTH or
            b["y"] < -GRID_LENGTH or b["y"] > GRID_LENGTH
        )
        if out:
            bullets_missed += 1
            continue

        hit = False
        for enemy in enemies:
            dist = math.hypot(b["x"] - enemy["x"], b["y"] - enemy["y"])
            if dist < ENEMY_BASE_RADIUS * 1.2:
                game_score += 1
                enemy["x"], enemy["y"] = random_enemy_position()
                hit = True
                break

        if not hit:
            new_bullets.append(b)

    bullets = new_bullets

def update_cheat_mode():
    global gun_angle

    if not cheat_mode:
        return

    # rotate continuously (full 360 over time)
    step = 1.2 if cheat_vision else 3.0
    gun_angle = (gun_angle + step) % 360

    # only fire when cooldown is ready
    if bullet_cooldown > 0:
        return

    # Finding an enemy that is actually in the gun's line-of-sight.
    # We pick the enemy with the smallest angle difference from the gun direction.
    best_i = None
    best_diff = 999999

    for i, e in enumerate(enemies):
        vx = e["x"] - player_x
        vy = e["y"] - player_y

        # Convert vector ; angle where 0 degrees means +Y
        ang = math.degrees(math.atan2(vx, vy))
        diff = abs(normalize_angle_diff(ang - gun_angle))

        if diff < best_diff:
            best_diff = diff
            best_i = i

    # Fire ONLY if the enemy is within a small aiming cone (line-of-sight).
    # Bullet is a cheat bullet (homing) so it will not count as "miss".
    if best_i is not None and best_diff <= cheat_aiming:
        fire_bullet(best_i)

def check_game_over():
    global game_over
    if player_life <= 0:
        game_over = True
    if bullets_missed >= GAME_OVER_MISS:
        game_over = True

def idle():
    global bullet_cooldown, last_frame_time

    # Simple FPS limiter (keeps movement speed stable even if idle() runs super fast)
    now = time.perf_counter()
    if last_frame_time == 0.0:
        last_frame_time = now

    if (now - last_frame_time) < MIN_FRAME_TIME:
        glutPostRedisplay()
        return

    last_frame_time = now

    if bullet_cooldown > 0:
        bullet_cooldown -= 1

    if not game_over:
        update_enemy_pulse()
        update_cheat_mode()
        update_enemies()
        update_bullets()
        check_game_over()

    glutPostRedisplay()

def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, window_width, window_height)

    setupCamera()

    draw_grid_floor()
    draw_boundary_walls()

    for enemy in enemies:
        draw_enemy(enemy)

    for b in bullets:
        draw_bullet(b)

    if not first_person:
        draw_player()
    else:
        draw_firstperson_gun_overlay()
        draw_crosshair()

    draw_text(10, 770, f"Player Life Remaining: {player_life}")
    draw_text(10, 745, f"Game Score: {game_score}")
    draw_text(10, 720, f"Player Bullet Missed: {bullets_missed}")

    if game_over:
        draw_text(400, 770, "GAME OVER")
        draw_text(350, 745, "Press R to Restart")

    glutSwapBuffers()


# Main# 
def main():
    reset_game()

    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(window_width, window_height)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"Bullet Frenzy - Assignment 3")

    # IMPORTANT OpenGL settings
    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)

    glutMainLoop()

if __name__ == "__main__":
    main()
