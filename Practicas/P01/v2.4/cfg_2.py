#!/usr/bin/python
# encoding: utf-8

# symbols
#   # walls
#   | vertical windows
#   - horizontal windows
#   = horizontal door
#   space blank
#   + blank
#   * blank
#   O punto de recarga

config_walls = [
    '###################',
    '#              +++|',
    '# +++++++++    +++|',
    '# +++++++++    +++|',
    '# +++++++++    +++|',
    '# +**++++++       #-----#',
    '# +**++++++             #',
    '# +++++++++             #',
    '#                       #',
    '##====##                #',
    '       |                #',
    '       |                #',
    '       |                #',
    '       |                #',
    '       |                #',
    '#------#                #',
    '#                       #',
    '#      +++              #',
    '#      +++              #',
    '#      +++              #',
    '# ++++                  #',
    '# ++++**                #',
    '# ++++**              OO#',
    '# ++++                OO#',
    '#########################'
]

config_static_objects = [
    {
        'ignore': True,             # ignore in collisions check
        'level': -1,                # -1 = below the robot, 1 = above the robot
        'position': (6.5, 5),       # position (x, y) in meters of center cell
        'size': (9, 6),             # size (w, h) in meters
        'type': 'clothes',          # text identifier
        'file': './img/carpet.png'  # image file
    },
    {
        'position': (4, 6),
        'size': (2, 2),
        'type': 'clothes',
        'file': './img/shoes.png'
    },
    {
        'position': (4, 22),
        'size': (2, 2),
        'type': 'plant',
        'file': './img/plant-base.png'
    },
    {
        'ignore': True,
        'level': 1,
        'position': (4, 22),
        'size': (4, 4),
        'type': 'plant',
        'file': './img/plant-upper.png'
    },
    {
        'position': (17, 3),
        'size': (2, 2),
        'type': 'plant',
        'file': './img/plant-base.png'
    },
    {
        'ignore': True,
        'level': 1,
        'position': (17, 3),
        'size': (4, 4),
        'type': 'plant',
        'file': './img/plant-upper.png'
    },
    {
        'position': (7, 22),
        'size': (2, 2),
        'type': 'plant',
        'file': './img/cactus.png'
    },
    {
        'position': (13, 12.5),
        'size': (3.75, 2.5),
        'type': 'person',
        'file': './img/persona-base.png'
    },
    {
        'ignore': True,
        'level': 1,
        'position': (15, 11),
        'size': (6, 6),
        'type': 'person',
        'file': './img/persona-upper.png'
    },
]

