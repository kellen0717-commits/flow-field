import pygame as pg
import math
import random

pg.init()

Width = 1920
Height = 1080
noise_width = 400
cell_width = 5

clock = pg.time.Clock()
screen = pg.display.set_mode((Width, Height))
screen_2 = pg.Surface((Width, Height), pg.SRCALPHA)
font = pg.font.Font('freesansbold.ttf', 10)

class dot:
    def __init__(self, pos, velocity, color, grid, follow = True):
        self.pos = pos
        self.velocity = pg.Vector2(velocity)
        self.color = color
        self.grid = grid
        self.follow = follow

    def check_movement(self):
        x,y = self.pos
        cell_pos = ((x//cell_width)*cell_width, (y//cell_width)*cell_width)
        direction = self.grid[cell_pos]
        self.velocity = self.velocity.length() * direction

    def move(self):
        self.old_pos = self.pos
        x,y = self.pos

        if self.follow:
            x = (x + self.velocity[0]) % Width
            y = (y + self.velocity[1]) % Height
        else:
            x = (x - self.velocity[0]) % Width
            y = (y - self.velocity[1]) % Height

        self.pos = (x,y)

        # dist = pg.Vector2((Width//2, Height//2)).distance_to(self.pos)
        
        # max_dist = math.hypot(Width//2, Height//2)
        # ratio = dist/max_dist
        # color = pg.Color(0)
        # color.hsva = ((ratio*10%1 * 360)%200,100,100,100)
        # self.color = color[:3]

    def draw(self, visited_pixels):

        pixel = (int(self.pos[0]), int(self.pos[1]))

        if pixel not in visited_pixels:
            visited_pixels[pixel] = 0
        visited_pixels[pixel] += 1

        brightness = 1 - math.exp(-.3 * visited_pixels[pixel])
        color = tuple(int(v * brightness) for v in self.color)

        if pg.Vector2(self.old_pos).distance_to(self.pos) < self.velocity.length()*2:
            pg.draw.line(screen, (color[0], color[1], color[2]), self.old_pos, self.pos, 1)

def noise_grid():
    n_grid = {}
    for x in range(0,Width+noise_width,noise_width):
        for y in range(0,Height+noise_width,noise_width):
            angle = math.radians(random.randint(0,359))
            n_grid[(x,y)] = pg.Vector2((math.cos(angle),math.sin(angle)))

    return n_grid


def flow_grid():
    flow_grid = []
    for x in range(0,Width, cell_width):
        for y in range(0,Height, cell_width):
            flow_grid.append((x,y))

    return flow_grid

def lerp(a,b,t):
    return a + (b-a) * t

def smooth(t):
    #return 6*(t**5) - 15*(t**4) + 10*(t**3)
    return 3*(t**2) - 2*(t**3)

def lerp_it(noise_grid, flow_grid):

    vector_grid = {}

    for (x,y) in flow_grid:

        left = (x//noise_width) * noise_width
        right = left + noise_width
        top = (y//noise_width) * noise_width
        bottom = top + noise_width

        x_ratio = smooth((x - left) / noise_width)
        y_ratio = smooth((y-top)/ noise_width)

        dots = []

        for corner in [(left,top),(left,bottom),(right,top),(right,bottom)]:
            displacement = pg.Vector2((x,y)) - pg.Vector2(corner)
            displacement.x /= noise_width
            displacement.y /= noise_width

            dots.append(displacement.dot(noise_grid[corner]))
            
        top = lerp(dots[0], dots[2], (x_ratio))
        bottom = lerp(dots[1], dots[3], (x_ratio))
        noise = lerp(top, bottom, y_ratio)
        angle = noise * 2 * math.pi
        vector_grid[(x,y)] = pg.Vector2(math.cos(angle), math.sin(angle))

    return vector_grid
    
def draw_grid(grid):
    for k,v in grid.items():
        end_pos = k + (5*v)
        pg.draw.line(screen, (100,50,255), k, end_pos, 1)
main_color = (150,100,30)
def spawn(dots,grid, grid_2):
    for i in range(50):
        dots.append(dot((random.randint(10,Width-10),random.randint(10,Height-10)),(10,0), main_color, grid,True))

    for j in range(50):
        dots.append(dot((random.randint(10,Width-10),random.randint(10,Height-10)),(10,0), (200,20,20), grid_2,False))

def main():
    dots = []
    visited_pixels = {}
    
    grid = lerp_it(noise_grid(), flow_grid())
    grid_2 = lerp_it(noise_grid(), flow_grid())
    dragging = False
    running = True
    
    while running:
        
        for event in pg.event.get():
            if event.type == pg.QUIT:
                running = False

            if event.type == pg.KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    running = False

                if event.key == pg.K_g:
                    grid = lerp_it(noise_grid(), flow_grid())
                    for d in dots:
                        d.pos = (random.randint(10,Width-10),random.randint(10,Height-10))
                        d.grid = grid
                        visited_pixels = {}
                        
                if event.key == pg.K_p:
                    spawn(dots,grid, grid)

                if event.key == pg.K_c:
                    visited_pixels.clear()
                    screen.fill((main_color[0]//10, main_color[1]//10, main_color[2]//10))
                    dots.clear()

            if event.type == pg.MOUSEBUTTONDOWN:
                if event.button == 1:
                    dragging = not dragging
                    
             
                
        for d in dots:
            d.check_movement()
            d.move()
            d.draw(visited_pixels)

        # draw_grid(grid)

        for k, v in visited_pixels.items():
            if v > 0:
                visited_pixels[k] *= 0.965

        # if dragging:
        #     m_pos = pg.Vector2(pg.mouse.get_pos()  )  
        #     radius = 800

        #     for cell in grid.keys():
        #         dist = m_pos.distance_to(cell)
        #         vector_to = m_pos - pg.Vector2(cell)
        #         if vector_to.length() > 0:
        #             t = smooth(1 - vector_to.length() / radius) * 0.09
        #             dir = vector_to.normalize()
        #             if dir.length() > 0:
        #                 if dist < radius:
        #                     grid[cell] = lerp(grid[cell], dir, t)


        pg.display.update()
        clock.tick(120)
    pg.quit()        

main()

