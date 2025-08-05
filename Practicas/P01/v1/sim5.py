#!/usr/bin/pyton
# encoding: utf-8

import pygame
from pygame.locals import *

from sim_board_models import sim_floorplan
from sim_platform_models import sim_mobile
from random import randint

# user defined
screen_size = (600, 600)
FPS = 30

pygame.init()

screen = pygame.display.set_mode((screen_size[0], screen_size[1]))
clock = pygame.time.Clock()

pygame.display.set_caption("rds")

# init models
my_floorplan = sim_floorplan(screen_size, "floorplan.txt", "objects_list.txt")
my_robot = sim_mobile((450, 450), 6, my_floorplan)

#my_robot.stop_when_obstacles()  # default
my_robot.rotate_when_obstacles()

my_robot.start()

#
# press Q to quit
#
loop = True
while loop:

    clock.tick(FPS)

    #
    # check keyboard
    #
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            loop = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_q:
                loop = False

        # teleoperation
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                my_robot.rotate(1)
            elif event.key == pygame.K_RIGHT:
                my_robot.rotate(-1)
            elif event.key == pygame.K_UP:
                my_robot.start()
            elif event.key == pygame.K_SPACE:
                if my_robot.status['running']:
                    my_robot.stop()
                else:
                    my_robot.start()
        elif event.type == pygame.KEYUP:
            if event.key == pygame.K_UP:
                my_robot.stop()

    # update status
    my_floorplan.update(screen)
    my_robot.update(screen)
    pygame.display.update()

pygame.quit()

# exit stats
if my_robot.status['n_collisions'] > 0:
    print("el robot se ha golpeado {} veces".format(my_robot.status['n_collisions']))

