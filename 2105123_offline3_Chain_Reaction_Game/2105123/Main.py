from A_Params import PLAYER, MOVES, CELL_STATE,PR,WIN
from B_Board import BOARD_STATE
from E_Game_engine import GameEngine
from G_Enhanced_game_engine import EnhancedGameEngine
from D_Minimax import MINIMAX_WITH_ALPHA_BETA_PRUNING
from H_Report_generation import REPORT

import threading
import time
import os
import csv
import tkinter as tk
from tkinter import messagebox, ttk
from tkinter import messagebox, ttk
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import webbrowser

class ChainReactionGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Chain Reaction Game")
        self.root.geometry("900x800")
        self.root.configure(bg='#2c3e50')
        self.game_state = None
        self.game_mode = None  
        self.human_is_red = True
        self.game_engine = None
        self.enhanced_engine = None
        self.game_file = "gamestate.txt"
        self.game_running = False
        self.waiting_for_ai = False
        self.ai_time=0
        self.ai_move=0
        
        self.agent1_type = "minimax"
        self.agent2_type = "random"
        self.agent1_depth = 4
        self.agent2_depth = 4
        self.agent_depth = 4
        self.agent1_heuristic = "combined"
        self.agent2_heuristic = "combined"
        self.agent_heuristic = "combined"
        self.move_delay = 1.0
        
        self.canvas = None
        self.buttons = []
        self.status_label = None
        self.current_player_label = None
        self.ai_config_frame = None

         
        self.setup_menu()

        
    def setup_menu(self):
        for widget in self.root.winfo_children():
            widget.destroy()
            
        title_label = tk.Label(self.root, text="Chain Reaction", 
                              font=("Arial", 28, "bold"), 
                              fg='#ecf0f1', bg='#2c3e50')
        title_label.pack(pady=30)
        
        mode_frame = tk.Frame(self.root, bg='#2c3e50')
        mode_frame.pack(pady=20)
        
        tk.Label(mode_frame, text="Select Game Mode:", 
                font=("Arial", 16), fg='#ecf0f1', bg='#2c3e50').pack(pady=10)
        
        btn_hvh = tk.Button(mode_frame, text="Human vs Human", 
                           font=("Arial", 14), width=20, height=2,
                           bg='#3498db', fg='white', relief='flat',
                           command=lambda: self.start_game("HvH"))
        btn_hvh.pack(pady=5)
        
        btn_hvai = tk.Button(mode_frame, text="Human vs AI", 
                            font=("Arial", 14), width=20, height=2,
                            bg="#e7423c", fg='white', relief='flat',
                            command=self.show_ai_config2)
        btn_hvai.pack(pady=5)
        
        btn_aivai = tk.Button(mode_frame, text="AI vs AI", 
                             font=("Arial", 14), width=20, height=2,
                             bg='#9b59b6', fg='white', relief='flat',
                             command=self.show_ai_config)
        btn_aivai.pack(pady=5)
        
        settings_frame = tk.Frame(self.root, bg='#2c3e50')
        settings_frame.pack(pady=20)
        
        tk.Label(settings_frame, text="Board Size:", 
                font=("Arial", 12), fg='#ecf0f1', bg='#2c3e50').pack()
        
        size_frame = tk.Frame(settings_frame, bg='#2c3e50')
        size_frame.pack()
        
        self.rows_var = tk.StringVar(value="9")
        self.cols_var = tk.StringVar(value="6")
        
        tk.Label(size_frame, text="Rows:", fg='#ecf0f1', bg='#2c3e50').pack(side=tk.LEFT)
        rows_entry = tk.Entry(size_frame, textvariable=self.rows_var, width=5)
        rows_entry.pack(side=tk.LEFT, padx=5)
        
        tk.Label(size_frame, text="Cols:", fg='#ecf0f1', bg='#2c3e50').pack(side=tk.LEFT)
        cols_entry = tk.Entry(size_frame, textvariable=self.cols_var, width=5)
        cols_entry.pack(side=tk.LEFT, padx=5)
      
        
        
        # reportss
        report_frame = tk.Frame(self.root, bg='#2c3e50')
        report_frame.place(relx=0.01, rely=0.85)

        btn_show_csv_files = tk.Button(report_frame, text="Show CSV Files",
            font=("Arial", 10), bg="#236cb4", fg="white", relief="flat", width=18,
            command=self.open_csv_files)
        btn_show_csv_files.pack(pady=4)

        btn_view_report = tk.Button(report_frame, text="Show Report",
            font=("Arial", 10), bg="#f312ce", fg="white", relief="flat", width=18,
            command=self.show_report)
        btn_view_report.pack(pady=4)
        

    def show_ai_config2(self):
        for widget in self.root.winfo_children():
            widget.destroy()
            
        title_label = tk.Label(self.root, text="Human vs AI Configuration", 
                            font=("Arial", 24, "bold"), 
                            fg='#ecf0f1', bg='#2c3e50')
        title_label.pack(pady=20)
        
        config_frame = tk.Frame(self.root, bg='#2c3e50')
        config_frame.pack(pady=20, padx=20, fill=tk.BOTH, expand=True)
        agent_frame = tk.LabelFrame(config_frame, text="Agent (BLUE)", 
                                    font=("Arial", 14, "bold"),
                                    fg='#3498db', bg='#34495e', relief='groove', bd=2)
        agent_frame.pack(fill=tk.X, pady=10, padx=10)
        depth_frame = tk.Frame(agent_frame, bg='#34495e')
        depth_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(depth_frame, text="Depth:", font=("Arial", 12), 
                fg='#ecf0f1', bg='#34495e').pack(side=tk.LEFT)

        self.agent_depth = tk.StringVar(value="4")
        tk.Spinbox(depth_frame, from_=1, to=8, width=5,
                textvariable=self.agent_depth).pack(side=tk.LEFT, padx=10)
        heuristic_frame = tk.Frame(agent_frame, bg='#34495e')
        heuristic_frame.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(heuristic_frame, text="Heuristic:", font=("Arial", 12), 
                fg='#ecf0f1', bg='#34495e').pack(side=tk.LEFT)

        self.agent_heuristic = tk.StringVar(value="combined")
        ttk.Combobox(heuristic_frame, textvariable=self.agent_heuristic,
                    values=["control_over_different_regions", "chain_reaction_potential_value", 
                            "critical_mass_proximity", "weighted_position", 
                            "orbs_count", "combined"],
                    state="readonly", width=20).pack(side=tk.LEFT, padx=10)
        control_frame = tk.Frame(self.root, bg='#2c3e50')
        control_frame.pack(pady=20)

        tk.Button(control_frame, text="Start Human vs AI Game", 
                font=("Arial", 14), bg='#e74c3c', fg='white', relief='flat',
                command=lambda: self.start_game("HvAI")).pack(side=tk.LEFT, padx=10)

        tk.Button(control_frame, text="Back to Menu", 
                font=("Arial", 14), bg='#95a5a6', fg='white', relief='flat',
                command=self.setup_menu).pack(side=tk.LEFT, padx=10)
          
    def show_ai_config(self):
        for widget in self.root.winfo_children():
            widget.destroy()
            
        title_label = tk.Label(self.root, text="AI vs AI Configuration", 
                              font=("Arial", 24, "bold"), 
                              fg='#ecf0f1', bg='#2c3e50')
        title_label.pack(pady=20)
        
        config_frame = tk.Frame(self.root, bg='#2c3e50')
        config_frame.pack(pady=20, padx=20, fill=tk.BOTH, expand=True)
        

        agent1_frame = tk.LabelFrame(config_frame, text="Agent 1 (RED)", 
                                    font=("Arial", 14, "bold"),
                                    fg='#e74c3c', bg='#34495e', relief='groove', bd=2)
        agent1_frame.pack(fill=tk.X, pady=10, padx=10)
        
        tk.Label(agent1_frame, text="Agent Type:", font=("Arial", 12), 
                fg='#ecf0f1', bg='#34495e').pack(anchor='w', padx=10, pady=5)
        
        self.agent1_type_var = tk.StringVar(value="minimax")
        agent1_type_frame = tk.Frame(agent1_frame, bg='#34495e')
        agent1_type_frame.pack(fill=tk.X, padx=10)
        
        tk.Radiobutton(agent1_type_frame, text="Minimax", variable=self.agent1_type_var, 
                      value="minimax", bg='#34495e', fg='#ecf0f1', 
                      selectcolor='#2c3e50', command=self.update_agent1_options).pack(side=tk.LEFT)
        tk.Radiobutton(agent1_type_frame, text="Random", variable=self.agent1_type_var, 
                      value="random", bg='#34495e', fg='#ecf0f1', 
                      selectcolor='#2c3e50', command=self.update_agent1_options).pack(side=tk.LEFT)
        
        self.agent1_options_frame = tk.Frame(agent1_frame, bg='#34495e')
        self.agent1_options_frame.pack(fill=tk.X, padx=10, pady=5)
      
        agent2_frame = tk.LabelFrame(config_frame, text="Agent 2 (BLUE)", 
                                    font=("Arial", 14, "bold"),
                                    fg='#3498db', bg='#34495e', relief='groove', bd=2)
        agent2_frame.pack(fill=tk.X, pady=10, padx=10)
       
        tk.Label(agent2_frame, text="Agent Type:", font=("Arial", 12), 
                fg='#ecf0f1', bg='#34495e').pack(anchor='w', padx=10, pady=5)
        
        self.agent2_type_var = tk.StringVar(value="random")
        agent2_type_frame = tk.Frame(agent2_frame, bg='#34495e')
        agent2_type_frame.pack(fill=tk.X, padx=10)
        
        tk.Radiobutton(agent2_type_frame, text="Minimax", variable=self.agent2_type_var, 
                      value="minimax", bg='#34495e', fg='#ecf0f1', 
                      selectcolor='#2c3e50', command=self.update_agent2_options).pack(side=tk.LEFT)
        tk.Radiobutton(agent2_type_frame, text="Random", variable=self.agent2_type_var, 
                      value="random", bg='#34495e', fg='#ecf0f1', 
                      selectcolor='#2c3e50', command=self.update_agent2_options).pack(side=tk.LEFT)
       
        self.agent2_options_frame = tk.Frame(agent2_frame, bg='#34495e')
        self.agent2_options_frame.pack(fill=tk.X, padx=10, pady=5)
       
        game_settings_frame = tk.LabelFrame(config_frame, text="Game Settings", 
                                           font=("Arial", 14, "bold"),
                                           fg='#f39c12', bg='#34495e', relief='groove', bd=2)
        game_settings_frame.pack(fill=tk.X, pady=10, padx=10)
       
        delay_frame = tk.Frame(game_settings_frame, bg='#34495e')
        delay_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Label(delay_frame, text="Move Delay (seconds):", font=("Arial", 12), 
                fg='#ecf0f1', bg='#34495e').pack(side=tk.LEFT)
        
        self.delay_var = tk.StringVar(value="1.0")
        delay_entry = tk.Entry(delay_frame, textvariable=self.delay_var, width=10)
        delay_entry.pack(side=tk.LEFT, padx=10)
        control_frame = tk.Frame(self.root, bg='#2c3e50')
        control_frame.pack(pady=20)
        
        tk.Button(control_frame, text="Start AI vs AI Game", 
                 font=("Arial", 14), bg='#27ae60', fg='white',
                 command=self.start_ai_vs_ai_game).pack(side=tk.LEFT, padx=10)
        
        tk.Button(control_frame, text="Back to Menu", 
                 font=("Arial", 14), bg='#95a5a6', fg='white',
                 command=self.setup_menu).pack(side=tk.LEFT, padx=10)
        
        self.update_agent1_options()
        self.update_agent2_options()
        
    def update_agent1_options(self):
        for widget in self.agent1_options_frame.winfo_children():
            widget.destroy()
            
        if self.agent1_type_var.get() == "minimax":
            depth_frame = tk.Frame(self.agent1_options_frame, bg='#34495e')
            depth_frame.pack(fill=tk.X, pady=2)
            
            tk.Label(depth_frame, text="Depth:", font=("Arial", 11), 
                    fg='#ecf0f1', bg='#34495e').pack(side=tk.LEFT)
            
            self.agent1_depth_var = tk.StringVar(value="4")
            depth_spinbox = tk.Spinbox(depth_frame, from_=1, to=8, width=5,
                                      textvariable=self.agent1_depth_var)
            depth_spinbox.pack(side=tk.LEFT, padx=10)
            heuristic_frame = tk.Frame(self.agent1_options_frame, bg='#34495e')
            heuristic_frame.pack(fill=tk.X, pady=2)
            
            tk.Label(heuristic_frame, text="Heuristic:", font=("Arial", 11), 
                    fg='#ecf0f1', bg='#34495e').pack(side=tk.LEFT)
            
            self.agent1_heuristic_var = tk.StringVar(value="combined")
            heuristic_combo = ttk.Combobox(heuristic_frame, textvariable=self.agent1_heuristic_var,
                                          values=["control_over_different_regions", "chain_reaction_potential_value", "critical_mass_proximity", 
                                                 "weighted_position", "orbs_count", "combined"],
                                          state="readonly", width=15)
            heuristic_combo.pack(side=tk.LEFT, padx=10)
            
    def update_agent2_options(self):

        for widget in self.agent2_options_frame.winfo_children():
            widget.destroy()
            
        if self.agent2_type_var.get() == "minimax":

            depth_frame = tk.Frame(self.agent2_options_frame, bg='#34495e')
            depth_frame.pack(fill=tk.X, pady=2)
            
            tk.Label(depth_frame, text="Depth:", font=("Arial", 11), 
                    fg='#ecf0f1', bg='#34495e').pack(side=tk.LEFT)
            
            self.agent2_depth_var = tk.StringVar(value="4")
            depth_spinbox = tk.Spinbox(depth_frame, from_=1, to=8, width=5,
                                      textvariable=self.agent2_depth_var)
            depth_spinbox.pack(side=tk.LEFT, padx=10)
            
            heuristic_frame = tk.Frame(self.agent2_options_frame, bg='#34495e')
            heuristic_frame.pack(fill=tk.X, pady=2)
            
            tk.Label(heuristic_frame, text="Heuristic:", font=("Arial", 11), 
                    fg='#ecf0f1', bg='#34495e').pack(side=tk.LEFT)
            
            self.agent2_heuristic_var = tk.StringVar(value="combined")
            heuristic_combo = ttk.Combobox(heuristic_frame, textvariable=self.agent2_heuristic_var,
                                                    values=["control_over_different_regions", "chain_reaction_potential_value", "critical_mass_proximity", 
                                                 "weighted_position", "orbs_count", "combined"],
                                          state="readonly", width=15)
            heuristic_combo.pack(side=tk.LEFT, padx=10)
            
    def start_ai_vs_ai_game(self):

        try:
            rows = int(self.rows_var.get())
            cols = int(self.cols_var.get())
            if rows < 3 or cols < 3 or rows > 15 or cols > 15:
                raise ValueError("Board size must be between 3x3 and 15x15")
        except ValueError as e:
            messagebox.showerror("Invalid Input", f"Please enter valid board dimensions: {e}")
            return
            
        try:
            self.move_delay = float(self.delay_var.get())
            if self.move_delay < 0.1 or self.move_delay > 10:
                raise ValueError("Move delay must be between 0.1 and 10 seconds")
        except ValueError as e:
            messagebox.showerror("Invalid Input", f"Please enter valid move delay: {e}")
            return
            
        self.agent1_type = self.agent1_type_var.get()
        self.agent2_type = self.agent2_type_var.get()
        

        if self.agent1_type == "minimax":
            try:
                self.agent1_depth = int(self.agent1_depth_var.get())
                self.agent1_heuristic = self.agent1_heuristic_var.get()
            except:
                self.agent1_depth = 4
                self.agent1_heuristic = "combined"
        
        if self.agent2_type == "minimax":
            try:
                self.agent2_depth = int(self.agent2_depth_var.get())
                self.agent2_heuristic = self.agent2_heuristic_var.get()
            except:
                self.agent2_depth = 4
                self.agent2_heuristic = "combined"
        
   
        self.game_mode = "AIvAI"
        self.game_state = BOARD_STATE(rows, cols, PLAYER.RED)
        self.game_running = True

        self.enhanced_engine = EnhancedGameEngine()

        self.enhanced_engine.set_callbacks(
            move_callback=self.on_ai_move,
            game_over_callback=self.on_ai_game_over
        )
        
        self.clear_game_file()
        self.setup_ai_vs_ai_board()

        threading.Thread(target=self.run_ai_vs_ai_game, daemon=True).start()
        
    def setup_ai_vs_ai_board(self):

        for widget in self.root.winfo_children():
            widget.destroy()

        top_frame = tk.Frame(self.root, bg='#2c3e50')
        top_frame.pack(fill=tk.X, padx=10, pady=5)

        agent_info_frame = tk.Frame(top_frame, bg='#2c3e50')
        agent_info_frame.pack(side=tk.LEFT)
        
        agent1_info = f"Agent 1 (RED): {self.agent1_type}"
        if self.agent1_type == "minimax":
            agent1_info += f" (depth={self.agent1_depth}, {self.agent1_heuristic})"
        
        agent2_info = f"Agent 2 (BLUE): {self.agent2_type}"
        if self.agent2_type == "minimax":
            agent2_info += f" (depth={self.agent2_depth}, {self.agent2_heuristic})"
        
        tk.Label(agent_info_frame, text=agent1_info, 
                font=("Arial", 10), fg='#e74c3c', bg='#2c3e50').pack(anchor='w')
        tk.Label(agent_info_frame, text=agent2_info, 
                font=("Arial", 10), fg='#3498db', bg='#2c3e50').pack(anchor='w')

        self.current_player_label = tk.Label(top_frame, text="Current Player: RED", 
                                           font=("Arial", 14, "bold"),
                                           fg='#e74c3c', bg='#2c3e50')
        self.current_player_label.pack(side=tk.RIGHT)
        self.status_label = tk.Label(self.root, text="AI vs AI Game Starting...", 
                                   font=("Arial", 12),
                                   fg='#ecf0f1', bg='#2c3e50')
        self.status_label.pack(pady=5)
    
        board_frame = tk.Frame(self.root, bg='#2c3e50')
        board_frame.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)
    
        self.buttons = []
        rows, cols = self.game_state.get_ROWS(), self.game_state.get_COLS()
        
        for i in range(rows):
            button_row = []
            for j in range(cols):
                btn = tk.Button(board_frame, text="", 
                               width=8, height=4,
                               font=("Arial", 10, "bold"),
                               bg='#34495e', fg='white',
                               relief='raised', bd=2,
                               state='disabled') 
                btn.grid(row=i, column=j, padx=2, pady=2, sticky='nsew')
                button_row.append(btn)
            self.buttons.append(button_row)

        for i in range(rows):
            board_frame.grid_rowconfigure(i, weight=1)
        for j in range(cols):
            board_frame.grid_columnconfigure(j, weight=1)

        control_frame = tk.Frame(self.root, bg='#2c3e50')
        control_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Button(control_frame, text="New Game", 
                 command=self.setup_menu, bg='#27ae60', fg='white').pack(side=tk.LEFT)
        
        tk.Button(control_frame, text="Stop Game", 
                 command=self.stop_ai_game, bg='#e74c3c', fg='white').pack(side=tk.LEFT, padx=5)
        
        self.update_board_display()
        
    def run_ai_vs_ai_game(self):
        try:
            rows, cols = self.game_state.get_ROWS(), self.game_state.get_COLS()
            if self.agent1_type == "minimax" and self.agent2_type == "minimax":
                self.run_custom_minimax_vs_minimax_game(rows, cols)
            else:
                if self.agent1_type == "minimax":
                    depth = self.agent1_depth
                    heuristic = self.agent1_heuristic
                elif self.agent2_type == "minimax":
                    depth = self.agent2_depth
                    heuristic = self.agent2_heuristic
                else:
                    depth = 4
                    heuristic = "combined"
                
                self.enhanced_engine.configure_agents(
                    self.agent1_type, self.agent2_type,
                    PLAYER.RED, PLAYER.BLUE,
                    depth, heuristic
                )
                
                result = self.enhanced_engine.play_single_game(
                    rows=rows, cols=cols, gui_mode=True, move_delay=self.move_delay
                )
                
                if result and self.game_running:
                    winner = result["winner"]
                    moves = result["moves"]
                    self.root.after(0, lambda: self.handle_ai_game_over(winner, moves))
                
        except Exception as e:
            print(f"Error in AI vs AI game: {e}")
            self.root.after(0, lambda: self.status_label.config(
                text=f"Game error: {e}", fg='#e74c3c'))
    
    def run_custom_minimax_vs_minimax_game(self, rows, cols):

        try:

            minimax1 = MINIMAX_WITH_ALPHA_BETA_PRUNING()
            minimax2 = MINIMAX_WITH_ALPHA_BETA_PRUNING()

            minimax1.set_heuristic_type(self.agent1_heuristic)
            minimax2.set_heuristic_type(self.agent2_heuristic)
            
            game_moves = 0
            max_moves = 500

            self.root.after(0, lambda: self.on_ai_move(self.game_state, "Game started"))
            
            while not self.game_state.is_game_over()  and self.game_running and game_moves < max_moves:
                current_player = self.game_state.get_current_player()
                
                if current_player == PLAYER.RED:
                    minimax1.reset_alpha_beta()
                    minimax1.set_heuristic(self.game_state, current_player)
                    score, move = minimax1.minimax(self.game_state, self.agent1_depth, True)
                    agent_name = f"Agent1(minimax-{self.agent1_heuristic})"
                else:
                    minimax2.reset_alpha_beta()
                    minimax2.set_heuristic(self.game_state, current_player)
                    score, move = minimax2.minimax(self.game_state, self.agent2_depth, True)
                    agent_name = f"Agent2(minimax-{self.agent2_heuristic})"
                
                if move.get_row() == -1:
                    print(f"No valid move found for {agent_name}")
                    break
                self.game_state.make_a_move(move)
                game_moves += 1
                move_info = f"{agent_name} played ({move.get_row()}, {move.get_col()})"
                self.root.after(0, lambda info=move_info: self.on_ai_move(self.game_state, info))
                self.write_game_state_to_file(f"{agent_name} Move:")
                if self.move_delay > 0:
                    time.sleep(self.move_delay)
            winner = WIN.DRAW
            if self.game_state.is_game_over():
                winner = self.game_state.winner_of_the_game()
            
            if self.game_running:
                self.root.after(0, lambda: self.handle_ai_game_over(winner, game_moves))
                
        except Exception as e:
            print(f"Error in custom minimax vs minimax game: {e}")
            self.root.after(0, lambda: self.status_label.config(
                text=f"Game error: {e}", fg='#e74c3c'))
        
    def on_ai_move(self, game_state, move_info):
        if not self.game_running:
            return
        self.game_state = game_state
        self.root.after(0, lambda: self.update_ai_move_display(move_info))
        
    def update_ai_move_display(self, move_info):
        self.update_board_display()
        self.status_label.config(text=move_info, fg='#ecf0f1')
        current_player = self.game_state.get_current_player()
        if current_player == PLAYER.RED:
            self.current_player_label.config(text="Current Player: RED", fg='#e74c3c')
        else:
            self.current_player_label.config(text="Current Player: BLUE", fg='#3498db')
        
    def on_ai_game_over(self, winner, moves):
        self.root.after(0, lambda: self.handle_ai_game_over(winner, moves))
        
    def handle_ai_game_over(self, winner, moves):
        self.game_running = False
        
        if winner == WIN.RED:
            winner_text = f"Agent 1 (RED) Wins in {moves} moves!"
            color = '#e74c3c'
        elif winner == WIN.BLUE:
            winner_text = f"Agent 2 (BLUE) Wins in {moves} moves!"
            color = '#3498db'
        else:
            winner_text = f"Game Draw after {moves} moves!"
            color = '#95a5a6'
            
        self.status_label.config(text=winner_text, fg=color)
        messagebox.showinfo("Game Over", winner_text)
        
    def stop_ai_game(self):
        self.game_running = False
        self.enhanced_engine.stop()
        self.status_label.config(text="Game Stopped", fg='#f39c12')
        
    def write_game_state_to_file(self, move_type):
        try:
            with open(self.game_file, 'w') as f:
                f.write(f"{move_type}\n")
                
                board = self.game_state.get_board_state()
                rows, cols = self.game_state.get_ROWS(), self.game_state.get_COLS()
                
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
        
    def start_game(self, mode):
        try:
            rows = int(self.rows_var.get())
            cols = int(self.cols_var.get())
            if rows < 3 or cols < 3 or rows > 15 or cols > 15:
                raise ValueError("Board size must be between 3x3 and 15x15")
        except ValueError as e:
            messagebox.showerror("Invalid Input", f"Please enter valid board dimensions: {e}")
            return
            
        self.game_mode = mode
        self.game_state = BOARD_STATE(rows, cols, PLAYER.RED)
        self.game_running = True
        
        if mode == "HvAI":
            self.ai_move=0
            self.ai_time=0
            selected_depth = int(self.agent_depth.get())
            self.agent_depth=selected_depth
            selected_heuristic = self.agent_heuristic.get()
            print(selected_depth)
            print(selected_heuristic)
            self.game_engine = GameEngine()
            self.game_engine.getMinimax().set_heuristic_type(selected_heuristic)
        if mode == "AIvAI":
            self.game_engine=EnhancedGameEngine()    
            
        self.clear_game_file()
        self.setup_game_board()
        
            
    def setup_game_board(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        top_frame = tk.Frame(self.root, bg='#2c3e50')
        top_frame.pack(fill=tk.X, padx=10, pady=5)
        self.current_player_label = tk.Label(top_frame, text="Current Player: RED", 
                                           font=("Arial", 14, "bold"),
                                           fg='#e74c3c', bg='#2c3e50')
        self.current_player_label.pack(side=tk.LEFT)
        self.status_label = tk.Label(top_frame, text=f"Mode: {self.game_mode}", 
                                   font=("Arial", 12),
                                   fg='#ecf0f1', bg='#2c3e50')
        self.status_label.pack(side=tk.RIGHT)
        board_frame = tk.Frame(self.root, bg='#2c3e50')
        board_frame.pack(expand=True, fill=tk.BOTH, padx=10, pady=10)
        
        self.buttons = []
        rows, cols = self.game_state.get_ROWS(), self.game_state.get_COLS()
        
        for i in range(rows):
            button_row = []
            for j in range(cols):
                btn = tk.Button(board_frame, text="", 
                               width=8, height=4,
                               font=("Arial", 10, "bold"),
                               bg='#34495e', fg='white',
                               relief='raised', bd=2,
                               command=lambda r=i, c=j: self.make_move(r, c))
                btn.grid(row=i, column=j, padx=2, pady=2, sticky='nsew')
                button_row.append(btn)
            self.buttons.append(button_row)
        for i in range(rows):
            board_frame.grid_rowconfigure(i, weight=1)
        for j in range(cols):
            board_frame.grid_columnconfigure(j, weight=1)
        control_frame = tk.Frame(self.root, bg='#2c3e50')
        control_frame.pack(fill=tk.X, padx=10, pady=5)
        
        tk.Button(control_frame, text="New Game", 
                 command=self.setup_menu, bg='#27ae60', fg='white').pack(side=tk.LEFT)
        
        if self.game_mode == "HvAI":
            tk.Button(control_frame, text="AI Move", 
                     command=self.request_ai_move, bg='#f39c12', fg='white').pack(side=tk.LEFT, padx=5)
        

        self.update_board_display()
        
    def make_move(self, row, col):

        if not self.game_running:
            return
            
        if self.waiting_for_ai:
            messagebox.showinfo("Please Wait", "Waiting for AI move...")
            return

        if self.game_mode == "HvAI":
            current_player = self.game_state.get_current_player()
            if current_player == PLAYER.BLUE:  
                messagebox.showinfo("Not Your Turn", "It's AI's turn!")
                return
                
        move = MOVES(row, col)
        if not self.game_state.is_valid_move(move):
            messagebox.showwarning("Invalid Move", "This move is not allowed!")
            return
            

        self.game_state.make_a_move(move)
        self.update_board_display()
        self.write_game_state("Human Move:")
        if self.game_state.is_game_over():
            self.handle_game_over()
            return
        if self.game_mode == "HvAI" and self.game_state.get_current_player() == PLAYER.BLUE:
            self.request_ai_move()
            
    def request_ai_move(self):
        if not self.game_running or self.waiting_for_ai:
            return
            
        self.waiting_for_ai = True
        self.status_label.config(text="AI is thinking...")
        threading.Thread(target=self.ai_move_thread, daemon=True).start()
        
    def ai_move_thread(self):
        try:
          
            time.sleep(1)
            start = time.time()
            best_move = self.game_engine.get_best_move(self.game_state, depth=self.agent_depth)
            
            self.ai_move += 1
            if best_move and best_move.get_row() != -1:
                self.game_state.make_a_move(best_move)
                self.root.after(0, self.after_ai_move)
            else:
                self.root.after(0, lambda: self.status_label.config(text="AI couldn't find a move"))
            self.ai_time += time.time() - start    
        except Exception as e:
            print(f"AI move error: {e}")
            self.root.after(0, lambda: self.status_label.config(text="AI error"))
        finally:
            self.waiting_for_ai = False
            
    def after_ai_move(self):
        self.update_board_display()
        self.write_game_state("AI Move:")
        self.status_label.config(text=f"Mode: {self.game_mode}")
        
        if self.game_state.is_game_over():
            self.handle_game_over()
                      
    def update_board_display(self):

        if not self.buttons:
            return
            
        rows, cols = self.game_state.get_ROWS(), self.game_state.get_COLS()
        board = self.game_state.get_board_state()
        
        for i in range(rows):
            for j in range(cols):
                cell = board[i][j]
                orb_count = cell.get_current_cell_orb_count()
                player = cell.get_player()
                
                btn = self.buttons[i][j]
                
                if orb_count == 0:
                    btn.config(text="", bg='#34495e')
                else:
                    if player == PLAYER.RED:
                        color = '#e74c3c'
                        text_color = 'white'
                    else:  
                        color = '#3498db'
                        text_color = 'white'
                        
                    btn.config(text=str(orb_count), bg=color, fg=text_color)
                    
        current = self.game_state.get_current_player()
        if current == PLAYER.RED:
            self.current_player_label.config(text="Current Player: RED", fg='#e74c3c')
        else:
            self.current_player_label.config(text="Current Player: BLUE", fg='#3498db')
            
    def write_game_state(self, move_type):
        try:
            with open(self.game_file, 'w') as f:
                f.write(f"{move_type}\n")
                
                board = self.game_state.get_board_state()
                rows, cols = self.game_state.get_ROWS(), self.game_state.get_COLS()
                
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
            
    def read_game_state(self):
        try:
            if not os.path.exists(self.game_file):
                return None
                
            with open(self.game_file, 'r') as f:
                lines = f.readlines()
                
            if len(lines) < 2:
                return None
                
            move_type = lines[0].strip()
            
            rows, cols = self.game_state.get_ROWS(), self.game_state.get_COLS()
            new_board = [[CELL_STATE() for _ in range(cols)] for _ in range(rows)]
            
            for i in range(min(rows, len(lines) - 1)):
                cells = lines[i + 1].strip().split()
                for j in range(min(cols, len(cells))):
                    cell_data = cells[j]
                    if cell_data == "0":
                        new_board[i][j] = CELL_STATE(0, PLAYER.EMPTY)
                    else:
                        count = int(cell_data[:-1])
                        player = PLAYER.RED if cell_data[-1] == 'R' else PLAYER.BLUE
                        new_board[i][j] = CELL_STATE(count, player)
                        
            return move_type, new_board
            
        except Exception as e:
            print(f"Error reading game state: {e}")
            return None
            
    def clear_game_file(self):

        try:
            with open(self.game_file, 'w') as f:
                f.write("Game Start:\n")
                rows, cols = self.game_state.get_ROWS(), self.game_state.get_COLS()
                for i in range(rows):
                    f.write(" ".join(["0"] * cols) + "\n")
        except Exception as e:
            print(f"Error clearing game file: {e}")
            
    def handle_game_over(self):
 
        self.game_running = False
        winner = self.game_state.winner_of_the_game()
        
        if winner == WIN.RED:
            winner_text = "RED Player Wins!"
            color = '#e74c3c'
        elif winner == WIN.BLUE:
            winner_text = "BLUE Player Wins!"
            color = '#3498db'
        else:
            winner_text = "Game Draw!"
            color = '#95a5a6'
            
        self.status_label.config(text=winner_text, fg=color)
        messagebox.showinfo("Game Over", winner_text)
        if self.game_mode == "HvAI":
            self.log_hvai_result(winner)
    def log_hvai_result(self, winner):
        log_file = "ai_game_results.csv"
        file_exists = os.path.isfile(log_file)
        
        with open(log_file, mode='a', newline='') as f:
            writer = csv.writer(f)
            
            if not file_exists:
                writer.writerow(["Heuristic", "Depth", "Time(s)", "AI_Win", "Total_Moves"])
            
            heuristic = self.agent_heuristic.get()
            depth = self.agent_depth
            time_taken = round(self.ai_time, 2)
            ai_won = (winner == WIN.BLUE)
            total_moves = self.ai_move
            
            writer.writerow([heuristic, depth, time_taken, ai_won, total_moves])
        
    def open_csv_files(self):
        try:
            csv_window = tk.Toplevel(self.root)
            csv_window.title("CSV Files Viewer")
            csv_window.geometry("1500x1200")
            csv_window.configure(bg='#2c3e50')
            notebook = ttk.Notebook(csv_window)
            notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            self.create_heuristic_vs_random_tab(notebook)
            self.create_depth_vs_random_tab(notebook)
            self.create_minimax_vs_minimax_tab(notebook)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open CSV files: {str(e)}")
    def create_data_table(self, parent, df, title):
        try:
            table_frame = tk.Frame(parent, bg='#34495e')
            table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            style = ttk.Style()
            style.theme_use('clam')
            style.configure("Treeview", background="#2c3e50", foreground="white", fieldbackground="#2c3e50")
            style.configure("Treeview.Heading", background="#34495e", foreground="white", font=('Arial', 10, 'bold'))
            tree_frame = tk.Frame(table_frame, bg='#34495e')
            tree_frame.pack(fill=tk.BOTH, expand=True)
            
            tree = ttk.Treeview(tree_frame)
            tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            v_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview)
            v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            tree.configure(yscrollcommand=v_scrollbar.set)
            h_scrollbar = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=tree.xview)
            h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
            tree.configure(xscrollcommand=h_scrollbar.set)
            tree['columns'] = list(df.columns)
            tree['show'] = 'headings'
            for col in df.columns:
                tree.heading(col, text=col)
                tree.column(col, width=120, minwidth=100)
            for index, row in df.iterrows():
                tree.insert('', tk.END, values=list(row))
            summary_frame = tk.Frame(table_frame, bg='#34495e')
            summary_frame.pack(fill=tk.X, pady=10)
            
            summary_label = tk.Label(summary_frame, text=f"Total Records: {len(df)}", 
                                    font=("Arial", 10, "bold"), fg='#ecf0f1', bg='#34495e')
            summary_label.pack(side=tk.LEFT)
            
            if 'Time(s)' in df.columns:
                avg_time = df['Time(s)'].mean()
                avg_time_label = tk.Label(summary_frame, text=f"Average Time: {avg_time:.2f}s", 
                                        font=("Arial", 10), fg='#ecf0f1', bg='#34495e')
                avg_time_label.pack(side=tk.LEFT, padx=20)
            
            if 'Moves' in df.columns:
                avg_moves = df['Moves'].mean()
                avg_moves_label = tk.Label(summary_frame, text=f"Average Moves: {avg_moves:.1f}", 
                                        font=("Arial", 10), fg='#ecf0f1', bg='#34495e')
                avg_moves_label.pack(side=tk.LEFT, padx=20)
            
        except Exception as e:
            error_label = tk.Label(parent, text=f"Error creating table: {str(e)}", 
                                font=("Arial", 12), fg='#e74c3c', bg='#34495e')
            error_label.pack(pady=20)
    def create_heuristic_vs_random_tab(self, notebook):
        try:
            df = pd.read_csv('1_heuristic_vs_random_results.csv')
            tab_frame = ttk.Frame(notebook)
            notebook.add(tab_frame, text="Heuristic vs Random")
            canvas = tk.Canvas(tab_frame, bg='#34495e')
            scrollbar = ttk.Scrollbar(tab_frame, orient="vertical", command=canvas.yview)
            scrollable_frame = ttk.Frame(canvas)
            
            scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
            )
            
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            title_label = tk.Label(scrollable_frame, text="Heuristic vs Random Results", 
                                font=("Arial", 16, "bold"), fg='#ecf0f1', bg='#34495e')
            title_label.pack(pady=10)
            self.create_data_table(scrollable_frame, df, "Heuristic Performance Analysis")
            viz_frame = tk.Frame(scrollable_frame, bg='#34495e')
            viz_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))
            fig.patch.set_facecolor('#34495e')
            heuristics = df['Agent1(RED)'].str.replace('Minimax(', '').str.replace(')', '')
            x_pos = range(len(heuristics))
            red_winrates = df['RED Winrate']
            blue_winrates = df['BLUE Winrate']
            
            width = 0.35
            ax1.bar([x - width/2 for x in x_pos], red_winrates, width, 
                    label='RED Winrate', color='#e74c3c', alpha=0.8)
            ax1.bar([x + width/2 for x in x_pos], blue_winrates, width, 
                    label='BLUE Winrate', color='#3498db', alpha=0.8)
            
            ax1.set_xlabel('Heuristics', fontsize=10, color='white')
            ax1.set_ylabel('Win Rate (%)', fontsize=10, color='white')
            ax1.set_title('Win Rates: RED vs BLUE', fontsize=12, color='white', fontweight='bold')
            ax1.set_xticks(x_pos)
            ax1.set_xticklabels([h.replace('_', '\n') for h in heuristics], rotation=45, ha='right', fontsize=8)
            ax1.legend()
            ax1.grid(True, alpha=0.3)
            ax1.set_facecolor('#2c3e50')
            ax1.tick_params(colors='white')
            colors = ['#e74c3c', '#3498db', '#f39c12', '#27ae60', '#9b59b6', '#e67e22']
            wedges, texts, autotexts = ax2.pie(red_winrates, labels=[h.replace('_', '\n') for h in heuristics], 
                                            autopct='%1.1f%%', colors=colors, startangle=90)
            ax2.set_title('RED Heuristic Performance Distribution', fontsize=12, color='white', fontweight='bold')
            for text in texts:
                text.set_color('white')
                text.set_fontsize(8)
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontsize(8)
                autotext.set_fontweight('bold')
            ax3.bar(range(len(heuristics)), df['Time(s)'], color='#f39c12', alpha=0.8)
            ax3.set_xlabel('Heuristics', fontsize=10, color='white')
            ax3.set_ylabel('Time (seconds)', fontsize=10, color='white')
            ax3.set_title('Execution Time by Heuristic', fontsize=12, color='white', fontweight='bold')
            ax3.set_xticks(range(len(heuristics)))
            ax3.set_xticklabels([h.replace('_', '\n') for h in heuristics], rotation=45, ha='right', fontsize=8)
            ax3.grid(True, alpha=0.3)
            ax3.set_facecolor('#2c3e50')
            ax3.tick_params(colors='white')
            ax4.bar(range(len(heuristics)), df['Moves'], color='#27ae60', alpha=0.8)
            ax4.set_xlabel('Heuristics', fontsize=10, color='white')
            ax4.set_ylabel('Total Moves', fontsize=10, color='white')
            ax4.set_title('Total Moves by Heuristic', fontsize=12, color='white', fontweight='bold')
            ax4.set_xticks(range(len(heuristics)))
            ax4.set_xticklabels([h.replace('_', '\n') for h in heuristics], rotation=45, ha='right', fontsize=8)
            ax4.grid(True, alpha=0.3)
            ax4.set_facecolor('#2c3e50')
            ax4.tick_params(colors='white')
            
            plt.tight_layout()
            canvas_widget = FigureCanvasTkAgg(fig, viz_frame)
            canvas_widget.draw()
            canvas_widget.get_tk_widget().pack(fill=tk.BOTH, expand=True)
            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create heuristic vs random tab: {str(e)}")

    def create_depth_vs_random_tab(self, notebook):
        try:
            df = pd.read_csv('2_diff_depth_vs_random_results.csv')
            tab_frame = ttk.Frame(notebook)
            notebook.add(tab_frame, text="Depth vs Random")
            canvas = tk.Canvas(tab_frame, bg='#34495e')
            scrollbar = ttk.Scrollbar(tab_frame, orient="vertical", command=canvas.yview)
            scrollable_frame = ttk.Frame(canvas)
            
            scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
            )
            
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            title_label = tk.Label(scrollable_frame, text="Different Depth vs Random Results", 
                                font=("Arial", 16, "bold"), fg='#ecf0f1', bg='#34495e')
            title_label.pack(pady=10)
            self.create_data_table(scrollable_frame, df, "Depth Performance Analysis")
            viz_frame = tk.Frame(scrollable_frame, bg='#34495e')
            viz_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(14, 10))
            fig.patch.set_facecolor('#34495e')
            depths = df['Depth']
            width = 0.35
            x_pos = range(len(depths))
            red_winrates = df['RED Winrate']
            blue_winrates = df['BLUE Winrate']
            
            ax1.bar([x - width/2 for x in x_pos], red_winrates, width, 
                    label='RED Winrate', color='#e74c3c', alpha=0.8)
            ax1.bar([x + width/2 for x in x_pos], blue_winrates, width, 
                    label='BLUE Winrate', color='#3498db', alpha=0.8)
            
            ax1.set_xlabel('Depth', fontsize=10, color='white')
            ax1.set_ylabel('Win Rate (%)', fontsize=10, color='white')
            ax1.set_title('Win Rates by Search Depth', fontsize=12, color='white', fontweight='bold')
            ax1.set_xticks(x_pos)
            ax1.set_xticklabels(depths)
            ax1.legend()
            ax1.grid(True, alpha=0.3)
            ax1.set_facecolor('#2c3e50')
            ax1.tick_params(colors='white')
            ax2.plot(depths, red_winrates, marker='o', linewidth=2, markersize=8, 
                    color='#e74c3c', label='RED Winrate')
            ax2.plot(depths, blue_winrates, marker='s', linewidth=2, markersize=8, 
                    color='#3498db', label='BLUE Winrate')
            
            ax2.set_xlabel('Depth', fontsize=10, color='white')
            ax2.set_ylabel('Win Rate (%)', fontsize=10, color='white')
            ax2.set_title('Win Rate Trends by Depth', fontsize=12, color='white', fontweight='bold')
            ax2.legend()
            ax2.grid(True, alpha=0.3)
            ax2.set_facecolor('#2c3e50')
            ax2.tick_params(colors='white')
            ax3.bar(range(len(depths)), df['Time(s)'], color='#f39c12', alpha=0.8)
            ax3.set_xlabel('Depth', fontsize=10, color='white')
            ax3.set_ylabel('Time (seconds)', fontsize=10, color='white')
            ax3.set_title('Execution Time by Depth', fontsize=12, color='white', fontweight='bold')
            ax3.set_xticks(range(len(depths)))
            ax3.set_xticklabels(depths)
            ax3.grid(True, alpha=0.3)
            ax3.set_facecolor('#2c3e50')
            ax3.tick_params(colors='white')
            ax4.bar(range(len(depths)), df['Moves'], color='#27ae60', alpha=0.8)
            ax4.set_xlabel('Depth', fontsize=10, color='white')
            ax4.set_ylabel('Total Moves', fontsize=10, color='white')
            ax4.set_title('Total Moves by Depth', fontsize=12, color='white', fontweight='bold')
            ax4.set_xticks(range(len(depths)))
            ax4.set_xticklabels(depths)
            ax4.grid(True, alpha=0.3)
            ax4.set_facecolor('#2c3e50')
            ax4.tick_params(colors='white')
            plt.tight_layout()
            canvas_widget = FigureCanvasTkAgg(fig, viz_frame)
            canvas_widget.draw()
            canvas_widget.get_tk_widget().pack(fill=tk.BOTH, expand=True)
            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create depth vs random tab: {str(e)}")
    def abbreviate(self, heuristic_name):
        clean_name = heuristic_name.strip('"')
        if '(' in clean_name and ')' in clean_name:
            heuristic = clean_name.split('(')[1].split(')')[0]
        else:
            heuristic = clean_name
        parts = heuristic.split('_')
        abbreviation = ''.join(p[0] for p in parts if p)
        return abbreviation.lower()
    def create_minimax_vs_minimax_tab(self, notebook):
        try:
            # df1=self.manual_csv_parse('3_minimax_vs_minimax_report.csv')
            
            df = pd.read_csv('3_minimax_vs_minimax_report.csv', skipinitialspace=True)
            
            # df['Agent1(RED)'] = df['Agent1(RED)'].astype(str).str.strip(',')
            # df['Agent2(BLUE)'] = df['Agent2(BLUE)'].astype(str).str.strip(',')
            if PR:
                print("Cleaned DataFrame columns:", df.columns.tolist())
                print("Sample Agent1(RED):", df["Agent1(RED)"])
                print("Sample Agent2(BLUE):", df["Agent2(BLUE)"])

            tab_frame = ttk.Frame(notebook)
            notebook.add(tab_frame, text="Minimax vs Minimax")
            
            canvas = tk.Canvas(tab_frame, bg='#34495e')
            scrollbar = ttk.Scrollbar(tab_frame, orient="vertical", command=canvas.yview)
            scrollable_frame = ttk.Frame(canvas)
            
            scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
            )
            
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            
            title_label = tk.Label(scrollable_frame, text="Minimax vs Minimax Results", 
                                font=("Arial", 16, "bold"), fg='#ecf0f1', bg='#34495e')
            title_label.pack(pady=10)
            
            self.create_data_table(scrollable_frame, df, "Minimax vs Minimax Analysis")
            
            viz_frame = tk.Frame(scrollable_frame, bg='#34495e')
            viz_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

            heuristics = set()
            for agent in df['Agent1(RED)']:
                if PR:
                    print(f"RED{agent}")
                if pd.notna(agent) and str(agent).strip() and str(agent) != 'nan':
                    heuristics.add(str(agent).strip())
            
            for agent in df['Agent2(BLUE)']:
                if PR:
                    print(f"BLUE{agent}")
                if pd.notna(agent) and str(agent).strip() and str(agent) != 'nan':
                    heuristics.add(str(agent).strip())
            
            heuristics = {h for h in heuristics if h and h != 'nan'}
            
            
            print("Found heuristics:", heuristics)
            
            if not heuristics:
                error_label = tk.Label(scrollable_frame, text="No valid heuristics found in data", 
                                    font=("Arial", 12), fg='#e74c3c', bg='#34495e')
                error_label.pack(pady=20)
                return
            heuristic_performance = {}
            for heuristic in heuristics:
                red_wins = []
                blue_wins = []
                red_times = []
                blue_times = []
                red_moves = []
                blue_moves = []
                red_matches = df[df['Agent1(RED)'] == heuristic]
                if not red_matches.empty:
                    red_wins.extend(red_matches['RED Winrate'].dropna().tolist())
                    red_times.extend(red_matches['Time(s)'].dropna().tolist())
                    red_moves.extend(red_matches['Moves'].dropna().tolist())

                blue_matches = df[df['Agent2(BLUE)'] == heuristic]
                if not blue_matches.empty:
                    blue_wins.extend(blue_matches['BLUE Winrate'].dropna().tolist())
                    blue_times.extend(blue_matches['Time(s)'].dropna().tolist())
                    blue_moves.extend(blue_matches['Moves'].dropna().tolist())
                
                all_wins = red_wins + blue_wins
                all_times = red_times + blue_times
                all_moves = red_moves + blue_moves
                
                heuristic_performance[heuristic] = {
                    'avg_winrate': sum(all_wins) / len(all_wins) if all_wins else 0,
                    'avg_time': sum(all_times) / len(all_times) if all_times else 0,
                    'avg_moves': sum(all_moves) / len(all_moves) if all_moves else 0,
                    'red_winrate': sum(red_wins) / len(red_wins) if red_wins else 0,
                    'blue_winrate': sum(blue_wins) / len(blue_wins) if blue_wins else 0,
                    'games_played': len(all_wins)
                }
            fig1, axes1 = plt.subplots(2, 3, figsize=(18, 12))
            fig1.patch.set_facecolor('#34495e')
            fig1.suptitle('Individual Heuristic Performance Analysis', fontsize=16, color='white', fontweight='bold')
            
            axes1 = axes1.flatten()
            colors = ['#e74c3c', '#3498db', '#f39c12', '#27ae60', '#9b59b6', '#e67e22']
            
            for i, heuristic in enumerate(sorted(heuristics)):
                if i < len(axes1):
                    ax = axes1[i]
                    red_matches = df[df['Agent1(RED)'] == heuristic]
                    blue_matches = df[df['Agent2(BLUE)'] == heuristic]
                    
                    opponents = []
                    heuristic_winrates = []
                    opponent_winrates = []
                    for _, row in red_matches.iterrows():
                        if pd.notna(row['Agent2(BLUE)']) and pd.notna(row['RED Winrate']) and pd.notna(row['BLUE Winrate']):
                            opponent = str(row['Agent2(BLUE)']).strip()
                            if opponent and opponent != 'nan':
                               
                                if '(' in opponent and ')' in opponent:
                                    opp_heuristic = opponent.split('(')[1].split(')')[0]
                                else:
                                    opp_heuristic = opponent
                                opponents.append(f"vs {opp_heuristic}")
                                heuristic_winrates.append(float(row['RED Winrate']))
                                opponent_winrates.append(float(row['BLUE Winrate']))

                    for _, row in blue_matches.iterrows():
                        if pd.notna(row['Agent1(RED)']) and pd.notna(row['RED Winrate']) and pd.notna(row['BLUE Winrate']):
                            opponent = str(row['Agent1(RED)']).strip()
                            if opponent and opponent != 'nan':
                                if '(' in opponent and ')' in opponent:
                                    opp_heuristic = opponent.split('(')[1].split(')')[0]
                                else:
                                    opp_heuristic = opponent
                                opponents.append(f"vs {opp_heuristic}")
                                heuristic_winrates.append(float(row['BLUE Winrate']))
                                opponent_winrates.append(float(row['RED Winrate']))
                    
                    if opponents:
                        width = 0.35
                        x_pos = range(len(opponents))
                        if '(' in heuristic and ')' in heuristic:
                            heuristic_name = heuristic.split('(')[1].split(')')[0]
                        else:
                            heuristic_name = heuristic
                        
                        ax.bar([x - width/2 for x in x_pos], heuristic_winrates, width, 
                            label=f'{heuristic_name} Winrate', color='#e74c3c', alpha=0.8)
                        ax.bar([x + width/2 for x in x_pos], opponent_winrates, width, 
                            label='Opponent Winrate', color='#3498db', alpha=0.8)
                        
                        ax.set_title(heuristic_name.replace('_', ' ').title(), fontsize=12, color='white', fontweight='bold')
                        ax.set_ylabel('Win Rate (%)', fontsize=10, color='white')
                        ax.set_ylim(0, 100)
                        ax.set_xticks(x_pos)
                        ax.set_xticklabels([opp.replace('_', '\n') for opp in opponents], rotation=45, ha='right', fontsize=8)
                        ax.legend(fontsize=8)
                        ax.grid(True, alpha=0.3)
                        ax.set_facecolor('#2c3e50')
                        ax.tick_params(colors='white')
                    else:
                        heuristic_name = heuristic.split('(')[1].split(')')[0] if '(' in heuristic else heuristic
                        ax.text(0.5, 0.5, f'No data for\n{heuristic_name}', ha='center', va='center', 
                            transform=ax.transAxes, color='white', fontsize=10)
                        ax.set_facecolor('#2c3e50')
            
            for i in range(len(heuristics), len(axes1)):
                axes1[i].set_visible(False)
            
            plt.tight_layout()
            canvas_widget1 = FigureCanvasTkAgg(fig1, viz_frame)
            canvas_widget1.draw()
            canvas_widget1.get_tk_widget().pack(fill=tk.BOTH, expand=True, pady=10)
            
            fig2, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
            fig2.patch.set_facecolor('#34495e')
            fig2.suptitle('Matchup Analysis', fontsize=16, color='white', fontweight='bold')

            matchup_labels = []
            for _, row in df.iterrows():
                if pd.notna(row['Agent1(RED)']) and pd.notna(row['Agent2(BLUE)']):
                    agent1 = str(row['Agent1(RED)']).strip()
                    agent2 = str(row['Agent2(BLUE)']).strip()
                    
                    try:
                        name1 = self.abbreviate(agent1)
                        name2 = self.abbreviate(agent2)
                        matchup_labels.append(f"{name1}_vs_{name2}")
                    except Exception as e:
                        print(f"Error processing agent names: {agent1}, {agent2} - {e}")
                        matchup_labels.append("unknown_vs_unknown")
                else:
                    matchup_labels.append("unknown_vs_unknown")
            
            width = 0.35
            x_pos = range(len(df))
            red_winrates = df['RED Winrate'].fillna(0)
            blue_winrates = df['BLUE Winrate'].fillna(0)
            
            ax1.bar([x - width/2 for x in x_pos], red_winrates, width, 
                    label='RED Winrate', color='#e74c3c', alpha=0.8)
            ax1.bar([x + width/2 for x in x_pos], blue_winrates, width, 
                    label='BLUE Winrate', color='#3498db', alpha=0.8)
            
            ax1.set_xlabel('Matchups', fontsize=10, color='white')
            ax1.set_ylabel('Win Rate (%)', fontsize=10, color='white')
            ax1.set_title('Win Rates by Matchup', fontsize=12, color='white', fontweight='bold')
            ax1.set_xticks(x_pos)
            ax1.set_xticklabels(matchup_labels, rotation=45, ha='right', fontsize=6)
            ax1.legend()
            ax1.grid(True, alpha=0.3)
            ax1.set_facecolor('#2c3e50')
            ax1.tick_params(colors='white')
            time_data = df['Time(s)'].fillna(0)
            ax2.bar(range(len(df)), time_data, color='#f39c12', alpha=0.8)
            ax2.set_xlabel('Matchups', fontsize=10, color='white')
            ax2.set_ylabel('Time (seconds)', fontsize=10, color='white')
            ax2.set_title('Execution Time by Matchup', fontsize=12, color='white', fontweight='bold')
            ax2.set_xticks(range(len(df)))
            ax2.set_xticklabels(matchup_labels, rotation=45, ha='right', fontsize=6)
            ax2.grid(True, alpha=0.3)
            ax2.set_facecolor('#2c3e50')
            ax2.tick_params(colors='white')

            moves_data = df['Moves'].fillna(0)
            ax3.bar(range(len(df)), moves_data, color='#27ae60', alpha=0.8)
            ax3.set_xlabel('Matchups', fontsize=10, color='white')
            ax3.set_ylabel('Total Moves', fontsize=10, color='white')
            ax3.set_title('Total Moves by Matchup', fontsize=12, color='white', fontweight='bold')
            ax3.set_xticks(range(len(df)))
            ax3.set_xticklabels(matchup_labels, rotation=45, ha='right', fontsize=6)
            ax3.grid(True, alpha=0.3)
            ax3.set_facecolor('#2c3e50')
            ax3.tick_params(colors='white')
        
            if heuristic_performance:
                heuristic_display_names = {}
                for h in heuristics:
                    if '(' in h and ')' in h:
                        display_name = h.split('(')[1].split(')')[0]
                    else:
                        display_name = h
                    heuristic_display_names[h] = display_name
                
                sorted_heuristics = sorted(heuristics, key=lambda h: heuristic_performance[h]['avg_winrate'], reverse=True)
                avg_winrates = [heuristic_performance[h]['avg_winrate'] for h in sorted_heuristics]
                display_names = [heuristic_display_names[h] for h in sorted_heuristics]
                
                bars = ax4.bar(range(len(sorted_heuristics)), avg_winrates, color=colors[:len(sorted_heuristics)], alpha=0.8)
                ax4.set_xlabel('Heuristics (Ranked)', fontsize=10, color='white')
                ax4.set_ylabel('Average Win Rate (%)', fontsize=10, color='white')
                ax4.set_title('Overall Performance Ranking', fontsize=12, color='white', fontweight='bold')
                ax4.set_xticks(range(len(sorted_heuristics)))
                ax4.set_xticklabels([name.replace('_', '\n') for name in display_names], rotation=45, ha='right', fontsize=8)
                ax4.grid(True, alpha=0.3)
                ax4.set_facecolor('#2c3e50')
                ax4.tick_params(colors='white')
                for i, (bar, value) in enumerate(zip(bars, avg_winrates)):
                    height = bar.get_height()
                    ax4.text(bar.get_x() + bar.get_width()/2., height + 1,
                            f'{value:.1f}%\n(#{i+1})', ha='center', va='bottom', color='white', fontweight='bold', fontsize=8)
            else:
                ax4.text(0.5, 0.5, 'No performance data available', ha='center', va='center', 
                        transform=ax4.transAxes, color='white', fontsize=12)
                ax4.set_facecolor('#2c3e50')
            
            plt.tight_layout()
            
            canvas_widget2 = FigureCanvasTkAgg(fig2, viz_frame)
            canvas_widget2.draw()
            canvas_widget2.get_tk_widget().pack(fill=tk.BOTH, expand=True, pady=10)
            summary_frame = tk.Frame(scrollable_frame, bg='#34495e')
            summary_frame.pack(fill=tk.X, pady=10)
            
            summary_title = tk.Label(summary_frame, text="Performance Summary", 
                                font=("Arial", 14, "bold"), fg='#ecf0f1', bg='#34495e')
            summary_title.pack(pady=5)
            
            if heuristic_performance:
                ranking_text = "Heuristic Performance Ranking:\n"
                for i, heuristic in enumerate(sorted_heuristics):
                    display_name = heuristic_display_names[heuristic]
                    perf = heuristic_performance[heuristic]
                    ranking_text += f"{i+1}. {display_name.replace('_', ' ').title()}: {perf['avg_winrate']:.1f}% avg winrate\n"
                    ranking_text += f"   (Avg Time: {perf['avg_time']:.2f}s, Avg Moves: {perf['avg_moves']:.1f})\n"
            else:
                ranking_text = "No performance data available for ranking."
            
            ranking_label = tk.Label(summary_frame, text=ranking_text, 
                                font=("Arial", 10), fg='#ecf0f1', bg='#34495e', justify=tk.LEFT)
            ranking_label.pack(pady=5)
            
            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create minimax vs minimax tab: {str(e)}")
          
    def show_report(self):
        pdf_path=os.path.abspath("2105123.pdf")
        webbrowser.open(pdf_path)         
    def generate_report(self):
        REPORT.evaluate_heuristics_vs_random_save_csv()
        REPORT.evaluate_diff_depth_vs_random_save_csv()
        REPORT.evaluate_minimax_vs_minimax_report_csv()
    def run(self):
        self.root.mainloop()        
if __name__ == "__main__":
    app = ChainReactionGUI()
    app.run()