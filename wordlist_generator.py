#!/usr/bin/env python3
"""
Wordlist Generator Ultra — Bucky (fixed include buttons bug)
All comments and messages in English.
"""

import tkinter as tk
from tkinter import messagebox, filedialog
import random, itertools, string, datetime, threading

TITLE = "Wordlist Generator Ultra — Bucky"
MAX_SAFE_LIMIT = 1_000_000
SYMBOLS_POOL = ['!', '@', '#', '$', '%', '&', '*', '_', '-', '.', '?']

def safe_int(s, default=10000):
    try:
        return int(str(s).replace(',', '').strip())
    except Exception:
        return default

def generate_variants(base, include_upper, include_lower, include_symbols):
    variants = set()
    variants.add(base)
    if include_lower:
        variants.add(base.lower())
    if include_upper:
        variants.add(base.upper())
        variants.add(base.capitalize())
    if include_symbols:
        for _ in range(3):
            variants.add(base + random.choice(SYMBOLS_POOL))
            variants.add(base + str(random.randint(0, 9999)))
            variants.add(random.choice(SYMBOLS_POOL) + base)
            variants.add(base + random.choice(SYMBOLS_POOL) + str(random.randint(0, 999)))
    return variants

def smart_augment(existing_set, fields, include_upper, include_lower, include_symbols, desired, max_attempts=500000):
    if len(existing_set) >= desired:
        return existing_set
    attempts = 0
    base_candidates = list(existing_set) or ['']
    while len(existing_set) < desired and attempts < max_attempts:
        attempts += 1
        b = random.choice(base_candidates)
        cand = b + random.choice(string.ascii_letters) + str(random.randint(0,999))
        variants = generate_variants(cand, include_upper, include_lower, include_symbols)
        for v in variants:
            if len(existing_set) >= desired:
                break
            existing_set.add(v)
    return existing_set

def build_wordlist_from_fields(fields, include_upper, include_lower, include_symbols, desired):
    fields = [f for f in fields if f]
    base_set = set()
    n = len(fields)
    for L in range(1, n+1):
        for combo in itertools.permutations(fields, L):
            base_set.add(''.join(combo))
    final_set = set()
    for b in base_set:
        final_set.update(generate_variants(b, include_upper, include_lower, include_symbols))
    if len(final_set) < desired:
        final_set = smart_augment(final_set, fields, include_upper, include_lower, include_symbols, desired)
    final_list = list(final_set)
    if len(final_list) > desired:
        final_list = random.sample(final_list, desired)
    return final_list

def estimate_preview_size(fields_count, include_upper, include_lower, include_symbols):
    if fields_count <= 0:
        return 0
    total_perms = 0
    n = fields_count
    for L in range(1, n+1):
        p = 1
        for i in range(n, n-L, -1):
            p *= i
        total_perms += p
    var_mult = 1
    if include_upper: var_mult *= 2
    if include_symbols: var_mult *= 3
    estimate = int(total_perms * var_mult * 2.5)
    return estimate

def start_gui():
    root = tk.Tk()
    root.title(TITLE)
    root.geometry("800x800")
    root.configure(bg="#0f1720")

    header = tk.Label(root, text=TITLE, fg="white", bg="#0f1720", font=("Consolas", 16, "bold"))
    header.pack(pady=10)

    frm = tk.Frame(root, bg="#0f1720")
    frm.pack(padx=12, pady=6, anchor='w')

    labels = [
        ("First Name", "e_first"),
        ("Last Name", "e_last"),
        ("Nickname", "e_nick"),
        ("Phone / Mobile", "e_phone"),
        ("Year / DOB", "e_year"),
        ("Favorite word", "e_fav"),
    ]
    entries = {}
    for i, (lab, key) in enumerate(labels):
        tk.Label(frm, text=lab, fg="white", bg="#0f1720", font=("Consolas", 11)).grid(row=i, column=0, sticky='w', pady=4)
        ent = tk.Entry(frm, width=52, font=("Consolas", 11))
        ent.grid(row=i, column=1, pady=4, padx=8)
        entries[key] = ent

    opt = tk.Frame(root, bg="#0f1720")
    opt.pack(pady=6, anchor='w', padx=12)

    # ✅ Fixed variables: use on/off values to ensure toggling works
    var_upper = tk.BooleanVar(value=True)
    var_lower = tk.BooleanVar(value=True)
    var_symbols = tk.BooleanVar(value=True)

    cb_up = tk.Checkbutton(opt, text="Include Uppercase", variable=var_upper,
                           onvalue=True, offvalue=False, bg="#0f1720", fg="white", font=("Consolas", 10))
    cb_low = tk.Checkbutton(opt, text="Include Lowercase", variable=var_lower,
                            onvalue=True, offvalue=False, bg="#0f1720", fg="white", font=("Consolas", 10))
    cb_sym = tk.Checkbutton(opt, text="Include Symbols", variable=var_symbols,
                            onvalue=True, offvalue=False, bg="#0f1720", fg="white", font=("Consolas", 10))
    cb_up.grid(row=0, column=0, padx=8)
    cb_low.grid(row=0, column=1, padx=8)
    cb_sym.grid(row=0, column=2, padx=8)

    limit_frm = tk.Frame(root, bg="#0f1720")
    limit_frm.pack(pady=6, anchor='w', padx=12)
    tk.Label(limit_frm, text="Desired output size:", fg="white", bg="#0f1720", font=("Consolas", 11)).pack(side='left')
    limit_entry = tk.Entry(limit_frm, width=14, font=("Consolas", 11))
    limit_entry.pack(side='left', padx=8)
    limit_entry.insert(0, "10000")

    btn_frm = tk.Frame(root, bg="#0f1720")
    btn_frm.pack(pady=8)
    btn_generate = tk.Button(btn_frm, text="Generate Wordlist", bg="#00cc66", fg="black", font=("Consolas", 12, "bold"), width=18)
    btn_preview = tk.Button(btn_frm, text="Preview size", bg="#ffb84d", fg="black", font=("Consolas", 11, "bold"), width=14)
    btn_save = tk.Button(btn_frm, text="Save Wordlist", bg="#1e90ff", fg="white", font=("Consolas", 12, "bold"), width=14)
    btn_clear = tk.Button(btn_frm, text="Clear", bg="#3a3f4a", fg="white", font=("Consolas", 11), width=10)
    btn_generate.grid(row=0, column=0, padx=6)
    btn_preview.grid(row=0, column=1, padx=6)
    btn_save.grid(row=0, column=2, padx=6)
    btn_clear.grid(row=0, column=3, padx=6)

    result_text = tk.Text(root, wrap=tk.WORD, width=96, height=30, bg="#0b1220", fg="white", font=("Consolas", 10))
    result_text.pack(padx=12, pady=6)

    status_var = tk.StringVar(value="Ready")
    status_lbl = tk.Label(root, textvariable=status_var, fg="white", bg="#0f1720", font=("Consolas", 10))
    status_lbl.pack(pady=4)

    last_generated = {"words": []}
    lock = threading.Lock()

    def set_buttons_state(enabled: bool):
        state = "normal" if enabled else "disabled"
        for b in [btn_generate, btn_save, btn_preview, btn_clear]:
            b.config(state=state)

    def do_generate_thread(fields, include_upper, include_lower, include_symbols, desired):
        try:
            with lock:
                status_var.set("Generating... please wait")
                set_buttons_state(False)
            words = build_wordlist_from_fields(fields, include_upper, include_lower, include_symbols, desired)
            with lock:
                last_generated["words"] = words
                result_text.delete("1.0", tk.END)
                result_text.insert(tk.END, f"Generated {len(words)} entries (showing first 100):\n\n")
                for w in words[:100]:
                    result_text.insert(tk.END, w + "\n")
                if len(words) > 100:
                    result_text.insert(tk.END, f"\n... and {len(words)-100} more lines\n")
                status_var.set(f"Done — {len(words)} entries ready | U:{include_upper} L:{include_lower} S:{include_symbols}")
        finally:
            set_buttons_state(True)

    def on_generate():
        fields = [entries[k].get().strip() for k in entries]
        fields = [x for x in fields if x]
        if not fields:
            messagebox.showwarning("Input needed", "Please enter at least one field.")
            return
        desired = safe_int(limit_entry.get(), default=10000)
        if desired > MAX_SAFE_LIMIT:
            desired = MAX_SAFE_LIMIT
        include_upper = var_upper.get()
        include_lower = var_lower.get()
        include_symbols = var_symbols.get()
        t = threading.Thread(target=do_generate_thread, args=(fields, include_upper, include_lower, include_symbols, desired), daemon=True)
        t.start()

    def on_preview():
        fields = [entries[k].get().strip() for k in entries if entries[k].get().strip()]
        if not fields:
            messagebox.showwarning("Input needed", "Please enter at least one field to estimate.")
            return
        est = estimate_preview_size(len(fields), var_upper.get(), var_lower.get(), var_symbols.get())
        messagebox.showinfo("Preview estimate", f"Estimated possible outputs ≈ {est:,}\n\nUppercase={var_upper.get()} | Lowercase={var_lower.get()} | Symbols={var_symbols.get()}")

    def on_save():
        if not last_generated["words"]:
            messagebox.showinfo("No data", "No generated wordlist found.")
            return
        path = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files","*.txt"),("All files","*.*")])
        if not path:
            return
        with open(path, "w", encoding="utf-8") as f:
            for w in last_generated["words"]:
                f.write(w + "\n")
        messagebox.showinfo("Saved", f"Saved {len(last_generated['words']):,} lines to:\n{path}")

    def on_clear():
        result_text.delete("1.0", tk.END)
        for k in entries:
            entries[k].delete(0, tk.END)
        last_generated["words"] = []
        status_var.set("Ready")

    btn_generate.config(command=on_generate)
    btn_preview.config(command=on_preview)
    btn_save.config(command=on_save)
    btn_clear.config(command=on_clear)

    root.mainloop()

if __name__ == "__main__":
    start_gui()
