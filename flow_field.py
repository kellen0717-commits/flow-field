import pygame as pg
import math
import random

pg.init()

Width = 1920
Height = 1080
cell_width = 10
clock = pg.time.Clock()
screen = pg.display.set_mode((Width, Height))
font = pg.font.Font('freesansbold.ttf', 10)

class dot:
    def __init__(self, pos, velocity, color):
        self.pos = pos
        self.velocity = pg.Vector2(velocity)
        self.color = color

    def check_movement(self, grid):
        x,y = self.pos
        cell_pos = ((x//cell_width)*cell_width, (y//cell_width)*cell_width)
        direction = grid[cell_pos]
        self.velocity = self.velocity.length() * direction

    def move(self):
        x,y = self.pos
        x = (x + self.velocity[0]) % Width
        y = (y + self.velocity[1]) % Height
        self.pos = (x,y)

    def draw(self, visited_pixels):

        pixel = self.pos

        if pixel not in visited_pixels:
            visited_pixels[pixel] = 0
        visited_pixels[pixel] += 1

        brightness = 1 - math.exp(-.3 * visited_pixels[pixel])
        color = tuple(int(v * brightness) for v in self.color)

        screen.set_at(self.pos, color)
        


def build_grid():
    grid = {}
    for x in range(0,Width,cell_width):
        for y in range(0,Height,cell_width):
            angle = math.pi * math.sin(.012*x) + math.pi * math.cos(.023*y)
            grid[(x,y)] = pg.Vector2((math.cos(angle),math.sin(angle)))

    return grid

def draw_grid(grid):
    for k,v in grid.items():
        end_pos = k + (10*v)
        
        pg.draw.line(screen, 'blue', k, end_pos, 1)


def main():
    base_color = (255,50,80)
    dots = []
    visited_pixels = {}
    for i in range(3000):
        dots.append(dot((random.randint(10,700),random.randint(10,700)),(10,0), (255,50,80)))

    grid = build_grid()
    showing = False
    running = True
    while running:
        #screen.fill('black')
        for event in pg.event.get():
            if event.type == pg.QUIT:
                running = False

            if event.type == pg.KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    running = False

                if event.key == pg.K_g:
                    showing = not showing
                    screen.fill('black')
        for d in dots:
            d.check_movement(grid)
            d.move()
            d.draw(visited_pixels)

        if showing:
            draw_grid(grid)

            

        pg.display.update()
        clock.tick(60)
    pg.quit()        

main()

