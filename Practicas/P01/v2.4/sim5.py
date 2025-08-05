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
my_floorplan = basic_floorplan(my_simulation, "cfg_1.py", debugging = False)
my_simulation.register_static_objects(my_floorplan)

my_robot = basic_vacuum(my_simulation, (3, 3), 0, debugging = True)
my_robot.set_stop_when_collision()
#my_robot.set_rotate_when_collision()
my_robot.set_simulate_battery_status(True)
my_simulation.register_robot(my_robot)

my_robot.start()

my_simulation.loop = True
while my_simulation.loop:

    # teleoperation
    for event in pygame.event.get():
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                my_robot.rotate(15)
            elif event.key == pygame.K_RIGHT:
                my_robot.rotate(-15)
            elif event.key == pygame.K_UP:
                my_robot.start()
        elif event.type == pygame.KEYUP:
            if event.key == pygame.K_UP:
                my_robot.stop()

        # este gestor de eventos (teclado) bloquea al que hay definido
        # en simulation.update(); se añaden los casos de Q, B y SPACE
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if my_robot.running:
                    my_robot.stop()
                else:
                    my_robot.start()
            elif event.key == pygame.K_q:
                my_simulation.loop = False
            elif event.key == pygame.K_b:
                if my_robot.check_battery:
                    if my_robot.recharge():
                        print(f"battery: {my_robot.sensor['battery']}")
                    else:
                        print(f"imposible recargar")

        elif event.type == pygame.QUIT:
            my_simulation.loop = False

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

