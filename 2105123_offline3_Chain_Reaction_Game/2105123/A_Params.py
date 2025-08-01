from enum import Enum
PR=0

class PLAYER(Enum):
    EMPTY = 0
    RED = 1
    BLUE = 2

class WIN(Enum):
    DRAW=0
    RED=1
    BLUE=2


class CELL_STATE:
    def __init__(self, current_cell_orb_count=0, player=PLAYER.EMPTY):
        self.current_cell_orb_count = current_cell_orb_count
        self.player = player

    def set_current_cell_orb_count(self, current_cell_orb_count):
        self.current_cell_orb_count = current_cell_orb_count

    def get_current_cell_orb_count(self):
        return self.current_cell_orb_count

    def set_player(self, player):
        self.player = player

    def get_player(self):
        return self.player


class MOVES:
    def __init__(self, row=-1, col=-1):
        self.row = row
        self.col = col

    def set_row(self, row):
        if row < -1:
            print(f"Invalid row value {row}")
        self.row = row

    def get_row(self):
        return self.row

    def set_col(self, col):
        if col < -1:
            print(f"Invalid column value {col}")
        self.col = col

    def get_col(self):
        return self.col

    def is_valid_move(self, ROWS, COLS):
        return (0 <= self.row < ROWS) and (0 <= self.col < COLS)
