import tkinter as tk
from tkinter import messagebox, simpledialog
import random
import json
import os
import time

SAVE_FILE = "hazes_dungeon_master_save.json"

class HazesDungeonMasterpiece:
    def __init__(self, root):
        self.root = root
        self.root.title("Haze's Dungeon: Definitive Ultimate Edition")
        self.root.attributes('-fullscreen', True)
        self.root.configure(bg="#010409")

        self.screen_w = self.root.winfo_screenwidth()
        self.screen_h = self.root.winfo_screenheight()

        # --- MODERN RETRO FONTS ---
        self.font_title = ("Century Gothic", 46, "bold")
        self.font_header = ("Segoe UI", 14, "bold")
        self.font_sub = ("Segoe UI", 11, "bold")
        self.font_retro = ("Courier New", 10, "bold")

        # --- GAME STATE ---
        self.level = 1
        self.xp = 0
        self.xp_needed = 100
        self.hp = 100
        self.max_hp = 100
        self.gold = 300
        self.gems = 15
        
        # Hub & Gear Upgrades
        self.base_damage_bonus = 0
        self.armor_rating = 5
        self.aura_level = 0
        self.aura_color = "#00ffff"
        self.aura_name = "Geen Aura"
        self.equipped_weapon = "Common Dagger"
        self.equipped_armor = "Standard Leather Rags"
        
        # Inventory Systeem
        self.inventory = ["Common Dagger", "Rusty Sword", "Old Shield"]
        
        self.room_number = 1
        self.tower_floor = 1
        self.active_hero = "Lyo"
        self.unlocked_title = "[BEGINNER]"
        self.has_special_armor = False
        
        # Modus & Moeilijkheidsgraden
        self.current_game_mode = "Story" 
        self.story_difficulty = "Easy" # Easy, Medium, Hard, Extreme
        self.in_arena_match = False
        self.arena_index = 0

        # Combo Systeem State
        self.combo_active = False
        self.combo_target_keys = []
        self.combo_user_inputs = []
        self.combo_start_time = 0

        # Helden Database
        self.hero_database = {
            "Lyo": {"req_lvl": 1, "color": "#d1d5db", "cape": "#991b1b"},
            "Artc": {"req_lvl": 10, "color": "#1e3a8a", "cape": "#00ffff"},
            "Goldquick": {"req_lvl": 20, "color": "#fbbf24", "cape": "#b45309"},
            "Bliss": {"req_lvl": 30, "color": "#f472b6", "cape": "#db2777"},
            "Haze": {"req_lvl": 40, "color": "#ffd700", "cape": "#7c3aed"}
        }

        # Monster Pools per Difficulty + Eindbazen / Superwezens
        self.monster_pools = {
            "Easy": ["vhh", "torith", "eska"],
            "Medium": ["entity", "solstice", "shadow_creeper"],
            "Hard": ["void_demon", "cyber_wraith", "neon_stalker"],
            "Extreme": ["plasma_titan", "matrix_abomination", "abyss_corruptor"]
        }
        self.boss_pool = {
            10: "👹 SUPERWEZEN: RAGNAROK (Eindbaas Lvl 10)",
            20: "🐉 SUPERWEZEN: KRONOS THE TIME CONSUMER (Eindbaas Lvl 20)",
            30: "🌌 SUPERWEZEN: VOID ECLIPSE GOD (Eindbaas Lvl 30)",
            40: "⚡ SUPERWEZEN: HAZE'S NIGHTMARE (Eindbaas Lvl 40)",
            50: "👑 ULTIEME GOD VAN DE DUNGEON (Eindbaas Lvl 50)"
        }

        # Competitive Arena Ladder
        self.arena_ladder = [
            {"name": "🤖 Recruit Bot", "hp": 100, "dmg": 12},
            {"name": "⚔️ Knight Bot", "hp": 180, "dmg": 18},
            {"name": "🔥 Elite Bot", "hp": 260, "dmg": 26},
            {"name": "⚡ Grandmaster Bot", "hp": 350, "dmg": 38},
            {"name": "👑 THE ARENA CHAMPION", "hp": 600, "dmg": 55}
        ]

        # Missie Systeem (Verplicht om Story uit te spelen!)
        self.missions = [
            {"id": 1, "desc": "Versla 5 monsters in de Dungeon", "req_kills": 5, "current_kills": 0, "done": False},
            {"id": 2, "desc": "Verzamel 1000 Goud voor de schatkist", "req_gold": 1000, "done": False},
            {"id": 3, "desc": "Gebruik de Fuse Machine om gear te smelten", "req_fuse": 1, "current_fuse": 0, "done": False}
        ]

        self.friends_list = [
            {"name": "HazeSFX_Fan", "status": "Online"},
            {"name": "ShadowSlayer", "status": "Offline"},
            {"name": "PixelKnight", "status": "Online"}
        ]

        self.current_weather = "Cyber Glow"
        self.combat_active = False
        self.is_striking = False
        
        # Coördinaten voor animatie
        self.hero_x = 180
        self.hero_y = 150
        self.monster_default_x = self.screen_w - 550 if self.screen_w > 1000 else 650
        self.monster_x = self.monster_default_x
        self.monster_y = 150

        self.particles = []

        self.load_game_data()
        self.main_container = tk.Frame(self.root, bg="#010409")
        self.main_container.pack(fill="both", expand=True)

        self.start_cinematic_intro()

    # --- 💾 AUTOMATISCH SAVE & LOAD SYSTEEM ---
    def save_game_data(self):
        data = {
            "level": self.level, "xp": self.xp, "xp_needed": self.xp_needed, "max_hp": self.max_hp,
            "gold": self.gold, "gems": self.gems, "base_damage_bonus": self.base_damage_bonus,
            "armor_rating": self.armor_rating, "aura_level": self.aura_level, "aura_name": self.aura_name,
            "aura_color": self.aura_color, "equipped_weapon": self.equipped_weapon, "equipped_armor": self.equipped_armor,
            "inventory": self.inventory, "room_number": self.room_number, "tower_floor": self.tower_floor,
            "active_hero": self.active_hero, "unlocked_title": self.unlocked_title, "has_special_armor": self.has_special_armor,
            "story_difficulty": self.story_difficulty, "arena_index": self.arena_index, "friends_list": self.friends_list,
            "missions": self.missions
        }
        try:
            with open(SAVE_FILE, "w") as f:
                json.dump(data, f)
        except: pass

    def load_game_data(self):
        if os.path.exists(SAVE_FILE):
            try:
                with open(SAVE_FILE, "r") as f:
                    data = json.load(f)
                    self.level = data.get("level", self.level)
                    self.xp = data.get("xp", self.xp)
                    self.xp_needed = data.get("xp_needed", self.xp_needed)
                    self.max_hp = data.get("max_hp", self.max_hp)
                    self.hp = self.max_hp
                    self.gold = data.get("gold", self.gold)
                    self.gems = data.get("gems", self.gems)
                    self.base_damage_bonus = data.get("base_damage_bonus", self.base_damage_bonus)
                    self.armor_rating = data.get("armor_rating", self.armor_rating)
                    self.aura_level = data.get("aura_level", self.aura_level)
                    self.aura_name = data.get("aura_name", self.aura_name)
                    self.aura_color = data.get("aura_color", self.aura_color)
                    self.equipped_weapon = data.get("equipped_weapon", self.equipped_weapon)
                    self.equipped_armor = data.get("equipped_armor", self.equipped_armor)
                    self.inventory = data.get("inventory", self.inventory)
                    self.room_number = data.get("room_number", self.room_number)
                    self.tower_floor = data.get("tower_floor", self.tower_floor)
                    self.active_hero = data.get("active_hero", self.active_hero)
                    self.unlocked_title = data.get("unlocked_title", self.unlocked_title)
                    self.has_special_armor = data.get("has_special_armor", self.has_special_armor)
                    self.story_difficulty = data.get("story_difficulty", self.story_difficulty)
                    self.arena_index = data.get("arena_index", self.arena_index)
                    self.friends_list = data.get("friends_list", self.friends_list)
                    self.missions = data.get("missions", self.missions)
            except: pass

    # --- SCHERM 1: RETRO INTRO HOOFDMENU ---
    def start_cinematic_intro(self):
        self.intro_canvas = tk.Canvas(self.main_container, bg="#02050c", highlightthickness=0)
        self.intro_canvas.pack(fill="both", expand=True)

        mid_x = self.screen_w / 2
        mid_y = self.screen_h / 2

        self.intro_canvas.create_text(mid_x, mid_y - 180, text="HAZE'S DUNGEON", font=self.font_title, fill="#39ff14")
        self.intro_canvas.create_text(mid_x, mid_y - 110, text="⚔️ THE TRUE DEFINTIVE RPG MASTERPIECE ⚔️", font=self.font_header, fill="#ff0055")
        
        status_txt = f"💾 Data Ingeladen: Lvl {self.level} | Status: " + ("STORY VOLTOOID" if self.level >= 50 else f"Story Mode Lvl {self.level}/50")
        self.intro_canvas.create_text(mid_x, mid_y - 50, text=status_txt, font=self.font_sub, fill="#00ffff")

        # Knoppen Hoofdmenu
        self.draw_custom_btn(self.intro_canvas, mid_x - 180, mid_y + 20, 360, 50, "🚀 ENTER THE HUB", "#39ff14", self.show_game_configuration_screen, "btn_hub")
        self.draw_custom_btn(self.intro_canvas, mid_x - 180, mid_y + 85, 360, 50, "📖 HOE WERKT HET? (UITLEG)", "#ffaa00", self.open_game_manual, "btn_manual")
        self.draw_custom_btn(self.intro_canvas, mid_x - 180, mid_y + 150, 360, 50, "🗑️ CLEAR SAVE DATA (HARD RESET)", "#ef4444", self.action_hard_reset_save, "btn_reset")

    def draw_custom_btn(self, canvas, x, y, w, h, text, color, command, tag):
        canvas.create_rectangle(x, y, x+w, y+h, fill="#0d1527", outline=color, width=2, tags=tag)
        canvas.create_text(x+w/2, y+h/2, text=text, fill="white", font=self.font_sub, tags=tag)
        canvas.tag_bind(tag, "<Button-1>", lambda e: command())

    # --- 📖 DE UITLEG KNOP LOGICA ---
    def open_game_manual(self):
        msg = (
            "📖 --- HAZE'S DUNGEON HANDLEIDING ---\n\n"
            "1. COMBAT [K]: Klik op de handmatige [K] toets om aan te vallen. Geen lui gedoe, je moet zelf slaan!\n"
            "   Je held maakt een neerwaartse slagbepaling met zijn zwaard en het monster stormt op je af!\n\n"
            "2. STORY MODES: Kies bij de start uit Easy, Medium, Hard of Extreme. Elk niveau heeft zwaardere monsters.\n\n"
            "3. LEVEL LOCKS VOOR HEROES:\n"
            "   • Lyo: Begint op Level 1\n"
            "   • Artc: Ontgrendelt op Level 10\n"
            "   • Goldquick: Ontgrendelt op Level 20\n"
            "   • Bliss: Ontgrendelt op Level 30\n"
            "   • Haze: Ontgrendelt op Level 40\n\n"
            "4. SUPERWEZENS: Bij elk laatste level (10, 20, 30, 40, 50) spawnt er een gigantische brute Eindbaas!\n\n"
            "5. COMBO EVENTS: Willekeurig verschijnt er een combo-opdracht in beeld. Voer de toetsencombinatie "
            "binnen 3 seconden in om direct 400 SCHADE aan te richten!\n\n"
            "6. UPGRADE HUB & FUSE: Upgrade je Aura, versterk je Armor bij de Smid of smelt 2 wapens samen in de Fuse Machine."
        )
        messagebox.showinfo("Game Manual / Uitleg", msg)

    def action_hard_reset_save(self):
        if messagebox.askyesno("Hard Reset", "Weet je heel zeker dat je ALLES wilt wissen?"):
            if os.path.exists(SAVE_FILE): os.remove(SAVE_FILE)
            messagebox.showinfo("Reset", "Spel gereset. Start de game opnieuw op!")
            self.root.destroy()

    # --- SELECTION DECK: STORY DIFFICULTY & ARENA ---
    def show_game_configuration_screen(self):
        self.intro_canvas.destroy()
        self.config_frame = tk.Frame(self.main_container, bg="#030712")
        self.config_frame.pack(fill="both", expand=True)

        panel = tk.Frame(self.config_frame, bg="#091124", bd=2, relief="solid", padx=40, pady=25)
        panel.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(panel, text="KIES JOUW MODUS", font=self.font_header, fg="#39ff14", bg="#091124").pack(pady=5)
        self.mode_var = tk.StringVar(value="Story")
        tk.Radiobutton(panel, text="📖 Story Mode (Voltooi alle floors & missies)", variable=self.mode_var, value="Story", font=self.font_sub, bg="#091124", fg="white", selectcolor="#030712").pack(anchor="w")
        tk.Radiobutton(panel, text="🏆 Competitive 1v1 Arena (Ladder Bots)", variable=self.mode_var, value="Competitive", font=self.font_sub, bg="#091124", fg="#ffaa00", selectcolor="#030712").pack(anchor="w", pady=(0,15))

        tk.Label(panel, text="STORY DIFFICULTIES", font=self.font_header, fg="#ff0055", bg="#091124").pack(pady=5)
        self.diff_var = tk.StringVar(value="Easy")
        for d in ["Easy", "Medium", "Hard", "Extreme"]:
            tk.Radiobutton(panel, text=f"• {d} Mode", variable=self.diff_var, value=d, font=self.font_sub, bg="#091124", fg="white", selectcolor="#030712").pack(anchor="w")

        tk.Button(panel, text="⚔️ START GAME HUB ⚔️", font=self.font_header, bg="#39ff14", fg="black", padx=25, pady=8, command=self.confirm_and_launch_core_hub).pack(pady=20)

    def confirm_and_launch_core_hub(self):
        self.current_game_mode = self.mode_var.get()
        self.story_difficulty = self.diff_var.get()
        self.in_arena_match = True if self.current_game_mode == "Competitive" else False
        self.config_frame.destroy()
        self.build_main_interface()

    # --- CORE RPG GAME INTERFACE ---
    def build_main_interface(self):
        # Top HUD Dashboard
        self.top_hud = tk.Frame(self.main_container, bg="#091124", height=75, bd=1, relief="solid")
        self.top_hud.pack(fill="x", side="top")

        self.split_frame = tk.Frame(self.main_container, bg="#010409")
        self.split_frame.pack(fill="both", expand=True, side="top")

        # Links: Command Deck met de gevraagde functies & knoppen
        self.left_control = tk.Frame(self.split_frame, bg="#050a14", width=310, bd=1, relief="solid")
        self.left_control.pack(fill="y", side="left")

        # Rechts: Social Hub & Vrienden Hub
        self.right_social = tk.Frame(self.split_frame, bg="#050a14", width=250, bd=1, relief="solid")
        self.right_social.pack(fill="y", side="right")

        self.center_display = tk.Frame(self.split_frame, bg="#010409")
        self.center_display.pack(fill="both", expand=True, side="left")

        self.setup_hud_labels()
        self.setup_ten_command_buttons()
        self.setup_social_hub_layout()
        self.setup_battle_arena_canvas()

        # Keyboard bindings voor handmatig gevecht en combo's
        self.root.bind("<Key>", self.handle_global_key_press)

        if self.in_arena_match: self.load_arena_bot_opponent()
        else: self.spawn_dungeon_monster_encounter()

        self.engine_particles_loop()

    def setup_hud_labels(self):
        self.lbl_level = tk.Label(self.top_hud, text="", font=self.font_header, fg="#39ff14", bg="#091124")
        self.lbl_level.pack(side="left", padx=15)
        self.lbl_hp = tk.Label(self.top_hud, text="", font=self.font_header, fg="#ef4444", bg="#091124")
        self.lbl_hp.pack(side="left", padx=15)
        self.lbl_currency = tk.Label(self.top_hud, text="", font=self.font_header, fg="#fbbf24", bg="#091124")
        self.lbl_currency.pack(side="right", padx=15)
        self.update_hud_display()

    # --- COMMAND CENTER: ALLE FUNCTIES EN GEKOPPELDE KNOPPEN ---
    def setup_ten_command_buttons(self):
        tk.Label(self.left_control, text="⚙️ CORE COMMANDS", font=self.font_header, fg="#00ffff", bg="#050a14").pack(pady=6)
        
        btn_opt = {"font": self.font_sub, "bg": "#141f36", "fg": "white", "activebackground": "#ff0055", "width": 25, "pady": 4}

        # 1. Handmatig Slaan Knop
        tk.Button(self.left_control, text="⚔️ STRIKE TARGET [K]", font=self.font_header, bg="#ff0055", fg="white", width=18, command=self.trigger_hero_manual_strike).pack(pady=5)
        
        # 2. Open Hero Gids & Locks (Nieuw gevraagd overzicht)
        tk.Button(self.left_control, text="👤 [1] Heroes & Level Locks", command=self.open_hero_locks_guide, **btn_opt).pack(pady=2)
        # 3. Aura & Armor Modification Hub (Nieuw gevraagd)
        tk.Button(self.left_control, text="✨ [2] Aura & Armor Upgrade Hub", command=self.open_aura_armor_modification_hub, **btn_opt).pack(pady=2)
        # 4. Inventory Bekijken (Nieuw gevraagd)
        tk.Button(self.left_control, text="🎒 [3] Open Inventory", command=self.open_inventory_display, **btn_opt).pack(pady=2)
        # 5. Fuse Machine
        tk.Button(self.left_control, text="🧪 [4] Fuse Machine", command=self.action_fuse_weapons, **btn_opt).pack(pady=2)
        # 6. Mission Tracker
        tk.Button(self.left_control, text="📜 [5] Mission Tracker Log", command=self.open_mission_tracker, **btn_opt).pack(pady=2)
        # 7. Mijn Profiel & Titels (Nieuw gevraagd)
        tk.Button(self.left_control, text="👑 [6] Profiel & Titel Eisen", command=self.open_profile_and_titles_window, **btn_opt).pack(pady=2)
        # 8. Stat Potion Shop
        tk.Button(self.left_control, text="🧪 [7] Stat Potion Shop", command=self.action_buy_potion, **btn_opt).pack(pady=2)
        # 9. Wheel of Fortune Casino
        tk.Button(self.left_control, text="🎰 [8] Wheel of Fortune", command=self.action_casino_wheel, **btn_opt).pack(pady=2)
        # 10. Weather Manipulator
        tk.Button(self.left_control, text="🌌 [9] Weather Manipulator", command=self.action_change_weather_system, **btn_opt).pack(pady=2)
        # 11. Save & Exit
        tk.Button(self.left_control, text="🔄 [10] Save & Return to Menu", font=self.font_sub, bg="#ef4444", fg="white", width=25, pady=4, command=self.action_exit_to_main_menu).pack(pady=15)

    # --- RECHTS: VRIENDEN LIJST MET ONLINE STATUS & ADD KNOP ---
    def setup_social_hub_layout(self):
        tk.Label(self.right_social, text="👥 VRIENDEN Hub", font=self.font_header, fg="#39ff14", bg="#050a14").pack(pady=8)
        tk.Button(self.right_social, text="➕ Vriend Toevoegen", font=self.font_sub, bg="#10b981", fg="white", width=18, command=self.action_trigger_add_friend).pack(pady=5)
        
        self.friends_container = tk.Frame(self.right_social, bg="#050a14")
        self.friends_container.pack(fill="both", expand=True, padx=8, pady=8)
        self.render_friends_list_ui()

    def render_friends_list_ui(self):
        for w in self.friends_container.winfo_children(): w.destroy()
        for f in self.friends_list:
            row = tk.Frame(self.friends_container, bg="#0f172a", pady=5, padx=8, bd=1, relief="groove")
            row.pack(fill="x", pady=2)
            
            dot_color = "#39ff14" if f["status"] == "Online" else "#6b7280"
            dot = tk.Canvas(row, width=8, height=8, bg="#0f172a", highlightthickness=0)
            dot.create_oval(0, 0, 8, 8, fill=dot_color, outline="")
            dot.pack(side="left", padx=(0, 6))
            
            tk.Label(row, text=f["name"], font=self.font_sub, fg="white", bg="#0f172a").pack(side="left")
            tk.Label(row, text=f.get("status", "Offline"), font=self.font_retro, fg="#9ca3af", bg="#0f172a").pack(side="right")

    def action_trigger_add_friend(self):
        naam = simpledialog.askstring("Vriend Toevoegen", "Vul de in-game naam van je vriend in:")
        if naam:
            self.friends_list.append({"name": naam, "status": "Online"})
            self.render_friends_list_ui()
            self.save_game_data()

    # --- 👤 HELDE GIDS MET LEVEL REQUIREMENT ---
    def open_hero_locks_guide(self):
        win = tk.Toplevel(self.root); win.title("Hero Lock Gids"); win.geometry("400x380"); win.configure(bg="#050a14")
        tk.Label(win, text="🛡️ HELDEN & LEVEL REVEREISTEN", font=self.font_header, fg="#39ff14", bg="#050a14").pack(pady=10)

        for name, info in self.hero_database.items():
            locked = self.level < info["req_lvl"]
            status_txt = f"🔒 VERGRENDELD (Vereist Level {info['req_lvl']})" if locked else "✅ VRIJGESPEELD - INZETBAAR"
            btn_color = "#1f2937" if locked else "#10b981"
            
            tk.Button(win, text=f"{name} -> {status_txt}", font=self.font_sub, bg=btn_color, fg="white", width=32, state="disabled" if locked else "normal",
                      command=lambda n=name, w=win: [setattr(self, 'active_hero', n), w.destroy(), self.update_hud_display(), self.game_canvas.itemconfig(self.txt_hero_label, text=n), self.render_hero_canvas_sprite()]).pack(pady=5)

    # --- ✨ AURA & ARMOR MODIFICATION HUB ---
    def open_aura_armor_modification_hub(self):
        win = tk.Toplevel(self.root); win.title("Aura & Armor Modification Hub"); win.geometry("420x350"); win.configure(bg="#050a14")
        tk.Label(win, text="✨ AURA & ARMOR UPGRADE HUB", font=self.font_header, fg="#00ffff", bg="#050a14").pack(pady=10)
        
        tk.Label(win, text=f"Huidige Aura: {self.aura_name} (Lvl {self.aura_level})", font=self.font_sub, fg="white", bg="#050a14").pack()
        tk.Label(win, text=f"Huidig Harnas: {self.equipped_armor} (Verdediging: {self.armor_rating})", font=self.font_sub, fg="white", bg="#050a14").pack(pady=5)

        # Aura Upgrade Actie
        def upgrade_aura():
            if self.gold >= 150:
                self.gold -= 150; self.aura_level += 1
                auras = [("#00ffff", "Cyan Flash Aura"), ("#ff0055", "Blood Rage Aura"), ("#ffd700", "Godly Gold Aura")]
                chosen = auras[min(self.aura_level, len(auras)-1)]
                self.aura_color = chosen[0]; self.aura_name = chosen[1]
                self.base_damage_bonus += 15
                self.log_msg(f"✨ Aura geüpgraded naar {self.aura_name}! (+15 DMG)")
                self.update_hud_display(); self.render_hero_canvas_sprite(); win.destroy()
            else: messagebox.showwarning("Hub", "Niet genoeg goud (150 nodig).")

        # Armor Upgrade Actie
        def upgrade_armor():
            if self.gold >= 100:
                self.gold -= 100; self.armor_rating += 5
                self.equipped_armor = f"Reinforced Knight Armor +{self.armor_rating}"
                self.log_msg(f"🛠️ Blacksmith heeft je armor aangepast! Verdediging verhoogd.")
                self.update_hud_display(); win.destroy()
            else: messagebox.showwarning("Hub", "Niet genoeg goud (100 nodig).")

        tk.Button(win, text="✨ Upgrade Aura (150 Goud)", font=self.font_sub, bg="#141f36", fg="white", width=25, command=upgrade_aura).pack(pady=6)
        tk.Button(win, text="🛠️ Smeed Armor Hoger (100 Goud)", font=self.font_sub, bg="#141f36", fg="white", width=25, command=upgrade_armor).pack(pady=6)

    # --- 🎒 INVENTORY DISPLAY ---
    def open_inventory_display(self):
        win = tk.Toplevel(self.root); win.title("Mijn Inventory"); win.geometry("350x300"); win.configure(bg="#050a14")
        tk.Label(win, text="🎒 JOUW GEWAPENDE INVENTORY", font=self.font_header, fg="#fbbf24", bg="#050a14").pack(pady=10)
        
        for item in self.inventory:
            tk.Label(win, text=f"⚔️ {item}", font=self.font_sub, fg="white", bg="#050a14").pack(anchor="w", padx=30, pady=2)

    # --- 👑 MIJN PROFIEL & TITEL EISEN ---
    def open_profile_and_titles_window(self):
        win = tk.Toplevel(self.root); win.title("Profiel & Titels"); win.geometry("450x350"); win.configure(bg="#050a14")
        tk.Label(win, text="👑 SPELER PROFIEL & EXP STATS", font=self.font_header, fg="#39ff14", bg="#050a14").pack(pady=10)
        
        profiel_data = (
            f"👤 Actieve Held: {self.active_hero}\n"
            f"🎖️ Huidige Titel: {self.unlocked_title}\n"
            f"🔥 Level Progressie: Lvl {self.level} ({self.xp}/{self.xp_needed} XP)\n"
            f"⚔️ Extra Bonus Schade: +{self.base_damage_bonus} DMG\n"
            f"🛡️ Armor Rating: {self.armor_rating}\n"
        )
        tk.Label(win, text=profiel_data, font=self.font_sub, fg="white", bg="#050a14", justify="left").pack(padx=20, pady=5)
        
        tk.Label(win, text="🏆 HOE VERKRIJG JE TITELS?", font=self.font_sub, fg="#ffaa00", bg="#050a14").pack(pady=5)
        titels_info = (
            "• [BEGINNER]: Start de game.\n"
            "• [ELITE]: Bereik Level 25 in de Story Mode.\n"
            "• [CHAMPION]: Versla de 1v1 Arena Champion op de Ladder!"
        )
        tk.Label(win, text=titels_info, font=self.font_retro, fg="#9ca3af", bg="#050a14", justify="left").pack(padx=20)

    # --- RESTERENDE SYSTEMEN (FUSE, POTION, CASINO, WEATHER) ---
    def action_fuse_weapons(self):
        if len(self.inventory) < 2:
            messagebox.showinfo("Fuse Machine", "Je hebt minimaal 2 wapens in je inventory nodig om te smelten!")
            return
        w1 = self.inventory.pop(0)
        w2 = self.inventory.pop(0)
        nieuw_wapen = "🔥 Mythical Fire Blade (+65 DMG)"
        self.inventory.append(nieuw_wapen)
        self.base_damage_bonus += 65
        
        for m in self.missions:
            if m["id"] == 3:
                m["current_fuse"] += 1
                if m["current_fuse"] >= m["req_fuse"]: m["done"] = True

        self.log_msg(f"🧪 FUSE SUCCESS: [{w1}] + [{w2}] gesmolten tot {nieuw_wapen}!")
        self.update_hud_display()

    def open_mission_tracker(self):
        win = tk.Toplevel(self.root); win.title("Mission tracker"); win.geometry("450x260"); win.configure(bg="#050a14")
        tk.Label(win, text="📜 VERPLICHTE MISSIES VOOR LEVEL 50 ENDGAME", font=self.font_sub, fg="#ff0055", bg="#050a14").pack(pady=10)
        for m in self.missions:
            status = "✅ VOLTOOID" if m["done"] else "❌ BEZIG"
            desc = m["desc"]
            if "req_kills" in m: desc += f" ({m['current_kills']}/{m['req_kills']})"
            if "req_fuse" in m: desc += f" ({m['current_fuse']}/{m['req_fuse']})"
            tk.Label(win, text=f"• {desc} -> {status}", font=self.font_sub, fg="white", bg="#050a14").pack(anchor="w", padx=20, pady=3)

    def action_buy_potion(self):
        if self.gold >= 70:
            self.gold -= 70; self.max_hp += 20; self.hp = self.max_hp
            self.log_msg("🧪 Potion geconsumeerd! Max HP permanent verhoogd met +20.")
            self.update_hud_display()
        else: messagebox.showwarning("Shop", "Onvoldoende goud.")

    def action_casino_wheel(self):
        if self.gold >= 60:
            self.gold -= 60
            prijzen = ["+200 Goud", "+15 Gems", "Niks", "Zeldzaam Zwaard"]
            p = random.choice(prijzen)
            if "+200" in p: self.gold += 200
            elif "+15" in p: self.gems += 15
            elif "Zwaard" in p: self.inventory.append("Dungeon Cleaver")
            self.log_msg(f"🎰 CASINO: Het rad stopt op: {p}!")
            self.update_hud_display()
        else: messagebox.showwarning("Casino", "Je hebt 60 goud nodig.")

    def action_change_weather_system(self):
        opties = ["Neon Rain (+10% Crit)", "Plasma Storm (+15 DMG)", "Void Eclipse"]
        self.current_weather = random.choice(opties)
        self.log_msg(f"🌌 Weermanipulatie geslaagd: Het is nu {self.current_weather}!")

    def action_exit_to_main_menu(self):
        self.save_game_data()
        for w in self.main_container.winfo_children(): w.destroy()
        self.start_cinematic_intro()

    # --- ⚔️ ANIMATED COMBAT ENGINE (MET ZWAARDNEERWAARTSE SLAG & MONSTER MOTION) ---
    def setup_battle_arena_canvas(self):
        self.game_canvas = tk.Canvas(self.center_display, bg="#02050c", height=360, highlightthickness=0, bd=1, relief="solid")
        self.game_canvas.pack(fill="x", padx=15, pady=10)
        
        # De vloer van de kerker
        self.game_canvas.create_rectangle(0, 260, self.screen_w, 360, fill="#111827", outline="")

        self.hero_render_ids = []
        self.monster_render_ids = []

        # Labels op de arena
        self.txt_hero_label = self.game_canvas.create_text(self.hero_x + 35, 100, text=self.active_hero, fill="white", font=self.font_header)
        self.txt_hero_title_tag = self.game_canvas.create_text(self.hero_x + 35, 120, text=self.unlocked_title, fill="#ffaa00", font=self.font_retro)
        self.txt_enemy_label = self.game_canvas.create_text(self.monster_x + 40, 110, text="", fill="#ef4444", font=self.font_header, state="hidden")
        
        # Combo Waarschuwing Label op scherm!
        self.txt_combo_alert = self.game_canvas.create_text(self.screen_w / 3 + 50, 50, text="", fill="#ff0055", font=("Courier New", 14, "bold"))

        self.render_hero_canvas_sprite()

        self.txt_log = tk.Text(self.center_display, font=self.font_retro, bg="#010204", fg="#34d399", state="disabled", wrap="word")
        self.txt_log.pack(fill="both", expand=True, padx=15, pady=10)

    def render_hero_canvas_sprite(self):
        for _id in self.hero_render_ids: self.game_canvas.delete(_id)
        self.hero_render_ids.clear()
        c = self.game_canvas
        cfg = self.hero_database[self.active_hero]

        armor_col = "#ffd700" if self.has_special_armor else cfg["color"]

        # Teken Aura gloed rondom het personage
        if self.aura_level > 0:
            self.hero_render_ids.append(c.create_oval(self.hero_x-15, self.hero_y-15, self.hero_x+85, self.hero_y+95, outline=self.aura_color, width=2))

        # Body & Head
        self.hero_render_ids.append(c.create_rectangle(self.hero_x+15, self.hero_y+25, self.hero_x+55, self.hero_y+75, fill=armor_col, outline="white"))
        self.hero_render_ids.append(c.create_rectangle(self.hero_x+22, self.hero_y, self.hero_x+48, self.hero_y+25, fill="#64748b"))

        # ZWAARDSLAG ANIMATIE: Als is_striking True is, slaat het zwaard omlaag!
        if self.is_striking:
            # Neerwaartse slag positie van het zwaard
            self.hero_render_ids.append(c.create_line(self.hero_x+50, self.hero_y+50, self.hero_x+90, self.hero_y+85, fill="#00ffcc", width=5))
        else:
            # Normale rustpositie van het zwaard (omhoog gericht)
            self.hero_render_ids.append(c.create_line(self.hero_x+52, self.hero_y+30, self.hero_x+75, self.hero_y, fill="#94a3b8", width=4))

    def render_monster_canvas_sprite(self):
        for _id in self.monster_render_ids: self.game_canvas.delete(_id)
        self.monster_render_ids.clear()
        c = self.game_canvas

        # Verschillende visualisatie bij Eindbazen / Superwezens!
        if "SUPERWEZEN" in self.current_enemy or "GOD" in self.current_enemy:
            self.monster_render_ids.append(c.create_rectangle(self.monster_x, self.monster_y-20, self.monster_x+90, self.monster_y+80, fill="#7f1d1d", outline="#ff0055", width=3))
            self.monster_render_ids.append(c.create_text(self.monster_x+45, self.monster_y+30, text="BOSS", fill="white", font=self.font_retro))
        else:
            # Normaal monster
            self.monster_render_ids.append(c.create_rectangle(self.monster_x+10, self.monster_y+15, self.monster_x+75, self.monster_y+85, fill="#4c1d95", outline="#a855f7", width=2))

    def load_arena_bot_opponent(self):
        if self.arena_index >= len(self.arena_ladder):
            self.log_msg("👑 Je bent de absolute Arena Kampioen!")
            return
        bot = self.arena_ladder[self.arena_index]
        self.current_enemy = bot["name"]
        self.enemy_max_hp = bot["hp"]
        self.enemy_hp = self.enemy_max_hp
        self.combat_active = True
        
        self.monster_x = self.monster_default_x
        self.game_canvas.itemconfig(self.txt_enemy_label, state="normal", text=f"{self.current_enemy} ({self.enemy_hp} HP)")
        self.game_canvas.coords(self.txt_enemy_label, self.monster_x + 40, 110)
        self.render_monster_canvas_sprite()
        self.log_msg(f"⚔️ 1v1 MATCH STARTED: Daag {self.current_enemy} uit!")

    def spawn_dungeon_monster_encounter(self):
        # Controleer of het huidige level een Eindbaas / Superwezen vereist!
        if self.level in self.boss_pool:
            self.current_enemy = self.boss_pool[self.level]
            self.enemy_max_hp = 250 + (self.level * 10)
        else:
            # Pak monster uit de geselecteerde Story Difficulty pool
            pool = self.monster_pools.get(self.story_difficulty, ["vhh"])
            self.current_enemy = random.choice(pool).upper()
            self.enemy_max_hp = 45 + (self.level * 8)

        self.enemy_hp = self.enemy_max_hp
        self.combat_active = True
        self.monster_x = self.monster_default_x
        
        self.game_canvas.itemconfig(self.txt_enemy_label, state="normal", text=f"{self.current_enemy} ({self.enemy_hp} HP)")
        self.game_canvas.coords(self.txt_enemy_label, self.monster_x + 40, 110)
        self.render_monster_canvas_sprite()

        # 25% Kans om direct een 3-seconden Quick Combo event te triggeren bij de start!
        if random.random() < 0.25:
            self.trigger_random_quick_combo_event()

    # --- 💥 INTERACTIEF KEYBOARD COMBAT & QUICK COMBO EVENT ---
    def handle_global_key_press(self, event):
        key = event.char.lower()
        
        # Als er een actieve combo loopt, vang dan de input op!
        if self.combo_active:
            self.combo_user_inputs.append(key)
            # Controleer of de ingevoerde combo overeenkomt
            current_index = len(self.combo_user_inputs) - 1
            if self.combo_user_inputs[current_index] == self.combo_target_keys[current_index]:
                if len(self.combo_user_inputs) == len(self.combo_target_keys):
                    # Combo gehaald binnen de tijd!
                    if time.time() - self.combo_start_time <= 3.0:
                        self.enemy_hp -= 400
                        self.log_msg("🔥 COMBO VOLTOOID! Je gooit de combo erin en doet DIRECT 400 SCHADE!")
                        if self.enemy_hp <= 0: self.resolve_enemy_defeat_check()
                        else: self.game_canvas.itemconfig(self.txt_enemy_label, text=f"{self.current_enemy} ({self.enemy_hp} HP)")
                    else:
                        self.log_msg("⏳ Te laat! De 3 seconden waren al voorbij.")
                    self.end_combo_event()
            else:
                self.log_msg("❌ Verkeerde toets! Combo afgebroken.")
                self.end_combo_event()
            return

        # Normale handmatige aanval met K
        if key == 'k':
            self.trigger_hero_manual_strike()

    def trigger_random_quick_combo_event(self):
        self.combo_active = True
        self.combo_target_keys = [random.choice(['a', 's', 'd', 'w']) for _ in range(3)]
        self.combo_user_inputs = []
        self.combo_start_time = time.time()
        
        combo_str = " -> ".join(self.combo_target_keys).upper()
        self.game_canvas.itemconfig(self.txt_combo_alert, text=f"⚠️ COMBO EVENT! Druk snel: {combo_str} (Binnen 3s voor 400 DMG!)")

    def end_combo_event(self):
        self.combo_active = False
        self.game_canvas.itemconfig(self.txt_combo_alert, text="")

    def trigger_hero_manual_strike(self):
        if not self.combat_active:
            if self.in_arena_match: self.load_arena_bot_opponent()
            else: self.spawn_dungeon_monster_encounter()
            return

        if self.is_striking: return
        self.is_striking = True
        
        # Start de beweging van het monster naar de Hero toe!
        self.animate_monster_charge_attack(self.monster_default_x)

    def animate_monster_charge_attack(self, start_x):
        # Beweeg het monster stap voor stap naar links richting de held
        if self.monster_x > self.hero_x + 70:
            self.monster_x -= 50
            self.game_canvas.coords(self.txt_enemy_label, self.monster_x + 40, 110)
            self.render_hero_canvas_sprite()
            self.render_monster_canvas_sprite()
            self.root.after(20, lambda: self.animate_monster_charge_attack(start_x))
        else:
            # Impact berekening op het raakpunt
            self.execute_damage_calculations()
            
            # Reset positie van het monster en zwaard
            self.monster_x = self.monster_default_x
            self.is_striking = False
            self.game_canvas.coords(self.txt_enemy_label, self.monster_x + 40, 110)
            self.render_hero_canvas_sprite()
            self.render_monster_canvas_sprite()

    def execute_damage_calculations(self):
        # Bereken de toegebrachte en ontvangen klappen
        dmg_player = random.randint(20, 40) + self.base_damage_bonus
        raw_monster_dmg = self.arena_ladder[self.arena_index]["dmg"] if self.in_arena_match else (12 + self.level * 2)
        dmg_received = max(3, raw_monster_dmg - self.armor_rating)

        self.enemy_hp -= dmg_player
        self.hp -= dmg_received

        # Genereer retro impact vonken (particles)
        for _ in range(8):
            self.particles.append({"x": self.hero_x + 80, "y": self.hero_y + 40, "vx": random.uniform(-6, 6), "vy": random.uniform(-6, 6), "life": 10})

        self.log_msg(f"💥 JIJ SLAAT NEERWAARTS: {dmg_player} DMG toegebracht. {self.current_enemy} raakt jou voor {dmg_received} HP.")
        
        self.resolve_enemy_defeat_check()
        self.update_hud_display()
        self.verify_story_endgame_locks()
        self.save_game_data()

    def resolve_enemy_defeat_check(self):
        if self.enemy_hp <= 0:
            if self.in_arena_match:
                self.resolve_arena_victory()
            else:
                self.resolve_standard_dungeon_victory()
        elif self.hp <= 0:
            self.hp = self.max_hp
            self.combat_active = False
            self.clear_enemy_field_from_arena()
            self.log_msg("💀 Je bent flauwgevallen! Bezoek de upgrade hub om je gear te versterken.")

    def resolve_standard_dungeon_victory(self):
        self.log_msg(f"🏆 {self.current_enemy} IS ELIMINEERD!")
        self.gold += random.randint(50, 120)
        
        # Update Missie Kills
        for m in self.missions:
            if "req_kills" in m:
                m["current_kills"] += 1
                if m["current_kills"] >= m["req_kills"]: m["done"] = True

        self.clear_enemy_field_from_arena()
        self.add_experience_points(50)

    def resolve_arena_victory(self):
        bot_name = self.arena_ladder[self.arena_index]["name"]
        self.log_msg(f"🎉 Je hebt {bot_name} verslagen op de ladder!")
        self.clear_enemy_field_from_arena()

        if bot_name == "👑 THE ARENA CHAMPION":
            self.unlocked_title = "[CHAMPION]"
            self.has_special_armor = True
            self.arena_index += 1
            self.in_arena_match = False
            self.game_canvas.itemconfig(self.txt_hero_title_tag, text=self.unlocked_title)
            self.render_hero_canvas_sprite()
            messagebox.showinfo("👑 CHAMPION RANK ACQUIRED", "ONGELEOFLIJK! Je hebt de Arena Champion verslagen! De gouden Godslayer armor en [CHAMPION] titel zijn nu permanent van jou!")
        else:
            self.arena_index += 1
            self.load_arena_bot_opponent()

    def clear_enemy_field_from_arena(self):
        self.combat_active = False
        for _id in self.monster_render_ids: self.game_canvas.delete(_id)
        self.game_canvas.itemconfig(self.txt_enemy_label, state="hidden")

    # --- EXP & ENDGAME VERPLICHTE VERIFICATIE ---
    def add_experience_points(self, amount):
        self.xp += amount
        if self.xp >= self.xp_needed:
            self.xp -= self.xp_needed; self.level += 1
            self.xp_needed = int(self.xp_needed * 1.4)
            self.max_hp += 20; self.hp = self.max_hp
            self.log_msg(f"🚀 LEVEL UP! Je bent nu Level {self.level}!")
            
            # Melding bij specifieke Level Locks unlocks!
            for h_name, h_info in self.hero_database.items():
                if self.level == h_info["req_lvl"]:
                    messagebox.showinfo("🔓 HERO UNLOCKED", f"Gefeliciteerd! Je hebt {h_name} vrijgespeeld op Level {self.level}!")

            # Titel upgrade op level 25
            if self.level == 25 and self.unlocked_title != "[CHAMPION]":
                self.unlocked_title = "[ELITE]"
                self.game_canvas.itemconfig(self.txt_hero_title_tag, text=self.unlocked_title)

    def verify_story_endgame_locks(self):
        # Update Live de goudmissie
        for m in self.missions:
            if "req_gold" in m and self.gold >= m["req_gold"]: m["done"] = True
            
        all_done = all(m["done"] for m in self.missions)
        
        if self.level >= 50:
            if all_done:
                messagebox.showinfo("🏆 RPG FINISHED", "GEGEVENS VERIFIEERD! Je bent Level 50 en ALLE verplichte missies zijn voltooid! Je hebt Haze's Dungeon officieel uitgespeeld!")
            else:
                self.log_msg("⚠️ STATUS POORT GEBLOKKEERD: Je bent level 50, maar je moet EERST alle missies in de Tracker voltooien om de Story te eindigen!")

    def update_hud_display(self):
        self.lbl_level.config(text=f"🔥 LVL: {self.level} ({self.xp}/{self.xp_needed} XP)")
        self.lbl_hp.config(text=f"❤️ HP: {self.hp}/{self.max_hp} | 🛡️ Armor: {self.armor_rating}")
        
        mode_info = f"🏆 Arena Match ({self.arena_index+1}/5)" if self.in_arena_match else f"🎮 Story: {self.story_difficulty} Mode"
        self.lbl_currency.config(text=f"{mode_info} | 💰 GOUD: {self.gold} | 💎 GEMS: {self.gems}")

    def log_msg(self, text):
        self.txt_log.config(state="normal"); self.txt_log.insert(tk.END, text + "\n"); self.txt_log.see(tk.END); self.txt_log.config(state="disabled")

    def engine_particles_loop(self):
        if not hasattr(self, 'game_canvas') or not self.game_canvas.winfo_exists(): return
        self.game_canvas.delete("fx")
        for p in self.particles[:]:
            p["x"] += p["vx"]; p["y"] += p["vy"]; p["life"] -= 1
            if p["life"] <= 0: self.particles.remove(p)
            else: self.game_canvas.create_oval(p["x"], p["y"], p["x"]+4, p["y"]+4, fill="#ff0055", tags="fx")
        self.root.after(40, self.engine_particles_loop)

if __name__ == "__main__":
    root = tk.Tk()
    app = HazesDungeonMasterpiece(root)
    root.mainloop()