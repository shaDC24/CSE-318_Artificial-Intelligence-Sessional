import os
import time
from A_Params import PLAYER, MOVES, CELL_STATE,PR
from B_Board import BOARD_STATE
from D_Minimax import MINIMAX_WITH_ALPHA_BETA_PRUNING

class GameEngine:
    def __init__(self, game_file="gamestate.txt"):
        self.game_file = game_file
        self.minimax = MINIMAX_WITH_ALPHA_BETA_PRUNING()
        self.ai_player = PLAYER.BLUE 
        self.running = False
    def getMinimax(self):
        return self.minimax
      
    def set_ai_player(self, player):
        self.ai_player = player
        
    def get_best_move(self, game_state, depth):
        try: 
            # start_time = time.time()
            if PR:
                print(f"minimax depth : {depth}")
                print(f"minimax heuristc : {self.minimax.get_heuristic_type()}")
            self.minimax.reset_alpha_beta()
            current_player = game_state.get_current_player()
            self.minimax.set_heuristic(game_state, current_player)
            score, best_move = self.minimax.minimax(game_state, depth, True)
            # print(f"Depth: {depth}, Heuristic: {self.minimax.get_heuristic_type()}, Time: {end_time - start_time:.4f}s, Move: ({best_move.get_row()}, {best_move.get_col()})")
            # end_time = time.time()
            return best_move
            
        except Exception as e:
            print(f"Best move not found from minimax : {e}")
            valid_moves = game_state.get_all_valid_moves()
            if valid_moves:
                return valid_moves[0]
            return MOVES(-1, -1)
    
    def parse_game_state_file(self):
        try:
            if not os.path.exists(self.game_file):
                return None, None
                
            with open(self.game_file, 'r') as f:
                lines = f.readlines()
                
            if len(lines) < 2:
                return None, None
            header = lines[0].strip()
            board_lines = [line.strip() for line in lines[1:] if line.strip()]
            if not board_lines:
                return None, None
                
            rows = len(board_lines)
            cols = len(board_lines[0].split()) if board_lines else 0
            
            if rows == 0 or cols == 0:
                return None, None
                
            if "Human Move:" in header:
                current_player = PLAYER.BLUE  
            elif "AI Move:" in header:
                current_player = PLAYER.RED  
            else:
                current_player = PLAYER.RED   
                
            game_state = BOARD_STATE(rows, cols, current_player)
            board = [[CELL_STATE() for _ in range(cols)] for _ in range(rows)]
            
            for i, line in enumerate(board_lines):
                if i >= rows:
                    break
                    
                cells = line.split()
                for j, cell_data in enumerate(cells):
                    if j >= cols:
                        break
                        
                    if cell_data == "0":
                        board[i][j] = CELL_STATE(0, PLAYER.EMPTY)
                    else:
                        try:
                            count = int(cell_data[:-1])
                            player_char = cell_data[-1]
                            player = PLAYER.RED if player_char == 'R' else PLAYER.BLUE
                            board[i][j] = CELL_STATE(count, player)
                        except (ValueError, IndexError):
                            board[i][j] = CELL_STATE(0, PLAYER.EMPTY)
                            
            game_state.set_board_state(board)
            return game_state, header
            
        except Exception as e:
            print(f"Error in reading input from file : {e}")
            return None, None
    
    def write_game_state_file(self, game_state, move_type):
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
            print(f"Error in writing output to file : {e}")
    
    def run_ai_engine(self, ai_player=PLAYER.BLUE, depth=4):
        self.ai_player = ai_player
        self.running = True
        
        print(f"AI Engine started for player {ai_player}")
        print(f"Monitoring file: {self.game_file}")
        
        last_modified = 0
        
        while self.running and not game_state.is_game_over():
            try:
                if not os.path.exists(self.game_file):
                    #time.sleep(0.5)
                    continue
                    
                current_modified = os.path.getmtime(self.game_file)
                if current_modified <= last_modified:
                    #time.sleep(0.5)
                    continue
                    
                last_modified = current_modified
                
                game_state, header = self.parse_game_state_file()
                if not game_state:
                    #time.sleep(0.5)
                    continue
                current_player = game_state.get_current_player()
                
                should_move = False
                if "Human Move:" in header and current_player == self.ai_player:
                    should_move = True
                elif "Game Start:" in header and self.ai_player == PLAYER.RED:
                    should_move = True
                
                if not should_move:
                    #time.sleep(0.5)
                    continue
                
              
                if game_state.is_game_over():
                    winner = game_state.winner_of_the_game()
                    print(f"Game Over! Winner: {winner}")
                    break
                
                print(f"AI ({self.ai_player}) is thinking...")
                
          
                best_move = self.get_best_move(game_state, depth)
                
                if best_move.get_row() == -1:
                    print("No valid moves available")
                    break
                
          
                game_state.make_a_move(best_move)
                
                print(f"AI played: ({best_move.get_row()}, {best_move.get_col()})")
                
      
                self.write_game_state_file(game_state, "AI Move:")
   
                if game_state.is_game_over():
                    winner = game_state.winner_of_the_game()
                    print(f"Game Over! Winner: {winner}")
                    break
                    
            except Exception as e:
                print(f"Error in AI engine: {e}")
                #time.sleep(1)
                
        print("AI Engine stopped")
    
    def stop_ai_engine(self):
        self.running = False
