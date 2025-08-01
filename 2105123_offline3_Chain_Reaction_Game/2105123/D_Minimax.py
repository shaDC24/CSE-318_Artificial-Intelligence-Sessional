import sys,random
from A_Params import PR, PLAYER, MOVES
from C_Heuristic import HEURISTIC_CLASS

INT_MIN = -sys.maxsize - 1
INT_MAX = sys.maxsize

class MINIMAX_WITH_ALPHA_BETA_PRUNING:
    def __init__(self, alpha= INT_MIN, beta = INT_MAX, player=None):
        self.alpha = alpha
        self.beta = beta
        self.heuristic = None
        self.maximized_player = player
        self.heuristic_type = "combined"
        self.nodes_evaluated = 0
        

    def set_heuristic(self, game_state, player):
        self.heuristic = HEURISTIC_CLASS(game_state, player)
        self.maximized_player = player
    def set_heuristic_type(self, heuristic_type):
        self.heuristic_type = heuristic_type
        if PR:
            print(f"Heuristic type set to: {heuristic_type}")   
    def get_heuristic_type(self):
        return self.heuristic_type          
    # def set_heuristic_type(self, heuristic_type,player):
    #     self.heuristic_type = heuristic_type
    #     self.maximized_player=player
    #     if PR:
    #         print(f"Heuristic type set to: {heuristic_type}")                     
    def is_terminal_node(self, depth: int, game_state):
        if PR:
            print(f"Checking terminal node at depth: {depth}")
        return depth == 0 or game_state.is_game_over()

    def evaluation_of_terminal_state_heuristic(self,game_state,player):
        self.maximized_player=player
        if PR:
            print(f"Evaluating terminal node with heuristic: {self.heuristic.heuristic_combined()} with maximized player : {self.maximized_player}")
        if game_state.is_game_over():
            winner = game_state.winner_of_the_game()
            if winner == self.maximized_player:
                return INT_MAX  
            elif winner != PLAYER.EMPTY: 
                return INT_MIN 
            else: 
                return 0            
        if not self.heuristic:
            self.heuristic = HEURISTIC_CLASS(game_state, self.maximized_player)
        
        self.heuristic.game_state = game_state
        self.heuristic.player = self.maximized_player
        self.heuristic.ROWS = game_state.get_ROWS()
        self.heuristic.COLS = game_state.get_COLS()
        self.heuristic.board_state = game_state.get_board_state()
            
        self.nodes_evaluated += 1
        
        try:
            if self.heuristic_type == "control_over_different_regions":
                return self.heuristic.heuristic1_control_over_different_regions()
            elif self.heuristic_type == "chain_reaction_potential_value":
                return self.heuristic.heuristic2_chain_reaction_potential_value()
            elif self.heuristic_type == "critical_mass_proximity":
                return self.heuristic.heuristic3_critical_mass_proximity()
            elif self.heuristic_type == "weighted_position":
                return self.heuristic.heuristic4_weighted_position()
            elif self.heuristic_type == "orbs_count":
                return self.heuristic.heuristic5_orbs_count()
            elif self.heuristic_type == "combined":
                return self.heuristic.heuristic_combined()
            else:
                return self.heuristic.heuristic_combined()
                
        except Exception as e:
            print(f"Error in heuristic evaluation: {e}", file=sys.stderr)
            return 0
        
    def maximize(self, game_state, depth,alpha,beta):
        max_value = INT_MIN
        best_move = MOVES(-1, -1)
        legal_moves = game_state.get_all_valid_moves()
        random.shuffle(legal_moves)

        if not legal_moves:
            return self.evaluation_of_terminal_state_heuristic(game_state, self.maximized_player), best_move

        for move in legal_moves:
            temp_state = game_state.copy()
            temp_state.make_a_move(move)
            current_value, _ = self.minimax(temp_state, depth - 1, False,alpha,beta)
            if current_value > max_value or (current_value == max_value and best_move.get_row() == -1):
                max_value = current_value
                best_move = move

            self.alpha = max(self.alpha, max_value)
            if self.beta <= self.alpha:
                if PR:
                    print(f"Alpha-beta pruning at maximize: alpha={self.alpha}, beta={self.beta}")                
                break

        return max_value, best_move

    def minimize(self, game_state, depth,alpha,beta):
        min_value = INT_MAX
        best_move = MOVES(-1, -1)
        legal_moves = game_state.get_all_valid_moves()
        random.shuffle(legal_moves)

        if not legal_moves:
            return self.evaluation_of_terminal_state_heuristic(game_state, self.maximized_player), best_move

        for move in legal_moves:
            temp_state = game_state.copy()
            temp_state.make_a_move(move)
            current_value, _ = self.minimax(temp_state, depth - 1, True,alpha,beta)

            if current_value < min_value or (current_value == min_value and best_move.get_row() == -1):
                min_value = current_value
                best_move = move

            self.beta = min(self.beta, min_value)
            if self.beta <= self.alpha:
                break

        return min_value, best_move

    def minimax(self, game_state, depth, is_maximizing,alpha=INT_MIN,beta=INT_MAX):
        if self.is_terminal_node(depth, game_state):
            return self.evaluation_of_terminal_state_heuristic(game_state, self.maximized_player), MOVES(-1, -1)  
        if is_maximizing:    
            return self.maximize(game_state, depth,alpha,beta) 
        else:
            return self.minimize(game_state, depth,alpha,beta)
    
    def reset_alpha_beta(self):
        if PR:
            print("RESET alpha-beta")
        self.alpha = INT_MIN
        self.beta = INT_MAX
        self.nodes_evaluated = 0
