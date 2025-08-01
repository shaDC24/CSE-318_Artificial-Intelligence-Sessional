from A_Params import PR, CELL_STATE, PLAYER, MOVES , WIN
directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

class BOARD_STATE:
    def __init__(self, ROWS=None, COLS=None, player=None):
        self.moves_made = 0
        if ROWS is not None and COLS is not None and player is not None:
            self.ROWS = ROWS
            self.COLS = COLS
            self.board_state = [[CELL_STATE() for _ in range(COLS)] for _ in range(ROWS)]
            self.current_player = player
            if PR:
                print(f"BOARD_STATE initialized with ROWS={ROWS}, COLS={COLS}")
        else:
            self.board_state = []
            self.current_player = None
            self.ROWS = 0
            self.COLS = 0

    def copy(self):
        new_state = BOARD_STATE(self.ROWS, self.COLS, self.current_player)

        for i in range(self.ROWS):
            for j in range(self.COLS):
                orig_cell = self.board_state[i][j]
                new_cell = new_state.board_state[i][j]
                new_cell.set_current_cell_orb_count(orig_cell.get_current_cell_orb_count())
                new_cell.set_player(orig_cell.get_player())
        if PR:
            print("BOARD_STATE copy constructor is called.")
        return new_state

    def assign(self, other):
        if self is not other:
            self.ROWS = other.ROWS
            self.COLS = other.COLS
            self.current_player = other.current_player
            self.board_state = [[CELL_STATE(cell.get_current_cell_orb_count(), cell.get_player())
                                for cell in row] for row in other.board_state]
            self.moves_made = other.moves_made
            if PR:
                print("BOARD_STATE assignment operator called.")
        return self


    def set_rows(self, rows):
        self.ROWS = rows

    def set_cols(self, cols):
        self.COLS = cols

    def set_current_player(self, player):
        self.current_player = player

    def set_board_state(self, new_board_state):
        self.board_state = new_board_state

    def get_ROWS(self):
        return self.ROWS

    def get_COLS(self):
        return self.COLS

    def get_current_player(self):
        return self.current_player

    def get_board_state(self):
        return self.board_state

    def compute_critical_mass(self, row, col):
        if (row, col) in [(0, 0), (0, self.COLS - 1), (self.ROWS - 1, 0), (self.ROWS - 1, self.COLS - 1)]:
            return 2
        if (row == 0) or (row == self.ROWS - 1) or (col == 0) or (col == self.COLS - 1):
            return 3
        return 4

    def is_valid_move(self, move):
        if not move.is_valid_move(self.ROWS, self.COLS):
            if PR:
                print(f"Move ({move.get_row()}, {move.get_col()}) is out of board range.")
            return False
        cell = self.board_state[move.get_row()][move.get_col()]
        if cell.get_player() in (PLAYER.EMPTY, self.current_player):
            if PR:
                print(f"Move ({move.get_row()}, {move.get_col()}) is valid for player {self.current_player}")
            return True
        if PR:
            print(f"Move ({move.get_row()}, {move.get_col()}) is invalid: cell occupied by opponent.")
        return False

    def get_all_valid_moves(self):
        move_list = []
        for r in range(self.ROWS):
            for c in range(self.COLS):
                m = MOVES(r, c)
                if self.is_valid_move(m):
                    move_list.append(m)
        return move_list
    
    def serialize_board(self,board):
        return tuple(
            tuple(
                (cell.get_current_cell_orb_count(), str(cell.get_player()))
                for cell in row
            )
            for row in board
        )
    def explotion_operation(self):
        should_exploded = True
        visited_states = set()  
        while should_exploded:
            if self.is_game_over():
                if PR:
                    print(".............................Game is over.....................")
                break

            board_key = self.serialize_board(self.board_state)
            if board_key in visited_states:
                if PR:
                    print("....................................Detected repeating board state.... Stopping explosions.....................")
                break
            visited_states.add(board_key)
            should_exploded = False

            copy_board = [[CELL_STATE(cell.get_current_cell_orb_count(), cell.get_player())
                        for cell in row] for row in self.board_state]

            for i in range(self.ROWS):
                for j in range(self.COLS):
                    critical_mass = self.compute_critical_mass(i, j)
                    cell = self.board_state[i][j]

                    if cell.get_current_cell_orb_count() >= critical_mass:
                        should_exploded = True
                        exploding_player = cell.get_player()
                        remaining_orb = cell.get_current_cell_orb_count() - critical_mass

                        if PR:
                            print(f"Explosion at ({i}, {j}) by player {exploding_player}")
                        copy_board[i][j].set_current_cell_orb_count(remaining_orb)
                        copy_board[i][j].set_player(PLAYER.EMPTY if remaining_orb == 0 else exploding_player)

                        for d in directions:
                            new_row, new_col = i + d[0], j + d[1]
                            m = MOVES(new_row, new_col)
                            if m.is_valid_move(self.ROWS, self.COLS):
                                orb_count = copy_board[new_row][new_col].get_current_cell_orb_count() + 1
                                copy_board[new_row][new_col].set_current_cell_orb_count(orb_count)
                                copy_board[new_row][new_col].set_player(exploding_player)
                                if PR:
                                    print(f"   ### Orb added to ({new_row}, {new_col}) ###")

            if should_exploded:
                self.board_state = copy_board
                if PR:
                    print("Board updated after explosions.")

    def make_a_move(self, move):
        if not self.is_valid_move(move):
            print(f"Invalid move attempted: ({move.get_row()}, {move.get_col()})")
            return

        cell = self.board_state[move.get_row()][move.get_col()]
        cell.set_current_cell_orb_count(cell.get_current_cell_orb_count() + 1)
        cell.set_player(self.current_player)

        self.explotion_operation()
        self.moves_made += 1
        self.current_player = PLAYER.BLUE if self.current_player == PLAYER.RED else PLAYER.RED
        if PR:
            print(f"Turn changed......................... Next player: {self.current_player}")

    def is_game_over(self):
        has_red=False
        has_blue = False
        total_orbs = 0
        
        for i in range(self.ROWS):
            for j in range(self.COLS):
                cell = self.board_state[i][j]
                orb_count = cell.get_current_cell_orb_count()
                if cell.get_player() == PLAYER.RED and orb_count > 0:
                    has_red = True
                if cell.get_player() == PLAYER.BLUE and orb_count > 0:
                    has_blue = True
                total_orbs += orb_count

        if total_orbs == 0 and self.moves_made > 0:
            return True
        if total_orbs > 0 and self.moves_made <=2 :
            return False

        if (has_red and not has_blue) or (has_blue and not has_red):
            return True
            
        return False

    def winner_of_the_game(self):
        if not self.is_game_over():
            return PLAYER.EMPTY
            
        has_red, has_blue = False, False
        for i in range(self.ROWS):
            for j in range(self.COLS):
                cell = self.board_state[i][j]
                if cell.get_current_cell_orb_count() > 0:
                    if cell.get_player() == PLAYER.RED:
                        has_red = True
                    elif cell.get_player() == PLAYER.BLUE:
                        has_blue = True
        
        if has_red and not has_blue:
            return WIN.RED
        elif has_blue and not has_red:
            return WIN.BLUE
        else:
            return WIN.DRAW 