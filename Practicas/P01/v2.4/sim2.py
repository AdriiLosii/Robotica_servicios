#!/usr/bin/python
# encoding: utf-8

import pygame
from pygame.locals import *

import rds_controls
from rds_environment import basic_floorplan
from rds_platforms import basic_vacuum

# user defined data
display_size = (800, 800)
#dispay_density = 10 # pixels per meter
dispay_density = -1 # auto
FPS = 15

# init system
my_simulation = rds_controls.coordinator(display_size, dispay_density, FPS)
my_simulation.start()

# init models
my_floorplan = basic_floorplan(my_simulation, "cfg_2.py", debugging = True)
my_simulation.register_static_objects(my_floorplan)

my_simulation.loop = True
while my_simulation.loop:

    #
    # update world
    # press Q to quit and SPACE to stop/run
    #
    my_simulation.update()

# end
pygame.quit()

