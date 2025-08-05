#!/usr/bin/pyton
# encoding: utf-8

import pygame

# constants
OBJECT_WALL = 1
OBJECT_UNKNOWN = -1

class sim_floorplan():
    def __init__(self, display_size, fn, gn):
        self.tiles = []
        self.objects = []
        self.my_geometry = {
            'screen_size_px': display_size,
            'tile_size_px': -1,
            'n_cols': 0,
            'n_rows': 0
        }
        # read floorplan from file
        data = []
        with open(fn) as file:
            k = 0
            for i in file:
                if len(i.strip()) == 0: continue
                j = -1
                while True:
                    j = i.find("#", j+1)
                    if j == -1:
                        break
                    else:
                        data.append((j, k))
                        if j+1 > self.my_geometry['n_cols']:
                            self.my_geometry['n_cols'] = j+1
                        if k+1 > self.my_geometry['n_rows']:
                            self.my_geometry['n_rows'] = k+1
                k += 1
        self.my_geometry['tile_size_px'] = min(
            self.my_geometry['screen_size_px'][0] // self.my_geometry['n_cols'],
            self.my_geometry['screen_size_px'][1] // self.my_geometry['n_rows']
        )
        # load floorplan images
        img = pygame.transform.scale(pygame.image.load("img/wall.png"),
             (self.my_geometry['tile_size_px'], self.my_geometry['tile_size_px'])
        )
        for i in data:
            img_rect = img.get_rect()
            img_rect.x = i[0] * self.my_geometry['tile_size_px']
            img_rect.y = i[1] * self.my_geometry['tile_size_px']
            self.tiles.append((img, img_rect, OBJECT_WALL))
        # read objects from file
        with open(gn) as file:
            l = 0
            for i in file:
                if len(i.strip()) == 0: continue
                j = i.split(",")
                if len(j) < 5: continue
                # images
                img = pygame.transform.scale(pygame.image.load(j[4].strip()),
                     (int(j[2])* self.my_geometry['tile_size_px'], int(j[3])* self.my_geometry['tile_size_px'])
                )
                img_rect = img.get_rect()
                img_rect.x = int(j[0]) *  self.my_geometry['tile_size_px']
                img_rect.y = int(j[1]) *  self.my_geometry['tile_size_px']
                self.objects.append((img, img_rect, OBJECT_UNKNOWN))

    def update(self, screen):
        screen.fill((200, 200, 200))
        for i in self.tiles:
            screen.blit(i[0], i[1])
        for i in self.objects:
            screen.blit(i[0], i[1])

