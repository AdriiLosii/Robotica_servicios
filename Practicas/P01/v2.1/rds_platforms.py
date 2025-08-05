#!/usr/bin/python
# encoding: utf-8

import math
from random import randint
import pygame
from pygame.locals import *

pygame.init()
font = pygame.font.SysFont('calibri', 20)

class basic_vacuum():

    # physical params
    ROBOT_SIZE = 2
    ROBOT_SPEED = ROBOT_SIZE / 4.0

    my_image, backup_image = None, None
    simulation = None
    velocity = (0, 0)
    strategy = 2 # 1:stop, 2:rotate
    collisions = 0
    my_name = ""

    running = False
    debugging = False
    current_collision_already_counted = False
    forward_is_blocked = False

    sensor = {
        'position': (0, 0),
        'orientation': 0,
        'proximity': [False, False, False],
        'detection': "",
        'cells': [(-1, -1), (-1, -1), (-1, -1), (-1, -1)]
    }
       
    def __init__(self, simulation, position, orientation, my_name="", debugging=False):
        self.simulation = simulation
        self.my_name = my_name if my_name != "" else "r"
        self.debugging = debugging

        # adjust
        self.ROBOT_SIZE *= int(self.simulation.window['window_density'])
        self.ROBOT_SPEED *= self.simulation.window['window_density']
        
        # sensor
        self.sensor['position'] = (
            position[0] * simulation.window['window_density'],
            position[1] * simulation.window['window_density']
        )
        self.sensor['orientation'] = orientation

        # image
        img = pygame.transform.scale(
            pygame.image.load("img/vacuum.png"), (self.ROBOT_SIZE, self.ROBOT_SIZE)
        )
        
        # adjust image position
        img_rect = img.get_rect()
        img_rect.x = self.sensor['position'][0] - self.ROBOT_SIZE//2
        img_rect.y = self.sensor['position'][1] - self.ROBOT_SIZE//2
        self.my_image = (img, img_rect.copy(), "robot")
        self.backup_image = (img.copy(), img_rect.copy(), "robot")

        # sensor
        self.update_proximity_sensor()
        self.update_cells_sensor()

        if self.debugging:
            print(f"DEBUG: robot '{self.my_name}' has a size of {self.ROBOT_SIZE}x{self.ROBOT_SIZE}")
            print(f"DEBUG: initial centered position is ({self.sensor['position']})")
            print(f"DEBUG: initial orientation is {orientation} degrees")
            print(f"DEBUG: sensors {self.sensor}")

    def set_stop_when_collision(self):
        self.strategy = 1 # just stop
        
    def set_rotate_when_collision(self):
        self.strategy = 2 # random rotate
        
    def update_proximity_sensor(self):
        if self.forward_is_blocked:
            return
        tile1 = self.my_image[1].copy()
        tile1.x = self.sensor['position'][0] - self.ROBOT_SIZE//2
        tile1.y = self.sensor['position'][1] - self.ROBOT_SIZE//2
        tile1.x += self.velocity[0]
        tile1.y += self.velocity[1]
        tile0 = tile1.copy()
        tile0.x -= self.velocity[1]
        tile0.y += self.velocity[0]
        tile2 = tile1.copy()
        tile2.x += self.velocity[1]
        tile2.y -= self.velocity[0]
        self.sensor['proximity'] = [False, False, False]
        self.sensor['detection'] = ''
        for i in self.simulation.environment.objects:
            if not i[3]: # ignore collisions
                if self.sensor['proximity'][1] == False and i[1].colliderect(tile1):
                    self.sensor['proximity'][1] = True
                    self.sensor['detection'] = i[2]
                if self.sensor['proximity'][0] == False and i[1].colliderect(tile0):
                    self.sensor['proximity'][0] = True
                if self.sensor['proximity'][2] == False and i[1].colliderect(tile2):
                    self.sensor['proximity'][2] = True
                    
    def update_cells_sensor(self):
        self.sensor['cells'][0] = (
            math.floor((self.sensor['position'][0] - self.ROBOT_SIZE/4)/self.simulation.window['window_density']),
            math.floor((self.sensor['position'][1] - self.ROBOT_SIZE/4)/self.simulation.window['window_density'])
        )
        self.sensor['cells'][1] = (
            math.floor((self.sensor['position'][0] + self.ROBOT_SIZE/4)/self.simulation.window['window_density']),
            math.floor((self.sensor['position'][1] - self.ROBOT_SIZE/4)/self.simulation.window['window_density'])
        )
        self.sensor['cells'][2] = (
            math.floor((self.sensor['position'][0] - self.ROBOT_SIZE/4)/self.simulation.window['window_density']),
            math.floor((self.sensor['position'][1] + self.ROBOT_SIZE/4)/self.simulation.window['window_density'])
        )
        self.sensor['cells'][3] = (
            math.floor((self.sensor['position'][0] + self.ROBOT_SIZE/4)/self.simulation.window['window_density']),
            math.floor((self.sensor['position'][1] + self.ROBOT_SIZE/4)/self.simulation.window['window_density'])
        )
    
    def check_collision(self):
        self.update_proximity_sensor()
        return self.sensor['proximity'][1]

    def start(self):
        self.running = True
        self.velocity = (
            int(self.ROBOT_SPEED * math.cos(self.sensor['orientation'] * math.pi/180.0)),
            -int(self.ROBOT_SPEED * math.sin(self.sensor['orientation'] * math.pi/180.0))
        )

    def stop(self):
        self.running = False
        self.velocity = (0, 0)

    def rotate(self, n):
        self.forward_is_blocked = False
        self.sensor['orientation'] += n
        self.sensor['orientation'] %= 360
        if self.running == True:
            self.velocity = (
                int(self.ROBOT_SPEED * math.cos(self.sensor['orientation']*math.pi/180.0)),
                -int(self.ROBOT_SPEED * math.sin(self.sensor['orientation']*math.pi/180.0))
            )
        # rotate image
        r_img = pygame.transform.rotate(self.backup_image[0], self.sensor['orientation'])
        p_img = r_img.get_rect().center
        c_img = r_img.subsurface(pygame.Rect(
            (p_img[0] - self.my_image[1].width//2, p_img[1] - self.my_image[1].height//2),
            (self.my_image[1].width, self.my_image[1].height))
        )
        self.my_image = (c_img, self.my_image[1])

    def update(self, screen):
        self.update_proximity_sensor()
        if self.running:
            if not self.check_collision():
                # running and moving: update coordinates
                self.sensor['position'] = (
                    self.sensor['position'][0] + self.velocity[0],
                    self.sensor['position'][1] + self.velocity[1]
                )
                self.current_collision_already_counted = False
            else:
                # collisions stats
                if self.current_collision_already_counted == False:
                    self.current_collision_already_counted = True
                    self.collisions += 1
                    self.forward_is_blocked = True
                if self.strategy == 1:
                    # stop when collide
                    self.stop()
                else:
                    # random rotate
                    self.rotate(randint(-45, +45))
            self.update_cells_sensor()
        # show
        rect = self.my_image[1].copy()
        rect.x = self.sensor['position'][0] - self.ROBOT_SIZE//2
        rect.y = self.sensor['position'][1] - self.ROBOT_SIZE//2
        if self.current_collision_already_counted:
            pygame.draw.circle(screen, (255, 0, 0),
                (rect.x+rect.width//2, rect.y+rect.height//2), int(1.0*self.ROBOT_SIZE), 1)
            pygame.draw.circle(screen, (255, 0, 0),
                (rect.x+rect.width//2, rect.y+rect.height//2), int(1.5*self.ROBOT_SIZE), 1)
            pygame.draw.circle(screen, (255, 0, 0),
                (rect.x+rect.width//2, rect.y+rect.height//2), int(3.0*self.ROBOT_SIZE), 1)
                
        # show
        screen.blit(self.my_image[0], rect)
        if self.debugging:
            pygame.draw.rect(screen, (255, 10, 10), rect, 1)
            screen.blit(font.render(
                f"proximity: {self.sensor['proximity']} " +
                f"detect: '{self.sensor['detection']}'", True, (0, 0, 0)), (0, 0)
            )
            #for i in self.sensor['cells']:
            #    rect.x = i[0] * self.simulation.window['window_density']
            #    rect.y = i[1] * self.simulation.window['window_density']
            #    rect.width = self.simulation.window['window_density']
            #    rect.height = self.simulation.window['window_density']
            #    pygame.draw.rect(screen, (20, 20, 20), rect, 1)

