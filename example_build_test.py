import tiles
import json

# Here you basically say how many tiles away from the projectile source each guide is.
# Use the format [distance:"left" or "right"]
upgrades = [
    i
    for i in open('upgrades.txt', 'r').read().split('\n')
    if len(i) > 0 and i[0] != '#'
]
world_info = {}

# print(upgrades)

example = tiles.ship(12,  upgrades, world_info)

# example.set_build(["add projectile"]*3+["clone"])
example.set_build(
    ['add 100 dmg']
    + ['add projectile'] * 2
    + ['clone']
    + ['2x dmg'] * 6
)
# print(example.build)
ans = example.rate_build(1000)
print(json.dumps(ans, indent=4))
