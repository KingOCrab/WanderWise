"""WanderWise - Travel Discovery & Route Planner (Tkinter + SQLite)."""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime
import calendar
import webbrowser
import logging

from database import initialize_database, get_connection, DB_PATH
from auth import register_user, authenticate
from routing import optimize_route
from exporters import export_pdf, export_csv, export_json
from paths import EXPORT_DIR, ASSET_DIR, LOG_DIR

logging.basicConfig(
    filename=str(LOG_DIR / "wanderwise.log"),
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
    encoding="utf-8",
)

# Warm, nature-inspired travel palette: forest, terracotta, sand and cream.
NAVY = "#24513F"       # deep forest green (header / primary text)
TEAL = "#C46E45"       # terracotta accent
INK = "#35483D"
MUTED = "#7B8174"
BG = "#F4EFE4"         # warm sand
WHITE = "#FFFCF5"       # soft cream
GOLD = "#D9A441"
GREEN = "#527A55"
CORAL = "#C46E45"


class TravelApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("WanderWise | Travel Discovery & Route Planner")
        self.geometry("1280x830")
        self.minsize(1080, 720)
        self.configure(bg=BG)
        self.user = None
        self.current_route = None
        self.route_ids = []
        self._login_image = None
        self._style()
        initialize_database()
        self.show_login()

    def report_callback_exception(self, exc, value, tb):
        """Record unexpected Tk callback errors and show a helpful message."""
        logging.error("Unhandled GUI callback error", exc_info=(exc, value, tb))
        messagebox.showerror(
            "Unexpected error",
            "WanderWise encountered an unexpected problem.\n\n"
            f"Details were saved to:\n{LOG_DIR / 'wanderwise.log'}",
        )

    def _style(self):
        s = ttk.Style(self)
        try: s.theme_use("clam")
        except tk.TclError: pass
        s.configure("TFrame", background=BG)
        s.configure("Card.TFrame", background=WHITE)
        s.configure("TLabel", background=BG, foreground=INK, font=("Segoe UI", 10))
        s.configure("Title.TLabel", font=("Segoe UI", 24, "bold"), foreground=NAVY)
        s.configure("Subtitle.TLabel", font=("Segoe UI", 10), foreground=MUTED)
        s.configure("CardTitle.TLabel", background=WHITE, font=("Segoe UI", 11, "bold"), foreground=NAVY)
        s.configure("TButton", font=("Segoe UI", 9, "bold"), padding=(11, 7))
        s.configure("Accent.TButton", background=TEAL, foreground=WHITE)
        s.map("Accent.TButton", background=[("active", "#117474")], foreground=[("disabled", "#DDE7E4")])
        s.configure("Warm.TButton", background="#E7B86A", foreground="#3B2B18")
        s.configure("Treeview", rowheight=31, font=("Segoe UI", 9), background=WHITE, fieldbackground=WHITE, foreground=INK)
        s.configure("Treeview.Heading", font=("Segoe UI", 9, "bold"), background="#E9DDC8", foreground=NAVY, padding=7)
        s.map("Treeview", background=[("selected", "#F1D8C8")], foreground=[("selected", NAVY)])
        s.configure("TNotebook", background=BG, borderwidth=0)
        s.configure("TNotebook.Tab", padding=(15, 10), font=("Segoe UI", 9, "bold"))
        s.map("TNotebook.Tab", background=[("selected", WHITE), ("!selected", "#E7DCC9")], foreground=[("selected", NAVY)])
        s.configure("TEntry", padding=7)
        s.configure("TCombobox", padding=6)

    def clear(self):
        for child in self.winfo_children(): child.destroy()

    def _travel_background(self, parent):
        """Render the full scenic image at the actual frame size, including first launch."""
        self._login_original_image = None
        self._login_bg_label = None
        self._login_resize_job = None
        try:
            from PIL import Image
            path = ASSET_DIR / "vietnam_travel_background.png"
            self._login_original_image = Image.open(path).convert("RGB")
            self._login_bg_label = tk.Label(parent, bd=0, bg="#D8C7A6")
            self._login_bg_label.place(x=0, y=0, relwidth=1, relheight=1)
            parent.bind("<Configure>", self._schedule_login_background_resize, add="+")
            parent.after_idle(self._resize_login_background)
        except Exception:
            parent.configure(bg="#D8C7A6")
            tk.Frame(parent, bg="#D8C7A6").place(x=0, y=0, relwidth=1, relheight=1)

    def _schedule_login_background_resize(self, _event=None):
        """Debounce resize events so Tk does not repeatedly resample the image."""
        if self._login_resize_job is not None:
            try: self.after_cancel(self._login_resize_job)
            except tk.TclError: pass
        self._login_resize_job = self.after(60, self._resize_login_background)

    def _resize_login_background(self):
        self._login_resize_job = None
        if self._login_original_image is None or self._login_bg_label is None:
            return
        try:
            if not self._login_bg_label.winfo_exists(): return
            from PIL import Image, ImageTk, ImageOps
            parent = self._login_bg_label.master
            width, height = parent.winfo_width(), parent.winfo_height()
            if width < 2 or height < 2:
                parent.after(80, self._resize_login_background)
                return
            # ImageOps.pad preserves the entire photograph (no crop) while filling
            # the window with a subtle warm-sand letterbox if aspect ratios differ.
            rendered = ImageOps.pad(self._login_original_image, (width, height),
                                    method=Image.Resampling.LANCZOS,
                                    color="#D8C7A6", centering=(0.5, 0.5))
            self._login_image = ImageTk.PhotoImage(rendered)
            self._login_bg_label.configure(image=self._login_image)
        except (tk.TclError, RuntimeError):
            pass

    def show_login(self):
        self.clear()
        scene = tk.Frame(self, bg="#D8C7A6")
        scene.pack(fill="both", expand=True)
        self._travel_background(scene)
        # Keep the landscape visible; the solid card on the right preserves text contrast.
        panel = tk.Frame(scene, bg=WHITE, padx=38, pady=34, highlightthickness=1, highlightbackground="#D9C6A8")
        panel.place(relx=.69, rely=.5, anchor="center", width=430)
        tk.Label(panel, text="✦  WANDERWISE", bg=WHITE, fg=TEAL, font=("Segoe UI", 12, "bold")).pack(anchor="w")
        tk.Label(panel, text="Your next story\nstarts somewhere new.", bg=WHITE, fg=NAVY, justify="left", font=("Segoe UI", 23, "bold")).pack(anchor="w", pady=(12, 6))
        tk.Label(panel, text="Discover local treasures and build a journey worth remembering.", bg=WHITE, fg=MUTED, wraplength=340, justify="left", font=("Segoe UI", 10)).pack(anchor="w", pady=(0, 24))
        tk.Label(panel, text="USERNAME OR EMAIL", bg=WHITE, fg=INK, font=("Segoe UI", 8, "bold")).pack(anchor="w")
        self.login_name = ttk.Entry(panel)
        self.login_name.pack(fill="x", pady=(5, 14), ipady=3)
        tk.Label(panel, text="PASSWORD", bg=WHITE, fg=INK, font=("Segoe UI", 8, "bold")).pack(anchor="w")
        self.login_password = ttk.Entry(panel, show="•")
        self.login_password.pack(fill="x", pady=(5, 18), ipady=3)
        ttk.Button(panel, text="Sign in", style="Accent.TButton", command=self.do_login).pack(fill="x")
        ttk.Button(panel, text="Create a new account", command=self.show_register).pack(fill="x", pady=(9, 0))
        tk.Label(panel, text="12 sample destinations across Vietnam are ready to explore.", bg=WHITE, fg=MUTED, font=("Segoe UI", 8)).pack(anchor="w", pady=(18, 0))
        self.login_password.bind("<Return>", lambda _e: self.do_login())
        self.login_name.focus_set()

    def show_register(self):
        self.clear()
        scene = tk.Frame(self, bg="#D8C7A6")
        scene.pack(fill="both", expand=True)
        self._travel_background(scene)
        panel = tk.Frame(scene, bg=WHITE, padx=34, pady=28, highlightthickness=1, highlightbackground="#D9C6A8")
        panel.place(relx=.69, rely=.5, anchor="center", width=440)
        tk.Label(panel, text="WANDERWISE · JOIN THE JOURNEY", bg=WHITE, fg=TEAL, font=("Segoe UI", 10, "bold")).pack(anchor="w")
        tk.Label(panel, text="Create your account", bg=WHITE, fg=NAVY, font=("Segoe UI", 21, "bold")).pack(anchor="w", pady=(8, 18))
        self.reg_username = self._field(panel, "Username")
        self.reg_email = self._field(panel, "Email")
        self.reg_password = self._field(panel, "Password (at least 8 characters)", show="•")
        self.reg_confirm = self._field(panel, "Confirm password", show="•")
        ttk.Button(panel, text="Create account", style="Accent.TButton", command=self.do_register).pack(fill="x", pady=(8, 6))
        ttk.Button(panel, text="Back to sign in", command=self.show_login).pack(fill="x")

    def _field(self, parent, label, show=None):
        tk.Label(parent, text=label, bg=WHITE, fg=INK, font=("Segoe UI", 9, "bold")).pack(anchor="w")
        entry = ttk.Entry(parent, show=show)
        entry.pack(fill="x", pady=(4, 10), ipady=2)
        return entry

    def do_register(self):
        username, email = self.reg_username.get().strip(), self.reg_email.get().strip()
        password, confirm = self.reg_password.get(), self.reg_confirm.get()
        if password != confirm:
            messagebox.showerror("Registration", "The passwords do not match."); return
        try:
            register_user(username, email, password)
            messagebox.showinfo("Account created", "Your account was created. Please sign in.")
            self.show_login()
        except ValueError as exc: messagebox.showerror("Registration", str(exc))
        except Exception as exc: messagebox.showerror("Database error", f"Could not create account:\n{exc}")

    def do_login(self):
        user = authenticate(self.login_name.get(), self.login_password.get())
        if not user:
            messagebox.showerror("Sign in", "Incorrect username/email or password."); return
        self.user = user
        self.show_main()

    def logout(self):
        if messagebox.askyesno("Log out", "Are you sure you want to log out?"):
            self.user = None; self.current_route = None; self.route_ids = []; self.show_login()

    def show_main(self):
        self.clear()
        header = tk.Frame(self, bg=NAVY, height=72, highlightthickness=0); header.pack(fill="x"); header.pack_propagate(False)
        tk.Label(header, text="✦  WANDERWISE", bg=NAVY, fg=WHITE, font=("Segoe UI", 18, "bold")).pack(side="left", padx=24)
        tk.Label(header, text="Find your own way", bg=NAVY, fg="#D3E7DD", font=("Segoe UI", 9, "italic")).pack(side="left", padx=10)
        tk.Label(header, text=f"Welcome, {self.user['username']}", bg=NAVY, fg="#F4E6C7", font=("Segoe UI", 10)).pack(side="right", padx=22)
        ttk.Button(header, text="Log out", command=self.logout).pack(side="right", pady=17)
        body = ttk.Frame(self, padding=(18, 13, 18, 16)); body.pack(fill="both", expand=True)
        ttk.Label(body, text="Your travel workspace", style="Title.TLabel").pack(anchor="w")
        ttk.Label(body, text="Collect places, shape a route, and keep every journey in one place.", style="Subtitle.TLabel").pack(anchor="w", pady=(2, 12))
        self.tabs = ttk.Notebook(body); self.tabs.pack(fill="both", expand=True)
        self.dashboard_tab, self.dest_tab, self.planner_tab = (ttk.Frame(self.tabs, padding=16) for _ in range(3))
        self.trips_tab, self.fav_tab, self.settings_tab = (ttk.Frame(self.tabs, padding=16) for _ in range(3))
        for tab, label in [(self.dashboard_tab,"Overview"),(self.dest_tab,"Discover destinations"),(self.planner_tab,"Route planner"),(self.trips_tab,"My itineraries"),(self.fav_tab,"Saved places"),(self.settings_tab,"Preferences")]: self.tabs.add(tab, text=label)
        self.build_dashboard(); self.build_destinations(); self.build_planner(); self.build_trips(); self.build_favorites(); self.build_preferences()

    def _recommend(self, conn, pref, limit=100):
        rows = conn.execute("SELECT * FROM destinations ORDER BY name").fetchall()
        interests = {x.strip().casefold() for x in (pref["interests"] or "").split(",") if x.strip()} if pref else set()
        budget = float(pref["max_budget"]) if pref else 500000
        def score(d):
            match = d["category"].casefold() in interests
            affordable = float(d["estimated_cost"]) <= budget
            return (int(match), int(affordable), -float(d["estimated_cost"]))
        return sorted(rows, key=score, reverse=True)[:limit]

    def build_dashboard(self):
        for child in self.dashboard_tab.winfo_children(): child.destroy()
        with get_connection() as conn:
            counts = [conn.execute("SELECT COUNT(*) FROM destinations").fetchone()[0],
                      conn.execute("SELECT COUNT(*) FROM trips WHERE user_id=?", (self.user["id"],)).fetchone()[0],
                      conn.execute("SELECT COUNT(*) FROM favorites WHERE user_id=?", (self.user["id"],)).fetchone()[0]]
            pref = conn.execute("SELECT * FROM preferences WHERE user_id=?", (self.user["id"],)).fetchone()
            recommended = self._recommend(conn, pref, 3)
        hero = tk.Frame(self.dashboard_tab, bg="#E9E0CC", padx=22, pady=17); hero.pack(fill="x", pady=(0, 14))
        tk.Label(hero, text="A LITTLE INSPIRATION GOES A LONG WAY", bg="#E9E0CC", fg=GREEN, font=("Segoe UI", 9, "bold")).pack(anchor="w")
        tk.Label(hero, text="Make room for the unexpected.", bg="#E9E0CC", fg=NAVY, font=("Segoe UI", 19, "bold")).pack(anchor="w", pady=(4, 2))
        tk.Label(hero, text="Explore culture, nature and craft villages across Vietnam — then turn your favourites into a plan.", bg="#E9E0CC", fg=INK, font=("Segoe UI", 9)).pack(anchor="w")
        cards = tk.Frame(self.dashboard_tab, bg=BG); cards.pack(fill="x")
        card_data = [("DESTINATIONS", counts[0], "Places in your discovery library", "#2F7180", "✦"), ("MY ITINERARIES", counts[1], "Journeys you have planned", "#64845F", "↗"), ("SAVED PLACES", counts[2], "Ideas for your next adventure", "#C17A4D", "♡")]
        for title, value, sub, color, symbol in card_data:
            card = tk.Frame(cards, bg=color, padx=18, pady=15); card.pack(side="left", fill="both", expand=True, padx=(0, 10))
            tk.Label(card, text=symbol, bg=color, fg="#FFFFFF", font=("Segoe UI", 21, "bold")).pack(anchor="e")
            tk.Label(card, text=title, bg=color, fg="#F2F5EA", font=("Segoe UI", 8, "bold")).pack(anchor="w")
            tk.Label(card, text=str(value), bg=color, fg=WHITE, font=("Segoe UI", 25, "bold")).pack(anchor="w", pady=2)
            tk.Label(card, text=sub, bg=color, fg="#F2F5EA", font=("Segoe UI", 8)).pack(anchor="w")
        tk.Label(self.dashboard_tab, text="Picked for your interests", bg=BG, fg=NAVY, font=("Segoe UI", 15, "bold")).pack(anchor="w", pady=(19, 8))
        for idx, d in enumerate(recommended):
            row = tk.Frame(self.dashboard_tab, bg=WHITE, padx=13, pady=10); row.pack(fill="x", pady=3)
            tk.Label(row, text=f"0{idx+1}", bg=WHITE, fg=TEAL, font=("Segoe UI", 12, "bold")).pack(side="left", padx=(0, 12))
            tk.Label(row, text=f"{d['name']}  ·  {d['city']}", bg=WHITE, fg=NAVY, font=("Segoe UI", 10, "bold")).pack(side="left")
            tk.Label(row, text=f"{d['category']}  |  {d['estimated_cost']:,.0f} VND", bg=WHITE, fg=MUTED, font=("Segoe UI", 9)).pack(side="right")
        actions = ttk.Frame(self.dashboard_tab); actions.pack(fill="x", pady=(13, 0))
        ttk.Button(actions, text="Explore destinations", style="Accent.TButton", command=lambda: self.tabs.select(self.dest_tab)).pack(side="left")
        ttk.Button(actions, text="Plan a route", command=lambda: self.tabs.select(self.planner_tab)).pack(side="left", padx=8)
        tk.Label(self.dashboard_tab, text="Planning estimates are approximate straight-line distances, not live road navigation.", bg=BG, fg=MUTED, font=("Segoe UI", 8)).pack(anchor="w", pady=(12, 0))

    def build_destinations(self):
        bar = ttk.Frame(self.dest_tab); bar.pack(fill="x", pady=(0, 8))
        ttk.Label(bar, text="Find a place").pack(side="left")
        self.dest_query = tk.StringVar()
        self.dest_search = ttk.Entry(bar, textvariable=self.dest_query, width=30); self.dest_search.pack(side="left", padx=8)
        self.dest_query.trace_add("write", lambda *_: self.refresh_destinations())
        ttk.Label(bar, text="Category").pack(side="left", padx=(10, 4))
        self.dest_category = ttk.Combobox(bar, width=22, state="readonly", values=["All categories", "Heritage", "Local Crafts", "Nature", "Architecture", "Spiritual Heritage", "Food & Culture", "Community & Culture"])
        self.dest_category.set("All categories"); self.dest_category.pack(side="left")
        self.dest_category.bind("<<ComboboxSelected>>", lambda _e: self.refresh_destinations())
        ttk.Button(bar, text="Clear", command=self.clear_dest_search).pack(side="left", padx=8)
        filters = ttk.Frame(self.dest_tab); filters.pack(fill="x", pady=(0, 9))
        ttk.Label(filters, text="Max cost (VND)").pack(side="left")
        self.dest_budget = ttk.Entry(filters, width=12); self.dest_budget.pack(side="left", padx=(5, 12))
        ttk.Label(filters, text="Max visit (min)").pack(side="left")
        self.dest_time = ttk.Entry(filters, width=10); self.dest_time.pack(side="left", padx=(5, 12))
        self.match_pref = tk.BooleanVar(value=False)
        ttk.Checkbutton(filters, text="Prioritise my preferences", variable=self.match_pref, command=self.refresh_destinations).pack(side="left", padx=(3, 12))
        ttk.Button(filters, text="Apply filters", command=self.refresh_destinations).pack(side="left")
        self.dest_count = ttk.Label(self.dest_tab, text="", style="Subtitle.TLabel"); self.dest_count.pack(anchor="w", pady=(0, 5))
        cols = ("id", "name", "city", "category", "cost", "visit")
        self.dest_tree = ttk.Treeview(self.dest_tab, columns=cols, show="headings", selectmode="extended", height=12)
        for c, label, width in [("id","ID",45),("name","Destination",290),("city","City",145),("category","Category",175),("cost","Entry estimate (VND)",155),("visit","Visit (min)",90)]:
            self.dest_tree.heading(c, text=label); self.dest_tree.column(c, width=width, anchor="w")
        self.dest_tree.pack(fill="both", expand=True)
        self.dest_tree.bind("<Double-1>", lambda _e: self.destination_details())
        actions = ttk.Frame(self.dest_tab); actions.pack(fill="x", pady=(9, 0))
        ttk.Button(actions, text="View details", command=self.destination_details).pack(side="left")
        ttk.Button(actions, text="＋ Add to route", style="Accent.TButton", command=self.add_selected_to_route).pack(side="left", padx=6)
        ttk.Button(actions, text="♡ Save place", command=self.toggle_favorite).pack(side="left")
        ttk.Button(actions, text="Add destination", command=self.add_destination_dialog).pack(side="right")
        ttk.Button(actions, text="Edit selected", command=self.edit_destination_dialog).pack(side="right", padx=6)
        ttk.Button(actions, text="Delete selected", command=self.delete_destination).pack(side="right", padx=6)
        self.refresh_destinations()

    def clear_dest_search(self):
        self.dest_query.set(""); self.dest_category.set("All categories")
        self.dest_budget.delete(0, "end"); self.dest_time.delete(0, "end"); self.match_pref.set(False)
        self.refresh_destinations()

    def refresh_destinations(self):
        if not hasattr(self, "dest_tree"): return
        for item in self.dest_tree.get_children(): self.dest_tree.delete(item)
        keyword = self.dest_query.get().strip().casefold(); category = self.dest_category.get()
        try:
            max_cost = float(self.dest_budget.get()) if self.dest_budget.get().strip() else None
            max_visit = int(self.dest_time.get()) if self.dest_time.get().strip() else None
            if max_cost is not None and max_cost < 0: raise ValueError("Maximum cost cannot be negative.")
            if max_visit is not None and max_visit <= 0: raise ValueError("Maximum visit time must be positive.")
        except ValueError as exc:
            self.dest_count.configure(text=f"Check your filters: {exc}"); return
        with get_connection() as conn:
            rows = conn.execute("SELECT * FROM destinations ORDER BY name").fetchall()
            pref = conn.execute("SELECT * FROM preferences WHERE user_id=?", (self.user["id"],)).fetchone()
        interests = {x.strip().casefold() for x in (pref["interests"] or "").split(",") if x.strip()} if pref else set()
        budget = float(pref["max_budget"]) if pref else 500000
        matches = []
        for d in rows:
            haystack = " ".join(str(d[k] or "") for k in ("name", "city", "region", "category", "description", "cultural_notes")).casefold()
            if category != "All categories" and d["category"].casefold() != category.casefold(): continue
            if keyword and keyword not in haystack: continue
            if max_cost is not None and float(d["estimated_cost"]) > max_cost: continue
            if max_visit is not None and int(d["visit_minutes"]) > max_visit: continue
            matches.append(d)
        if self.match_pref.get():
            matches.sort(key=lambda d: (d["category"].casefold() not in interests, float(d["estimated_cost"]) > budget, d["name"].casefold()))
        for d in matches:
            self.dest_tree.insert("", "end", iid=str(d["id"]), values=(d["id"], d["name"], d["city"], d["category"], f"{d['estimated_cost']:,.0f}", d["visit_minutes"]))
        self.dest_count.configure(text=f"Showing {len(matches)} of {len(rows)} destinations · Search updates as you type")

    def selected_destination(self):
        selected = self.dest_tree.selection() if hasattr(self, "dest_tree") else ()
        if not selected:
            messagebox.showwarning("Select a destination", "Select one or more destinations in the list first."); return None
        with get_connection() as conn:
            return conn.execute("SELECT * FROM destinations WHERE id=?", (int(selected[0]),)).fetchone()

    def destination_details(self):
        d = self.selected_destination()
        if d:
            messagebox.showinfo(d["name"], f"{d['name']}\n{d['city']} · {d['region']}\nCategory: {d['category']}\nEstimated cost: {d['estimated_cost']:,.0f} VND\nVisit time: {d['visit_minutes']} minutes\nOpening hours: {d['opening_hours']}\n\n{d['description']}\n\nLocal notes: {d['cultural_notes']}\n\nAddress: {d['address']}")

    def add_selected_to_route(self):
        selected = self.dest_tree.selection()
        if not selected:
            messagebox.showwarning("Route planner", "Select one or more rows in the destination table first."); return
        added = 0
        for iid in selected:
            did = int(iid)
            if did not in self.route_ids: self.route_ids.append(did); added += 1
        self.current_route = None
        self.refresh_route_list()
        self.tabs.select(self.planner_tab)
        if added: self._set_route_hint(f"Added {added} destination(s). Choose Optimize route to calculate your journey.")
        else: self._set_route_hint("Those destinations are already in this route.")

    def toggle_favorite(self):
        selected = self.dest_tree.selection()
        if not selected:
            messagebox.showwarning("Saved places", "Select a destination first."); return
        changed = 0
        with get_connection() as conn:
            for iid in selected:
                did = int(iid)
                exists = conn.execute("SELECT 1 FROM favorites WHERE user_id=? AND destination_id=?", (self.user["id"], did)).fetchone()
                if exists: conn.execute("DELETE FROM favorites WHERE user_id=? AND destination_id=?", (self.user["id"], did))
                else: conn.execute("INSERT INTO favorites(user_id,destination_id,created_at) VALUES(?,?,?)", (self.user["id"], did, datetime.now().isoformat(timespec="seconds")))
                changed += 1
        self.refresh_favorites(); self.build_dashboard()
        messagebox.showinfo("Saved places", f"Updated saved status for {changed} destination(s). Open Saved places to view your list.")

    def destination_form(self, existing=None):
        win = tk.Toplevel(self); win.title("Edit destination" if existing else "Add destination"); win.geometry("540x650"); win.transient(self); win.grab_set()
        frm = ttk.Frame(win, padding=18); frm.pack(fill="both", expand=True)
        fields = [("Name","name"),("City","city"),("Region","region"),("Category","category"),("Address","address"),("Description","description"),("Local / cultural notes","cultural_notes"),("Estimated cost (VND)","estimated_cost"),("Visit duration (minutes)","visit_minutes"),("Latitude","latitude"),("Longitude","longitude"),("Opening hours","opening_hours")]
        entries = {}
        for label, key in fields:
            ttk.Label(frm, text=label).pack(anchor="w", pady=(4,1)); ent = ttk.Entry(frm); ent.pack(fill="x")
            if existing: ent.insert(0, str(existing[key] or ""))
            entries[key] = ent
        def save():
            try:
                v = {k:e.get().strip() for k,e in entries.items()}
                if any(not v[k] for k in ("name","city","category","description")): raise ValueError("Name, city, category and description are required.")
                cost, visit, lat, lon = float(v["estimated_cost"] or 0), int(v["visit_minutes"] or 60), float(v["latitude"]), float(v["longitude"])
                if cost < 0 or visit <= 0 or not -90 <= lat <= 90 or not -180 <= lon <= 180: raise ValueError("Check cost, visit duration and coordinate ranges.")
                params = (v["name"],v["city"],v["region"] or "Vietnam",v["category"],v["description"],v["cultural_notes"],v["address"],cost,visit,lat,lon,v["opening_hours"] or "08:00 - 17:00")
                with get_connection() as conn:
                    if existing: conn.execute("UPDATE destinations SET name=?,city=?,region=?,category=?,description=?,cultural_notes=?,address=?,estimated_cost=?,visit_minutes=?,latitude=?,longitude=?,opening_hours=? WHERE id=?", params+(existing["id"],))
                    else: conn.execute("INSERT INTO destinations(name,city,region,category,description,cultural_notes,address,estimated_cost,visit_minutes,latitude,longitude,opening_hours,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)", params+(datetime.now().isoformat(timespec="seconds"),))
                win.destroy(); self.refresh_destinations(); messagebox.showinfo("Destinations", "Destination saved successfully.")
            except ValueError as exc: messagebox.showerror("Invalid destination", str(exc), parent=win)
            except Exception as exc: messagebox.showerror("Database error", str(exc), parent=win)
        ttk.Button(frm, text="Save destination", style="Accent.TButton", command=save).pack(fill="x", pady=14)
    def add_destination_dialog(self): self.destination_form()
    def edit_destination_dialog(self):
        d = self.selected_destination()
        if d: self.destination_form(d)
    def delete_destination(self):
        d = self.selected_destination()
        if not d: return
        if not messagebox.askyesno("Delete destination", f"Delete {d['name']}? A destination used by a saved itinerary cannot be deleted."): return
        try:
            with get_connection() as conn: conn.execute("DELETE FROM destinations WHERE id=?", (d["id"],))
            self.route_ids = [x for x in self.route_ids if x != d["id"]]
            self.refresh_destinations(); self.refresh_favorites(); self.build_dashboard()
        except Exception as exc: messagebox.showerror("Cannot delete", f"This destination may be used in a saved itinerary.\n{exc}")

    def build_planner(self):
        self.route_ids = []
        top = ttk.Frame(self.planner_tab); top.pack(fill="x")
        ttk.Label(top, text="Trip title").pack(side="left")
        self.trip_title = ttk.Entry(top, width=27); self.trip_title.insert(0, "My Vietnam discovery trip"); self.trip_title.pack(side="left", padx=7)
        ttk.Label(top, text="Travel date").pack(side="left", padx=(10,4))
        self.trip_date_var = tk.StringVar(value=date.today().isoformat())
        self.trip_date = ttk.Entry(top, textvariable=self.trip_date_var, width=13, state="readonly"); self.trip_date.pack(side="left")
        ttk.Button(top, text="▣", width=3, command=self.open_calendar).pack(side="left", padx=(3, 10))
        ttk.Label(top, text="Transport").pack(side="left", padx=(4,4))
        self.transport = ttk.Combobox(top, state="readonly", width=12, values=["Walking","Cycling","Driving"])
        with get_connection() as conn:
            saved_pref = conn.execute("SELECT preferred_transport FROM preferences WHERE user_id=?", (self.user["id"],)).fetchone()
        self.transport.set(saved_pref["preferred_transport"] if saved_pref else "Walking"); self.transport.pack(side="left")
        mid = ttk.Frame(self.planner_tab); mid.pack(fill="both", expand=True, pady=13)
        left = ttk.Frame(mid, style="Card.TFrame", padding=12); left.pack(side="left", fill="both", expand=True, padx=(0,10))
        ttk.Label(left, text="YOUR STOPS", style="CardTitle.TLabel").pack(anchor="w")
        self.route_list = tk.Listbox(left, selectmode="extended", height=14, font=("Segoe UI",10), relief="flat", highlightthickness=1, highlightbackground="#D7E1E8", activestyle="none", selectbackground="#D4EAE3", selectforeground=NAVY)
        self.route_list.pack(fill="both", expand=True, pady=8)
        controls = ttk.Frame(left, style="Card.TFrame"); controls.pack(fill="x")
        ttk.Button(controls, text="Remove selected", command=self.remove_route_stops).pack(side="left")
        ttk.Button(controls, text="Clear route", command=self.clear_route).pack(side="left", padx=6)
        right = ttk.Frame(mid, style="Card.TFrame", padding=14); right.pack(side="left", fill="both", expand=True)
        ttk.Label(right, text="JOURNEY SUMMARY", style="CardTitle.TLabel").pack(anchor="w")
        self.route_summary = tk.Text(right, height=14, wrap="word", font=("Segoe UI",10), relief="flat", bg="#F7F1E5", fg=INK, padx=12, pady=12, state="disabled")
        self.route_summary.pack(fill="both", expand=True, pady=8)
        self.route_hint = ttk.Label(self.planner_tab, text="Step 1: add destinations from Discover destinations. Step 2: optimize your route.", style="Subtitle.TLabel"); self.route_hint.pack(anchor="w", pady=(0,7))
        bottom = ttk.Frame(self.planner_tab); bottom.pack(fill="x")
        ttk.Button(bottom, text="Optimize route", style="Accent.TButton", command=self.calculate_route).pack(side="left")
        ttk.Button(bottom, text="Save itinerary", command=self.save_trip).pack(side="left", padx=7)
        ttk.Button(bottom, text="Open interactive map", command=self.open_route_map).pack(side="left")
        self._write_route_summary("Your route will appear here. Add at least two destinations to get started.")
        self.refresh_route_list()

    def _write_route_summary(self, text):
        self.route_summary.configure(state="normal"); self.route_summary.delete("1.0", "end"); self.route_summary.insert("end", text); self.route_summary.configure(state="disabled")
    def _set_route_hint(self, text):
        if hasattr(self, "route_hint"): self.route_hint.configure(text=text)

    def refresh_route_list(self):
        if not hasattr(self, "route_list"): return
        self.route_list.delete(0, "end")
        if not self.route_ids: self.route_list.insert("end", "No stops added yet — discover a place to begin."); return
        with get_connection() as conn:
            for i, did in enumerate(self.route_ids, 1):
                d = conn.execute("SELECT name,city FROM destinations WHERE id=?", (did,)).fetchone()
                if d: self.route_list.insert("end", f"{i}. {d['name']} — {d['city']}")

    def remove_route_stops(self):
        selected = list(self.route_list.curselection())
        if not selected or (len(self.route_ids) == 0): return
        for i in reversed(selected):
            if i < len(self.route_ids): self.route_ids.pop(i)
        self.current_route = None; self.refresh_route_list(); self._write_route_summary("Stops changed. Optimize the route again to refresh the summary.")
    def clear_route(self):
        self.route_ids = []; self.current_route = None; self.refresh_route_list(); self._write_route_summary("Your route is empty. Add destinations from Discover destinations.")

    def calculate_route(self):
        if len(self.route_ids) < 2:
            messagebox.showwarning("Route planner", "Add at least two destinations. Go to Discover destinations, select rows, and click + Add to route."); return
        with get_connection() as conn:
            marks = ",".join("?" for _ in self.route_ids)
            rows = conn.execute(f"SELECT * FROM destinations WHERE id IN ({marks})", self.route_ids).fetchall()
        by_id = {r["id"]: r for r in rows}; selected = [by_id[i] for i in self.route_ids if i in by_id]
        if len(selected) < 2:
            messagebox.showerror("Route planner", "Some selected destinations are no longer available. Clear the route and add them again."); return
        result = optimize_route(selected, self.transport.get())
        self.current_route = result; self.route_ids = [d["id"] for d in result["stops"]]; self.refresh_route_list()
        lines = [f"✦  OPTIMIZED JOURNEY  ·  {result['transport']}", "─" * 43, ""]
        for i, d in enumerate(result["stops"], 1):
            lines.append(f"STOP {i}  ·  {d['name']}"); lines.append(f"          {d['city']}  |  Visit {d['visit_minutes']} min")
            if i <= len(result["legs"]):
                leg = result["legs"][i-1]; lines.append(f"          ↓ {leg['distance_km']:.2f} km  ·  approx. {leg['minutes']} min travel")
            lines.append("")
        lines += ["─" * 43, f"TOTAL DISTANCE       {result['distance_km']:.2f} km", f"TRAVEL TIME          {result['travel_minutes']} min", f"VISIT TIME           {result['visit_minutes']} min", f"TOTAL PLANNED TIME   {result['total_minutes']} min", "", "Method: nearest-neighbour + 2-opt improvement.", "Estimates use straight-line distance and average speeds, not live road directions."]
        self._write_route_summary("\n".join(lines)); self._set_route_hint(f"Route calculated with {len(result['stops'])} stops. You can now save it as an itinerary or open the map.")

    def open_calendar(self):
        try: current = datetime.strptime(self.trip_date_var.get(), "%Y-%m-%d").date()
        except ValueError: current = date.today()
        self.cal_year, self.cal_month = current.year, current.month
        win = tk.Toplevel(self); win.title("Choose travel date"); win.resizable(False, False); win.transient(self); win.grab_set()
        self.calendar_window = win
        head = tk.Frame(win, bg=NAVY, padx=10, pady=9); head.pack(fill="x")
        ttk.Button(head, text="‹", width=3, command=lambda: self._draw_calendar(-1)).pack(side="left")
        self.calendar_title = tk.Label(head, text="", bg=NAVY, fg=WHITE, font=("Segoe UI",11,"bold")); self.calendar_title.pack(side="left", expand=True)
        ttk.Button(head, text="›", width=3, command=lambda: self._draw_calendar(1)).pack(side="right")
        self.calendar_grid = tk.Frame(win, bg=WHITE, padx=10, pady=10); self.calendar_grid.pack()
        self._draw_calendar(0)

    def _draw_calendar(self, shift):
        if shift:
            self.cal_month += shift
            if self.cal_month < 1: self.cal_month = 12; self.cal_year -= 1
            if self.cal_month > 12: self.cal_month = 1; self.cal_year += 1
        for w in self.calendar_grid.winfo_children(): w.destroy()
        self.calendar_title.configure(text=f"{calendar.month_name[self.cal_month]} {self.cal_year}")
        for c, day in enumerate(("Mo","Tu","We","Th","Fr","Sa","Su")):
            tk.Label(self.calendar_grid, text=day, bg=WHITE, fg=MUTED, width=5, font=("Segoe UI",8,"bold")).grid(row=0,column=c,pady=(0,5))
        month_grid = calendar.monthcalendar(self.cal_year, self.cal_month)
        for r, week in enumerate(month_grid, 1):
            for c, number in enumerate(week):
                if number:
                    chosen = date(self.cal_year,self.cal_month,number)
                    is_past = chosen < date.today()
                    b = tk.Button(self.calendar_grid, text=str(number), width=4, relief="flat", bg="#E8F2EB" if chosen.isoformat()==self.trip_date_var.get() else WHITE, fg="#AAB4B0" if is_past else NAVY, state="disabled" if is_past else "normal", command=lambda d=chosen: self._choose_date(d))
                    b.grid(row=r,column=c,padx=2,pady=2)
        ttk.Button(self.calendar_grid, text="Today", command=lambda: self._choose_date(date.today())).grid(row=1,column=7,padx=(8,0))

    def _choose_date(self, chosen):
        self.trip_date_var.set(chosen.isoformat()); self.calendar_window.destroy()

    def save_trip(self):
        if not self.current_route: self.calculate_route()
        if not self.current_route: return
        title = self.trip_title.get().strip()
        if not title: messagebox.showerror("Trip title", "Please enter a trip title."); return
        try: travel_date = datetime.strptime(self.trip_date_var.get().strip(), "%Y-%m-%d").date().isoformat()
        except ValueError: messagebox.showerror("Travel date", "Choose a valid date using the calendar."); return
        r = self.current_route
        try:
            with get_connection() as conn:
                cur = conn.execute("INSERT INTO trips(user_id,title,travel_date,transport,total_distance_km,total_minutes,created_at) VALUES(?,?,?,?,?,?,?)", (self.user["id"],title,travel_date,r["transport"],r["distance_km"],r["total_minutes"],datetime.now().isoformat(timespec="seconds")))
                trip_id = cur.lastrowid
                for idx, d in enumerate(r["stops"]):
                    leg = r["legs"][idx-1] if idx > 0 else {"distance_km":0,"minutes":0}
                    conn.execute("INSERT INTO trip_stops(trip_id,destination_id,stop_order,leg_distance_km,leg_minutes) VALUES(?,?,?,?,?)", (trip_id,d["id"],idx+1,leg["distance_km"],leg["minutes"]))
            self.refresh_trips(); self.build_dashboard(); self.tabs.select(self.trips_tab)
            messagebox.showinfo("Itinerary saved", f"'{title}' was saved successfully. Select it in My itineraries to view, export or delete it.")
        except Exception as exc: messagebox.showerror("Save failed", str(exc))

    def open_route_map(self):
        if not self.current_route: self.calculate_route()
        if not self.current_route: return
        try:
            import folium
            from folium.plugins import PolyLineTextPath
            from branca.element import Element
            from routing import haversine, estimate_minutes

            stops = self.current_route["stops"]
            transport = self.current_route.get("transport", self.transport.get())
            center = [sum(float(x["latitude"]) for x in stops)/len(stops),
                      sum(float(x["longitude"]) for x in stops)/len(stops)]
            # OpenStreetMap tiles are free to use without a CARTO API key.
            m = folium.Map(location=center, zoom_start=6, tiles="OpenStreetMap",
                           control_scale=True, prefer_canvas=True)

            points = []
            leg_rows = []
            total_distance = 0.0
            total_minutes = 0
            for i, d in enumerate(stops, 1):
                lat, lon = float(d["latitude"]), float(d["longitude"])
                point = [lat, lon]
                points.append(point)
                google_url = f"https://www.google.com/maps/search/?api=1&query={lat:.6f}%2C{lon:.6f}"
                leg_html = ""
                if i > 1:
                    leg_distance = haversine(stops[i-2], d)
                    leg_minutes = estimate_minutes(leg_distance, transport)
                    total_distance += leg_distance
                    total_minutes += leg_minutes
                    leg_rows.append((i-1, stops[i-2]["name"], d["name"], leg_distance, leg_minutes))
                    leg_html = (f"<br><b>From previous stop:</b> {leg_distance:.2f} km"
                                f"<br><b>Estimated {transport.lower()} time:</b> {leg_minutes} min")
                popup_html = (f"<div style='min-width:210px'><b>{i}. {d['name']}</b><br>{d['city']}"
                              f"{leg_html}<br><small>Coordinates: {lat:.6f}, {lon:.6f}</small><br>"
                              f"<a href='{google_url}' target='_blank'>Open this pin in Google Maps</a></div>")
                folium.Marker(point, popup=folium.Popup(popup_html, max_width=300),
                              tooltip=f"Stop {i}: {d['name']}",
                              icon=folium.Icon(color="green" if i == 1 else "orange", icon="map-marker")).add_to(m)

            if len(points) > 1:
                route_line = folium.PolyLine(points, color="#C46E45", weight=5, opacity=.9,
                                             tooltip="Approximate straight-line route").add_to(m)
                # Add a permanent distance label at the midpoint of each leg.
                for index, (a, b) in enumerate(zip(points, points[1:])):
                    midpoint = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]
                    distance = leg_rows[index][3]
                    label = ("<div style=\'background:#fffdf7;border:1px solid #c46e45;"
                             "border-radius:12px;padding:3px 7px;font:bold 12px Segoe UI;"
                             "color:#24513f;white-space:nowrap;box-shadow:0 1px 4px #8888;\'>"
                             f"{distance:.1f} km</div>")
                    folium.Marker(midpoint, icon=folium.DivIcon(html=label,
                        icon_size=(78, 24), icon_anchor=(39, 12))).add_to(m)
                if len(points) > 1:
                    m.fit_bounds(points, padding=(45, 45))

            # Fixed route-distance panel so users can compare every consecutive leg.
            rows_html = "".join(
                f"<tr><td style='padding:5px 8px;border-bottom:1px solid #eee'>{idx}. {a} → {b}</td>"
                f"<td style='padding:5px 8px;border-bottom:1px solid #eee;text-align:right;white-space:nowrap'>"
                f"<b>{dist:.2f} km</b><br><small>~{mins} min</small></td></tr>"
                for idx, a, b, dist, mins in leg_rows
            )
            panel = f"""
            <div style='position:fixed;left:58px;top:18px;z-index:9999;max-width:390px;
                        max-height:55vh;overflow:auto;background:#fffdf7;border:1px solid #d9c9ae;
                        border-radius:12px;padding:12px 14px;box-shadow:0 2px 12px #0003;
                        font:13px Segoe UI,Arial;color:#263b32'>
              <div style='font-size:16px;font-weight:700;color:#24513f;margin-bottom:7px'>Journey distances</div>
              <table style='border-collapse:collapse;width:100%'>{rows_html}</table>
              <div style='margin-top:9px;padding-top:8px;border-top:2px solid #c46e45'>
                <b>Total: {total_distance:.2f} km</b> · Approx. {total_minutes} min ({transport})
              </div>
              <div style='font-size:11px;color:#68756d;margin-top:6px'>Straight-line geographic estimates, not road distances or live navigation.</div>
            </div>"""
            m.get_root().html.add_child(Element(panel))

            path = EXPORT_DIR / f"route_map_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
            m.save(str(path))
            webbrowser.open(path.as_uri())
        except ImportError: messagebox.showerror("Map dependency", "Install Folium with: python -m pip install folium")
        except Exception as exc: messagebox.showerror("Map error", str(exc))

    def build_trips(self):
        top = ttk.Frame(self.trips_tab); top.pack(fill="x")
        ttk.Label(top, text="Your saved journeys", font=("Segoe UI",15,"bold"), foreground=NAVY).pack(side="left")
        ttk.Label(top, text="Select a journey to view its stops, export a report, or remove it.", style="Subtitle.TLabel").pack(side="left", padx=12)
        ttk.Button(top, text="Refresh", command=self.refresh_trips).pack(side="right")
        cols = ("id","title","date","transport","distance","duration","created")
        self.trip_tree = ttk.Treeview(self.trips_tab, columns=cols, show="headings", height=13)
        for c,t,w in [("id","ID",45),("title","Trip title",240),("date","Travel date",110),("transport","Transport",90),("distance","Distance (km)",110),("duration","Total (min)",100),("created","Created",150)]: self.trip_tree.heading(c,text=t); self.trip_tree.column(c,width=w)
        self.trip_tree.pack(fill="both",expand=True,pady=10)
        self.trip_tree.bind("<Double-1>", lambda _e: self.view_trip())
        bar = ttk.Frame(self.trips_tab); bar.pack(fill="x")
        ttk.Button(bar,text="View itinerary",style="Accent.TButton",command=self.view_trip).pack(side="left")
        ttk.Button(bar,text="Export PDF",command=lambda:self.export_selected("pdf")).pack(side="left",padx=6)
        ttk.Button(bar,text="Export CSV",command=lambda:self.export_selected("csv")).pack(side="left")
        ttk.Button(bar,text="Export JSON",command=lambda:self.export_selected("json")).pack(side="left",padx=6)
        ttk.Button(bar,text="Delete itinerary",command=self.delete_trip).pack(side="right")
        self.refresh_trips()

    def refresh_trips(self):
        if not hasattr(self,"trip_tree"): return
        for x in self.trip_tree.get_children(): self.trip_tree.delete(x)
        with get_connection() as conn: rows = conn.execute("SELECT * FROM trips WHERE user_id=? ORDER BY id DESC",(self.user["id"],)).fetchall()
        for r in rows: self.trip_tree.insert("","end",iid=str(r["id"]),values=(r["id"],r["title"],r["travel_date"],r["transport"],f"{r['total_distance_km']:.2f}",r["total_minutes"],r["created_at"][:16]))

    def selected_trip_data(self):
        sel = self.trip_tree.selection()
        if not sel: messagebox.showwarning("Select itinerary","Select a saved itinerary first."); return None,None
        with get_connection() as conn:
            trip = conn.execute("SELECT * FROM trips WHERE id=? AND user_id=?",(int(sel[0]),self.user["id"])).fetchone()
            stops = conn.execute("SELECT ts.stop_order,ts.leg_distance_km,ts.leg_minutes,d.* FROM trip_stops ts JOIN destinations d ON d.id=ts.destination_id WHERE ts.trip_id=? ORDER BY ts.stop_order",(int(sel[0]),)).fetchall()
        return trip,stops

    def view_trip(self):
        trip, stops = self.selected_trip_data()
        if not trip: return
        lines = [f"{trip['title']}", f"{trip['travel_date']} · {trip['transport']}", ""]
        for s in stops: lines.append(f"{s['stop_order']}. {s['name']} — {s['city']}\n   Leg: {s['leg_distance_km']:.2f} km / {s['leg_minutes']} min · Visit {s['visit_minutes']} min")
        lines += ["",f"Total distance: {trip['total_distance_km']:.2f} km",f"Total planned time: {trip['total_minutes']} min"]
        messagebox.showinfo("Saved itinerary", "\n".join(lines))

    def export_selected(self, kind):
        trip, stops = self.selected_trip_data()
        if not trip: return
        try:
            path = {"pdf":export_pdf,"csv":export_csv,"json":export_json}[kind](trip,stops)
            messagebox.showinfo("Export complete",f"File created:\n{path}")
        except Exception as exc: messagebox.showerror("Export failed",str(exc))

    def delete_trip(self):
        trip,_ = self.selected_trip_data()
        if not trip: return
        if messagebox.askyesno("Delete itinerary",f"Permanently delete '{trip['title']}'?"):
            with get_connection() as conn: conn.execute("DELETE FROM trips WHERE id=? AND user_id=?",(trip["id"],self.user["id"]))
            self.refresh_trips(); self.build_dashboard()

    def build_favorites(self):
        head = ttk.Frame(self.fav_tab); head.pack(fill="x")
        ttk.Label(head,text="Your saved places",font=("Segoe UI",15,"bold"),foreground=NAVY).pack(side="left")
        ttk.Label(head,text="Save a place from Discover destinations to keep it here.",style="Subtitle.TLabel").pack(side="left",padx=12)
        cols = ("id","name","city","category","cost")
        self.fav_tree = ttk.Treeview(self.fav_tab,columns=cols,show="headings",height=13)
        for c,t,w in [("id","ID",50),("name","Destination",300),("city","City",160),("category","Category",190),("cost","Est. cost (VND)",140)]: self.fav_tree.heading(c,text=t); self.fav_tree.column(c,width=w)
        self.fav_tree.pack(fill="both",expand=True,pady=10)
        self.fav_tree.bind("<Double-1>",lambda _e:self.favorite_details())
        bar = ttk.Frame(self.fav_tab); bar.pack(fill="x")
        ttk.Button(bar,text="View details",command=self.favorite_details).pack(side="left")
        ttk.Button(bar,text="Add to route",style="Accent.TButton",command=self.favorite_add_route).pack(side="left",padx=6)
        ttk.Button(bar,text="Remove from saved places",command=self.remove_favorite).pack(side="right")
        self.refresh_favorites()

    def refresh_favorites(self):
        if not hasattr(self,"fav_tree"): return
        for x in self.fav_tree.get_children(): self.fav_tree.delete(x)
        with get_connection() as conn:
            rows = conn.execute("SELECT d.* FROM favorites f JOIN destinations d ON d.id=f.destination_id WHERE f.user_id=?",(self.user["id"],)).fetchall()
            pref = conn.execute("SELECT interests,max_budget FROM preferences WHERE user_id=?",(self.user["id"],)).fetchone()
        interests = {x.strip().casefold() for x in (pref["interests"] or "").split(",") if x.strip()} if pref else set()
        budget = float(pref["max_budget"]) if pref else 500000
        rows = sorted(rows, key=lambda d: (d["category"].casefold() not in interests, float(d["estimated_cost"]) > budget, d["name"].casefold()))
        for d in rows: self.fav_tree.insert("","end",iid=str(d["id"]),values=(d["id"],d["name"],d["city"],d["category"],f"{d['estimated_cost']:,.0f}"))
        if not rows: self.fav_tree.insert("","end",iid="empty",values=("","No saved places yet","","",""))

    def _selected_favorite(self):
        sel = self.fav_tree.selection()
        if not sel or sel[0] == "empty": messagebox.showwarning("Saved places","Select a saved destination first."); return None
        with get_connection() as conn: return conn.execute("SELECT * FROM destinations WHERE id=?",(int(sel[0]),)).fetchone()
    def favorite_details(self):
        d = self._selected_favorite()
        if d: messagebox.showinfo(d["name"],f"{d['name']}\n{d['city']} · {d['category']}\n\n{d['description']}\n\n{d['cultural_notes']}")
    def favorite_add_route(self):
        d = self._selected_favorite()
        if not d: return
        if d["id"] not in self.route_ids: self.route_ids.append(d["id"])
        self.current_route = None; self.refresh_route_list(); self.tabs.select(self.planner_tab)
        self._set_route_hint(f"Added {d['name']} from Saved places. Add another stop and optimize the route.")
    def remove_favorite(self):
        d = self._selected_favorite()
        if not d: return
        with get_connection() as conn: conn.execute("DELETE FROM favorites WHERE user_id=? AND destination_id=?",(self.user["id"],d["id"]))
        self.refresh_favorites(); self.build_dashboard()

    def build_preferences(self):
        for child in self.settings_tab.winfo_children(): child.destroy()
        with get_connection() as conn: pref = conn.execute("SELECT * FROM preferences WHERE user_id=?",(self.user["id"],)).fetchone()
        interests = {x.strip() for x in (pref["interests"] or "").split(",") if x.strip()} if pref else {"Heritage","Local Crafts","Nature"}
        shell = tk.Frame(self.settings_tab,bg="#E9E0CC",padx=20,pady=18); shell.pack(fill="x")
        tk.Label(shell,text="TRAVEL STYLE",bg="#E9E0CC",fg=GREEN,font=("Segoe UI",9,"bold")).pack(anchor="w")
        tk.Label(shell,text="Shape recommendations around what you love.",bg="#E9E0CC",fg=NAVY,font=("Segoe UI",17,"bold")).pack(anchor="w",pady=(4,12))
        self.pref_vars = {}
        category_list = ["Heritage","Local Crafts","Nature","Architecture","Spiritual Heritage","Food & Culture","Community & Culture"]
        tk.Label(shell,text="Your interests",bg="#E9E0CC",fg=INK,font=("Segoe UI",9,"bold")).pack(anchor="w")
        choices = tk.Frame(shell,bg="#E9E0CC"); choices.pack(fill="x",pady=(5,12))
        for i, category in enumerate(category_list):
            var = tk.BooleanVar(value=category in interests); self.pref_vars[category] = var
            ttk.Checkbutton(choices,text=category,variable=var).grid(row=i//4,column=i%4,sticky="w",padx=(0,18),pady=4)
        budget_row = tk.Frame(shell,bg="#E9E0CC"); budget_row.pack(fill="x",pady=(0,10))
        tk.Label(budget_row,text="Maximum entry budget (VND)",bg="#E9E0CC",fg=INK,font=("Segoe UI",9,"bold")).pack(side="left")
        self.pref_budget = ttk.Entry(budget_row,width=18); self.pref_budget.insert(0,str(pref["max_budget"] if pref else 500000)); self.pref_budget.pack(side="left",padx=12)
        tk.Label(budget_row,text="Preferred transport",bg="#E9E0CC",fg=INK,font=("Segoe UI",9,"bold")).pack(side="left",padx=(24,6))
        self.pref_transport = ttk.Combobox(budget_row,state="readonly",values=["Walking","Cycling","Driving"],width=15); self.pref_transport.set(pref["preferred_transport"] if pref else "Walking"); self.pref_transport.pack(side="left")
        ttk.Button(shell,text="Save my travel style",style="Accent.TButton",command=self.save_preferences).pack(anchor="w",pady=(5,0))
        info = tk.Frame(self.settings_tab,bg=WHITE,padx=16,pady=13); info.pack(fill="x",pady=14)
        tk.Label(info,text="HOW YOUR PREFERENCES ARE USED",bg=WHITE,fg=TEAL,font=("Segoe UI",9,"bold")).pack(anchor="w")
        tk.Label(info,text="• Overview ranks destinations that match your selected interests and budget.\n• Discover destinations can prioritise your preferences with its checkbox.\n• Your preferred transport is automatically selected when you open Route planner.\n• Your settings are saved to your local SQLite account.",bg=WHITE,fg=INK,justify="left",font=("Segoe UI",9)).pack(anchor="w",pady=(6,0))
        tk.Label(self.settings_tab,text=f"Local database: {DB_PATH}\nSigned in as: {self.user['email']}  ·  Passwords are stored as salted PBKDF2-HMAC-SHA256 hashes.",bg=BG,fg=MUTED,justify="left",font=("Segoe UI",8)).pack(anchor="w",pady=4)

    def save_preferences(self):
        try:
            budget = float(self.pref_budget.get())
            if budget < 0: raise ValueError("Budget cannot be negative.")
            interests = ",".join(k for k,v in self.pref_vars.items() if v.get())
            with get_connection() as conn:
                conn.execute("UPDATE preferences SET interests=?,max_budget=?,preferred_transport=? WHERE user_id=?",(interests,budget,self.pref_transport.get(),self.user["id"]))
            messagebox.showinfo("Preferences","Your travel style has been saved and will now influence recommendations.")
            self.transport.set(self.pref_transport.get()); self.build_dashboard(); self.refresh_destinations()
        except ValueError as exc: messagebox.showerror("Invalid preferences",str(exc))


def main():
    """Start WanderWise and record fatal startup errors for packaged users."""
    try:
        logging.info("Starting WanderWise")
        app = TravelApp()
        app.mainloop()
        logging.info("WanderWise closed normally")
    except Exception as exc:
        logging.exception("Fatal application startup/runtime error")
        try:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror(
                "WanderWise could not start",
                "The application could not start successfully.\n\n"
                f"Error: {exc}\n\n"
                f"A diagnostic log was saved to:\n{LOG_DIR / 'wanderwise.log'}",
            )
            root.destroy()
        except Exception:
            pass


if __name__ == "__main__":
    main()
