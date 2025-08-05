#!/usr/bin/pyton
# encoding: utf-8

import runpy
import pygame
from pygame.locals import *

class basic_floorplan():

    objects = []
    decoration = []
    debugging = False

    def __init__(self, simulation, config_file, debugging=False):
        self.simulation = simulation
        self.debugging = debugging
        
        # config
        walls = []
        n_rows = 0
        n_cols = 0
        data = runpy.run_path(config_file)
        for r in data['config_walls']:
            r_col = 0
            for c in r.rstrip():
                r_col += 1
                if c in " +*":
                    continue
                elif c == '#':
                    walls.append((r_col-1, n_rows, 0)) # wall
                elif c == '|':
                    walls.append((r_col-1, n_rows, 1)) # vertical window
                elif c == '-':
                    walls.append((r_col-1, n_rows, 2)) # horizontal window
                elif c == '=':
                    walls.append((r_col-1, n_rows, 3)) # horizontal door
                elif c == 'O':
                    walls.append((r_col-1, n_rows, 4)) # recharge point
                else:
                    print(f"error: unknown symbol '{c}'")
            if r_col > n_cols: n_cols = r_col
            n_rows += 1
        dd = int(simulation.window['window_density'])
        if dd == -1:
            hd = simulation.window['window_size'][0] // n_cols
            vd = simulation.window['window_size'][1] // n_rows
            if hd < vd:
                dd = hd
            else:
                dd = vd

        if debugging:
            sz = simulation.window['window_size']
            msg = "calculated" if simulation.window['window_density'] == -1 else "provided by the user"
            print(f"DEBUG: size of current floorplan is {n_rows}x{n_cols} m2")
            print(f"DEBUG: window size is {sz[0]}x{sz[1]} pixels")
            print(f"DEBUG: density is {dd} pixels/m ({msg})")
        
        # global update
        simulation.window['window_density'] = dd
        
        # wall images (1x1 m)
        img = [
            pygame.transform.scale(pygame.image.load('img/wall.png'), (dd, dd)),
            pygame.transform.scale(pygame.image.load('img/window_v.png'), (dd, dd)),
            pygame.transform.scale(pygame.image.load('img/window_h.png'), (dd, dd)),
            pygame.transform.scale(pygame.image.load('img/door_h.png'), (dd, dd)),
            pygame.transform.scale(pygame.image.load('img/recharge.png'), (dd, dd))
        ]
        rect_img = img[0].get_rect()
        for obj in walls:
            rect_img.x = obj[0] * dd
            rect_img.y = obj[1] * dd
            if obj[2] == 4:
                self.decoration.append((img[obj[2]], rect_img.copy(), 'recharge', True, -1))
            else:
                self.objects.append((img[obj[2]], rect_img.copy(), 'wall', False))

        if debugging:
            print("DEBUG: size of every object 'wall' is 1x1 m2")
        
        # add extra objects
        for obj in data['config_static_objects']:
            img = pygame.transform.scale(
                pygame.image.load(obj['file']), (int(obj['size'][0] * dd), int(obj['size'][1] * dd))
            )
            ignore_obj = False
            if 'ignore' in obj:
                ignore_obj = obj['ignore']
            rect_img = img.get_rect()
            rect_img.x = (obj['position'][0] - obj['size'][0]//2) * dd
            rect_img.y = (obj['position'][1] - obj['size'][1]//2) * dd
            if ignore_obj:
                level = -1
                if 'level' in obj:
                    level = obj['level']
                self.decoration.append((img, rect_img.copy(), obj['type'], ignore_obj, level))
            else:
                self.objects.append((img, rect_img.copy(), obj['type'], ignore_obj))

            if debugging:
                sz = obj['size']
                ps = (rect_img.x, rect_img.y)
                msg = " to be ignored in collisions" if ignore_obj else ""
                print(f"DEBUG: loaded object '{obj['type']}' from file '{obj['file']}'" +
                    f" with a size of {sz[0]}x{sz[1]} m2 in centered position ({ps[0]}, {ps[1]}){msg}")

    def update(self):
        screen = self.simulation.display
        screen.fill((200, 200, 200))
        for i in self.decoration:
            if i[4] == -1:
                screen.blit(i[0], i[1])
        for i in self.objects:
            screen.blit(i[0], i[1])
            if self.debugging:
                pygame.draw.rect(screen,
                    (200, 200, 200) if i[2] == 'wall' else(100, 100, 200),  i[1], 1)

    def re_update(self):
        screen = self.simulation.display
        for i in self.decoration:
            if i[4] == 1:
                screen.blit(i[0], i[1])
