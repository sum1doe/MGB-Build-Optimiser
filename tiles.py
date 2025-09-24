import json
import random
import typing


def reset_upgrades_file():
    content = [
        '+1 dmg.1',
        '+1 dmg.2',
        '10x dmg.1',
        '10x dmg.2',
        'rnd dmg.1',
        'rnd dmg.2',
        'charger.1',
        'tier damage.1',
        'tier damage.2',
        'dmg comeback.1',
        'dmg stockpile.1',
        'combine 10.2',
        '100 dmg.1',
        '100 dmg.2',
        'ejector dmg.1',
        'guided dmg.1',
        'left.1',
        'right.1',
        'source.1',
    ]
    file = open('upgrades.txt', 'w')
    file.write('\n'.join(content))
    file.close()


def reset_tiles_file():
    content = [
        '+1 dmg',
        '2x dmg',
        '10x dmg',
        'random dmg',
        'charger',
        'add projectile',
        'tier damage',
        'damage comeback',
        'damage stockpile',
        'combine 10',
        'criss cross',
        'guided dmg',
        'add 100 dmg',
        'ejector dmg',
        'sparse dmg',
        'clone',
        'left',
        'right',
        'empty', 
    ]
    file = open('tiles.txt', 'w')
    file.write('\n'.join(content))
    file.close()


class Build:
    def __init__(self, build, moveable_parts):
        self.moveable_parts = moveable_parts
        self.legendary_list = [
                'tier damage',
                    'damage comeback',
                    'damage stockpile',
                    'combine 10',
                    'criss cross',
                    'guided dmg',
                    'add 100 dmg',
                    'ejector dmg',
                    'sparse dmg',
                    'clone',
                ]
        self.set_build(build)

    def set_build(self, build):
        if type(build) == type(self):
            build = build.build
        self.build = build
        self.immutable = [j in self.moveable_parts for j in self.build]
        self.mutable = [
            j
            for j in range(len(self.build))
            if self.build[j] in self.moveable_parts
        ]

    def shuffle(self):
        choice = random.choice(self.moveable_parts)
        while True:
            if choice in self.build and choice in self.legendary_list:
                choice = random.choice(self.moveable_parts)
            else:
                break


        self.build[
            self.mutable[random.randint(0, len(self.mutable)-1)]
        ] = choice

    def compare_with(self, other):
        a = str(self)
        print(a)
        b = str(other)
        print(f"\033[{a.count("\n")+1}A", end = "", flush = True)
        print("\n\t\t\t\t".join(b.split("\n")))

    def __str__(self):
        if len(self.build) == 0:
            return 'This build is empty.'

        out_string = ''

        prev = self.build[0]
        count = 1
        for i in self.build[1:] + ['']:
            if i == prev:
                count += 1
                continue

            if count > 1:
                out_string += f'\n{count: >5}x {prev}'
            else:
                out_string += f'\n{' '*7}{prev}'
            count = 1
            prev = i

        if count > 1:
            out_string += f'\n{count: >5}x {prev}'
        else:
            out_string += f'\n{' '*7}{prev}'
        return out_string

    def __getitem__(self, index):
        return self.build[index]

    def __len__(self):
        return len(self.build)

    def count(self, target):
        return self.build.count(target)

    def find(self, target):
        return self.build.index(target)


class ship:
    def __init__(self, path_length, upgrades, world_info={}):
        self.len = path_length
        self.projectiles = []
        self.salvo = []

        self.upgrades = upgrades
        self.world_info = world_info

        self.reset()
        self.set_build(['empty'] * self.len, [])

        self.legendary_list = [
                'tier damage',
                    'damage comeback',
                    'damage stockpile',
                    'combine 10',
                    'criss cross',
                    'guided dmg',
                    'add 100 dmg',
                    'ejector dmg',
                    'sparse dmg',
                    'clone',
                ]


    def reset(self):
        # ongoing counters
        self.guide_mod = False
        self.prev_guide = None

        self.chargers = {}
        self.prev = 0
        self.combiner = []
        self.combiner_prev = 0

    def set_build(self, build, moveable_parts):
        if self.len > len(build):
            build += ['empty'] * (self.len - len(self.build))

        if self.len < len(build):
            build = build[: self.len]
            print(
                'The build you entered was too long, it has been auto-trimmed'
            )
        self.build = Build(build, moveable_parts)

    def sim(self, rounds):
        for _ in range(rounds):
            self.eval_salvo()

    def rate_build(self, rounds):
        self.reset()
        self.sim(rounds)

        return self.salvo_info(source=self.projectiles)

    def eval_tile(self, tile, index):
        match tile:
            case '+1 dmg':
                self.simple_dmg()
            case '2x dmg':
                self.crit_2x()
            case '10x dmg':
                self.crit_10x()
            case 'random dmg':
                self.crit_random()
            case 'charger':
                self.charger(index)
            case 'add projectile':
                self.proj_inc()
            case 'tier damage':
                self.leg_tier_damage()
            case 'damage comeback':
                self.leg_dmg_comeback()
            case 'damage stockpile':
                self.leg_dmg_stockpile()
            case 'combine 10':
                self.leg_combine10()
            case 'criss cross':
                self.leg_crisscross()
            case 'guided dmg':
                self.leg_guided_dmg()
            case 'add 100 dmg':
                self.leg_100_dmg(index)
            case 'ejector dmg':
                self.leg_ejector_dmg()
            case 'sparse dmg':
                self.leg_sparse_dmg()
            case 'clone':
                self.leg_clone()
            case 'left':
                self.left()
            case 'right':
                self.right()
            case 'empty':
                pass
            case 'Empty':
                pass
            case _:
                print(f'Tile type {tile} used but unknown.')

    def simple_dmg(self):
        dmg_boost = 1
        if '+1 dmg.1' in self.upgrades:
            dmg_boost += 5
        if '+1 dmg.2' in self.upgrades:
            dmg_boost += self.build.count('+1 dmg') * 20

        for i in range(len(self.salvo)):
            self.salvo[i]['dmg'] += dmg_boost

    def crit_2x(self):
        dmg_boost = 2.5 if '2x dmg.2' else 2
        probability = 0.4 if '2x dmg.1' else 0.33
        for i in self.salvo:
            if random.random() < probability:
                i['dmg'] *= dmg_boost

    def crit_10x(self):
        dmg_boost = (
            30
            if '10x dmg.2' in self.upgrades
            else (20 if '10x dmg.1' in self.upgrades else 10)
        )
        probability = 0.04
        for i in self.salvo:
            if random.random() < probability:
                i['dmg'] *= dmg_boost

    def crit_random(self):
        dmg_boost = [0] + 9 * [1] + [2, 3, 4]
        if 'rnd dmg.1' in self.upgrades:
            dmg_boost = 2 * [0] + 4 * [1] + 2 * [2] + 2 * [3] + [4]

        chosen = random.choice(dmg_boost)
        if 'rnd dmg.2' in self.upgrades and chosen == 0:
            chosen = random.choice(dmg_boost) * 0.85

        for i in self.salvo:
            i['dmg'] *= chosen

    def charger(self, index):
        if not index in self.chargers:
            self.chargers[index] = 0

        stored = 0.3 if 'charger.1' in self.upgrades else 0.2
        for i in self.salvo:
            self.chargers[index] += stored * i['dmg']
            dmg_boost = 0.1 * self.chargers[index]
            self.chargers[index] -= dmg_boost
            i['dmg'] += dmg_boost

    def proj_inc(self):
        for i in self.salvo:
            if 'clone' in i.keys():
                continue

            self.salvo.append({'dmg': i['dmg'], 'clone': True})

    def leg_tier_damage(self):
        if not 'tier' in self.world_info:
            print(
                "Please add your completed world tier into the args if you're going to use the legendery item Tier Damage"
            )

        tier_percent = 0.1
        if 'tier damage.1' in self.upgrades:
            tier_percent = 0.15
        dmg_boost = self.world_info['tier'] * tier_percent

        if 'tier damage.2' in self.upgrades:
            if not 'playtime' in self.world_info:
                print(
                    "Please add your playtime (in hours) into the args if you're going to use the legendery item Tier Damage with upgrades."
                )

            tmp = 2 * (self.world_info['playtime'] // 1)
            tmp = 400 if tmp > 400 else tmp

            dmg_boost += tmp

        for i in self.salvo:
            i['dmg'] += dmg_boost

    def leg_dmg_comeback(self):
        dmg_boost = 6 if 'dmg comeback.1' in self.upgrades else 4

        for i in self.salvo:
            if i['dmg'] < self.prev:
                i['dmg'] *= dmg_boost
                self.prev = i['dmg']

    def leg_dmg_stockpile(self):
        if not 'num_empty' in self.world_info:
            print(
                'I require "num_empty" tiles to be passed in world_info for args'
            )
        count = self.build.count('empty') + self.world_info['num_empty']

        if 'dmg stockpile.1' in self.upgrades:
            for tile in self.build:

                if tile in self.legendary_list:
                    count += 1

    def leg_combine10(self):
        self.combiner.extend(self.salvo)
        self.salvo = []

        while len(self.combiner) > 10:
            dmg = 0
            for i in range(0, 10):
                # Unsure how exactly the upgrade here works. I'm gonna assume it compares small projectiles.
                if 'combine 10.2' in self.upgrades:
                    a = self.combiner.pop(0)["dmg"]
                    dmg += max(self.combiner_prev, a)
                    self.combiner_prev = a
                else:
                    dmg += self.combiner.pop(0)

            self.salvo.append({'dmg': dmg})

    def leg_crisscross(self):
        return
        # print(
            # 'Warning, the criss cross tile has a range of damage. Thus I assume it turns some random number of times before hand and give the projectile that expected (exponential) buff'
        # )
        if 'combine 10' in self.build and self.build.find(
            'criss cross'
        ) < self.build.find('combine 10'):
            print(
                "Warning: Put the criss cross AFTER the combiner. The combiner WILL eat this one's damage."
            )

        # I'm unsure if this buff is exponential or not. It occurs often thougu.

        for i in self.salvo:
            dmg_boost = 1.05 ** (random.choice(range(0, 21)))
            i['post_dmg'] = dmg_boost

    def leg_guided_dmg(self):
        # My understanding of the tile here might be incorrect
        self.guide_mod = True

    def leg_100_dmg(self, index):
        dmg_boost = 100

        if '100 dmg.1' in self.upgrades:
            dmg_boost += 100
        if '100 dmg.2' in self.upgrades:
            dmg_boost += 50 * (index + 1)

        for i in self.salvo:
            i['dmg'] += dmg_boost

    def leg_ejector_dmg(self):
        if 'num_ejectors' not in self.world_info:
            print('Need the number of ejectors in the world_info parameter')

        dmg_boost = 10

        if 'ejector dmg.1' in self.upgrades:
            dmg_boost += 30

        dmg_boost *= self.world_info['num_ejectors']

        for i in self.salvo:
            i['dmg'] += dmg_boost

    def leg_sparse_dmg(self):
        # I'm incredibly not sure about this one. I'm also fairly certain it won't ever be worth it.
        # From testing, the slow end limit seems to be about 1.5 proj/sec
        # The fast end seems to be about ?
        # I don't get this one. I'm gonna say meh and ignore it.
        pass

    def leg_clone(self):
        self.salvo.extend(self.salvo)

    def left(self):
        if 'left.1' in self.upgrades:
            for i in self.salvo:
                i['dmg'] += 5

        if not self.guide_mod:
            return

        if 'guided dmg.1' in self.upgrades:
            for i in self.salvo:
                i['dmg'] *= 1.1
            return

        if self.prev_guide == 'right':
            for i in self.salvo:
                i['dmg'] *= 1.1

        self.prev_guide == 'left'

    def right(self):
        if 'right.1' in self.upgrades:
            for i in self.salvo:
                i['dmg'] += 5

        if not self.guide_mod:
            return

        if 'guided dmg.1' in self.upgrades:
            for i in self.salvo:
                i['dmg'] *= 1.1
            return

        if self.prev_guide == 'left':
            for i in self.salvo:
                i['dmg'] *= 1.1

        self.prev_guide == 'right'

    def eval_salvo(self):
        self.salvo = [{'dmg': 1}]
        if 'source.1' in self.upgrades:
            self.salvo[0]['dmg'] += 5

        self.guide_mod = False
        self.prev_guide = None

        for i in range(self.len):
            self.eval_tile(self.build[i], i)
            # print(
            # self.build[i],
            # self.salvo_info(settings=['count', 'min', 'max']),
            # )

        self.projectiles.extend(self.salvo)

    def salvo_info(
        self,
        source=None,
        settings=['sum', 'count', 'mean', 'sdev', 'min', 'max'],
    ):

        if source is None:
            source = self.salvo

        if len(source) == 0:
            return {'sum':0, 'count':0, 'mean':0, 'sdev':0, 'min':0, 'max':0}

        temp = {}
        dmg_arr = [i['dmg'] for i in source]

        temp['sum'] = sum(dmg_arr)
        temp['count'] = len(dmg_arr)
        temp['mean'] = temp['sum'] / (temp['count'] if temp['count'] != 0 else 1)

        temp['sdev'] = (
            sum([(i - temp['mean']) ** 2 for i in dmg_arr]) / (temp['count'] if temp['count'] != 0 else 1)
        ) ** 0.5

        temp['min'] = min(dmg_arr)
        temp['max'] = max(dmg_arr)

        output = {}
        for i in settings:
            output[i] = temp[i]

        return output
