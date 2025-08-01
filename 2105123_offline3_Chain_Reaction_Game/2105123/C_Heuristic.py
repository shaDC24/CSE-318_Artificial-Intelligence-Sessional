from A_Params import PR, PLAYER
from B_Board import BOARD_STATE
import sys

INT_MIN = -sys.maxsize - 1
INT_MAX = sys.maxsize

class HEURISTIC_CLASS:
    def __init__(self, game_state = None, player = None):
        if game_state is not None and player is not None:
            self.game_state = game_state
            self.player = player
            self.ROWS = game_state.get_ROWS()
            self.COLS = game_state.get_COLS()
            self.board_state = game_state.get_board_state()
            if PR:
                print(f"Constructor called with player: {player}")
                print(f"Board dimensions: {self.ROWS}x{self.COLS}")
                
    def set_player(self, p):
        self.player = p
        if PR:
            print(f"Player set to: {p}")

    def get_opponent(self):
        opponent = PLAYER.BLUE if self.player == PLAYER.RED else PLAYER.RED
        if PR:
            print(f"Opponent player: {opponent}")
        return opponent   
    def parse_board(self):
        board=self.game_state.get_board_state()
        ai_orbs = []
        opponent_orbs = []
        cell_info = {}
        
        for i in range(self.ROWS):
            for j in range(self.COLS):
                cell = board[i][j]
                critical_mass = self.game_state.compute_critical_mass(i, j)
                
                if cell.get_player()==PLAYER.EMPTY:
                    cell_info[(i,j)] = {'count': 0, 'color': None, 'critical_mass': critical_mass}
                else:
                    count = cell. get_current_cell_orb_count()
                    color = cell.get_player()
                    cell_info[(i,j)] = {'count': count, 'color': color, 'critical_mass': critical_mass}
                    
                    if color == self.player:
                        ai_orbs.extend([(i,j)] * count)
                    elif color == self.get_opponent():  
                        opponent_orbs.extend([(i,j)] * count)
        
        return ai_orbs, opponent_orbs, cell_info 
    def get_region_type(self,row, col):
        _, _, cell_info = self.parse_board()
        corners = [(0,0), (0,self.COLS-1), (self.ROWS-1,0), (self.ROWS-1,self.COLS-1)]
        if (row, col) in corners:
             return 'corner'
        elif row == 0 or row == self.ROWS-1 or col == 0 or col == self.COLS-1:
            return 'edge'
        else:
            return 'center'
    def player_to_char(self, player_enum):
        if player_enum == PLAYER.RED:
            return 'R'
        elif player_enum == PLAYER.BLUE:
            return 'B'
        return None
    
    def heuristic1_control_over_different_regions(self):
        try:
            _, _, cell_info = self.parse_board()
            
            region_control = {'corner': {'B': 0, 'R': 0}, 
                            'edge': {'B': 0, 'R': 0}, 
                            'center': {'B': 0, 'R': 0}}
            
            for (i, j), info in cell_info.items():
                if info['count'] > 0:
                    region = self.get_region_type(i, j)
                    color_char = self.player_to_char(info['color'])
                    if color_char:
                        region_control[region][color_char] += info['count']

            
            region_weights = {'corner': 3.0, 'edge': 2.0, 'center': 1.0}
            
            
            ai_territory_score = 0
            opponent_territory_score = 0
            
            for region, weights in region_weights.items():
                if self.player==PLAYER.RED:
                    ai_control = region_control[region]['R']
                    opponent_control = region_control[region]['B']
                else:
                    ai_control = region_control[region]['B']
                    opponent_control = region_control[region]['R']
                                        
                
                if ai_control > opponent_control:
                    ai_territory_score += (ai_control - opponent_control) * weights * 1.5
                elif opponent_control > ai_control:
                    opponent_territory_score += (opponent_control - ai_control) * weights * 1.5
            
            if(self.player):
                diff = ai_territory_score - opponent_territory_score
            else:
                diff=-( ai_territory_score - opponent_territory_score)
            if PR:
                print(f"heuristic2_explosion: this = {ai_territory_score}, opponent = {opponent_territory_score}, diff = {diff}")
            return diff
        except Exception as e:
            print(f"Error in heuristic2_explosion: {e}")
            return 0
             
    def get_neighbors(self,row, col):
        neighbors = []
        for dr, dc in [(-1,0), (1,0), (0,-1), (0,1)]:
            nr, nc = row + dr, col + dc
            if 0 <= nr < self.ROWS and 0 <= nc < self.COLS:
                neighbors.append((nr, nc))
        return neighbors

    def calculate_chain_potential(self,start_row, start_col, color):
        _, _, cell_info = self.parse_board()        
        visited = set()
        queue = [(start_row, start_col, 1)]
        max_depth = 1
                
        while queue:
            row, col, depth = queue.pop(0)
            if (row, col) in visited:
                continue
            visited.add((row, col))
            max_depth = max(max_depth, depth)
            for nr, nc in self.get_neighbors(row, col):
                if (nr, nc) not in visited:
                    neighbor_info = cell_info[(nr, nc)]
                    if (neighbor_info['count'] >= (neighbor_info['critical_mass'] - 1) or 
                        neighbor_info['color'] != color):
                        queue.append((nr, nc, depth + 1))
                
        return max_depth
              
    def heuristic2_chain_reaction_potential_value(self):
        try:
            _, _, cell_info = self.parse_board()
            opponent=self.get_opponent()
 
            ai_chain_potential = 0
            opponent_chain_potential = 0
            
            for (i, j), info in cell_info.items():
                if info['count'] >= info['critical_mass'] - 1 and info['count'] > 0:
                    chain_length = self.calculate_chain_potential(i, j, info['color'])
                    
                    if info['color'] == self.player:
                        ai_chain_potential +=( chain_length ** 2)
                    elif info['color'] == opponent:
                        opponent_chain_potential +=( chain_length ** 2)
            
            if self.player:
                score = ai_chain_potential - opponent_chain_potential
            else :
                score = -(ai_chain_potential - opponent_chain_potential)    
            return score 
            
        except Exception as e:
            print(f"Error in heuristic1_legal_moves: {e}")
            return 0

    def heuristic3_critical_mass_proximity(self):
        try:
            _, _, cell_info = self.parse_board()            
            this_cell = 0
            opponent_cell = 0
            opponent = self.get_opponent()

            for (i, j), info in cell_info.items():
                if info['count'] > 0:
                    proximity_to_critical = info['count'] / info['critical_mass']
                    proximity_score = proximity_to_critical ** 2
                    if info['color'] == self.player:
                        this_cell += proximity_score
                    elif info['color'] == opponent:
                        opponent_cell += proximity_score
            if self.player:
             diff = this_cell - (opponent_cell*1.5)
            else:
                diff = -(this_cell - (opponent_cell*1.5))
            if PR:
                print(f"heuristic4_cell_count: this = {this_cell}, opponent = {opponent_cell}, diff = {diff}")
            return diff
        except Exception as e:
            print(f"Error in heuristic4_cell_count: {e}")
            return 0
    def heuristic4_weighted_position(self):
        try:
            _, _, cell_info = self.parse_board()
            this_score = 0
            opponent_score = 0
            opponent = self.get_opponent()
            position_weights = {
                2: 3.0,  
                3: 2.0, 
                4: 1.0   
            }
            for (i,j),info in cell_info.items():
                if info['color'] == self.player:
                    weight = position_weights[info['critical_mass']]
                    this_score+=weight
                elif info['color'] == opponent:
                    weight = position_weights[info['critical_mass']]
                    opponent_score += (info['count'] * weight)                               
            if self.player:
                diff = this_score - opponent_score
            else :
                 diff = -(this_score - opponent_score)
                    
            if PR:
                print(f"heuristic3_position: this = {this_score}, opponent = {opponent_score}, diff = {diff}")
            return diff
        except Exception as e:
            print(f"Error in heuristic3_position: {e}")
            return 0

    def heuristic5_orbs_count(self):
        try:
            ai_orbs, opponent_orbs, _ = self.parse_board()
            ai_count = len(ai_orbs)
            opponent_count = len(opponent_orbs)
            
            if self.player:
                diff = ai_count - opponent_count
            else :
                diff= -(ai_count - opponent_count)   
            if PR:
                print(f"heuristic5_orbs_count: this = {ai_count}, opponent = {opponent_count}, diff = {diff}")
            return diff
        except Exception as e:
            print(f"Error in heuristic5_orbs_count: {e}")
            return 0

    def heuristic_combined(self):
        if self.game_state.is_game_over():
            winner = self.game_state.winner_of_the_game()
            if PR:
                print(f"$$$$$Game over! Winner: {winner}$$$$$")
            if winner == self.player:
                return INT_MAX
            elif winner != PLAYER.EMPTY and winner != self.player:
                return INT_MIN
            else:
                return 0

        try:
            
            total_existing_orb = len(self.parse_board()[0]) + len(self.parse_board()[1])
            maximum_possible_orbs = self.ROWS * self.COLS * 4
            game_phase=(total_existing_orb/maximum_possible_orbs)
            h1 = self.heuristic1_control_over_different_regions()
            h2 = self.heuristic2_chain_reaction_potential_value()
            h3 = self.heuristic3_critical_mass_proximity()
            h4 = self.heuristic4_weighted_position()
            h5 = self.heuristic5_orbs_count()
            if PR:
                print(f"Phase on board: {game_phase}")
                print(f"Scores => Legal moves: {h1}, Explosion: {h2}, Position: {h3}, Cell count: {h4}, Orb count: {h5}")
# 🟢 Early Game (few orbs on the board)
# Goals:
# Maximize mobility and safe expansion
# Control strategic positions (corners, edges)
# Avoid early loss due to poor placement                
# heuristic1_control_over_different_regions	Controlling corners and edges is vital early because they’re safer and harder to capture.
# heuristic5_orbs_count	More orbs = more influence = more options. Early board control matters.
# heuristic3_critical_mass_proximity	Helps you build toward chain reactions without triggering them prematurely.
# Less Important Heuristics:
# heuristic2_chain_reaction_potential_value — not many orbs yet to start chains.
# heuristic4_critical_mass — early on, it’s more about territory than weighted positions.
            if game_phase<0.3:
                score = h1 * 55 + h2 * 10 + h3 * 75 + h4 * 15 + h5* 45
                if PR:
                    print(f"Combined heuristic (early game) score : {score}")
# 🟡 Mid Game (moderate orb density)
# Goals:

# Build toward chain reactions

# Prepare aggressive plays while minimizing vulnerability

# Maintain or improve territory control

# Most Important Heuristics:

# Heuristic	Why?
# heuristic2_chain_reaction_potential_value	As the board gets more filled, potential for chain explosions increases.
# heuristic4_critical_mass	Positions like corners/edges matter more now when combined with orb count.
# heuristic1_control_over_different_regions	Still important as region control defines safe zones.

# Medium Weight:

# heuristic3_critical_mass_proximity — helps prevent vulnerable pre-explosions.

# heuristic5_orbs_count — now less important than quality of positioning.                    
            elif 0.3<=game_phase<0.7 :
                score = h1 * 35 + h2 * 55 + h3 * 75 + h4 * 45 + h5* 10
                if PR:
                    print(f"Combined heuristic (mid game) score : {score}")
# 🔴 Late Game (most cells are occupied)
# Goals:

# Execute chain reactions to eliminate opponents

# Minimize over-extension and vulnerability

# Trigger decisive plays

# Most Important Heuristics:

# Heuristic	Why?
# heuristic2_chain_reaction_potential_value	Chains can now decide the game. Bigger chains = more likely to win.
# heuristic4_critical_mass	Maximizing final utility from critical positions is essential.
# heuristic3_critical_mass_proximity	You need to stay just under explosion thresholds or use them to win.

# Less Important Heuristics:

# heuristic1_control_over_different_regions — territory doesn't matter as much; it’s about explosions.

# heuristic5_orbs_count — raw count isn't as valuable as explosive potential.                                            
            else:

                score = h1 * 15 + h2 * 55 + h3 * 75 + h4 * 45 + h5* 10
                if PR:
                    print(f"Combined heuristic (late game) score : {score}")
            
            return score

        except Exception as e:
            print(f"Error in heuristic calculation: {e}")
            return 0          
               