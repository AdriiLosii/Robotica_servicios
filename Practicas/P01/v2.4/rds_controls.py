#!/usr/bin/python
# encoding: utf-8

import pygame
from pygame.locals import *

class coordinator():

    environment = None
    robot = None

    loop = False

    def __init__(self, window_size, window_density, window_fps):
        self.display = None
        self.clock = None
        self.window = {
            'window_size': window_size,
            'window_density': window_density,
            'fps': window_fps
        }

    def register_static_objects(self, obj):
        self.environment = obj
        
    def register_robot(self, obj):
        self.robot = obj
        
    def start(self):
        pygame.init()
        self.display = pygame.display.set_mode((
            self.window['window_size'][0],
            self.window['window_size'][1]
        ))
        pygame.display.set_caption('rds simple simulator')
        self.clock = pygame.time.Clock()

    def update(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.loop = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    self.loop = False
                elif event.key == pygame.K_SPACE:
                    if self.robot.running:
                        self.robot.stop()
                    else:
                        self.robot.start()
                elif event.key == pygame.K_b:
                    if self.robot.check_battery:
                        if self.robot.recharge():
                            print(f"battery: {self.robot.sensor['battery']}")
                        else:
                            print(f"imposible recargar")

        if self.environment is not None:
            self.environment.update()
        if self.robot is not None:
            self.robot.update()
        if self.environment is not None:
            self.environment.re_update()
        pygame.display.update()
        # tick
        self.clock.tick(self.window['fps'])

