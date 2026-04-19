import tkinter as tk
from tkinter import ttk
import random
import time

# --- 1. INITIALIZATION ---
root = tk.Tk()
root.geometry("1150x850")
root.title("Bakery Tycoon: Deluxe Edition")

# Global variables for state tracking
start_time = 0
running = False 
current_spawn_rate = 8000
is_baking = False 

# Game Variables (tk variables for easy UI updates)
yen = tk.IntVar(value=1000)
flour = tk.IntVar(value=10)
eggs = tk.IntVar(value=5)
butter = tk.IntVar(value=5)
olive_oil = tk.IntVar(value=5)
cherries = tk.IntVar(value=0)
stars = tk.IntVar(value=5) 
time_display = tk.StringVar(value="Time: 0:00")

current_order = tk.StringVar(value="None")
order_queue = [] 

recipes_data = {
    "Focaccia": {"req": {"flour": 5, "oil": 1, "butter": 1}, "pay": 400},
    "Cherry Tart": {"req": {"flour": 3, "eggs": 2, "cherries": 1}, "pay": 800},
    "Croissant": {"req": {"flour": 4, "butter": 3, "eggs": 1}, "pay": 600}
}

# --- 2. LOGIC ---

def update_timer():
    if running:
        elapsed = int(time.time() - start_time)
        mins = elapsed // 60
        secs = elapsed % 60
        time_display.set(f"Time: {mins}:{secs:02d}")
        root.after(1000, update_timer)

def open_recipe_book():
    book = tk.Toplevel(root)
    book.title("Recipe Book")
    book.geometry("350x500")
    tk.Label(book, text="📖 RECIPE GUIDE", font=("Arial", 14, "bold"), pady=10).pack()
    for dish, data in recipes_data.items():
        frame = tk.LabelFrame(book, text=dish, font=("Arial", 10, "bold"), padx=5, pady=5)
        frame.pack(fill="x", padx=10, pady=5)
        details = "\n".join([f"• {k.capitalize()}: {v}" for k, v in data['req'].items()])
        tk.Label(frame, text=f"{details}\nReward: {data['pay']}¥", justify="left").pack(anchor="w")

def show_instructions():
    menu_frame.pack_forget()
    instruction_frame.pack(fill="both", expand=True)

def hide_instructions():
    instruction_frame.pack_forget()
    menu_frame.pack(fill="both", expand=True)

def close_shop():
    global running
    running = False
    game_container.pack_forget()
    stats_frame.pack_forget()
    status_label.pack_forget()
    
    final_frame = tk.Frame(root, bg="#f2dede")
    final_frame.pack(expand=True, fill="both")
    tk.Label(final_frame, text="🏚️ SHOP CLOSED", font=("Arial", 40, "bold"), fg="red", bg="#f2dede").pack(pady=20)
    tk.Label(final_frame, text=f"Total Earnings: {yen.get()}¥", font=("Arial", 18), bg="#f2dede").pack()
    tk.Label(final_frame, text=f"Survival {time_display.get()}", font=("Arial", 18), bg="#f2dede").pack(pady=10)
    
    # Simple Exit button
    tk.Button(final_frame, text="EXIT", font=("Arial", 14), width=10, command=root.destroy).pack(pady=20)

def start_game():
    global start_time, running, current_spawn_rate, order_queue
    # Reset game state
    start_time = time.time()
    running = True
    current_spawn_rate = 8000
    order_queue = []
    stars.set(5)
    yen.set(1000)
    
    menu_frame.pack_forget()
    stats_frame.pack(fill="x", side="top", ipady=5)
    game_container.pack(fill="both", expand=True, padx=10, pady=10)
    status_label.pack(side="bottom", pady=5)
    
    update_timer()
    customer_timer()

def run_progress_bar(val, dish, pay):
    if val <= 100:
        oven_bar['value'] = val
        # This controls how fast it bakes (lower number = faster)
        root.after(30, lambda: run_progress_bar(val + 2, dish, pay))
    else:
        finish_baking(dish, pay)

def finish_baking(dish_name, reward):
    global is_baking, current_spawn_rate
    is_baking = False
    oven_bar['value'] = 0
    status_label.config(text=f"Ding! {dish_name} Delivered! ✅", fg="green")
    
    yen.set(yen.get() + reward)
    if order_queue:
        order_queue.pop(0)
    update_order_display()
    
    # Difficulty increases: Spawn rate gets faster
    if current_spawn_rate > 2500: 
        current_spawn_rate -= 250
        
    for btn in bake_buttons: 
        btn.config(state="normal")

def start_baking_process(dish_name):
    global is_baking
    if is_baking: return
    
    data = recipes_data[dish_name]
    r = data['req']
    
    # Ingredient Check Logic
    has_flour = flour.get() >= r.get('flour', 0)
    has_eggs = eggs.get() >= r.get('eggs', 0)
    has_butter = butter.get() >= r.get('butter', 0)
    has_oil = olive_oil.get() >= r.get('oil', 0)
    has_cherries = cherries.get() >= r.get('cherries', 0)
    
    if has_flour and has_eggs and has_butter and has_oil and has_cherries:
        if len(order_queue) > 0 and order_queue[0] == dish_name:
            # Deduct ingredients
            flour.set(flour.get() - r.get('flour', 0))
            eggs.set(eggs.get() - r.get('eggs', 0))
            butter.set(butter.get() - r.get('butter', 0))
            olive_oil.set(olive_oil.get() - r.get('oil', 0))
            cherries.set(cherries.get() - r.get('cherries', 0))
            
            is_baking = True
            for btn in bake_buttons: btn.config(state="disabled")
            run_progress_bar(0, dish_name, data['pay'])
        else:
            status_label.config(text="That's not what the customer ordered! ❌", fg="orange")
    else:
        status_label.config(text="Not enough ingredients! ❌", fg="red")

def customer_timer():
    if not running: return
    
    order_queue.append(random.choice(list(recipes_data.keys())))
    
    # If more than 6 customers are waiting, you lose a star
    if len(order_queue) > 6:
        stars.set(stars.get() - 1)
        if stars.get() <= 0:
            close_shop()
            return
            
    update_order_display()
    root.after(current_spawn_rate, customer_timer)

def update_order_display():
    if len(order_queue) > 0:
        current_order.set(order_queue[0])
        queue_label.config(text=f"Orders Waiting: {len(order_queue) - 1}")
    else:
        current_order.set("None")
        queue_label.config(text="Orders Waiting: 0")

# --- 3. UI LAYOUT ---

# --- MAIN MENU ---
menu_frame = tk.Frame(root, bg="#fdf5e6")
menu_frame.pack(fill="both", expand=True)
tk.Label(menu_frame, text="🥖 BREAD & BUTTER TYCOON 🧈", font=("Arial", 32, "bold"), bg="#fdf5e6").pack(pady=50)
tk.Button(menu_frame, text="START BAKING", font=("Arial", 18, "bold"), bg="#deb887", width=20, command=start_game).pack(pady=10)
tk.Button(menu_frame, text="HOW TO PLAY", font=("Arial", 14), width=20, command=show_instructions).pack(pady=10)

# --- INSTRUCTIONS ---
instruction_frame = tk.Frame(root, bg="#fdf5e6")
tk.Label(instruction_frame, text="📜 HOW TO PLAY", font=("Arial", 24, "bold"), bg="#fdf5e6").pack(pady=20)
rules = [
    "1. Customers arrive at the right. Check 'NOW SERVING'.",
    "2. Open the RECIPE BOOK to see required ingredients.",
    "3. Buy ingredients in the SHOP using your Yen (¥).",
    "4. Click BAKE. Wait for the OVEN BAR to finish!",
    "5. Don't let the line reach 7 customers or you lose a STAR ⭐.",
    "6. Lose all 5 stars and the bakery closes!"
]
for rule in rules:
    tk.Label(instruction_frame, text=rule, font=("Arial", 14), bg="#fdf5e6").pack(pady=5)
tk.Button(instruction_frame, text="BACK TO MENU", font=("Arial", 12, "bold"), command=hide_instructions).pack(pady=30)

# --- TOP STATS BAR ---
stats_frame = tk.Frame(root, pady=10, bg="#333") 
tk.Label(stats_frame, textvariable=time_display, font=("Arial", 11, "bold"), fg="white", bg="#333").pack(side="left", padx=10)
tk.Label(stats_frame, text="⭐ Stars:", fg="gold", bg="#333").pack(side="left")
tk.Label(stats_frame, textvariable=stars, fg="gold", bg="#333", font=("Arial", 11, "bold")).pack(side="left")
tk.Label(stats_frame, text=" | ¥:", fg="#00FF00", bg="#333").pack(side="left")
tk.Label(stats_frame, textvariable=yen, fg="#00FF00", bg="#333", font=("Arial", 11, "bold")).pack(side="left")

# Ingredients in bar
for name, v in [("Flour", flour), ("Eggs", eggs), ("Butter", butter), ("Oil", olive_oil), ("Cherries", cherries)]:
    tk.Label(stats_frame, text=f" | {name}:", fg="#ccc", bg="#333").pack(side="left")
    tk.Label(stats_frame, textvariable=v, fg="white", bg="#333", font=("Arial", 10, "bold")).pack(side="left")

# --- GAMEPLAY CONTAINER ---
game_container = tk.Frame(root)

# COLUMN 1: SHOP
shop_f = tk.LabelFrame(game_container, text="🛒 Shop", padx=10, pady=10)
shop_f.pack(side="left", fill="both", expand=True, padx=5)
shop_data = [("Flour (100¥)", flour, 100, 5), ("Eggs (20¥)", eggs, 20, 1), 
             ("Butter (60¥)", butter, 60, 1), ("Oil (20¥)", olive_oil, 20, 1), 
             ("Cherries (200¥)", cherries, 200, 1)]

for t, var, p, a in shop_data:
    tk.Button(shop_f, text=t, height=2, 
              command=lambda v=var, pr=p, am=a: yen.get()>=pr and (yen.set(yen.get()-pr), v.set(v.get()+am))).pack(fill="x", pady=4)

# COLUMN 2: KITCHEN
kitchen_f = tk.LabelFrame(game_container, text="🍳 Kitchen", padx=10, pady=10)
kitchen_f.pack(side="left", fill="both", expand=True, padx=5)

tk.Button(kitchen_f, text="📖 Recipe Book", bg="#deb887", fg="white", height=2, command=open_recipe_book).pack(fill="x", pady=5)
tk.Label(kitchen_f, text="OVEN PROGRESS", font=("Arial", 8, "bold")).pack(pady=(10,0))

oven_bar = ttk.Progressbar(kitchen_f, orient="horizontal", length=200, mode="determinate")
oven_bar.pack(fill="x", pady=5)

bake_buttons = []
for dish in ["Focaccia", "Cherry Tart", "Croissant"]:
    btn = tk.Button(kitchen_f, text=f"Bake {dish}", height=2, command=lambda d=dish: start_baking_process(d))
    btn.pack(fill="x", pady=4)
    bake_buttons.append(btn)

# COLUMN 3: CUSTOMERS
cust_f = tk.LabelFrame(game_container, text="👥 Customers", padx=10, pady=10)
cust_f.pack(side="left", fill="both", expand=True, padx=5)
tk.Label(cust_f, text="NOW SERVING:", font=("Arial", 10, "bold")).pack()
tk.Label(cust_f, textvariable=current_order, font=("Arial", 18, "bold"), fg="purple").pack(pady=20)

queue_label = tk.Label(cust_f, text="Orders Waiting: 0", font=("Arial", 11))
queue_label.pack()

# FEEDBACK STATUS
status_label = tk.Label(root, text="Bakery Open!", font=("Arial", 12, "italic"))

root.mainloop()