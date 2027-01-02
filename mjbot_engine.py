import random


class Game:
    round = 0

    def __init__(self):


        self.sticks = []
        self.balls = []
        self.characters = []
        self.winds = []
        self.dragons = []
        self.flowersA = []
        self.flowersB = []
        
        self.wall = []
        self.discards = []
        
        self.P1H = []
        self.P2H = []
        self.P3H = []
        self.P4H = []

 
        for n in range(1, 10): # n = 1,2,3,4,5,6,7,8,9
            for copy in range(4):
                self.sticks.append("S" + str(n))
                self.balls.append("B" + str(n))
                self.characters.append("C" + str(n))
 
        for n in range(1, 5):
            for copy in range(4):
                self.winds.append("W" + str(n))
 
        for n in range(1, 4):
            for copy in range(4):
                self.dragons.append("D" + str(n))
 
        for n in range(1, 5):
            self.flowersA.append("FA" + str(n))
            self.flowersB.append("FB" + str(n))
 
        # List of lists, grouped by category
        all_tiles = [self.sticks, self.balls, self.characters, self.winds, self.dragons, self.flowersA, self.flowersB]
 
        # Flatten into one list
        self.wall = []
        for group in all_tiles:
            for tile in group:
                self.wall.append(tile)

        #shuffle the wall
        random.shuffle(self.wall)
        # Player 1 (index 0) is waiting on D1 and draws it first from the wall.




        self.P1H = self.wall[0:13]
        self.wall = self.wall[13:]
        self.P2H = self.wall[0:13]
        self.wall = self.wall[13:]
        self.P3H = self.wall[0:13]
        self.wall = self.wall[13:]
        self.P4H = self.wall[0:13]
        self.wall = self.wall[13:]

        self.player_hands = [self.P1H, self.P2H, self.P3H, self.P4H]


        self.player_tiles_shown = [[], [], [], []]
        self.player_faan = [0, 0, 0, 0]

        # initial fower check:
        for who in range(4):
            for flower in self.flowersA + self.flowersB:
                if flower in self.player_hands[who]:
                    self.player_hands[who].remove(flower)
                    self.player_tiles_shown[who].append(flower)
                    self.draw_tile(who)

                    if flower[2] == str(who+1):
                        self.player_faan[who] += 1

    def draw_tile(self, players_turn):
        drawn_tile = self.wall.pop(0)

        if drawn_tile in self.flowersA or drawn_tile in self.flowersB:
            self.player_tiles_shown[players_turn].append(drawn_tile)

            self.faan_count(players_turn, True, None) # self_draw = True
                            
            if len(self.wall) > 0:
                self.draw_tile(players_turn)
        else:
            self.player_hands[players_turn].append(drawn_tile)
            self.faan_count(players_turn, True, None) # self_draw = True

    def discard_tile(self, players_turn):
        hand = self.player_hands[players_turn]
        discarded_tile = self.Bots[players_turn].discard(hand.copy(), self.discards.copy(),[s.copy() for s in self.player_tiles_shown], players_turn) # the tile the bot picks
        hand.remove(discarded_tile)
        self.discards.append(discarded_tile)

    def kong_check(self, players_turn):
        last_discarded_tile = self.discards[-1]

        for who in range(4):
            if who not in [players_turn]: # if the player isnt the one who discarded
                hand = self.player_hands[who]

                if hand.count(last_discarded_tile) == 3:
                    if self.Bots[who].kong(): # if bot returns true:
                        self.player_hands[who].append(last_discarded_tile)
                        self.discards.pop()
                        for i in range(4): # add to shown tiles
                            self.player_hands[who].remove(last_discarded_tile)
                            self.player_tiles_shown[who].append(last_discarded_tile)

                        return who # return the player who konged
        return None

    def pong_check(self, players_turn):
        last_discarded_tile = self.discards[-1]

        for who in range(4):
            if who not in [players_turn]: # if the player isnt the one who discarded
                hand = self.player_hands[who]

                if hand.count(last_discarded_tile) == 2:
                    if self.Bots[who].pong(last_discarded_tile): # if bot returns true:
                        self.player_hands[who].append(last_discarded_tile)
                        self.discards.pop()
                        for i in range(3): # add to shown tiles
                            self.player_hands[who].remove(last_discarded_tile)
                            self.player_tiles_shown[who].append(last_discarded_tile)

                        return who # return the player who ponged
        return None

    def chi_check(self, players_turn):
        last_discarded_tile = self.discards[-1]
        who = (players_turn + 1) % 4 # only the next player can chi
        hand = self.player_hands[who]

        if last_discarded_tile[0] in ["S", "B", "C"]:
            suit = last_discarded_tile[0]
            n = int(last_discarded_tile[1])
            pairs = [(n - 2, n - 1), (n - 1, n + 1), (n + 1, n + 2)] # [(2,3), (3,5), (4,5)] for example
            runs = []

            for a, b in pairs:
                if (suit + str(a)) in hand and (suit + str(b)) in hand:
                    runs.append([suit + str(a), suit + str(b), last_discarded_tile])# runs = [[S2, S3, S4], [S3, S5, S4], [S5, S6, S4]] for example

            

            if len(runs) > 0:
                which_chi = self.Bots[who].chi(runs) # bot picks a chi: 0, 1, 2 or None
                if which_chi is not None:

                    self.player_hands[who].append(self.discards.pop())

                    for tile in runs[which_chi]: 
                        self.player_tiles_shown[who].append(tile) #add picked run to shown tiles
                        self.player_hands[who].remove(tile) # remove run from hands
                    return True
        return False
 
    def hu_check(self,players_turn):
        #basically just check the tiles in the hand r all in triplets or a pair
        #then check the rest r in runs (this is hard i think)
        # then check if this would be 3 points 
        #then ask if bot wants to hu
        # win
        last_discarded_tile = self.discards[-1]
        for who in range(4):
            if who not in [players_turn]:
                hand = self.player_hands[who] + [last_discarded_tile]

                for tile in hand:  # tile = S2 for expmle 
                    #CHECK WITH EVERY PAIR INDIVIDUALLY FOR WIN
                    if hand.count(tile) >= 2:
                        for i in range (2): #removes pair from hand
                            hand.remove(tile) 

                        for honours in self.winds + self.dragons: # for tiles in [hand - pair] 
                            if  hand.count(honours) >= 3:
                                while honours in hand:
                                    hand.remove(honours)# removes all the honours that r tripleted/konged

                    # check if smallest suit is a triplet or run
                    while len(hand) > 0:

                        if any(t[0] in "WD" for t in hand):   # if a honour is left skip trying this pair
                            break 

                        smallest = hand[0] # find smallest suit (this block)
                        for stile in hand:
                            if int(stile[1]) < int(smallest[1]):
                                smallest = stile

                        if hand.count(smallest) >= 3: # find tripet cus if theres more than 3 theres at least a pong there
                            for n in range (3):
                                hand.remove(smallest) 

                        else: # if no triplets: try runs
                            s_suit = smallest[0]
                            s_n = smallest[1]

                            if (s_suit + str(int(s_n) +  1)) in hand and (s_suit + str(int(s_n) + 2)) in hand:
                                hand.remove(s_suit + str(int(s_n) +  1))
                                hand.remove(s_suit + str(int(s_n) +  2))
                                hand.remove(smallest)  # its 4 lines ik its chopped sybau
                            else:
                                break # exit inner while loop - stop checking
                                # this player cant hu with this particular pair


                    if len(hand) < 1: # if it passed screening
                        if self.faan_count(who, False, last_discarded_tile) >= 3: # self_draw = False
                            if self.Bots[who].hu(last_discarded_tile):
                                return who



        # if it does all that and continues: theres no hu
        return None # checked everyone - no hu

    def self_draw_check(self,players_turn):
        hand = self.player_hands[players_turn].copy()

        for tile in hand:  # tile = S2 for expmle 
            #CHECK WITH EVERY PAIR INDIVIDUALLY FOR WIN

            if hand.count(tile) >= 2:
                for i in range (2): #removes pair from hand
                    hand.remove(tile) 

                for honours in self.winds + self.dragons: # for tiles in [hand - pair] 
                    if hand.count(honours) >= 3:
                        while honours in hand:
                            hand.remove(honours)# removes all the honours that r tripleted/konged
 
            # check if smallest suit is a triplet or run
            while len(hand) > 0:


                if any(t[0] in "WD" for t in hand):   # if a honour is left skip trying this pair
                    break 

                smallest = hand[0] # find smallest suit (this block)
                for stile in hand:
                    if int(stile[1]) < int(smallest[1]):
                        smallest = stile

                if hand.count(smallest) >= 3: # find tripet cus if theres more than 3 theres at least a pong there
                    for n in range (3):
                        hand.remove(smallest) 

                else: # if no triplets: try runs
                    s_suit = smallest[0]
                    s_n = smallest[1]

                    if (s_suit + str(int(s_n) +  1)) in hand and (s_suit + str(int(s_n) + 2)) in hand:
                        hand.remove(s_suit + str(int(s_n) +  1))
                        hand.remove(s_suit + str(int(s_n) +  2))
                        hand.remove(smallest)  # its 4 lines ik its chopped sybau
                    else:
                        break # exit inner while loop - stop checking
                        # this player cant hu

            if len(hand) < 1: # if it passed screening
                if self.faan_count(players_turn, True, None) >= 3: # self_draw = True , extra_tile = False
                    if self.Bots[players_turn].self_draw():
                        return True



        # if it does all that and continues: theres no win
        return None # checked everyone - no win

    def faan_count(self, players_turn, self_draw, extra_tile): # used after check if hu/self_draw is possible 

            hand = self.player_hands[players_turn] + self.player_tiles_shown[players_turn]
            if extra_tile is not None:
                hand = hand + [extra_tile]
            faan = 0

            reasons = self.faan_reasons = []
            def add(name, points):
                reasons.append("%s +%d" % (name, points))
                return points


            earned_flowers = []
            for tile in self.player_tiles_shown[players_turn]:
                if tile in self.flowersA + self.flowersB:
                    earned_flowers.append(tile)

            for flower in earned_flowers:
                # normal counting flower
                if flower[2] == str(players_turn+1):
                    faan += add("Seat flower", 1)
                
                # if 7 flowers - 3 faan win 
                n_flowers = 0
                for flower in self.flowersA + self.flowersB:
                    if flower in self.player_tiles_shown[players_turn]:
                        n_flowers += 1
                if n_flowers >= 7:
                    faan += add("Seven flowers", 2) #self draw is added in faan_count 
                    return faan

            #all concealed = 1 point (these are together)
            # player_tiles_shown is just flowers = 1 point
            all_conceal = True
            no_flowers = True
            if self.player_tiles_shown[players_turn] is not None:
                for tile in self.player_tiles_shown[players_turn]:
                    if tile[0] != 'F':
                        all_conceal = False
                    elif tile[0] == 'F':
                        no_flowers = False
            if all_conceal:
                faan += add("Concealed", 1)
            if no_flowers:
                faan += add("No flowers", 1)

            #all flowersA or all flowersB = 1 point each
            all_flowersA = 0
            for flowers in self.flowersA:
                if flowers in self.player_tiles_shown[players_turn]:
                    all_flowersA += 1
            if all_flowersA == 4:
                faan += add("All A flowers", 1)

            all_flowersB = 0
            for flowers in self.flowersB:
                if flowers in self.player_tiles_shown[players_turn]:
                    all_flowersB += 1
            if all_flowersB == 4:
                faan += add("All B flowers", 1)



            # removes flowers cus theyve been counted
            for flower in self.flowersA + self.flowersB:
                if flower in hand:
                    hand.remove(flower) 

            '''hands'''
            
            # all tiles are pongs or kongs = 3 points
            all_triplets = False
            for tile in hand: 
                p_hand = hand.copy()
                #CHECK WITH EVERY PAIR INDIVIDUALLY FOR WIN
                if p_hand.count(tile) >= 2:
                    for i in range (2): #removes pair from hand
                        p_hand.remove(tile) 

                    for t_tile in set(p_hand): # for tiles in [hand - pair] 
                        if  p_hand.count(t_tile) >= 3:
                            while t_tile in p_hand:
                                p_hand.remove(t_tile)# removes all the tiles that r tripleted/konged

                if len(p_hand) < 1: # if it passed screening
                    all_triplets = True # all tiles are pongs/kongs = 3 point

            if all_triplets:
                faan += add("All triplets", 3)

            # all tiles are runs (pair can be any) = 1 point
            for tile in hand:
                if tile in self.winds + self.dragons:
                    break
                else:                
                    r_hand = hand.copy()
                    if hand.count(tile) >= 2:
                        for i in range (2): #removes pair from hand
                            r_hand.remove(tile)
                    
                        while len(r_hand) > 0:
                            smallest = r_hand[0] # find smallest suit (this block)
                            for stile in r_hand:
                                if int(stile[1]) < int(smallest[1]):
                                    smallest = stile
                        
                            s_suit = smallest[0]
                            s_n = smallest[1]

                            if (s_suit + str(int(s_n) +  1)) in r_hand and (s_suit + str(int(s_n) + 2)) in r_hand:
                                r_hand.remove(s_suit + str(int(s_n) +  1))
                                r_hand.remove(s_suit + str(int(s_n) +  2))
                                r_hand.remove(smallest)  # its 4 lines ik its chopped sybau
                            else:
                                break # exit inner while loop - stop checking
                                # not all_runs with this particular pair
                            
                        if len(r_hand) < 1:
                            faan += add("All runs", 1)
                            break

            # all 1s, 9s, honours = 1 extra point
            all_19_honours = True
            for tile in hand:
                if tile[1] not in ['1', '9'] and tile not in self.dragons + self.winds:
                    all_19_honours = False
            if all_19_honours:  
                faan += add("1s, 9s and honours", 1)

            
            # all one suit /w hounours = 3 points
            # all one suit no honours = 7 points
            all_one_suit_p = True
            for tile in hand:
                if tile in self.dragons + self.winds and tile in hand:
                    all_one_suit_p = False

            
            all_one_suit = True
            c_hand = hand.copy()
            for tile in self.winds + self.dragons:
                while tile in c_hand:
                    c_hand.remove(tile)

            #now c_hand = hand-honours
            for tile in c_hand:
                if tile[0] not in c_hand[0][0]:
                    all_one_suit = False

            if all_one_suit:
                faan += add("One suit", 3)
                if all_one_suit_p:
                    faan += add("No honours", 4)


            '''capped at 10'''
            # only honours
            all_honours = True
            
            for tile in hand:
                if tile not in self.dragons + self.winds:
                    all_honours = False
            if all_honours:
                reasons.clear()
                faan = add("All honours", 10)
                return faan

            # triplets of 9s and 1s only - no honours
            no_honours_19  = True
            for tile in hand:
                if tile in self.dragons + self.winds or tile[1] not in [1,9]:
                    no_honours_19 = False
            if no_honours_19:
                reasons.clear()
                faan = add("All 1s and 9s", 10)
                return faan


            '''capped at 13'''
            #pungs and kongs of all four winds (aka if theres two or more of [not winds])
            not_winds = 0
            for tile in hand:
                if tile not in self.winds:
                    not_winds += 1              
            
            if not_winds == 2:
                reasons.clear()
                faan = add("Four winds", 13)
                return faan
            #thirteen orphans
            orphans = ['B1','C1','S1','B9','C9','S9','D1','D2','D3','W1','W2','W3','W4']
            if sorted(hand) == sorted(orphans):
                reasons.clear()
                faan = add("Thirteen orphans", 13)
                return faan
            # four kongs + pair = 18 tiles
            if len(hand) == 18:
                reasons.clear()
                faan = add("Four kongs", 13)
                return faan


            '''extras'''

            #self_draw = True = 1 point
            if self_draw:
                faan += add("Self-draw", 1)


            
            # dragons that have 3 or more of the same = 1 point each
            d_hand = hand.copy()
            for dragon in self.dragons:
                if  d_hand.count(dragon) >= 3: 
                    faan += add("Dragon triplet", 1)
                    while dragon in d_hand:
                        d_hand.remove(dragon)
                        
            

            # triplets of 3 winds + pair of fourth = +6
            w_hand = hand.copy()
            w_count = 0
            for wind in self.winds:
                if w_hand.count(wind) >= 3:
                    w_count += 1
                    while wind in w_hand:
                        w_hand.remove(wind)
            if w_count == 3:
                for wind in self.winds:
                    if w_hand.count(wind) == 2:
                        faan += add("Three winds and a pair", 6)
                        break
            else:
                # wind that matches players_turn that have 2 or more of the same = 1 point
                # wind that matches the round 
                w_hand = hand.copy()
                for tile in w_hand:
                    if tile[0] == 'W': 
                        if w_hand.count(tile) >= 3 and players_turn + 1 == int(tile[1]):
                            faan += add("Seat wind", 1)
                        if w_hand.count(tile) >= 3 and self.round == int(tile[1]):
                            faan += add("Round wind", 1)
                        while tile in w_hand:
                            w_hand.remove(tile)


            # robbing a kong
            if not self_draw:
                if extra_tile is not None:
                    if hand.count(extra_tile) == 4:
                        faan += add("Robbing a kong", 1)
                        


            # if wall is empty = 1 point
            if self.wall == []:
                faan += add("Last tile", 1)


            # all three dragon pung/kong = 5 extra points
            d_count = 0
            d_hand = hand.copy()
            for dragon in self.dragons:
                if d_hand.count(dragon) >= 3:
                    d_count += 1
                    while dragon in d_hand:
                        d_hand.remove(dragon)
            if d_count == 3:
                faan += add("Three dragons", 5)


            #if faan > 13:
                #faan = 13

            return faan

    def snapshot(self, turn, action, **extra):
            """Save a COPY of the whole table so back/next can show it later."""
            snap = {
                "turn": turn,                                   # whose turn it is (0-3) or None
                "action": action,                               # text shown at the top
                "hands": [h.copy() for h in self.player_hands],
                "shown": [s.copy() for s in self.player_tiles_shown],
                "discards": self.discards.copy(),
                "wall": len(self.wall),
                "winner": None,
                "faan": None,
                "Final": False
            }
            snap.update(extra)
            self.history.append(snap)


    def play(self):
        self.history = []

        self.Bots = [Harambot(), Aggrobot(), Counterbot(), Normalbot()]
        self.points = [0,0,0,0]
        self.round = 0

        for i in range(4): 
            if i > 1:
                self.Bots = self.Bots[1:] + self.Bots[:1]
                self.points = self.points[1:] + self.points[:1]
            self.round += 1

            self.__init__()

            players_turn = 0 # = player 1's turn

            self.draw_tile(players_turn)
            if self.self_draw_check(players_turn):
                payout = 2**(self.faan_count(players_turn, True, None))
                for player in range(4):
                    if player == players_turn:
                        self.points[player] += payout
                    else:
                        self.points[player] -= payout/3 # if selfdraw win, everyone else splits paying winners prize

                self.history.append([self.Bots + self.points])
                self.snapshot(players_turn, 'self draw', Final=True, winner=players_turn)
                continue

            self.snapshot(players_turn, 'drew')
            while len(self.wall) > 0:

                self.discard_tile(players_turn)

                if (hu_player := self.hu_check(players_turn)) is not None: # this syntax is goofy but hu_check can only be executed once
                    players_turn = hu_player
                    payout = 2**(self.faan_count(hu_player, False, self.discards[-1]))
                    self.points[hu_player] += payout
                    self.points[players_turn] -= payout # last discarder has to pay winner

                    self.snapshot(hu_player, 'hu', Final=True, winner=players_turn)
                    break
                else:
                    if (kong_player := self.kong_check(players_turn)) is not None: 
                        players_turn = kong_player
                        self.snapshot(players_turn, 'konged')

                        self.draw_tile(players_turn)
                    else:
                        if (pong_player := self.pong_check(players_turn)) is not None:
                            players_turn = pong_player
                            self.snapshot(players_turn, 'ponged')
                        else:
                            chi_bool = self.chi_check(players_turn) # returns true or false
                            self.snapshot(players_turn, 'chi')
                            if chi_bool is True:
                                players_turn = (players_turn + 1) % 4 # next players turn
                                self.discard_tile(players_turn)
                                self.snapshot(players_turn, 'discarded')

                            players_turn = (players_turn + 1) % 4
                            self.draw_tile(players_turn)
                            if len(self.wall) > 0:
                                if self.self_draw_check(players_turn):
                                    payout = 2**(self.faan_count(players_turn, True, None))
                                    for player in range(4):
                                        if player == players_turn:
                                            self.points[player] += payout
                                        else:
                                            self.points[player] -= payout/3 # if selfdraw win, everyone else splits paying winners prize

                                    self.history.append([self.Bots + self.points])
                                    self.snapshot(players_turn, 'self draw', Final=True, winner=players_turn)
                                    break

            #its a draw
            if len(self.wall) == 0:
                self.snapshot(players_turn, 'draw', Final=True, winner=None)
                self.history.append([self.Bots + self.points])
        return (self.history)

class Harambot:
    def hu(self,tile):
        return True
    
    def discard(self, hand, discards, shown, me):
        from collections import Counter
        seen = Counter(hand + discards)
        for tiles in shown:
            seen.update(tiles)

        def danger(t):
            unseen = 4 - seen[t]
            score = 2 * unseen                  # could complete a pair or pong
            if t[0] in "SBC":                   # could complete a run
                n = int(t[1])
                for a, b in ((n-2, n-1), (n-1, n+1), (n+1, n+2)):
                    if a >= 1 and b <= 9:
                        score += min(4 - seen[t[0] + str(a)], 4 - seen[t[0] + str(b)])
            for p in range(4):                  # suits opponents are collecting
                melds = [x for x in shown[p] if x[0] != "F"]
                if p != me and any(x[0] == t[0] for x in melds):
                    score += len(melds) / 3
            if t in discards[-8:]:              # recently thrown and not claimed
                score *= 0.5
            return score

        return min(hand, key=danger)
    
    def pong(self,tile):
        #placeholder for your algorithm to decide whether to pong
        '''given tile, returns true or false'''
        return True # always pong
    def kong(self):
        #placeholder for your algorithm to decide whether to kong
        '''given tile, returns true or false'''
        return True # always kong
    def chi(self, runs):
        #placeholder for your algorithm to decide whether to chi
        '''is given a list of runs, returns number in the list to choose, or None if not to chi'''

        #return none if not to chi
        return 0 # always take the first chi option
    def self_draw(self):
        return True

class Aggrobot:
    def hu(self,tile):
        return True
    
    def discard(self, hand, *table):
        # suit to collect: the one we hold most of, counting our shown tiles
        mine = list(hand)
        if table:                              # (discards, shown, me), if passed
            shown, me = table[1], table[2]
            mine += shown[me]
        target = max("SBC", key=lambda s: sum(t[0] == s for t in mine))

        def value(t):
            copies = hand.count(t)
            score = 4 * (copies - 1)           # keep pairs and triplets
            if t[0] in "SBC":
                n = int(t[1])
                for d, points in ((-2, 1), (-1, 2), (1, 2), (2, 1)):
                    if t[0] + str(n + d) in hand:
                        score += points        # keep near-runs
                if t[0] == target:
                    score += 5                 # strongly keep the main suit
            else:
                score += 2                     # honours fit a one-suit hand
                if t[0] == "D" and copies >= 2:
                    score += 2                 # a dragon triplet adds faan
            return score

        return min(hand, key=value)
    
    def pong(self,tile):
        #placeholder for your algorithm to decide whether to pong
        '''given tile, returns true or false'''
        return True # always pong
    def kong(self):
        #placeholder for your algorithm to decide whether to kong
        '''given tile, returns true or false'''
        return True # always kong
    def chi(self, runs):
        #placeholder for your algorithm to decide whether to chi
        '''is given a list of runs, returns number in the list to choose, or None if not to chi'''

        #return none if not to chi
        return 0 # always take the first chi option
    def self_draw(self):
        return True

class Normalbot:
    def hu(self,tile):
        return True
    
    def discard(self, hand, *table):
        # tiles visible on the table, if discard_tile passes them in
        seen = table[0] + [t for s in table[1] for t in s] if table else []

        def left(t):                          # copies still unseen
            return max(0, 4 - hand.count(t) - seen.count(t))

        def value(t):
            copies = hand.count(t)
            score = {1: 0, 2: 6}.get(copies, 12)      # pair or triplet
            if copies < 3:
                score += 0.5 * left(t)                # chance to improve

            if t[0] in "SBC":
                s, n = t[0], int(t[1])
                def has(d):
                    return s + str(n + d) in hand

                if (has(-2) and has(-1)) or (has(-1) and has(1)) or (has(1) and has(2)):
                    score += 10                       # part of a complete run
                else:
                    waits = [0]
                    for d in (-2, -1, 1, 2):
                        if has(d):
                            if abs(d) == 2:           # needs the middle tile
                                needed = [n + d // 2]
                            else:                     # needs either end
                                needed = [n + min(0, d) - 1, n + max(0, d) + 1]
                            waits.append(1 + 0.5 * sum(left(s + str(x))
                                                       for x in needed if 1 <= x <= 9))
                    score += max(waits)

                # among lone tiles, middle numbers are more flexible than 1s and 9s
                score += 0.1 * sum(left(s + str(x))
                                   for x in range(max(1, n - 2), min(9, n + 2) + 1) if x != n)
            return score

        return min(hand, key=value)
    
    def pong(self,tile):
        #placeholder for your algorithm to decide whether to pong
        '''given tile, returns true or false'''
        return True # always pong
    def kong(self):
        #placeholder for your algorithm to decide whether to kong
        '''given tile, returns true or false'''
        return True # always kong
    def chi(self, runs):
        #placeholder for your algorithm to decide whether to chi
        '''is given a list of runs, returns number in the list to choose, or None if not to chi'''

        #return none if not to chi
        return 0 # always take the first chi option
    def self_draw(self):
        return True

class Counterbot:
    def hu(self,tile):
        return True

    def discard(self, hand, *table):
        if not table:                      # can't see the table, so play normally
            return super().discard(hand)
        discards, shown, me = table
        seen = discards + [t for tiles in shown for t in tiles]

        threats = {}                       # suit -> how strongly someone is collecting it
        for p in range(4):
            melds = [t for t in shown[p] if t[0] != "F"]
            suits = {t[0] for t in melds if t[0] in "SBC"}
            if p != me and len(suits) == 1:
                suit = suits.pop()
                threats[suit] = max(threats.get(suit, 0), len(melds) // 3)

        def cost(t):                       # how much we lose by throwing t
            copies = hand.count(t)
            keep = {1: 0, 2: 8}.get(copies, 14)
            unseen = max(0, 4 - copies - seen.count(t))
            if t[0] in "SBC":
                n = int(t[1])
                for d, points in ((-2, 1.5), (-1, 3), (1, 3), (2, 1.5)):
                    if t[0] + str(n + d) in hand:
                        keep += points
                risk = threats.get(t[0], 0) * (1 + unseen)
            else:
                risk = max(threats.values(), default=0) * unseen
            return keep + risk

        return min(hand, key=cost)
    
    def pong(self,tile):
        #placeholder for your algorithm to decide whether to pong
        '''given tile, returns true or false'''
        return True # always pong
    def kong(self):
        #placeholder for your algorithm to decide whether to kong
        '''given tile, returns true or false'''
        return True # always kong
    def chi(self, runs):
        #placeholder for your algorithm to decide whether to chi
        '''is given a list of runs, returns number in the list to choose, or None if not to chi'''

        #return none if not to chi
        return 0 # always take the first chi option
    def self_draw(self):
        return True
    
class Viewer:
    """
    Plays `matches` full matches (one game.play() each, 4 hands), lets you step
    through every move, then shows a graph of each bot's points.
    Use it with:   Viewer(Game, matches=5)
    """

    W, H = 1060, 664
    TW, TH = 32, 40          # tile size in the player rows
    DW, DH = 28, 36          # tile size in the discard pile
    PANEL_Y0, PANEL_H, PANEL_GAP = 98, 98, 4

    WIND_NAMES = ["East", "South", "West", "North"]
    SUIT_COLORS = {"S": "#2e7d32", "B": "#1565c0", "C": "#c62828",
                   "W": "#37474f", "D": "#6a1b9a", "F": "#ef6c00"}
    SUIT_ORDER = "SBCWDF"
    FACE, GOLD, FELT, PANEL, BAR = "#fffdf2", "#ffd54f", "#1f5c3a", "#174d31", "#102a1d"
    BOT_COLORS = ["#ffd54f", "#64b5f6", "#ff8a80", "#e1bee7"]

    # ------------------------------------------------------------------ window
    def __init__(self, game_class, matches=1):
        import tkinter as tk

        self.game_class, self.matches = game_class, matches
        self.steps, self.hand_starts, self.results, self.i = [], [], [], 0

        self.root = tk.Tk()
        self.root.title("Mahjong game replay")
        self.root.configure(bg=self.BAR)
        self.canvas = tk.Canvas(self.root, width=self.W, height=self.H, bg=self.FELT, highlightthickness=0)
        self.canvas.pack()

        bar = tk.Frame(self.root, bg=self.BAR)
        bar.pack(fill="x", pady=8)
        buttons = [("|<  Start", lambda: self.go(0)),
                   ("<  Back", lambda: self.go(self.i - 1)),
                   ("Next  >", lambda: self.go(self.i + 1)),
                   ("<< Hand", self.prev_hand),
                   ("Hand >>", self.next_hand),
                   ("Graph  >|", lambda: self.go(10 ** 9))]
        for label, command in buttons:
            tk.Button(bar, text=label, width=10, command=command).pack(side="left", padx=4)
        tk.Button(bar, text="New run", width=10, command=self.run_matches).pack(side="right", padx=8)
        tk.Button(bar, text="Go", command=self.go_to_match).pack(side="right")
        self.match_box = tk.Entry(bar, width=6)
        self.match_box.pack(side="right", padx=4)
        self.match_box.bind("<Return>", lambda e: self.go_to_match())
        tk.Label(bar, text="Match:", bg=self.BAR, fg="white").pack(side="right")

        self.root.bind("<Left>", lambda e: self.go(self.i - 1))
        self.root.bind("<Right>", lambda e: self.go(self.i + 1))
        self.root.bind("<Up>", lambda e: self.prev_hand())
        self.root.bind("<Down>", lambda e: self.next_hand())
        self.root.bind("<Home>", lambda e: self.go(0))
        self.root.bind("<End>", lambda e: self.go(10 ** 9))

        self.run_matches()
        self.root.mainloop()

    # ------------------------------------------------------------------ playing
    def run_matches(self):
        import io, traceback, contextlib

        self.steps, self.hand_starts, self.i = [], [], 0
        self.match_starts = {}
        self.names = []                       # filled in from game.Bots
        self.results = [[0, 0, 0, 0]]          # each bot's total after every hand

        for m in range(1, self.matches + 1):
            self.canvas.delete("all")
            self.canvas.create_text(self.W / 2, self.H / 2, fill="white", font=("Helvetica", 20, "bold"),
                                    text="Playing match %d of %d..." % (m, self.matches))
            self.root.update()

            records, error = [], None
            try:
                game = self.game_class()
                self._record(game, records)
                with contextlib.redirect_stdout(io.StringIO()):   # hides your debug prints
                    game.play()
            except Exception as e:
                traceback.print_exc()
                line = traceback.extract_tb(e.__traceback__)[-1].lineno
                error = "CRASH: %s: %s (line %d)" % (type(e).__name__, e, line)

            self._add_match(m, records)
            if error:
                self.steps.append({"kind": "error", "text": error[:120]})
                break

        self.steps.append({"kind": "graph"})
        self.go(0)

    def _record(self, game, records):
        """Keeps our own copy of every snapshot, because __init__ wipes game.history."""
        original = game.snapshot

        def snapshot(turn, action, **extra):
            original(turn, action, **extra)
            snap = dict(game.history[-1])
            snap["round"] = game.round
            snap["points"] = list(game.points)
            snap["bots"] = list(game.Bots)    # who is in each seat
            w = snap.get("winner")
            if w is not None:
                self_draw = snap["action"] == "self draw"
                pile = snap["hands"][w] if self_draw else snap["discards"]
                snap["tile"] = pile[-1] if pile else None
                if snap.get("faan") is None:
                    try:
                        snap["faan"] = game.faan_count(w, self_draw, None if self_draw else snap["tile"])
                    except Exception as e:
                        print("faan_count failed:", e)
                try:      # run it again just to collect the reasons for each point
                    game.faan_count(w, self_draw, None if self_draw else snap["tile"])
                    snap["reasons"] = list(getattr(game, "faan_reasons", []))
                except Exception as e:
                    print("faan_count failed:", e)
            records.append(snap)

        game.snapshot = snapshot

    # ------------------------------------------------------------------ building steps
    def _add_match(self, m, records):
        if records:
            self.match_starts[m] = len(self.steps)
        totals = list(self.results[-1])
        if records:
            # label each bot, numbering them if two share a name
            order = records[0]["bots"]
            plain = [getattr(b, "name", type(b).__name__) for b in order]
            labels = [n if plain.count(n) == 1 else "%s %d" % (n, plain[:k + 1].count(n))
                      for k, n in enumerate(plain)]
            self.names = self.names or labels
        prev, current, hand_no = None, 0, 0

        for snap in records:
            if prev is None or prev.get("Final") or snap["round"] != prev["round"]:
                prev, current, hand_no = None, 0, hand_no + 1
                self.hand_starts.append(len(self.steps))

            step = self._make_step(snap, prev, current)
            step["bots"] = [self.names.index(labels[order.index(b)]) for b in snap["bots"]]
            step["points"] = [totals[bot] + snap["points"][seat] for seat, bot in enumerate(step["bots"])]
            step["where"] = "Match %d/%d   Hand %d/4" % (m, self.matches, hand_no)
            if step["winner"] is not None:
                step["text"] = "%s: %s" % (self.names[step["bots"][step["winner"]]], step["text"])
            self.steps.append(step)

            if snap.get("Final"):
                by_bot = [0, 0, 0, 0]
                for seat, bot in enumerate(step["bots"]):
                    by_bot[bot] = step["points"][seat]
                self.results.append(by_bot)

            act, t = snap["action"], snap["turn"]
            if act in ("ponged", "konged"):
                current = t
            elif act in ("chi", "discarded"):
                current = (t + 1) % 4
            prev = snap

        if records and hand_no < 4:
            self.steps[-1]["warns"].append("play() only played %d of 4 hands" % hand_no)

    def _make_step(self, snap, prev, actor):
        from collections import Counter
        hands = [list(h) for h in snap["hands"]]
        shown = [list(s) for s in snap["shown"]]
        discards = list(snap["discards"])
        act, turn, winner = snap["action"], snap["turn"], snap.get("winner")
        step = {"kind": "normal", "hands": hands, "shown": shown, "discards": discards,
                "wall": snap["wall"], "turn": turn, "winner": winner, "faan": snap.get("faan"),
                "text": "", "detail": "", "warns": [], "hl_discard": False, "hl_hand": None, "hl_shown": None}

        def name(p):
            return "Player %d" % (p + 1)

        total = sum(map(len, hands)) + sum(map(len, shown)) + len(discards) + snap["wall"]
        if total != 144:
            step["warns"].append("tile count is %d, not 144" % total)

        meld = None
        if prev is not None:
            for p in range(4):
                gained = Counter(shown[p]) - Counter(prev["shown"][p])
                tiles = sorted((t for t in gained.elements() if t[0] != "F"), key=self._sort_key)
                if tiles:
                    meld = (p, tiles)

        if winner is not None:
            tile = snap.get("tile")
            step["kind"] = "win"
            step["hl_hand"] = (winner, tile)
            if act == "self draw":
                step["text"] = "wins by self-draw with %s!   %s faan" % (tile, step["faan"])
                full = hands[winner]
            else:
                if discards:
                    hands[winner].append(discards.pop())
                step["text"] = "wins on %s (discarded by %s)!   %s faan" % (tile, name(actor), step["faan"])
                if actor != winner:
                    step["detail"] = "Before that - " + self._turn_text(snap, prev, actor, tile)
                full = hands[winner]
            if not self._is_win(full):
                step["warns"].append("viewer check: winning hand is NOT pair + sets")
        elif act == "draw":
            step.update(kind="draw", turn=None, text="Wall is empty - the hand ends in a draw.")
        elif act in ("konged", "ponged", "chi") and meld:
            p, tiles = meld
            claimed = shown[p][-1] if act == "chi" else tiles[0]
            src = turn if act == "chi" else actor
            verb = {"konged": "konged", "ponged": "ponged", "chi": "chi'd"}[act]
            step["text"] = "%s %s %s  (%s discarded by %s)" % (name(p), verb, " ".join(tiles), claimed, name(src))
            step["detail"] = "Before that - " + self._turn_text(snap, prev, src, claimed)
            step["hl_shown"] = (p, len(tiles))
        elif act in ("chi", "discarded"):
            step["text"] = self._turn_text(snap, prev, turn, discards[-1] if discards else None)
            step["hl_discard"] = True
        elif act == "drew" and prev is None:
            step["text"] = "Hands dealt - %s (East) begins" % name(turn)
        else:
            step["text"] = "%s %s" % (name(turn), act)
        step["reasons"] = snap.get("reasons", [])
        return step

    def _turn_text(self, snap, prev, p, discarded):
        from collections import Counter
        name = "Player %d" % (p + 1)
        if prev is None or discarded is None:
            return "%s discarded %s" % (name, discarded)
        now, old = snap["hands"][p], prev["hands"][p]
        gained = list((Counter(now) - Counter(old)).elements())
        lost = list((Counter(old) - Counter(now)).elements())
        flowers = sorted(t for t in (Counter(snap["shown"][p]) - Counter(prev["shown"][p])).elements()
                         if t[0] == "F")
        if len(gained) > 1 or len(lost) > 1:
            return "%s discarded %s" % (name, discarded)
        if gained:
            drawn = gained[0]
        elif len(now) == len(old):
            drawn = discarded
        else:
            return "%s discarded %s" % (name, discarded)
        extra = " flower %s (replaced), then" % " ".join(flowers) if flowers else ""
        return "%s drew%s %s and discarded %s" % (name, extra, drawn, discarded)

    # ------------------------------------------------------------------ win check
    @staticmethod
    def _sort_key(tile):
        return (Viewer.SUIT_ORDER.find(tile[0]), tile[1:])

    @staticmethod
    def _sets_ok(counts):
        """True if the tiles left in counts split into pungs, kongs and chows."""
        tile = min((t for t, c in counts.items() if c > 0), default=None)
        if tile is None:
            return True
        for size in (3, 4):
            if counts[tile] >= size:
                counts[tile] -= size
                ok = Viewer._sets_ok(counts)
                counts[tile] += size
                if ok:
                    return True
        if tile[0] in "SBC" and int(tile[1]) <= 7:
            run = [tile[0] + str(int(tile[1]) + k) for k in range(3)]
            if all(counts.get(t, 0) > 0 for t in run):
                for t in run:
                    counts[t] -= 1
                ok = Viewer._sets_ok(counts)
                for t in run:
                    counts[t] += 1
                return ok
        return False

    @staticmethod
    def _is_win(tiles):
        from collections import Counter
        counts = Counter(tiles)
        for tile in list(counts):
            if counts[tile] >= 2:
                counts[tile] -= 2
                ok = Viewer._sets_ok(counts)
                counts[tile] += 2
                if ok:
                    return True
        return False

    # ------------------------------------------------------------------ navigation
    def go(self, index):
        self.i = max(0, min(index, len(self.steps) - 1))
        self.render()

    def next_hand(self):
        self.go(next((s for s in self.hand_starts if s > self.i), 10 ** 9))

    def go_to_match(self):
        text = self.match_box.get().strip()
        if text.isdecimal() and int(text) in self.match_starts:
            self.go(self.match_starts[int(text)])
            self.canvas.focus_set()          # so the arrow keys step through moves again
        else:
            self.match_box.delete(0, "end")  # no such match
            self.root.bell()

    def prev_hand(self):
        self.go(next((s for s in reversed(self.hand_starts) if s < self.i), 0))

    # ------------------------------------------------------------------ drawing
    def _text(self, x, y, text, size=11, colour="#cfe8d8", bold=False, anchor="nw"):
        font = ("Helvetica", size, "bold") if bold else ("Helvetica", size)
        self.canvas.create_text(x, y, text=text, fill=colour, font=font, anchor=anchor)

    def _draw_tile(self, x, y, tile, w, h, size, highlight=False):
        c = self.canvas
        colour = self.SUIT_COLORS.get(tile[0], "#444444")
        c.create_rectangle(x, y, x + w, y + h, fill=self.FACE,
                           outline=self.GOLD if highlight else "#8a8a8a", width=3 if highlight else 1)
        c.create_rectangle(x + 1, y + 1, x + w - 1, y + max(4, h // 8), fill=colour, outline="")
        c.create_text(x + w / 2, y + h / 2 + 2, text=tile, fill=colour, font=("Helvetica", size, "bold"))

    def render(self):
        self.canvas.delete("all")
        s = self.steps[self.i]
        if s["kind"] == "graph":
            self._draw_graph()
            return
        if s["kind"] == "error":
            self._text(14, 28, s["text"], 13, "#ff8a80", True)
            self._text(14, 60, "The full error is in your terminal. Press Back to see the moves before it.")
            return

        self._text(14, 8, "%s     Step %d / %d     Wall: %d tiles left" % (
            s["where"], self.i + 1, len(self.steps) - 1, s["wall"]))
        colour, size = {"win": (self.GOLD, 16), "draw": ("#ffab91", 15)}.get(s["kind"], ("white", 14))
        self._text(14, 28, s["text"], size, colour, True)
        self._text(14, 54, s["detail"], 12)
        self._text(14, 72, "   ".join(s.get("reasons", [])), 10, self.GOLD)
        self._text(14, 85, "  |  ".join(s["warns"])[:190], 9, "#ffb74d")

        for p in range(4):
            self._draw_player(p, s)

        y0 = self.PANEL_Y0 + 4 * (self.PANEL_H + self.PANEL_GAP) + 4
        self._text(14, y0, "Discards (%d)" % len(s["discards"]), bold=True)
        cols = (self.W - 24) // (self.DW + 3)
        for n, tile in enumerate(s["discards"]):
            x = 14 + (n % cols) * (self.DW + 3)
            y = y0 + 22 + (n // cols) * (self.DH + 3)
            self._draw_tile(x, y, tile, self.DW, self.DH, 9, s["hl_discard"] and n == len(s["discards"]) - 1)

    def _draw_player(self, p, s):
        y0 = self.PANEL_Y0 + p * (self.PANEL_H + self.PANEL_GAP)
        is_winner = s["winner"] == p
        outline, width = ("#69f0ae", 4) if is_winner else (
            (self.GOLD, 3) if s["turn"] == p else ("#2f7d52", 1))
        self.canvas.create_rectangle(8, y0, self.W - 8, y0 + self.PANEL_H,
                                     fill=self.PANEL, outline=outline, width=width)
        bot = s["bots"][p]
        self._text(18, y0 + 6, self.names[bot], 10, self.BOT_COLORS[bot], True)
        self._text(18, y0 + 28, "P%d  %s%s" % (p + 1, self.WIND_NAMES[p], " (dealer)" if p == 0 else ""), 10)
        self._text(18, y0 + 46, "%.1f points" % s["points"][p], 11, "white")
        if is_winner:
            self._text(18, y0 + 66, "WINNER", 12, "#69f0ae", True)

        hl = s["hl_hand"]
        hl_done = False
        for n, tile in enumerate(sorted(s["hands"][p], key=self._sort_key)):
            highlight = bool(hl and not hl_done and hl == (p, tile))
            hl_done = hl_done or highlight
            self._draw_tile(130 + n * (self.TW + 3), y0 + 6, tile, self.TW, self.TH, 10, highlight)

        shown, hl_s = s["shown"][p], s["hl_shown"]
        for n, tile in enumerate(shown):
            highlight = bool(hl_s and hl_s[0] == p and n >= len(shown) - hl_s[1])
            self._draw_tile(130 + n * (self.TW + 3), y0 + 52, tile, self.TW, self.TH, 10, highlight)
        if not shown:
            self._text(130, y0 + 62, "no shown tiles", 10, "#5f9a78")

    def _draw_graph(self):
        c = self.canvas
        data = self.results
        hands = len(data) - 1
        self._text(14, 12, "Points after each hand  (%d hands played)" % hands, 16, self.GOLD, True)
        left, right, top, bottom = 80, self.W - 260, 60, self.H - 60
        c.create_rectangle(left, top, right, bottom, fill=self.PANEL, outline="#2f7d52")

        values = [v for row in data for v in row]
        low, high = min(values), max(values)
        if low == high:
            low, high = low - 1, high + 1

        def px(n):
            return left + (right - left) * n / max(1, hands)

        def py(v):
            return bottom - (bottom - top) * (v - low) / (high - low)

        for k in range(7):
            v = low + (high - low) * k / 6
            c.create_line(left, py(v), right, py(v), fill="#2f7d52")
            self._text(left - 8, py(v), "%.1f" % v, 10, anchor="e")
        c.create_line(left, py(0), right, py(0), fill="white", dash=(4, 4))
        for n in range(0, hands + 1, max(1, hands // 12)):
            self._text(px(n), bottom + 8, str(n), 10, anchor="n")
        self._text((left + right) / 2, bottom + 30, "Hands played", anchor="n")

        # thicker lines go first, so bots with identical scores are all still visible
        for bot in range(4):
            colour = self.BOT_COLORS[bot]
            points = [(px(n), py(row[bot])) for n, row in enumerate(data)]
            if len(points) > 1:
                c.create_line(*points, fill=colour, width=9 - 2 * bot)
            y = top + 20 + bot * 30
            c.create_rectangle(right + 20, y - 6, right + 36, y + 6, fill=colour, outline="")
            self._text(right + 44, y, "%s:  %.1f" % (self.names[bot] if self.names else "-", data[-1][bot]), 11, "white", anchor="w")

Viewer(Game, matches=100)



