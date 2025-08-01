import random
from A_Params import PLAYER, MOVES,PR
class RandomAI:
    def __init__(self, player=PLAYER.RED):
        self.player = player
        self.name = f"Random AI ({player})"
        if PR:
            print(f"Random agent is : {self.player}")
            
    def get_move(self, game_state):
        try:
            valid_moves = game_state.get_all_valid_moves()
            if not valid_moves:
                return MOVES(-1, -1) 
                
            return random.choice(valid_moves)
            
        except Exception as e:
            print(f"Error in RandomAI.get_move: {e}")
            return MOVES(-1, -1)
            
    def set_player(self, player):
        self.player = player
        self.name = f"Random AI ({player})"
        
    def get_player(self):
        return self.player
        
    def get_name(self):
        return self.name