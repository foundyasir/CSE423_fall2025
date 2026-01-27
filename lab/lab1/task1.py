#task1
from OpenGL.GL import *
from OpenGL.GLUT import *
import random
width, height = 800, 500
currentwidth, currentheight = width, height  

def making2d(w, h):
    if h <= 0: h = 1
    glViewport(0, 0, w, h)
    glMatrixMode(GL_PROJECTION); glLoadIdentity()
    glOrtho(0.0, float(w), 0.0, float(h), 0.0, 1.0) 
    glMatrixMode(GL_MODELVIEW); glLoadIdentity()

# here: -------- task state --------
colorbggray = 0.20   # given:  0..1 (night..day)
colorbgstep = 0.05
tilt = 0.6       # given: sideways drift per frame (px)
fall = 5.0       # given:  downward fall per frame (px)
countdrop = 150
drops = []       # given: [ [x,y], ... ]

def makingdrops(w, h):
    drops[:] = []
    for i in range(countdrop):
        drops.append([random.uniform(0, w), random.uniform(0, h)])

# : -------- draw helpers --------
def drawing():
    # given:  a full-window rectangle as two triangles
    glColor3f(colorbggray, colorbggray, colorbggray)
    glBegin(GL_TRIANGLES)
    # given: tri 1
    glVertex2f(0.0, 0.0)
    glVertex2f(currentwidth, 0.0)
    glVertex2f(0.0, currentheight)
    # given: tri 2
    glVertex2f(currentwidth, 0.0)
    glVertex2f(currentwidth, currentheight)
    glVertex2f(0.0, currentheight)
    glEnd()

def drawinghouse():
    # given: body 
    glColor3f(0.85, 0.80, 0.65)
    glBegin(GL_TRIANGLES)
    glVertex2f(220, 170); glVertex2f(380, 170); glVertex2f(220, 260)
    glVertex2f(220, 260); glVertex2f(380, 170); glVertex2f(380, 260)
    glEnd()
    # given: roof
    glColor3f(0.70, 0.30, 0.20)
    glBegin(GL_TRIANGLES)
    glVertex2f(210, 260); glVertex2f(390, 260); glVertex2f(300, 330)
    glEnd()
    # given: door + windows (lines)
    glColor3f(0.20, 0.15, 0.12)
    glLineWidth(2)
    glBegin(GL_LINES)
    # given: door
    glVertex2f(290, 170); glVertex2f(290, 220)
    glVertex2f(310, 170); glVertex2f(310, 220)
    glVertex2f(290, 220); glVertex2f(310, 220)
    glVertex2f(306, 195); glVertex2f(307, 195)  # given: knob
    # given: left window box + cross
    glVertex2f(235, 205); glVertex2f(255, 205)
    glVertex2f(235, 190); glVertex2f(255, 190)
    glVertex2f(235, 190); glVertex2f(235, 205)
    glVertex2f(255, 190); glVertex2f(255, 205)
    glVertex2f(245, 190); glVertex2f(245, 205)
    glVertex2f(235, 197.5); glVertex2f(255, 197.5)
    # given: right window box + cross
    glVertex2f(345, 205); glVertex2f(365, 205)
    glVertex2f(345, 190); glVertex2f(365, 190)
    glVertex2f(345, 190); glVertex2f(345, 205)
    glVertex2f(365, 190); glVertex2f(365, 205)
    glVertex2f(355, 190); glVertex2f(355, 205)
    glVertex2f(345, 197.5); glVertex2f(365, 197.5)
    glEnd()

def drawingrain():
    # given: rain color to contrast with background
    if colorbggray >= 0.6:
        glColor3f(0.12, 0.28, 0.60)  # given: darker on bright bg
    else:
        glColor3f(0.60, 0.80, 1.00)  # given: brighter on dark bg
    glLineWidth(1)
    glBegin(GL_LINES)
    for x, y in drops:
        glVertex2f(x, y)
        glVertex2f(x + tilt, y - 12)
    glEnd()

def rainsteps():
    for d in drops:
        d[0] += tilt
        d[1] -= fall
        if d[0] < 0:   d[0] += currentwidth
        if d[0] > currentwidth: d[0] -= currentwidth
        if d[1] < 0:
            d[1] = currentheight
            d[0] = (d[0] + random.uniform(-60, 60)) % currentwidth

# given: -------- GLUT callbacks functions--------
def on_display():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    drawing()
    drawinghouse()
    drawingrain()
    glutSwapBuffers()

def onidle():
    rainsteps()
    glutPostRedisplay()

def onreshaping(w, h):
    global currentwidth, currentheight
    currentwidth, currentheight = w, max(h, 1)
    making2d(currentwidth, currentheight)

def onkey(key, x, y):
    global colorbggray
    if key == b'd':  # given: day
        colorbggray = min(1.0, colorbggray + colorbgstep)
    elif key == b'n':  # given: night
        colorbggray = max(0.0, colorbggray - colorbgstep)

def onleftright(key, x, y):
    global tilt
    if key == GLUT_KEY_LEFT:  tilt -= 0.4
    if key == GLUT_KEY_RIGHT: tilt += 0.4

def main():
    glutInit()
    glutInitDisplayMode(GLUT_RGBA)  
    glutInitWindowSize(width, height)
    glutInitWindowPosition(100, 100)
    glutCreateWindow(b"Task 1")
    making2d(width, height)
    makingdrops(width, height)
    glutDisplayFunc(on_display)
    glutIdleFunc(onidle)
    glutKeyboardFunc(onkey)
    glutSpecialFunc(onleftright)
    glutReshapeFunc(onreshaping)
    glutMainLoop()


main()




