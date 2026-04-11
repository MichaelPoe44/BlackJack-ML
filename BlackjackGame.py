import random


class Blackjack:
    """a game of blackjack that stops when player does
    specified number of hands. Reshuffle at cut card"""
    #unicodes for style
    SPADE =  "\u2664"
    HEART = "\u2661"
    DIAMOND = "\u2662"
    CLUB = "\u2667"

    VALUES = ['A','2','3','4','5','6','7','8','9','10','J','Q','K']
    SUITS = [SPADE, HEART, DIAMOND, CLUB]

    
    def __init__(self,log=True,deck_size=6,bet=15):
        self.log = log
        self.bet = bet
        self.payment = 0
        self.deck_size = deck_size
        #create deck
        self.reshuffle_make_deck()



    
    def reshuffle_make_deck(self):
        self.deck = []
        for n in range(self.deck_size):
            for suit in self.SUITS:
                for number in self.VALUES:
                    self.deck.append({"number": number, "suit": suit})
        random.shuffle(self.deck)
        #insert a cut card for reshuffle
        self.cut = False
        #placing cut in front half since popping i.e. cut near bottom random from 20 to half
        cut_index = random.randint(20,len(self.deck)//2)
        self.deck.insert(cut_index, {"number": "cut", "suit": None})


    
    def deal_card(self):
        card = self.deck.pop()
        if (card["number"] == "cut"):
            if self.log:
                print("Cut card found")
            self.cut = True
            card = self.deck.pop()
        return card
            
    def clear(self):
        for card in self.player:
            self.player.remove(card)
        for card in self.dealer:
            self.dealer.remove(card)


    def card_format(self, card):
        return f"{card["number"]}{card["suit"]}"

    def get_hand_value(self, hand):
        value = 0
        aces = 0
        for card in hand:
            if card["number"] in ['J','Q','K']:
                value += 10
            elif card["number"] == 'A':
                value += 11
                aces += 1
            else:
                value += int(card["number"])
        while value > 21 and aces:
            value -= 10
            aces -= 1
        return value


    def print_initial(self):
        print("~"*30)
        print(f"Dealer: {self.card_format(self.dealer[0])}")


    def hand_toString(self, hand):
        return " ".join(self.card_format(card) for card in hand)


    def player_action(self, action):
        if action == "hit" or action == "double":
            self.player.append(self.deal_card())
            if action == "double":
                self.bet *= 2
            if self.log:
                print(f"Player hits and has: {self.hand_toString(self.player)},  value: {self.get_hand_value(self.player)}")
        return self.game_status()
    

    def dealer_action(self):
        while self.get_hand_value(self.dealer) < 17:
            self.dealer.append(self.deal_card())
            if self.log:     
                print(f"Dealer hits and has: {self.hand_toString(self.dealer)},  value: {self.get_hand_value(self.dealer)}")


    def game_status(self):
        player_value = self.get_hand_value(self.player)
        if player_value > 21:
            return "player_bust"
        elif player_value == 21:
            return "player_blackjack"
        else:
            return "continue"
    

    def game_result(self):
        self.dealer_action()
        player_value = self.get_hand_value(self.player)
        dealer_value = self.get_hand_value(self.dealer)

        if player_value > 21:
            self.payment -= self.bet
            return "loss"
        elif dealer_value > 21 or player_value > dealer_value:
            self.payment += self.bet
            return "win"
        elif player_value == dealer_value:
            return "draw"
        else:
            self.payment -= self.bet
            return "loss"
    

    def play_game(self, hands=5):
        num_hands = 1
        while (num_hands <= hands):
            print("HAVE CUT AND LOOPED")
            #per deck
            while (not self.cut and num_hands <= hands):
                #create game
                self.player = [self.deal_card(), self.deal_card()]
                self.dealer = [self.deal_card(), self.deal_card()]
                num_hands += 1
                if self.log:  
                    self.print_initial()


                status = "continue"
                #per hand loop
                while status == "continue":
                    print(f"Player: {self.hand_toString(game.player)}  value: {self.get_hand_value(self.player)}")
                    action = input("Enter an action (hit/stay/double): ")
                    print()
                    status = self.player_action(action)

                    if action == "stay" or action == "double":
                        break

                if status == "continue":
                    print(f"Dealer has: {self.hand_toString(self.dealer)}  value: {self.get_hand_value(self.dealer)}")
                    self.dealer_action()

                print(self.game_result())
                self.clear()
            self.reshuffle_make_deck()


if __name__ == "__main__":
    game = Blackjack(deck_size=2)
    game.play_game(10)

    