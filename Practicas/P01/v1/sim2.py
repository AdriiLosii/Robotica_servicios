#!/usr/bin/pyton
# encoding: utf-8

import pygame
from pygame.locals import *

from sim_board_models import sim_floorplan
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

    # update status
    my_floorplan.update(screen)
    pygame.display.update()

pygame.quit()

