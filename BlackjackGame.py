import random


class Blackjack:
    #unicodes for style
    SPADE =  "\u2664"
    HEART = "\u2661"
    DIAMOND = "\u2662"
    CLUB = "\u2667"

    VALUES = ['A','2','3','4','5','6','7','8','9','10','J','Q','K']
    SUITS = [SPADE, HEART, DIAMOND, CLUB]

    
    def __init__(self,log=True,bet=15):
        self.log = log
        self.bet = bet
        self.payment = 0
        #create deck
        self.deck = [{"number": number, "suit": suit} for number in self.VALUES for suit in self.SUITS]
        random.shuffle(self.deck)
        #create game
        self.player = [self.deal_card(), self.deal_card()]
        self.dealer = [self.deal_card(), self.deal_card()]
        
        if self.log:  
            self.print_initial()

    
    def deal_card(self):
        return self.deck.pop()
            
    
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


if __name__ == "__main__":
    game = Blackjack()

    status = "continue"
    while status == "continue":
        print(f"Player: {game.hand_toString(game.player)}  value: {game.get_hand_value(game.player)}")
        action = input("Enter an action (hit/stay/double): ")
        print()
        status = game.player_action(action)

        if action == "stay" or action == "double":
            break

    if status == "continue":
        print(f"Dealer has: {game.hand_toString(game.dealer)}  value: {game.get_hand_value(game.dealer)}")
        game.dealer_action()

    print(game.game_result())