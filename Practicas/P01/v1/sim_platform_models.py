#!/usr/bin/pyton
# encoding: utf-8

import pygame
import math
from random import randint

# user defined
g_velocity = 4.0

pygame.init()
font = pygame.font.SysFont('calibri', 20)

# constants
STOP_WHEN_OBSTACLE = 1
ROTATE_WHEN_OBSTACLE = 2

class sim_mobile():
    def __init__(self, coordinates, angle, floorplan):
        self.tiles = []
        self.sensor = {
            'ang': angle,
            'pos': (0, 0),
            'touch': [False, False, False],
            'detect': -1
        }
        self.status = {
            'running': True,
            #'position': (coordinates[0], coordinates[1]),
            'orientation': [],
            'strategy': STOP_WHEN_OBSTACLE,
            'velocity': (0, 0),
            'n_collisions': 0
        }
        self.floorplan = floorplan
        self.my_size_px = 0
        self.collision_already_counted = False
        # load mobile images
        self.my_size_px = 2*floorplan.my_geometry['tile_size_px']
        img = pygame.transform.scale(pygame.image.load("img/vacuum0.png"),
            (self.my_size_px, self.my_size_px)) # 00
        img_rect = img.get_rect()
        img_rect.x = 0
        img_rect.y = 0
        self.tiles.append((img, img_rect))
        # more images
        for i in range(1, 4): # 30, 60 and 90
            self.tiles.append((pygame.transform.scale(
                pygame.image.load("img/vacuum{}.png".format(i)),
                    (self.my_size_px, self.my_size_px)), img_rect)
            )
        self.tiles.append((pygame.transform.flip(self.tiles[2][0], True, False), img_rect)) # 120
        self.tiles.append((pygame.transform.flip(self.tiles[1][0], True, False), img_rect)) # 150
        self.tiles.append((pygame.transform.flip(self.tiles[0][0], True, False), img_rect)) # 180
        self.tiles.append((pygame.transform.flip(self.tiles[5][0], False, True), img_rect)) # 210
        self.tiles.append((pygame.transform.flip(self.tiles[4][0], False, True), img_rect)) # 240
        self.tiles.append((pygame.transform.flip(self.tiles[3][0], False, True), img_rect)) # 270
        self.tiles.append((pygame.transform.flip(self.tiles[2][0], False, True), img_rect)) # 300
        self.tiles.append((pygame.transform.flip(self.tiles[1][0], False, True), img_rect)) # 330
        # calc angles
        for i in range(0, 12):
            self.status['orientation'].append((
                int(g_velocity * math.cos(i*math.pi/6.0)),
                -int(g_velocity * math.sin(i*math.pi/6.0))
            ))
        # calc centered position
        self.sensor['pos'] = (
            coordinates[0] + self.my_size_px//2,
            coordinates[1] + self.my_size_px//2)
        # calc
        self.check_for_obstacles()
        print(self.sensor)
            
    def start(self):
        self.status['running'] = True
        self.status['velocity'] = (
            self.status['orientation'][self.sensor['ang']][0],
            self.status['orientation'][self.sensor['ang']][1])
            
    def stop(self):
        self.status['running'] = False
        self.status['velocity'] = (0, 0)
        
    def rotate(self, angle):
        self.sensor['ang'] += angle
        self.sensor['ang'] %= 12
        self.status['velocity'] = (
            self.status['orientation'][self.sensor['ang']][0],
            self.status['orientation'][self.sensor['ang']][1])
            
    def stop_when_obstacles(self):
        self.status['strategy'] = STOP_WHEN_OBSTACLE
    
    def rotate_when_obstacles(self):
        self.status['strategy'] = ROTATE_WHEN_OBSTACLE
    
    def check_for_obstacles(self):
        self.sensor['detect'] = -1
        self.sensor['touch'] = [False, False, False]
        for i in self.floorplan.tiles:
            # left
            left_angle = (self.sensor['ang'] + 3) % 12
            if self.sensor['touch'][0] == False:
                if i[1].colliderect(
                    self.sensor['pos'][0] + self.status['orientation'][left_angle][0],
                    self.sensor['pos'][1] + self.status['orientation'][left_angle][1],
                    self.my_size_px, self.my_size_px):
                    self.sensor['touch'][0] = True
            # right
            right_angle = (self.sensor['ang'] - 3) % 12
            if self.sensor['touch'][2] == False:
                if i[1].colliderect(
                    self.sensor['pos'][0] + self.status['orientation'][right_angle][0],
                    self.sensor['pos'][1] + self.status['orientation'][right_angle][1],
                    self.my_size_px, self.my_size_px):
                    self.sensor['touch'][2] = True
            # front
            if i[1].colliderect(
                self.sensor['pos'][0] + 1.5*self.status['orientation'][self.sensor['ang']][0],
                self.sensor['pos'][1] + 1.5*self.status['orientation'][self.sensor['ang']][1],
                self.my_size_px, self.my_size_px):
                self.sensor['touch'][1] = True,
                self.sensor['detect'] = i[2]
                return True
        for i in self.floorplan.objects:
            # left
            left_angle = (self.sensor['ang'] + 3) % 12
            if self.sensor['touch'][0] == False:
                if i[1].colliderect(
                    self.sensor['pos'][0] + self.status['orientation'][left_angle][0],
                    self.sensor['pos'][1] + self.status['orientation'][left_angle][1],
                    self.my_size_px, self.my_size_px):
                    self.sensor['touch'][0] = True
            # right
            right_angle = (self.sensor['ang'] - 3) % 12
            if self.sensor['touch'][2] == False:
                if i[1].colliderect(
                    self.sensor['pos'][0] + self.status['orientation'][right_angle][0],
                    self.sensor['pos'][1] + self.status['orientation'][right_angle][1],
                    self.my_size_px, self.my_size_px):
                    self.sensor['touch'][2] = True
            # front
            if i[1].colliderect(
                self.sensor['pos'][0] + 1.5*self.status['orientation'][self.sensor['ang']][0],
                self.sensor['pos'][1] + 1.5*self.status['orientation'][self.sensor['ang']][1],
                self.my_size_px, self.my_size_px):
                self.sensor['touch'][1] = True,
                self.sensor['detect'] = i[2]
                return True
        return False

    def update(self, screen):
        img = self.tiles[self.sensor['ang']][0]
        rect = img.get_rect()
        rect.x = self.sensor['pos'][0]
        rect.y = self.sensor['pos'][1]
        # new position
        if self.check_for_obstacles():
            if self.collision_already_counted == False:
                self.collision_already_counted = True
                self.status['n_collisions'] += 1
            pygame.draw.circle(screen, (255, 0, 0), (rect.x+rect.width//2, rect.y+rect.height//2), 1*self.my_size_px, 2)
            pygame.draw.circle(screen, (255, 0, 0), (rect.x+rect.width//2, rect.y+rect.height//2), 2*self.my_size_px, 2)
            pygame.draw.circle(screen, (255, 0, 0), (rect.x+rect.width//2, rect.y+rect.height//2), 3*self.my_size_px, 2)
            if self.status['strategy'] == STOP_WHEN_OBSTACLE:
                self.stop()
            else:
                self.rotate(randint(-2, 2))
        else:
            self.collision_already_counted = False
            if self.status['running']:
                self.sensor['pos'] = (
                    self.sensor['pos'][0] + self.status['orientation'][self.sensor['ang']][0],
                    self.sensor['pos'][1] + self.status['orientation'][self.sensor['ang']][1]
                )
                rect.x = self.sensor['pos'][0]
                rect.y = self.sensor['pos'][1]
        # new image
        screen.blit(img, rect)
        # debug: touch sensors
        #screen.blit(font.render("TOUCH SENSOR: {}, {}, {}".format(
        #        1 if self.sensor['touch'][0] else 0,
        #        1 if self.sensor['touch'][1] else 0,
        #        1 if self.sensor['touch'][2] else 0
        #    ),
        #    True, (0, 0, 0)), (0, 0)
        #)

