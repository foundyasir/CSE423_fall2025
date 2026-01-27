
from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import time
# here, window settings

window_width = 600
window_height = 600

# here, setting game state variables
points = 0
flag_gameover = False
flag_gamepause = False
flag_cheatmode = False
last_frame_time = 0.0

# here, setting movement flags for keyboard arrows
flag_move_left = False
flag_move_right = False

# here, setting diamond data
diamond_x = 0.0
diamond_y = 0.0
diamond_size = 12
diamond_speed = 111.0  
diamond_color = (1.0, 1.0, 0.0)

# here, setting basket  data
basket_x = window_width // 2
basket_y = 50
basket_width = 111
basket_height = 15
basket_speed = 199.0
basket_color = (1.0, 1.0, 1.0)


# here, setting buttons of restart, pause/play, exit

button_restart_x = 60
button_restart_y = 550
button_restart_size = 14
button_restart_color = (0.0, 1.0, 1.0)  

button_pause_x = window_width // 2
button_pause_y = 550
button_pause_size = 14
button_pause_color = (1.0, 1.0, 0.0)  

button_exit_x = 540
button_exit_y = 550
button_exit_size = 14
button_exit_color = (1.0, 0.3, 0.3) 



# here,  setting Basic pixel and midpoint line draw of 8 zones

def draw_pixel(x, y):
    # here,Drawing a single pixel using GL_POINTS
    glBegin(GL_POINTS)
    glVertex2i(int(x), int(y))
    glEnd()


def find_zone(x1, y1, x2, y2):
    # here,Finding which of the 8 zones the line (x1,y1) -> (x2,y2) is in
    dx = x2 - x1
    dy = y2 - y1
    adx = abs(dx)
    ady = abs(dy)

    if adx >= ady:  # here, slope between -1 and 1
        if dx >= 0 and dy >= 0:
            return 0
        elif dx < 0 and dy >= 0:
            return 3
        elif dx < 0 and dy < 0:
            return 4
        else:  # here, dx >= 0 and dy < 0
            return 7
    else:  # here, steeper line
        if dx >= 0 and dy >= 0:
            return 1
        elif dx < 0 and dy >= 0:
            return 2
        elif dx < 0 and dy < 0:
            return 5
        else:  # here, dx >= 0 and dy < 0
            return 6


def to_zone0(x, y, zone):
    # here,Converting a point from its own zone to zone 0
    if zone == 0:
        return x, y
    elif zone == 1:
        return y, x
    elif zone == 2:
        return y, -x
    elif zone == 3:
        return -x, y
    elif zone == 4:
        return -x, -y
    elif zone == 5:
        return -y, -x
    elif zone == 6:
        return -y, x
    elif zone == 7:
        return x, -y


def from_zone0(x, y, zone):
    # here,Converting a point from zone 0 back to the original zone
    if zone == 0:
        return x, y
    elif zone == 1:
        return y, x
    elif zone == 2:
        return -y, x
    elif zone == 3:
        return -x, y
    elif zone == 4:
        return -x, -y
    elif zone == 5:
        return -y, -x
    elif zone == 6:
        return y, -x
    elif zone == 7:
        return x, -y


def midpoint_line_algorithm(x1, y1, x2, y2):
    
    zone = find_zone(x1, y1, x2, y2)

    x1z, y1z = to_zone0(x1, y1, zone)
    x2z, y2z = to_zone0(x2, y2, zone)

    dx = x2z - x1z
    dy = y2z - y1z

    d = 2 * dy - dx
    incrE = 2 * dy
    incrNE = 2 * (dy - dx)

    x = x1z
    y = y1z

    while x <= x2z:
        var_x, var_y = from_zone0(x, y, zone)
        draw_pixel(var_x, var_y)

        if d > 0:
            d += incrNE
            y += 1
        else:
            d += incrE

        x += 1



# here,  Shape drawing using midpoint lines

def draw_diamond(cx, cy, size):
    # here,Drawing a diamond  centered at (cx, cy)
    top = (cx, cy + size)
    right = (cx + size, cy)
    bottom = (cx, cy - size)
    left = (cx - size, cy)

    midpoint_line_algorithm(*top, *right)
    midpoint_line_algorithm(*right, *bottom)
    midpoint_line_algorithm(*bottom, *left)
    midpoint_line_algorithm(*left, *top)


def draw_basket(cx, cy, width, height):
    # here,Drawing the basket  at the bottom using 4 lines
    
    left_top = (cx - width // 2, cy)
    right_top = (cx + width // 2, cy)

    left_bottom = (left_top[0] + 10, cy - height)
    right_bottom = (right_top[0] - 10, cy - height)

    midpoint_line_algorithm(*left_top, *right_top)
    midpoint_line_algorithm(*left_top, *left_bottom)
    midpoint_line_algorithm(*right_top, *right_bottom)
    midpoint_line_algorithm(*left_bottom, *right_bottom)


def draw_button_restart():
    # here,it is the Left arrow button for restarting the game
    cx = button_restart_x
    cy = button_restart_y
    size = button_restart_size

    # here, horizontal line
    left = (cx - size, cy)
    right = (cx + size, cy)

    # here, arrow head to the left
    top = (left[0] + 8, cy + 10)
    bottom = (left[0] + 8, cy - 10)

    midpoint_line_algorithm(*left, *right)
    midpoint_line_algorithm(*left, *top)
    midpoint_line_algorithm(*left, *bottom)


def draw_button_exit():
    cx = button_exit_x
    cy = button_exit_y
    size = button_exit_size

    p1 = (cx - size, cy - size)
    p2 = (cx + size, cy + size)
    p3 = (cx - size, cy + size)
    p4 = (cx + size, cy - size)

    midpoint_line_algorithm(*p1, *p2)
    midpoint_line_algorithm(*p3, *p4)


def draw_button_pause():
    # here,Two vertical lines for pause
    cx = button_pause_x
    cy = button_pause_y
    size = button_pause_size
    gap = 9

    top_left = (cx - gap, cy + size)
    bottom_left = (cx - gap, cy - size)

    top_right = (cx + gap, cy + size)
    bottom_right = (cx + gap, cy - size)

    midpoint_line_algorithm(*bottom_left, *top_left)
    midpoint_line_algorithm(*bottom_right, *top_right)


def draw_button_play():
    cx = button_pause_x
    cy = button_pause_y
    size = button_pause_size

    left_top = (cx - size // 2, cy + size)
    left_bottom = (cx - size // 2, cy - size)
    right_point = (cx + size, cy)

    midpoint_line_algorithm(*left_bottom, *right_point)
    midpoint_line_algorithm(*right_point, *left_top)
    midpoint_line_algorithm(*left_top, *left_bottom)




def check_collision(ax, ay, aw, ah, bx, by, bw, bh):
    # here,Axis Aligned Bounding Box collision test.(ax,ay) is bottom-left corner of box A.

    return (
        ax < bx + bw
        and ax + aw > bx
        and ay < by + bh
        and ay + ah > by
    )


def check_hitting():
    # here,Check if current diamond and basket overlap
    dw = dh = diamond_size * 2
    dx_min = diamond_x - diamond_size
    dy_min = diamond_y - diamond_size

    # here, basket box 
    cw = basket_width
    ch = basket_height
    cx_min = basket_x - cw // 2
    cy_min = basket_y - ch

    return check_collision(dx_min, dy_min, dw, dh, cx_min, cy_min, cw, ch)



# here, implementing random diamond logic

def random_diamond():
    # here,Placing a new diamond at the top with random x and bright color
    global diamond_x, diamond_y, diamond_color, diamond_speed

    # here, keeping some margin so it doesn't grow outside the buttons area
    diamond_x = random.randint(80, window_width - 80)
    diamond_y = window_height - 40

    # here, assigning random color (each channel between 0.5 and 1.0)
    r = random.uniform(0.5, 1.0)
    g = random.uniform(0.5, 1.0)
    b = random.uniform(0.5, 1.0)
    diamond_color = (r, g, b)


def reset_game():
    # here,Resetting everything to initial state
    global points, flag_gameover, flag_gamepause, flag_cheatmode
    global basket_x, basket_color, diamond_speed

    points = 0
    flag_gameover = False
    flag_gamepause = False
    flag_cheatmode = False

    basket_x = window_width // 2
    basket_color = (1.0, 1.0, 1.0)

    diamond_speed = 111.0
    random_diamond()

    print("Starting again!")



# here,  Input handling

def press_left_right(key, x, y):
    global flag_move_left, flag_move_right

    if key == GLUT_KEY_LEFT:
        flag_move_left = True
    elif key == GLUT_KEY_RIGHT:
        flag_move_right = True


def release_left_right(key, x, y):
    global flag_move_left, flag_move_right

    if key == GLUT_KEY_LEFT:
        flag_move_left = False
    elif key == GLUT_KEY_RIGHT:
        flag_move_right = False


def type_c(key, x, y):
    global flag_cheatmode
    if key == b'c' or key == b'C':
        flag_cheatmode = not flag_cheatmode
        if flag_cheatmode:
            print("Cheat mode is ON")
        else:
            print("Cheat mode is OFF")


def click_mouse(button, state, mx, my):
    # here,Handling clicks on the three buttons
    global flag_gamepause

    if button != GLUT_LEFT_BUTTON or state != GLUT_DOWN:
        return

    # here, OpenGL's origin is bottom-left but GLUT gives mouse y from top-left
    my = window_height - my

    # here,  Restart button (left arrow) 
    if (button_restart_x - button_restart_size <= mx <= button_restart_x + button_restart_size and
            button_restart_y - button_restart_size <= my <= button_restart_y + button_restart_size):
        reset_game()
        return

    # here,  exit button 
    if (button_exit_x - button_exit_size <= mx <= button_exit_x + button_exit_size and
            button_exit_y - button_exit_size <= my <= button_exit_y + button_exit_size):
        print(" Final points:", points)
        glutLeaveMainLoop()
        return

    # here, Pause / play button
    if (button_pause_x - button_pause_size <= mx <= button_pause_x + button_pause_size and
            button_pause_y - button_pause_size <= my <= button_pause_y + button_pause_size):
        if not flag_gameover:
            flag_gamepause = not flag_gamepause
        return



# here,  Updating logic (called every frame)

def update_game():
    global last_frame_time
    global diamond_y, basket_x, basket_color
    global points, flag_gameover

    # here, computing delta time
    current_time = time.time()
    dt = current_time - last_frame_time
    last_frame_time = current_time

    if flag_gameover or flag_gamepause:
        return

    # here, moving diamond down
    diamond_y -= diamond_speed * dt

    # here, moving basket
    # here, if cheat mode is ON, ignoring manual left/right flags
    if flag_cheatmode:
        # here, moving towards the diamond's x position
        target_x = diamond_x
        direction = 0.0
        if target_x > basket_x:
            direction = 1.0
        elif target_x < basket_x:
            direction = -1.0
        basket_x += direction * basket_speed * dt
    else:
        # here, manual movement
        if flag_move_left:
            basket_x -= basket_speed * dt
        if flag_move_right:
            basket_x += basket_speed * dt

    # here, keeping basket inside screen
    width_half = basket_width // 2
    if basket_x < width_half:
        basket_x = width_half
    if basket_x > window_width - width_half:
        basket_x = window_width - width_half

    # here, checking collision
    if check_hitting():
        points += 1
        print("points:", points)
        random_diamond()
        return

    # here, if the diamond went below the screen
    if diamond_y + diamond_size < 0:
        flag_gameover = True
        basket_color = (1.0, 0.0, 0.0)  # here, red
        print("Game is Over! points:", points)



# here,  Rendering

def draw_scene():
    glClear(GL_COLOR_BUFFER_BIT)

    # here, basket info
    glColor3f(*basket_color)
    draw_basket(basket_x, basket_y, basket_width, basket_height)

    # here, diamond info
    if not flag_gameover:
        glColor3f(*diamond_color)
        draw_diamond(diamond_x, int(diamond_y), diamond_size)

    # here, restart button (left arrow)
    glColor3f(*button_restart_color)
    draw_button_restart()

    # here, exit button
    glColor3f(*button_exit_color)
    draw_button_exit()

    # here, pause / play button, it depends on state
    glColor3f(*button_pause_color)
    if flag_gamepause and not flag_gameover:
        draw_button_play()
    else:
        draw_button_pause()

    glutSwapBuffers()


def idle_func():
    update_game()
    glutPostRedisplay()



# here,  OpenGL & GLUT setup

def init_gl():
    glClearColor(0.0, 0.0, 0.0, 1.0)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(0, window_width, 0, window_height)


def main():
    global last_frame_time
    
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
    glutInitWindowSize(window_width, window_height)
    glutCreateWindow(b"Catch the Diamonds!")

    init_gl()
    reset_game()

    last_frame_time = time.time()

    glutDisplayFunc(draw_scene)
    glutIdleFunc(idle_func)
    glutSpecialFunc(press_left_right)
    glutSpecialUpFunc(release_left_right)
    glutKeyboardFunc(type_c)
    glutMouseFunc(click_mouse)

    glutMainLoop()


if __name__ == "__main__":
    main()
