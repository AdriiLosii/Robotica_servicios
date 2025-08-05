#!/usr/bin/python
# encoding: utf-8

from random import randint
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
my_floorplan = basic_floorplan(my_simulation, "cfg_0.py", debugging = False)
my_simulation.register_static_objects(my_floorplan)

my_robot = basic_vacuum(my_simulation, (3, 3), 0, debugging = False)
my_robot.set_stop_when_collision()
#my_robot.set_rotate_when_collision()
my_robot.set_simulate_battery_status(False)
my_simulation.register_robot(my_robot)

my_robot.start()

my_simulation.loop = True
while my_simulation.loop:

    # move robot randomly
    while my_robot.check_collision():
        my_robot.rotate(randint(-90, 90))
        #my_simulation.update()

    #
    # update world
    # press Q to quit, B to recharge and SPACE to stop/run
    #
    my_simulation.update()

# end
pygame.quit()

# exit stats
if my_robot.collisions > 0:
    print(f"el robot se ha golpeado {my_robot.collisions} veces")

if my_robot.check_battery:
    print(f"nivel de batería final: {my_robot.sensor['battery']}")

