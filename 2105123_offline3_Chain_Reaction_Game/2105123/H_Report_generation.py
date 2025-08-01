from A_Params import PLAYER,WIN
from B_Board import BOARD_STATE
from G_Enhanced_game_engine import EnhancedGameEngine
from D_Minimax import MINIMAX_WITH_ALPHA_BETA_PRUNING

import csv
import time

heuristics = ["control_over_different_regions", "chain_reaction_potential_value", "critical_mass_proximity","weighted_position", "orbs_count", "combined"]
header = [
        "Agent1(RED)", "Agent2(BLUE)", "#Games", "Time(s)", "Moves",
        "RED Wins", "BLUE Wins", "RED Winrate", "BLUE Winrate","Depth"
    ]

class REPORT:    

    def evaluate_heuristics_vs_random_save_csv(output_file="1_heuristic_vs_random_results.csv"):

        results = []

        for heuristic in heuristics:
            print(f"\nRunning 10 games: Minimax({heuristic}) vs RandomAI")

            games = 10
            red_wins = 0
            blue_wins = 0
            draws = 0
            total_moves = 0
            minimax_depth=4

            start_time = time.time()

            for i in range(games):
                engine = EnhancedGameEngine()
                engine.configure_agents(
                    agent1_type="minimax",
                    agent2_type="random",
                    agent1_player=PLAYER.RED,
                    agent2_player=PLAYER.BLUE,
                    minimax_depth=4,
                    minimax_heuristic=heuristic
                )

                result = engine.play_single_game(gui_mode=False, move_delay=0)
                total_moves += result["moves"]


                if result["winner"] == WIN.RED:
                    red_wins += 1
                    print("RED WINS")
                elif result["winner"] == WIN.BLUE:
                    blue_wins += 1
                    print("BLUE WINS")
                else:
                    draws += 1
                    print("DRAW")

            elapsed_time = round(time.time() - start_time, 2)
            red_winrate = round((red_wins / games) * 100, 2)
            blue_winrate = round((blue_wins / games) * 100, 2)

            results.append([
                f"Minimax({heuristic})", "RandomAI", games, elapsed_time,
                total_moves, red_wins, blue_wins, red_winrate, blue_winrate,minimax_depth
            ])

        try:
            with open(output_file, "w", newline="") as csvfile:
                writer = csv.writer(csvfile, quoting=csv.QUOTE_ALL)
                writer.writerow(header)
                writer.writerows(results)
            print(f"\nResults saved to: {output_file}")
        except Exception as e:
            print(f"Failed to save CSV: {e}")
            
    def evaluate_diff_depth_vs_random_save_csv(output_file="2_diff_depth_vs_random_results.csv"):

        results = []
    
        for d in range(8):
            if d==0:
                continue
            print(f"\nRunning 10 games: Minimax( combined heuristic depth:{d}) vs RandomAI")

            games = 10
            red_wins = 0
            blue_wins = 0
            draws = 0
            total_moves = 0


            start_time = time.time()

            for i in range(games):
                engine = EnhancedGameEngine()
                engine.configure_agents(
                    agent1_type="minimax",
                    agent2_type="random",
                    agent1_player=PLAYER.RED,
                    agent2_player=PLAYER.BLUE,
                    minimax_depth=d,
                    minimax_heuristic="combined"
                )

                result = engine.play_single_game(gui_mode=False, move_delay=0)
                total_moves += result["moves"]


                if result["winner"] == WIN.RED:
                    red_wins += 1
                    print("RED WINS")
                elif result["winner"] == WIN.BLUE:
                    blue_wins += 1
                    print("BLUE WINS")
                else:
                    draws += 1
                    print("DRAW")

            elapsed_time = round(time.time() - start_time, 2)
            red_winrate = round((red_wins / games) * 100, 2)
            blue_winrate = round((blue_wins / games) * 100, 2)

            results.append([
                f"Minimax(combined)", "RandomAI", games, elapsed_time,
                total_moves, red_wins, blue_wins, red_winrate, blue_winrate,d
            ])

        try:
            with open(output_file, "w", newline="") as csvfile:
                writer = csv.writer(csvfile, quoting=csv.QUOTE_ALL)
                writer.writerow(header)
                writer.writerows(results)
            print(f"\nResults saved to: {output_file}")
        except Exception as e:
            print(f"Failed to save CSV: {e}")   
        
            
    def evaluate_minimax_vs_minimax_report_csv(output_file="3_minimax_vs_minimax_report.csv"):
        results = []
        num_games = 10
        minimax_depth = 4

        for h1 in heuristics:
            for h2 in heuristics:
                if h1 == h2:
                    continue  

                print(f"\nRunning games: Minimax({h1}) [RED] vs Minimax({h2}) [BLUE]")

                red_wins = 0
                blue_wins = 0
                draws = 0
                total_moves = 0

                start_time = time.time()

                for game_index in range(num_games):
                    game_state = BOARD_STATE(9, 6, PLAYER.RED)
                    game_moves = 0

                    minimax1 = MINIMAX_WITH_ALPHA_BETA_PRUNING()
                    minimax2 = MINIMAX_WITH_ALPHA_BETA_PRUNING()
                    minimax1.set_heuristic_type(h1)
                    minimax2.set_heuristic_type(h2)

                    while not game_state.is_game_over():
                        current_player = game_state.get_current_player()

                        if current_player == PLAYER.RED:
                            minimax1.reset_alpha_beta()
                            minimax1.set_heuristic(game_state, current_player)
                            _, move = minimax1.minimax(game_state, minimax_depth, True)
                        else:
                            minimax2.reset_alpha_beta()
                            minimax2.set_heuristic(game_state, current_player)
                            _, move = minimax2.minimax(game_state, minimax_depth, True)

                        if move.get_row() == -1:
                            break

                        game_state.make_a_move(move)
                        game_moves += 1

                    total_moves += game_moves
                    winner = game_state.winner_of_the_game()
                    if winner == WIN.RED:
                        red_wins += 1
                        print("RED WINS")
                    elif winner == WIN.BLUE:
                        blue_wins += 1
                        print("BLUE WINS")
                    else:
                        draws += 1
                        print("DRAW")

                elapsed_time = round(time.time() - start_time, 2)
                red_winrate = round((red_wins / num_games) * 100, 2)
                blue_winrate = round((blue_wins / num_games) * 100, 2)

                results.append([
                    f"Minimax({h1})", f"Minimax({h2})", num_games, elapsed_time,
                    total_moves, red_wins, blue_wins,
                    red_winrate, blue_winrate, minimax_depth
                ])

        try:
            with open(output_file, "w", newline="") as csvfile:
                writer = csv.writer(csvfile,quoting=csv.QUOTE_ALL)
                writer.writerow(header)
                writer.writerows(results)
            print(f"\nReport saved to: {output_file}")
        except Exception as e:
            print(f"Error saving report CSV: {e}")
    
    
        
# if __name__ == "__main__":
    #  evaluate_heuristics_vs_random_save_csv()    
    #  evaluate_diff_depth_vs_random_save_csv()  
    # REPORT.evaluate_minimax_vs_minimax_report_csv()
