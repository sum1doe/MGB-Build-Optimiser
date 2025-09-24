import copy
import json
import tiles
import random

upgrades = [
    i
    for i in open('upgrades.txt', 'r').read().split('\n')
    if len(i) > 0 and i[0] != '#'
]
world_info = {
    'tier': 1300,
    'num_ejectors':17,
    'num_empty':15,
    'playtime':200
}


possible_parts = [
    i
    for i in open('tiles.txt', 'r').read().split('\n')
    if len(i) > 0 and i[0] != '#'
]
possible_parts.pop(possible_parts.index('left'))
possible_parts.pop(possible_parts.index('right'))

# Example here is a transmitter
ship_len = 50
base_build = (
    ['empty'] * 7
    + ['left'] * 2
    + ['empty'] * 5
    + ['right'] * 2
    + ['empty'] * 6
    + ['right']
    + ['empty'] * 3
    + ['left']
    + ['Empty']
    + ['empty'] * 3
    + ['left'] * 2
    + ['empty'] * 3
    + ['left']
    + ['Empty']
    + ['empty'] * 5
)


ship_obj = tiles.ship(len(base_build), upgrades, world_info)
ship_obj.set_build(base_build, possible_parts)

best = copy.deepcopy(ship_obj.build)
best_score = ship_obj.rate_build(1000)["sum"]


def iterate(ship, tries_per_iter=1000):
    global best, best_score, possible_parts

    ship.build.shuffle()
    ans = ship.rate_build(tries_per_iter)

    if ans["sum"] > best_score:
        best = copy.deepcopy(ship.build)
        best_score = ans["sum"]

    if random.random() < 0.1:
        ship.set_build(best.build, possible_parts)


while True:
    for i in range(10):
        print(i, end = "", flush = True)
        iterate(ship_obj)
    print(best_score)
    best.compare_with(ship_obj.build)
