#import random
import numpy as np
import os
from BlackjackGame import Blackjack

class QLearn:

    def __init__(self, log=True, alpha = .001, gamma = .9, epsilon = .01, file_path='blackjack_q_table.npy',
                 epsilon_min=.01, epsilon_decay = 0.99995):
        #learn rate, discount rate (how much you look at future rewards to determine best move),
        # exploration rate
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.log = log

        self.epsilon_min = epsilon_min
        self.epsilon_decay = epsilon_decay
        #Q table
        self.file_path = file_path
        self.load_q_table()
        #self.aces = 0
        

       

    def load_q_table(self):
        if os.path.exists(self.file_path):
            self.Q = np.load(self.file_path)
            print("Q-table loaded successfully!")
            
        else:
            print("NO PATH")
            self.Q = np.zeros((33,12,2,241,3)) #player sum, dealer card, has aces, running count, actions
                                        #defin stay = 1, hit = 0, double = 2
            print("No saved Q-table found. Starting from scratch.")

    def best_action(self,player,dealer,usable_aces, count):
        hit = self.Q[player,dealer,usable_aces,count,0]
        stay = self.Q[player,dealer,usable_aces,count,1]
        double = self.Q[player,dealer,usable_aces,count,2]
        if hit >= stay and hit >= double:
            return "hit"
        elif stay >= hit and stay >= double:
            return "stay"
        else:
            return "double"


    #determine action based on Q values or do random
    def choose_action(self, player, dealer, usable_aces, count):
        if (np.random.uniform(0,1)) < self.epsilon:
            return np.random.choice(["hit","stay","double"])
        else:
            return self.best_action(player,dealer,usable_aces,count)
        

    #update the Q values based on the formula
    #here maxQ' is the best Q value based on where we went after we made our last choice
    #basically when we chose Q, we got to Q' which has a very good/bad outcome
    #thus update our new Q to factor in what happened last time we choose the action
    def update(self, reward, action,  old_player, old_dealer, old_aces, old_count, new_player, new_dealer, new_aces, new_count, is_terminal=False):
        actionid = 0 if action == "hit" else (1 if action == "stay" else 2)
        oldQ = self.Q[old_player, old_dealer, old_aces, old_count, actionid]
        
        # If the game is over, future value is 0. 
        # Otherwise, look for the best action in the next state.
        if is_terminal:
            maxQ = 0
        else:
            maxQ = np.max(self.Q[new_player,new_dealer,new_aces,new_count]) #gets max of the actions with those new states

        # Q = Q + alpha(reward + gamma*maxQ' - Q)
        #update
        self.Q[old_player, old_dealer, old_aces, old_count, actionid] = oldQ + (self.alpha * (reward + (self.gamma * maxQ) - oldQ))

    
    def decay_epsilon(self):
        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay
    


    def adjust_count(self, card):
        """get affect on current count"""
        number = card["number"]
        if number in ['10','A','J','Q','K']:
            return  -1
        elif number in ['7','8','9']:
            return 0
        elif number in ['2','3','4','5','6']:
            return 1
        

    def get_count(self, player_hand, dealer_hand):
        """gets the count of all cards in hands except dealer down"""
        total_count = 0
        for card in player_hand:
            total_count += self.adjust_count(card)
        total_count += self.adjust_count(dealer_hand[0])
        return total_count
    
    def get_count_all(self, player_hand, dealer_hand):
        """count all cards in both hands"""
        total_count = 0
        for card in player_hand:
            total_count += self.adjust_count(card)
        for card in dealer_hand:
            total_count += self.adjust_count(card)
        return total_count



    def has_usable_ace(self, hand):
        value = 0
        ace = False
        for card in hand:
            number = card["number"]
            if number == 'A':
                value += 1
                ace = True
            elif number in ['J','Q','K']:
                value += 10
            else:
                value += int(number)

        is_usable = (ace and (value + 10 <= 21))
        #self.aces += is_usable
        return int(is_usable)
    

    def train(self,games):
        one_percent = np.round(games/100)
        
        #play for some amount of games
        num_hands = 1
        game = Blackjack(self.log,deck_size=6)
        while (num_hands <= games):

            #count is shifted by 60 to account for a 60 spread of count i.e. -60=0,0=60,+60=120
            running_count = 120 
            #play through the deck stop when cut card or done playing
            while (not game.cut and num_hands <= games):
                #print progress
                if num_hands % one_percent == 0:
                    progress = (num_hands/games) * 100
                    print(f"Training progress: {progress:.2f}%")
                
                #now start hand
                game.player = [game.deal_card(), game.deal_card()]
                game.dealer = [game.deal_card(), game.deal_card()]
                num_hands += 1
               

                dealer_up_card = game.dealer[0]["number"]
                dealer = int(dealer_up_card) if dealer_up_card not in ['J','Q','K','A'] else ((10 if dealer_up_card != 'A' else 11))

            

                #per hand
                status = "continue"
                while status == "continue":
                    #get info
                    player_sum = game.get_hand_value(game.player)
                    usable_aces = self.has_usable_ace(game.player)
                    hand_count =  running_count + self.get_count(game.player, game.dealer)

                    #choose action
                    action = self.choose_action(player_sum, dealer, usable_aces, hand_count)
                    #do the action
                    status = game.player_action(action)
                    #new info
                    new_player_sum = game.get_hand_value(game.player)
                    new_useable_aces = self.has_usable_ace(game.player)
                    new_hand_count = running_count + self.get_count(game.player, game.dealer)

                        

                    if status != "continue" or action in ["stay", "double"]:
                    # Game is over, maxQ for the next state is 0
                        final_result = game.game_result()
                        running_count += self.get_count_all(game.player,game.dealer)
                        if (status == "player_blackjack" or final_result == "win"):
                            reward = 1
                        elif (status == "player_bust" or final_result == "loss"):
                            reward = -1
                        else:
                            reward = 0
                            
                        if action == "double":
                            reward *= 2 #double bet on double
                        self.update(reward, action, player_sum, dealer, usable_aces,hand_count, new_player_sum, dealer, new_useable_aces,new_hand_count, is_terminal=True)
                        game.clear()
                            
                        break
                    else:
                        # Game continues, update with standard maxQ
                        #havent won or lost yet but in a better
                        # or worse position to win later i.e.(maxQ' and the discount rate)
                        self.update(0, action, player_sum, dealer, usable_aces, hand_count, new_player_sum, dealer, new_useable_aces, new_hand_count, is_terminal=False)
                ##DECAY FUNCTION WHEN TRAINING INITIALLY
            game.reshuffle_make_deck()    
                #self.decay_epsilon()
        
                

    

    #uses the learned info doesnt train further
    def play(self, games):
        wins = 0
        losses = 0
        draws = 0
        num_hands = 1
        game = Blackjack(self.log,deck_size=6)

        while (num_hands <= games):

            #count is shifted by 60 to account for a 60 spread of count i.e. -60=0,0=60,+60=120
            running_count = 120 

            while (not game.cut and num_hands <= games):
                #create game
                game.player = [game.deal_card(), game.deal_card()]
                game.dealer = [game.deal_card(), game.deal_card()]
                num_hands += 1

                if self.log:
                    print(f"Player: {game.hand_toString(game.player)}  value: {game.get_hand_value(game.player)}")
                
                status = "continue"
                while status == "continue":

                    player_sum = game.get_hand_value(game.player)
                    usable_ace = self.has_usable_ace(game.player)
                    dealer_card = int(game.dealer[0]['number']) if game.dealer[0]['number'] not in ['J', 'Q', 'K', 'A'] else (10 if game.dealer[0]['number'] != 'A' else 11)
                    hand_count = running_count + self.get_count(game.player, game.dealer)
                    action = self.best_action(player_sum,dealer_card,usable_ace,hand_count)
                    status = game.player_action(action)
                    
                    
                    if action in ["stay", "double"]:
                        break
                        
                    if self.log:
                        print(f"Player: {game.hand_toString(game.player)}  value: {game.get_hand_value(game.player)}")
                

                if status == "continue":
                    if self.log:
                        print(f"Dealer has: {game.hand_toString(game.dealer)}  value: {game.get_hand_value(game.dealer)}")
                    game.dealer_action()

                running_count += self.get_count_all(game.player,game.dealer)
                result = game.game_result()
                if result == "win":
                    wins += 1
                elif result == "loss":
                    losses += 1
                elif result == "draw":
                    draws += 1

                game.clear()
            game.reshuffle_make_deck()
        return wins, losses, draws
                



if __name__ == "__main__":

    PRINT_ALL_GAMES = False
    # Train the agent
    agent = QLearn(PRINT_ALL_GAMES)


    
    if (True):
        agent.train(100000)
        #save Q table to file
        np.save('blackjack_q_table.npy', agent.Q)
        print("Q-table saved!")
        #print(f"ACES: {agent.aces}")
        

    # start_money = 100
    # money = 100
    # bet_size = 15
    test_games = 100000
    

    if agent.log:
            print("-----")
    
    if (True):
        wins, losses, draws = agent.play(test_games)
    
    
        print()
        print(f"Wins: {wins}, Losses: {losses}, Draws: {draws}")
        print(f"Win rate: {wins/test_games*100:.2f}%")
        print(f"Draw rate: {draws/test_games*100:.2f}%")
        print(f"Loss rate: {losses/test_games*100:.2f}%")
        # print(f"start money: {start_money}")
        # print(f"end money: {money}")
        # print(f"gain/loss: {money-start_money}")
        # print()

    
    if (False):
        # print()
        # print("examining player sum 18 vs dealer 10")
        # print("without ace:")
        # print("\thit:")
        # print(f"\t\t{agent.Q[18][10][0][0]}")
        # print("\tstay:")
        # print(f"\t\t{agent.Q[18][10][0][1]}")
        # print("with ace")
        # print("\thit:")
        # print(f"\t\t{agent.Q[18][10][1][0]}")
        # print("\tstay:")
        # print(f"\t\t{agent.Q[18][10][1][1]}")

        # for i in range(22):
        #     print("~"*30)
        #     print(f"Player sum: {i}:")
        #     for j in range(2,12):
        #         print(f"\tDealer value: {j}:")
        #         print(f"\t\t{agent.Q[i][j]}")
                
        print(agent.Q[12][6][0])
