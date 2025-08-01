import time
from B_Board import BOARD_STATE
from A_Params import PLAYER, MOVES,PR
from D_Minimax import MINIMAX_WITH_ALPHA_BETA_PRUNING
from F_Random_Ai import RandomAI

class EnhancedGameEngine:
    def __init__(self, game_file="gamestate.txt"):
        self.game_file = game_file
        self.minimax = MINIMAX_WITH_ALPHA_BETA_PRUNING()
        self.random_ai = RandomAI()
        self.running = False

        
        self.agent1_type = "minimax"  
        self.agent2_type = "random"   
        self.agent1_player = PLAYER.RED
        self.agent2_player = PLAYER.BLUE
    
        self.minimax_depth = 4
        self.minimax_heuristic = "combined"
        

        self.move_callback = None
        self.game_over_callback = None
        
    def set_callbacks(self, move_callback=None, game_over_callback=None):
        self.move_callback = move_callback
        self.game_over_callback = game_over_callback
        
    def configure_agents(self, agent1_type="minimax", agent2_type="random", 
                        agent1_player=PLAYER.RED, agent2_player=PLAYER.BLUE,
                        minimax_depth=4, minimax_heuristic="combined"):

        self.agent1_type = agent1_type
        self.agent2_type = agent2_type
        self.agent1_player = agent1_player
        self.agent2_player = agent2_player
        self.minimax_depth = minimax_depth
        self.minimax_heuristic = minimax_heuristic
        print(f"the minimax depth : {minimax_depth}")
        
        self.minimax.set_heuristic_type(minimax_heuristic)
        
        print(f"Agent 1: {agent1_type} ({agent1_player})")
        print(f"Agent 2: {agent2_type} ({agent2_player})")
        if agent1_type == "minimax" or agent2_type == "minimax":
            print(f"Minimax depth: {minimax_depth}, heuristic: {minimax_heuristic}")
  
    def get_agent_move(self, game_state, agent_type, player):

        try:
            if agent_type == "minimax":
                self.minimax.reset_alpha_beta()
                self.minimax.set_heuristic(game_state, player)
                
              
                score, best_move = self.minimax.minimax(game_state, self.minimax_depth, True)
                return best_move
                
            elif agent_type == "random":
                self.random_ai.set_player(player)
                return self.random_ai.get_move(game_state)
                
            else:
                print(f"Unknown agent type: {agent_type}")
                return MOVES(-1, -1)
                
        except Exception as e:
            print(f"Error getting agent move: {e}")
            valid_moves = game_state.get_all_valid_moves()
            if valid_moves:
                return valid_moves[0]
            return MOVES(-1, -1)
    
    def write_game_state_to_file(self, game_state, move_type):

        try:
            with open(self.game_file, 'w') as f:
                f.write(f"{move_type}\n")
                
                board = game_state.get_board_state()
                rows, cols = game_state.get_ROWS(), game_state.get_COLS()
                
                for i in range(rows):
                    row_data = []
                    for j in range(cols):
                        cell = board[i][j]
                        orb_count = cell.get_current_cell_orb_count()
                        player = cell.get_player()
                        
                        if orb_count == 0:
                            row_data.append("0")
                        else:
                            player_char = "R" if player == PLAYER.RED else "B"
                            row_data.append(f"{orb_count}{player_char}")
                    
                    f.write(" ".join(row_data) + "\n")
                    
        except Exception as e:
            print(f"Error writing game state: {e}")
            
    def play_single_game(self, rows=9, cols=6, gui_mode=False, move_delay=1.0):
        try:
            self.running=True
            game_state = BOARD_STATE(rows, cols, self.agent1_player)
            game_moves = 0
            
            if PR:
                print(f"\n--- Starting Game ---")
                print(f"Board size: {rows}x{cols}")
            if gui_mode:
                self.write_game_state_to_file(game_state, "Game Start:")
                if self.move_callback:
                    self.move_callback(game_state, "Game started")
                
            # while not game_state.is_game_over() and game_moves < max_moves:
            while not game_state.is_game_over() and self.running :
                current_player = game_state.get_current_player()
                
                if current_player == self.agent1_player:
                    agent_type = self.agent1_type
                    agent_name = f"Agent1({self.agent1_type})"
                else:
                    agent_type = self.agent2_type
                    agent_name = f"Agent2({self.agent2_type})"
                move = self.get_agent_move(game_state, agent_type, current_player)
                if (not self.running) or game_state.is_game_over() :
                    break
                if move.get_row() == -1:
                    if PR:
                        print(f"No valid move found for {agent_name}")
                    break
                
                game_state.make_a_move(move)
                game_moves += 1
                
                if PR:
                    print(f"Move {game_moves}: {agent_name} played ({move.get_row()}, {move.get_col()})")
                if gui_mode:
                    move_type = f"{agent_name} Move:"
                    self.write_game_state_to_file(game_state, move_type)
                    
                    if self.move_callback:
                        self.move_callback(game_state, f"{agent_name} played ({move.get_row()}, {move.get_col()})")
                 
                    if move_delay > 0:
                        time.sleep(move_delay)
            self.running = False
            winner = PLAYER.EMPTY
            if game_state.is_game_over():
                winner = game_state.winner_of_the_game()
                
            if PR:
                print(f"Game ended after {game_moves} moves")
                if winner != PLAYER.EMPTY:
                    winner_agent = "Agent1" if winner == self.agent1_player else "Agent2"
                    print(f"Winner: {winner_agent} ({winner})")
                else:
                    print("Game ended in draw")
            if gui_mode and self.game_over_callback:
                self.game_over_callback(winner, game_moves)
            print(winner)        
            return {
                "winner": winner,
                "moves": game_moves,
                "game_state": game_state,
                "agent1_player": self.agent1_player,
                "agent2_player": self.agent2_player
            }
            
        except Exception as e:
            print(f"Error in play_single_game: {e}")
            self.running=False
            return None
    def stop(self):
        print("Stopping game...")
        self.running = False
   
