#import random
import numpy as np
import os
from BlackjackGame import Blackjack

class QLearn:

    def __init__(self, log=True, alpha = .001, gamma = .9, epsilon = .001, file_path='blackjack_q_table.npy',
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
            self.Q = np.zeros((33,12,2,3)) #player sum, dealer card, has aces, actions
                                        #defin stay = 1, hit = 0, double = 2
            print("No saved Q-table found. Starting from scratch.")

    def best_action(self,player,dealer,usable_aces):
        hit = self.Q[player,dealer,usable_aces,0]
        stay = self.Q[player,dealer,usable_aces,1]
        double = self.Q[player,dealer,usable_aces,2]
        if hit >= stay and hit >= double:
            return "hit"
        elif stay >= hit and stay >= double:
            return "stay"
        else:
            return "double"


    #determine action based on Q values or do random
    def choose_action(self, player, dealer, usable_aces):
        if (np.random.uniform(0,1)) < self.epsilon:
            return np.random.choice(["hit","stay","double"])
        else:
            return self.best_action(player,dealer,usable_aces)
        

    #update the Q values based on the formula
    #here maxQ' is the best Q value based on where we went after we made our last choice
    #basically when we chose Q, we got to Q' which has a very good/bad outcome
    #thus update our new Q to factor in what happened last time we choose the action
    def update(self, reward, action,  old_player, old_dealer, old_aces, new_player, new_dealer, new_aces, is_terminal=False):
        actionid = 0 if action == "hit" else (1 if action == "stay" else 2)
        oldQ = self.Q[old_player, old_dealer, old_aces, actionid]
        
        # If the game is over, future value is 0. 
        # Otherwise, look for the best action in the next state.
        if is_terminal:
            maxQ = 0
        else:
            maxQ = np.max(self.Q[new_player,new_dealer,new_aces]) #gets max of the actions with those new states

        # Q = Q + alpha(reward + gamma*maxQ' - Q)
        #update
        self.Q[old_player, old_dealer, old_aces, actionid] = oldQ + (self.alpha * (reward + (self.gamma * maxQ) - oldQ))

    
    def decay_epsilon(self):
        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay
    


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
        while (num_hands <= games):

            game = Blackjack(False)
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

                status = "continue"
                while status == "continue":
                    #get info
                    player_sum = game.get_hand_value(game.player)
                    usable_aces = self.has_usable_ace(game.player)
                    #choose action
                    action = self.choose_action(player_sum, dealer, usable_aces)
                    #do the action
                    status = game.player_action(action)
                    #new info
                    new_player_sum = game.get_hand_value(game.player)
                    new_useable_aces = self.has_usable_ace(game.player)

                        

                    if status != "continue" or action in ["stay", "double"]:
                    # Game is over, maxQ for the next state is 0
                        final_result = game.game_result()
                        if (status == "player_blackjack" or final_result == "win"):
                            reward = 1
                        elif (status == "player_bust" or final_result == "loss"):
                            reward = -1
                        else:
                            reward = 0
                            
                        if action == "double":
                            reward *= 2 #double bet on double
                        self.update(reward, action, player_sum, dealer, usable_aces, new_player_sum, dealer, new_useable_aces, is_terminal=True)
                        game.clear()
                            
                        break
                    else:
                        # Game continues, update with standard maxQ
                        #havent won or lost yet but in a better
                        # or worse position to win later i.e.(maxQ' and the discount rate)
                        self.update(0, action, player_sum, dealer, usable_aces, new_player_sum, dealer, new_useable_aces, is_terminal=False)
                game.reshuffle_make_deck()    
                ##DECAY FUNCTION WHEN TRAINING INITIALLY
                #self.decay_epsilon()
        
                

    

    #uses the learned info doesnt train further
    def play(self, games):
        wins = 0
        losses = 0
        draws = 0
        num_hands = 1
        game = Blackjack(self.log)

        while (num_hands <= games):
            print("DEBUG 1")


            while (not game.cut and num_hands <= games):
                #create game
                game.player = [game.deal_card(), game.deal_card()]
                game.dealer = [game.deal_card(), game.deal_card()]
                num_hands += 1
                print("DEBUG 2")
                status = "continue"
                if self.log:
                    print(f"Player: {game.hand_toString(game.player)}  value: {game.get_hand_value(game.player)}")
                
                while status == "continue":
                    print("DEBUG 3")

                    player_sum = game.get_hand_value(game.player)
                    usable_ace = self.has_usable_ace(game.player)
                    dealer_card = int(game.dealer[0]['number']) if game.dealer[0]['number'] not in ['J', 'Q', 'K', 'A'] else (10 if game.dealer[0]['number'] != 'A' else 11)
                    action = self.best_action(player_sum,dealer_card,usable_ace)
                    status = game.player_action(action)
                    
                    
                    if action in ["stay", "double"]:
                        break
                        
                    if self.log:
                        print(f"Player: {game.hand_toString(game.player)}  value: {game.get_hand_value(game.player)}")
                

                if status == "continue":
                    if self.log:
                        print(f"Dealer has: {game.hand_toString(game.dealer)}  value: {game.get_hand_value(game.dealer)}")
                    game.dealer_action()

                print(f"DEBUG CUT : {game.cut}")
                print("RESULT: "+game.game_result())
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


    train = False 
    if (train):
        agent.train(50000)
        #save Q table to file
        np.save('blackjack_q_table.npy', agent.Q)
        print("Q-table saved!")
        #print(f"ACES: {agent.aces}")
        

    start_money = 100
    money = 100
    bet_size = 15
    test_games = 10
    

    if agent.log:
            print("-----")
    
    wins, losses, draws = agent.play(test_games)
    
    
    print()
    print(f"Wins: {wins}, Losses: {losses}, Draws: {draws}")
    print(f"Win rate: {wins/test_games*100:.2f}%")
    print(f"Draw rate: {draws/test_games*100:.2f}%")
    print(f"Loss rate: {losses/test_games*100:.2f}%")
    print(f"start money: {start_money}")
    print(f"end money: {money}")
    print(f"gain/loss: {money-start_money}")
    print()

    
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

        for i in range(22):
            print("~"*30)
            print(f"Player sum: {i}:")
            for j in range(2,12):
                print(f"\tDealer value: {j}:")
                print(f"\t\tother: {agent.Q[i][j][0]}")
                print(f"\t\thas ace & is 11: {agent.Q[i][j][1]}")
        print(agent.Q[21][6])
