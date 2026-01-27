#task2
from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import random
import math

dots = []                
speedmeter = 2.5
width, height = 500, 500
freeze = False

bgshapes = []
bgpos = (0, 0)
blockscolor = (0, 0, 0)
scale = 3000
trianglevisibleflag = False

def addingtriangle(pos, blockscolor, scale):
    x, y = pos
    size = scale
    # given: formula of two triangles to make a big square
    bgshapes.append([(x, y), (x + size, y), (x, y + size)])
    bgshapes.append([(x + size, y), (x + size, y + size), (x, y + size)])

addingtriangle(bgpos, blockscolor, scale)

class movingdots:
    def __init__(self, x, y, speedmeter):
        angle_degree = random.choice([45, 135, 225, 315])
        ang = math.radians(angle_degree)
        self.direction = [math.cos(ang), math.sin(ang)]
        self.pos = [float(x), float(y)]
        self.speedmeter = float(speedmeter)
        self.color = (random.random(), random.random(), random.random())
        self.size = 5

    def updatingposition(self):
        # given: bounce on edges
        if self.pos[0] <= 0 or self.pos[0] >= width:
            self.direction[0] *= -1
            self.pos[0] = max(0, min(self.pos[0], width))
        if self.pos[1] <= 0 or self.pos[1] >= height:
            self.direction[1] *= -1
            self.pos[1] = max(0, min(self.pos[1], height))

        # given: moved using global speedmeter variable 
        self.pos[0] += self.direction[0] * speedmeter
        self.pos[1] += self.direction[1] * speedmeter

    def drawing(self):
        glColor3f(*self.color)
        glPointSize(self.size)
        glBegin(GL_POINTS)
        glVertex2f(self.pos[0], self.pos[1])
        glEnd()

def displayview(w, h):
    global width, height
    width, height = int(w), int(h)

    glViewport(0, 0, width, height)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()

    if width > height:
        aspect = width / float(height)
        glOrtho(0, 500 * aspect, 0, 500, -1, 1)
        width, height = int(500 * aspect), 500
    else:
        aspect = height / float(width if width != 0 else 1)
        glOrtho(0, 500, 0, 500 * aspect, -1, 1)
        width, height = 500, int(500 * aspect)

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

def mousefunc(button, whichstate, x, y):
    global trianglevisibleflag
    if freeze:
        return

    if button == GLUT_LEFT_BUTTON and whichstate == GLUT_DOWN:
        gx = x
        gy = height - y
        dots.append(movingdots(gx, gy, speedmeter))  

    elif button == GLUT_RIGHT_BUTTON and whichstate == GLUT_DOWN:
        trianglevisibleflag = not trianglevisibleflag
        glutPostRedisplay()

def keyboardfunc(key, x, y):
    global speedmeter
    if freeze:
        return
    if key == GLUT_KEY_UP:
        speedmeter += 0.5
    elif key == GLUT_KEY_DOWN:
        speedmeter = max(0.5, speedmeter - 0.5)

def keyboard(key, x, y):
    global freeze
    if key == b' ':
        freeze = not freeze
        glutPostRedisplay()

def drawingbackground():
    glColor3f(*blockscolor)
    for tri in bgshapes:
        glBegin(GL_TRIANGLES)
        for v in tri:
            glVertex2f(v[0], v[1])
        glEnd()

def showingscreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()

    for dot in dots:              
        if not freeze:
            dot.updatingposition()
        dot.drawing()

    if trianglevisibleflag:
        drawingbackground()

    glutSwapBuffers()

# given: ---- GLUT wiring ----
glutInit()
glutInitDisplayMode(GLUT_RGBA | GLUT_DOUBLE | GLUT_DEPTH)
glutInitWindowSize(500, 500)
glutInitWindowPosition(100, 100)
glutCreateWindow(b"Task 2")

glutDisplayFunc(showingscreen)
glutIdleFunc(showingscreen)
glutMouseFunc(mousefunc)
glutReshapeFunc(displayview)
glutSpecialFunc(keyboardfunc)   # given: UP/DOWN arrows
glutKeyboardFunc(keyboard)      # given: spacebar

glClearColor(0.0, 0.0, 0.0, 1.0)
glutMainLoop()