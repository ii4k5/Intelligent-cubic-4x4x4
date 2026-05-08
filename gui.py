# gui.py
# واجهة رسومية ثلاثية الأبعاد لعرض لوحة 4x4x4 والتفاعل معها
# متوافق مع Python 3.10, PyOpenGL (بدون accelerate) و pygame

import math
import numpy as np
import pygame
import OpenGL.GL as GL
import OpenGL.GLU as GLU

class GUI:
    def __init__(self, board_size=4, width=1000, height=800):
        self.board_size = board_size
        self.W, self.H = width, height

        # Camera
        self.cam_rot_x = 30.0
        self.cam_rot_y = 45.0
        self.cam_zoom = -25.0
        self.mouse_down = False
        self.last_mouse = (0, 0)

        # Board drawing config
        self.CUBE_GAP = 2.0
        self.CUBE_SIZE = 0.65
        self.OUTER_CUBE_SIZE = (board_size - 1) * self.CUBE_GAP / 2 + self.CUBE_SIZE + 0.2

        # Colors RGBA
        self.BASE_COLOR = (0.95, 0.95, 0.95, 0.5)
        self.HOVER_COLOR = (0.5, 0.8, 1.0, 0.6)
        self.OUTER_COLOR = (0.85, 0.85, 0.85, 0.0)
        self.hover_scales = np.ones((board_size, board_size, board_size), dtype=float)

        # Runtime state
        self._clicked_cell = None  # set when user clicks a cube (x,y,z)
        self._mouse_over = None     # currently hovered cube (x,y,z)

        # init pygame + opengl
        pygame.init()
        self.screen = pygame.display.set_mode((self.W, self.H), pygame.DOUBLEBUF | pygame.OPENGL)
        pygame.display.set_caption("Cubic 4x4x4 GUI")
        self._init_opengl()

        self.clock = pygame.time.Clock()

    # ----------------------
    # OpenGL init
    # ----------------------
    def _init_opengl(self):
        GL.glViewport(0, 0, self.W, self.H)
        GL.glEnable(GL.GL_DEPTH_TEST)
        GL.glEnable(GL.GL_BLEND)
        GL.glBlendFunc(GL.GL_SRC_ALPHA, GL.GL_ONE_MINUS_SRC_ALPHA)
        GL.glEnable(GL.GL_LINE_SMOOTH)
        GL.glHint(GL.GL_LINE_SMOOTH_HINT, GL.GL_NICEST)

        GL.glEnable(GL.GL_LIGHTING)
        GL.glEnable(GL.GL_LIGHT0)
        GL.glLightfv(GL.GL_LIGHT0, GL.GL_POSITION, (10.0, 10.0, 10.0, 1.0))
        GL.glLightfv(GL.GL_LIGHT0, GL.GL_AMBIENT, (0.3, 0.3, 0.3, 1.0))
        GL.glLightfv(GL.GL_LIGHT0, GL.GL_DIFFUSE, (0.7, 0.7, 0.7, 1.0))

        GL.glEnable(GL.GL_COLOR_MATERIAL)
        GL.glColorMaterial(GL.GL_FRONT_AND_BACK, GL.GL_AMBIENT_AND_DIFFUSE)

        GL.glClearColor(0.0, 0.0, 0.1, 1.0)
        GL.glMatrixMode(GL.GL_PROJECTION)
        GL.glLoadIdentity()
        GLU.gluPerspective(60.0, self.W / self.H, 0.1, 100.0)
        GL.glMatrixMode(GL.GL_MODELVIEW)

    # ----------------------
    # Utility drawing funcs
    # ----------------------
    def _draw_cube(self, x, y, z, size, color, scale=1.0):
        GL.glPushMatrix()
        GL.glTranslatef(x, y, z)
        GL.glScalef(scale, scale, scale)
        GL.glColor4fv(color)

        p = [
            (-size, -size, -size), (size, -size, -size), (size, size, -size), (-size, size, -size),
            (-size, -size, size),  (size, -size, size),  (size, size, size),  (-size, size, size)
        ]
        faces = [(0,1,2,3),(4,5,6,7),(0,1,5,4),(2,3,7,6),(0,3,7,4),(1,2,6,5)]

        def face_normal(a,b,c):
            ax,ay,az = a; bx,by,bz = b; cx,cy,cz = c
            ux,uy,uz = (bx-ax, by-ay, bz-az)
            vx,vy,vz = (cx-ax, cy-ay, cz-az)
            nx = uy*vz - uz*vy
            ny = uz*vx - ux*vz
            nz = ux*vy - uy*vx
            norm = math.sqrt(nx*nx+ny*ny+nz*nz) or 1.0
            return (nx/norm, ny/norm, nz/norm)

        GL.glEnable(GL.GL_LIGHTING)
        GL.glBegin(GL.GL_QUADS)
        for face in faces:
            n = face_normal(p[face[0]], p[face[1]], p[face[2]])
            GL.glNormal3fv(n)
            for idx in face:
                GL.glVertex3fv(p[idx])
        GL.glEnd()

        # wireframe
        GL.glDisable(GL.GL_LIGHTING)
        GL.glColor4f(0.2, 0.2, 0.2, 1.0)
        edges = [
            (0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)
        ]
        GL.glBegin(GL.GL_LINES)
        for e in edges:
            for idx in e:
                GL.glVertex3fv(p[idx])
        GL.glEnd()
        GL.glPopMatrix()

    def _draw_outer_frame(self):
        GL.glPushMatrix()
        GL.glColor4fv(self.OUTER_COLOR)
        s = self.OUTER_CUBE_SIZE
        verts = [
            (-s,-s,-s),(s,-s,-s),(s,s,-s),(-s,s,-s),
            (-s,-s,s),(s,-s,s),(s,s,s),(-s,s,s)
        ]
        edges = [(0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)]
        GL.glBegin(GL.GL_LINES)
        for e in edges:
            for idx in e:
                GL.glVertex3fv(verts[idx])
        GL.glEnd()
        GL.glPopMatrix()

    # ----------------------
    # Ray / picking
    # ----------------------
    def _mouse_ray(self, mx, my):
        model = GL.glGetDoublev(GL.GL_MODELVIEW_MATRIX)
        proj = GL.glGetDoublev(GL.GL_PROJECTION_MATRIX)
        view = GL.glGetIntegerv(GL.GL_VIEWPORT)
        win_x = float(mx)
        win_y = float(view[3]) - float(my)
        near = GLU.gluUnProject(win_x, win_y, 0.0, model, proj, view)
        far  = GLU.gluUnProject(win_x, win_y, 1.0, model, proj, view)
        ray_o = near
        ray_d = (far[0]-near[0], far[1]-near[1], far[2]-near[2])
        l = max(math.sqrt(ray_d[0]**2 + ray_d[1]**2 + ray_d[2]**2), 1e-8)
        return ray_o, (ray_d[0]/l, ray_d[1]/l, ray_d[2]/l)

    @staticmethod
    def _ray_intersect_aabb(ray_o, ray_d, aabb_min, aabb_max):
        tmin = (aabb_min[0]-ray_o[0]) / (ray_d[0] if ray_d[0] != 0 else 1e-8)
        tmax = (aabb_max[0]-ray_o[0]) / (ray_d[0] if ray_d[0] != 0 else 1e-8)
        if tmin > tmax: tmin, tmax = tmax, tmin
        tymin = (aabb_min[1]-ray_o[1]) / (ray_d[1] if ray_d[1] != 0 else 1e-8)
        tymax = (aabb_max[1]-ray_o[1]) / (ray_d[1] if ray_d[1] != 0 else 1e-8)
        if tymin > tymax: tymin, tymax = tymax, tymin
        if (tmin > tymax) or (tymin > tmax): return False, None
        if tymin > tmin: tmin = tymin
        if tymax < tmax: tmax = tymax
        tzmin = (aabb_min[2]-ray_o[2]) / (ray_d[2] if ray_d[2] != 0 else 1e-8)
        tzmax = (aabb_max[2]-ray_o[2]) / (ray_d[2] if ray_d[2] != 0 else 1e-8)
        if tzmin > tzmax: tzmin, tzmax = tzmax, tzmin
        if (tmin > tzmax) or (tzmin > tmax): return False, None
        if tzmin > tmin: tmin = tzmin
        return True, tmin

    # ----------------------
    # Public API
    # ----------------------
    def poll(self):
        """
        يجب استدعاء هذه الدالة كل دورة من الحلقة الرئيسية.
        تُرجع: (events, clicked_cell)
          - events: قائمة pygame events (للاستخدام إن أردت)
          - clicked_cell: (x,y,z) أو None إذا لم يُنقر شيء
        بعد قراءة clicked_cell، قُم بمعالجته ثم تجاهل القيمة (ستُعاد None حتى نقرة جديدة).
        """
        events = pygame.event.get()
        dt = self.clock.tick(60) / 1000.0

        for e in events:
            if e.type == pygame.QUIT:
                return events, ("__QUIT__", )
            if e.type == pygame.MOUSEBUTTONDOWN:
                if e.button == 1:
                    self.mouse_down = True
                    self.last_mouse = e.pos
                if e.button == 4:
                    self.cam_zoom += 1.0
                if e.button == 5:
                    self.cam_zoom -= 1.0
            if e.type == pygame.MOUSEBUTTONUP:
                if e.button == 1:
                    self.mouse_down = False
                    # register click on currently hovered cube (if any)
                    if self._mouse_over is not None:
                        self._clicked_cell = self._mouse_over
            if e.type == pygame.MOUSEMOTION and self.mouse_down:
                mx, my = e.pos
                lx, ly = self.last_mouse
                self.cam_rot_y += (mx - lx) * 0.3
                self.cam_rot_x += (my - ly) * 0.3
                self.last_mouse = (mx, my)

        # determine hovered cube every frame
        mx, my = pygame.mouse.get_pos()
        ray_o, ray_d = self._mouse_ray(mx, my)

        closest_t = float('inf')
        closest_cube = None
        for z in range(self.board_size):
            for y in range(self.board_size):
                for x in range(self.board_size):
                    cx = (x - (self.board_size - 1) / 2) * self.CUBE_GAP
                    cy = (y - (self.board_size - 1) / 2) * self.CUBE_GAP
                    cz = (z - (self.board_size - 1) / 2) * self.CUBE_GAP
                    aabb_min = (cx - self.CUBE_SIZE, cy - self.CUBE_SIZE, cz - self.CUBE_SIZE)
                    aabb_max = (cx + self.CUBE_SIZE, cy + self.CUBE_SIZE, cz + self.CUBE_SIZE)
                    hit, t = self._ray_intersect_aabb(ray_o, ray_d, aabb_min, aabb_max)
                    if hit and t is not None and t > 0 and t < closest_t:
                        closest_t = t
                        closest_cube = (x, y, z)

        self._mouse_over = closest_cube
        clicked = self._clicked_cell
        # consume clicked_cell so next call returns None unless new click occurs
        self._clicked_cell = None

        return events, clicked

    def render(self, board_state):
        """
        board_state: 3D iterable shape (board_size,board_size,board_size)
                     values: 0 empty, 1 player1, -1 player2 (or other encoding you choose)
        """
        GL.glClear(GL.GL_COLOR_BUFFER_BIT | GL.GL_DEPTH_BUFFER_BIT)
        GL.glLoadIdentity()
        GL.glTranslatef(0.0, 0.0, self.cam_zoom)
        GL.glRotatef(self.cam_rot_x, 1.0, 0.0, 0.0)
        GL.glRotatef(self.cam_rot_y, 0.0, 1.0, 0.0)

        self._draw_outer_frame()

        # hover detection already computed in poll(); use self._mouse_over
        for z in range(self.board_size):
            for y in range(self.board_size):
                for x in range(self.board_size):
                    cx = (x - (self.board_size - 1) / 2) * self.CUBE_GAP
                    cy = (y - (self.board_size - 1) / 2) * self.CUBE_GAP
                    cz = (z - (self.board_size - 1) / 2) * self.CUBE_GAP

                    if self._mouse_over == (x, y, z):
                        self.hover_scales[z, y, x] += (1.2 - self.hover_scales[z, y, x]) * 5.0 * (self.clock.get_time()/1000.0)
                        color = self.HOVER_COLOR
                    else:
                        self.hover_scales[z, y, x] += (1.0 - self.hover_scales[z, y, x]) * 5.0 * (self.clock.get_time()/1000.0)
                        # pick color by board state
                        val = board_state[z][y][x]
                        if val == 0:
                            color = self.BASE_COLOR
                        elif val == 1:
                            color = (0.9, 0.3, 0.3, 1.0)  # player color (redish)
                        else:
                            color = (0.3, 0.9, 0.3, 1.0)  # ai color (greenish)

                    self._draw_cube(cx, cy, cz, self.CUBE_SIZE, color, float(self.hover_scales[z, y, x]))

        pygame.display.flip()

    def close(self):
        pygame.quit()
