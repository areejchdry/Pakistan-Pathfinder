import tkinter as tk
from tkinter import ttk, messagebox
import collections, heapq, time, math

try:
    import tkintermapview
    HAS_MAP = True
except ImportError:
    HAS_MAP = False

#  CITY DATA  —  real GPS coordinates  (lat, lon)
CITY_COORDS = {
    # Sindh
    "Karachi"          : (24.8607,  67.0011),
    "Hyderabad"        : (25.3960,  68.3578),
    "Sukkur"           : (27.7052,  68.8574),
    "Larkana"          : (27.5570,  68.2247),
    "Nawabshah"        : (26.2442,  68.4100),
    "Mirpur Khas"      : (25.5270,  69.0137),
    # Balochistan
    "Gwadar"           : (25.1216,  62.3254),
    "Turbat"           : (26.0021,  63.0620),
    "Khuzdar"          : (27.8120,  66.6270),
    "Quetta"           : (30.1798,  66.9750),
    "Zhob"             : (31.3417,  69.4486),
    # Punjab
    "Dera Ghazi Khan"  : (30.0490,  70.6340),
    "Multan"           : (30.1575,  71.5249),
    "Bahawalpur"       : (29.3956,  71.6836),
    "Sahiwal"          : (30.6682,  73.1064),
    "Sargodha"         : (32.0836,  72.6711),
    "Faisalabad"       : (31.4180,  73.0790),
    "Lahore"           : (31.5497,  74.3436),
    "Gujranwala"       : (32.1877,  74.1945),
    "Sialkot"          : (32.4945,  74.5229),
    # KPK
    "Dera Ismail Khan" : (31.8314,  70.9019),
    "Peshawar"         : (34.0151,  71.5249),
    "Mardan"           : (34.1986,  72.0404),
    "Swat"             : (34.7717,  72.3597),
    "Abbottabad"       : (34.1558,  73.2194),
    "Chitral"          : (35.8511,  71.7864),
    # Capital / Rawalpindi
    "Rawalpindi"       : (33.6007,  73.0679),
    "Islamabad"        : (33.7294,  73.0931),
    # AJK / GB
    "Muzaffarabad"     : (34.3700,  73.4710),
    "Gilgit"           : (35.9220,  74.3085),
    "Skardu"           : (35.2971,  75.6332),
}

# Road graph  {city: [(neighbour, km), ...]}
GRAPH = {
    "Karachi"          : [("Hyderabad",163),("Turbat",680),("Gwadar",530)],
    "Hyderabad"        : [("Karachi",163),("Sukkur",290),("Nawabshah",115),("Mirpur Khas",70)],
    "Sukkur"           : [("Hyderabad",290),("Larkana",80),("Multan",380),("Quetta",570),("Nawabshah",180)],
    "Larkana"          : [("Sukkur",80),("Quetta",500),("Khuzdar",380)],
    "Nawabshah"        : [("Hyderabad",115),("Sukkur",180),("Mirpur Khas",90)],
    "Mirpur Khas"      : [("Hyderabad",70),("Nawabshah",90)],
    "Gwadar"           : [("Karachi",530),("Turbat",190)],
    "Turbat"           : [("Karachi",680),("Quetta",400),("Gwadar",190),("Khuzdar",310)],
    "Khuzdar"          : [("Turbat",310),("Larkana",380),("Quetta",200)],
    "Quetta"           : [("Sukkur",570),("Larkana",500),("Turbat",400),("Khuzdar",200),
                          ("Multan",590),("Dera Ghazi Khan",500),("Zhob",340)],
    "Zhob"             : [("Quetta",340),("Dera Ismail Khan",300),("Dera Ghazi Khan",290)],
    "Dera Ghazi Khan"  : [("Multan",190),("Quetta",500),("Dera Ismail Khan",165),("Zhob",290)],
    "Multan"           : [("Sukkur",380),("Bahawalpur",110),("Faisalabad",330),
                          ("Dera Ghazi Khan",190),("Sahiwal",170)],
    "Bahawalpur"       : [("Hyderabad",490),("Multan",110),("Lahore",360),("Sahiwal",200)],
    "Sahiwal"          : [("Multan",170),("Bahawalpur",200),("Faisalabad",150),("Lahore",155)],
    "Sargodha"         : [("Faisalabad",100),("Rawalpindi",180)],
    "Faisalabad"       : [("Lahore",128),("Multan",330),("Rawalpindi",270),
                          ("Sargodha",100),("Sahiwal",150)],
    "Lahore"           : [("Bahawalpur",360),("Faisalabad",128),("Gujranwala",75),("Sahiwal",155)],
    "Gujranwala"       : [("Lahore",75),("Sialkot",70),("Rawalpindi",160)],
    "Sialkot"          : [("Gujranwala",70),("Rawalpindi",150)],
    "Dera Ismail Khan" : [("Dera Ghazi Khan",165),("Peshawar",280),("Zhob",300)],
    "Peshawar"         : [("Rawalpindi",170),("Dera Ismail Khan",280),("Mardan",60),
                          ("Swat",100),("Chitral",320)],
    "Mardan"           : [("Peshawar",60),("Swat",70),("Abbottabad",120)],
    "Swat"             : [("Peshawar",100),("Mardan",70),("Chitral",220)],
    "Abbottabad"       : [("Rawalpindi",100),("Muzaffarabad",100),("Gilgit",240),("Mardan",120)],
    "Chitral"          : [("Peshawar",320),("Swat",220),("Gilgit",320)],
    "Rawalpindi"       : [("Islamabad",14),("Gujranwala",160),("Sialkot",150),
                          ("Faisalabad",270),("Peshawar",170),("Abbottabad",100),("Sargodha",180)],
    "Islamabad"        : [("Rawalpindi",14),("Muzaffarabad",140)],
    "Muzaffarabad"     : [("Islamabad",140),("Abbottabad",100)],
    "Gilgit"           : [("Abbottabad",240),("Skardu",180),("Chitral",320)],
    "Skardu"           : [("Gilgit",180)],
}

CITIES = sorted(GRAPH.keys())

H_KARACHI = {
    "Karachi":0,"Hyderabad":160,"Sukkur":420,"Larkana":460,
    "Nawabshah":250,"Mirpur Khas":200,"Gwadar":510,"Turbat":580,
    "Khuzdar":480,"Quetta":690,"Zhob":820,"Dera Ghazi Khan":760,
    "Multan":760,"Bahawalpur":730,"Sahiwal":870,"Sargodha":1000,
    "Faisalabad":1010,"Lahore":1100,"Gujranwala":1140,"Sialkot":1180,
    "Dera Ismail Khan":1000,"Peshawar":1380,"Mardan":1400,"Swat":1420,
    "Abbottabad":1260,"Chitral":1560,"Rawalpindi":1220,"Islamabad":1230,
    "Muzaffarabad":1310,"Gilgit":1500,"Skardu":1640,
}

# Default Pakistan overview position & zoom
PAK_LAT, PAK_LON, PAK_ZOOM = 30.3753, 69.3451, 6


#  ALGORITHMS

def path_cost(path):
    t = 0
    for i in range(len(path) - 1):
        a, b = path[i], path[i + 1]
        for nb, d in GRAPH[a]:
            if nb == b:
                t += d
                break
    return t

def bfs(s, g):
    t0 = time.perf_counter()
    q = collections.deque([(s, [s])]); vis = {s}; n = 0
    while q:
        c, p = q.popleft(); n += 1
        if c == g: return p, path_cost(p), n, (time.perf_counter()-t0)*1000
        for nb, _ in GRAPH.get(c, []):
            if nb not in vis: vis.add(nb); q.append((nb, p+[nb]))
    return None, 0, n, (time.perf_counter()-t0)*1000

def dfs(s, g):
    t0 = time.perf_counter()
    stk = [(s, [s])]; vis = set(); n = 0
    while stk:
        c, p = stk.pop()
        if c in vis: continue
        vis.add(c); n += 1
        if c == g: return p, path_cost(p), n, (time.perf_counter()-t0)*1000
        for nb, _ in reversed(GRAPH.get(c, [])):
            if nb not in vis: stk.append((nb, p+[nb]))
    return None, 0, n, (time.perf_counter()-t0)*1000

def _dls(s, g, lim):
    stk = [(s, [s], 0)]; vis = set(); n = 0
    while stk:
        c, p, d = stk.pop()
        if c in vis: continue
        vis.add(c); n += 1
        if c == g: return p, n
        if d < lim:
            for nb, _ in reversed(GRAPH.get(c, [])):
                if nb not in vis: stk.append((nb, p+[nb], d+1))
    return None, n

def ids(s, g, mx=60):
    t0 = time.perf_counter(); tot = 0
    for d in range(mx + 1):
        p, n = _dls(s, g, d); tot += n
        if p: return p, path_cost(p), tot, (time.perf_counter()-t0)*1000
    return None, 0, tot, (time.perf_counter()-t0)*1000

def astar(s, g, h):
    t0 = time.perf_counter()
    pq = [(h.get(s, 0), 0, s, [s])]; gc = {s: 0}; n = 0
    while pq:
        f, gv, c, p = heapq.heappop(pq); n += 1
        if c == g: return p, path_cost(p), n, (time.perf_counter()-t0)*1000
        for nb, d in GRAPH.get(c, []):
            ng = gv + d
            if nb not in gc or ng < gc[nb]:
                gc[nb] = ng; heapq.heappush(pq, (ng+h.get(nb,0), ng, nb, p+[nb]))
    return None, 0, n, (time.perf_counter()-t0)*1000

def make_h(goal):
    if goal == "Karachi": return H_KARACHI
    glat, glon = CITY_COORDS.get(goal, (30, 70))
    h = {}
    for c, (lat, lon) in CITY_COORDS.items():
        dlat = math.radians(lat - glat); dlon = math.radians(lon - glon)
        a = (math.sin(dlat/2)**2 +
             math.cos(math.radians(glat))*math.cos(math.radians(lat))*math.sin(dlon/2)**2)
        h[c] = 6371 * 2 * math.asin(math.sqrt(a))
    return h

# ═══════════════════════════════════════════════════════════════
#  COLOURS
# ═══════════════════════════════════════════════════════════════
ALG_HEX = {
    "BFS": "#e53935",
    "DFS": "#8e24aa",
    "IDS": "#fb8c00",
    "A*" : "#1e88e5",
}
PANEL_BG   = "#202124"
CARD_BG    = "#292b2f"
HEAD_COL   = "#1a73e8"
ACCENT     = "#8ab4f8"
TEXT_LIGHT = "#e8eaed"
TEXT_MUTED = "#9aa0a6"

#  APPLICATION
class App(tk.Tk):
    PANEL_W = 330

    def __init__(self):
        super().__init__()
        self.title("Pakistan Pathfinding Solver  —  Real Map")
        self.configure(bg=PANEL_BG)
        self.resizable(True, True)

        self._results     = {}
        self._map_paths   = []
        self._map_markers = []
        # Track the currently drawn path for re-draw after reset
        self._current_path     = None
        self._current_path_alg = None

        self._build_ui()
        self._apply_styles()

        try:    self.state("zoomed")
        except: self.geometry("1440x860")

        self.update_idletasks()
        if HAS_MAP:
            self.map_widget.set_position(PAK_LAT, PAK_LON)
            self.map_widget.set_zoom(PAK_ZOOM)
            self.after(600, self._place_all_markers)

    # ── Layout ──────────────────────────────────────────────────
    def _build_ui(self):
        left = tk.Frame(self, bg="#000000")
        left.pack(side="left", fill="both", expand=True)

        topbar = tk.Frame(left, bg=PANEL_BG, height=44)
        topbar.pack(fill="x")
        topbar.pack_propagate(False)
        self._build_topbar(topbar)

        if HAS_MAP:
            self.map_widget = tkintermapview.TkinterMapView(
                left, corner_radius=0)
            self.map_widget.pack(fill="both", expand=True)
        else:
            tk.Label(left,
                     text="⚠  tkintermapview not installed.\n\n"
                          "Run:  pip install tkintermapview pillow",
                     bg="#1a1a2e", fg="#ff6b6b",
                     font=("Segoe UI", 14, "bold")).pack(expand=True)

        right = tk.Frame(self, bg=PANEL_BG, width=self.PANEL_W)
        right.pack(side="right", fill="y")
        right.pack_propagate(False)
        self._build_panel(right)

    def _build_topbar(self, tb):
        tk.Label(tb, text="  🗺  Pakistan Pathfinding Solver",
                 bg=PANEL_BG, fg=ACCENT,
                 font=("Segoe UI", 11, "bold")).pack(side="left", padx=6)

        # ── Map style switcher ───────────────────────────────────
        style_frame = tk.Frame(tb, bg=PANEL_BG)
        style_frame.pack(side="right", padx=10)
        tk.Label(style_frame, text="Map:", bg=PANEL_BG, fg=TEXT_MUTED,
                 font=("Segoe UI", 8)).pack(side="left")
        self._map_style = tk.StringVar(value="Street")
        for label, val in [("Street", "Street"), ("Satellite", "Satellite")]:
            rb = tk.Radiobutton(
                style_frame, text=label, variable=self._map_style,
                value=val, command=self._switch_map,
                bg=PANEL_BG, fg=TEXT_LIGHT, selectcolor=PANEL_BG,
                activebackground=PANEL_BG, activeforeground=ACCENT,
                font=("Segoe UI", 8, "bold"), cursor="hand2")
            rb.pack(side="left", padx=4)

        # ── Reset View button ─────────────────────────────────
        reset_btn = tk.Button(
            tb,
            text="  Reset View",
            command=self._reset_view,
            bg="#34a853",           # Google green — stands out clearly
            fg="#ffffff",
            activebackground="#2d9248",
            activeforeground="#ffffff",
            font=("Segoe UI", 8, "bold"),
            relief="flat",
            cursor="hand2",
            padx=10, pady=3,
            bd=0,
        )
        reset_btn.pack(side="right", padx=(0, 8))

        tk.Label(tb, text="Scroll = zoom  ·  Drag = pan",
                 bg=PANEL_BG, fg=TEXT_MUTED,
                 font=("Segoe UI", 8, "italic")).pack(side="right", padx=14)

    def _switch_map(self):
        if not HAS_MAP: return
        style = self._map_style.get()
        if style == "Satellite":
            self.map_widget.set_tile_server(
                "https://mt0.google.com/vt/lyrs=s&hl=en&x={x}&y={y}&z={z}&s=Ga",
                max_zoom=22)
        else:
            self.map_widget.set_tile_server(
                "https://a.tile.openstreetmap.org/{z}/{x}/{y}.png")

    # ── Right panel ─────────────────────────────────────────────
    def _hdr(self, p, txt):
        f = tk.Frame(p, bg=HEAD_COL)
        f.pack(fill="x", pady=(10, 2))
        tk.Label(f, text=txt, bg=HEAD_COL, fg="#ffffff",
                 font=("Segoe UI", 9, "bold"), padx=10, pady=5).pack(anchor="w")

    def _build_panel(self, p):
        tc = tk.Frame(p, bg=CARD_BG)
        tc.pack(fill="x")
        tk.Label(tc, text="Pakistan Pathfinding",
                 bg=CARD_BG, fg=ACCENT,
                 font=("Segoe UI", 13, "bold")).pack(pady=(10, 0))
        tk.Label(tc, text="BFS  ·  DFS  ·  IDS  ·  A*",
                 bg=CARD_BG, fg=TEXT_MUTED,
                 font=("Segoe UI", 9)).pack(pady=(0, 8))

        self._hdr(p, "    CONFIGURATION")
        self._sv = self._combo(p, "Start City", "Islamabad")
        self._gv = self._combo(p, "Goal City",  "Karachi")

        self._hdr(p, "    ALGORITHMS")
        btn_data = [
            ("BFS  — Breadth-First Search", ALG_HEX["BFS"],  self._run_bfs),
            ("DFS  — Depth-First Search",   ALG_HEX["DFS"],  self._run_dfs),
            ("IDS  — Iterative Deepening",  ALG_HEX["IDS"],  self._run_ids),
            ("A*   — A-Star   f = g + h",   ALG_HEX["A*"],   self._run_astar),
        ]
        for txt, col, fn in btn_data:
            self._mkbtn(p, txt, col, fn)

        tk.Frame(p, bg="#3c4043", height=1).pack(fill="x", padx=12, pady=4)
        self._mkbtn(p, "  Run ALL 4 Algorithms", "#1a73e8", self._run_all)
        self._mkbtn(p, "  Clear Map",             "#5f6368", self._clear)

        self._hdr(p, "   LIVE METRICS")
        mf = tk.Frame(p, bg=CARD_BG)
        mf.pack(fill="x", padx=10, pady=2)
        self._m_alg  = self._mrow(mf, "Algorithm")
        self._m_n    = self._mrow(mf, "Nodes Explored")
        self._m_cost = self._mrow(mf, "Path Cost (km)")
        self._m_time = self._mrow(mf, "Exec Time (ms)")
        self._m_hops = self._mrow(mf, "Cities in Path")

        self._hdr(p, "   COMPARISON TABLE")
        tf = tk.Frame(p, bg=CARD_BG)
        tf.pack(fill="x", padx=10, pady=2)
        cols = ("Algo", "Nodes", "Cost km", "ms")
        self._tv = ttk.Treeview(tf, columns=cols, show="headings",
                                height=5, selectmode="none",
                                style="Dark.Treeview")
        for c, w in zip(cols, [70, 52, 66, 58]):
            self._tv.heading(c, text=c)
            self._tv.column(c, width=w, anchor="center", stretch=False)
        self._tv.column("Algo", anchor="w")
        sb = ttk.Scrollbar(tf, orient="vertical", command=self._tv.yview)
        self._tv.configure(yscrollcommand=sb.set)
        self._tv.pack(side="left", fill="x", expand=True)
        sb.pack(side="right", fill="y")

        self._hdr(p, "   LEGEND")
        lf = tk.Frame(p, bg=CARD_BG)
        lf.pack(fill="x", padx=10, pady=4)
        for col, lbl in [
            (ALG_HEX["BFS"], "BFS path"),
            (ALG_HEX["DFS"], "DFS path"),
            (ALG_HEX["IDS"], "IDS path"),
            (ALG_HEX["A*"],  "A* path"),
            ("#e53935",      "Start city marker"),
            ("#1e88e5",      "Goal city marker"),
            ("#34a853",      "City node"),
        ]:
            row = tk.Frame(lf, bg=CARD_BG); row.pack(anchor="w", pady=1)
            c2 = tk.Canvas(row, width=22, height=10,
                           bg=CARD_BG, highlightthickness=0)
            c2.create_rectangle(1, 2, 21, 9, fill=col, outline="")
            c2.pack(side="left", padx=(0, 6))
            tk.Label(row, text=lbl, bg=CARD_BG, fg=TEXT_LIGHT,
                     font=("Segoe UI", 8)).pack(side="left")

        self._hdr(p, "  🛣  CURRENT PATH")
        self._path_var = tk.StringVar(value="Select cities and run an algorithm")
        tk.Label(p, textvariable=self._path_var,
                 bg=CARD_BG, fg=ACCENT,
                 font=("Segoe UI", 7), wraplength=self.PANEL_W-20,
                 justify="left", anchor="w").pack(fill="x", padx=10, pady=4)

    def _combo(self, parent, label, default):
        tk.Label(parent, text=label, bg=PANEL_BG, fg=TEXT_MUTED,
                 font=("Segoe UI", 8, "bold"), anchor="w").pack(
                 fill="x", padx=12, pady=(4, 0))
        var = tk.StringVar(value=default)
        cb = ttk.Combobox(parent, textvariable=var, values=CITIES,
                          state="readonly", font=("Segoe UI", 10),
                          style="Dark.TCombobox")
        cb.pack(fill="x", padx=12, pady=(0, 3))
        return var

    def _mkbtn(self, parent, text, color, cmd):
        b = tk.Button(parent, text=text, command=cmd,
                      bg=color, fg="#ffffff",
                      activebackground="#ffffff", activeforeground="#111111",
                      font=("Segoe UI", 9, "bold"), relief="flat",
                      cursor="hand2", padx=12, pady=6, anchor="w", bd=0)
        b.pack(fill="x", padx=12, pady=2)

    def _mrow(self, parent, label):
        row = tk.Frame(parent, bg=CARD_BG); row.pack(fill="x", pady=2)
        tk.Label(row, text=label+":", bg=CARD_BG, fg=TEXT_MUTED,
                 font=("Segoe UI", 8), width=16, anchor="w").pack(side="left")
        var = tk.StringVar(value="—")
        tk.Label(row, textvariable=var, bg=CARD_BG, fg=TEXT_LIGHT,
                 font=("Segoe UI", 9, "bold")).pack(side="left")
        return var

    # ── TTK Styles ───────────────────────────────────────────────
    def _apply_styles(self):
        s = ttk.Style(); s.theme_use("clam")
        s.configure("Dark.TCombobox",
            fieldbackground=CARD_BG, background=CARD_BG,
            foreground=TEXT_LIGHT, selectbackground="#3c4043",
            selectforeground=TEXT_LIGHT,
            bordercolor="#5f6368", arrowcolor=ACCENT)
        s.map("Dark.TCombobox",
            fieldbackground=[("readonly", CARD_BG)],
            foreground=[("readonly", TEXT_LIGHT)],
            selectbackground=[("readonly", "#3c4043")],
            selectforeground=[("readonly", TEXT_LIGHT)])
        s.configure("Dark.Treeview",
            background="#1e2124", foreground=TEXT_LIGHT,
            fieldbackground="#1e2124", rowheight=24,
            font=("Segoe UI", 8), borderwidth=0)
        s.configure("Dark.Treeview.Heading",
            background="#1a73e8", foreground="#ffffff",
            font=("Segoe UI", 8, "bold"), relief="flat", borderwidth=0)
        s.map("Dark.Treeview",
            background=[("selected", "#1a73e8")],
            foreground=[("selected", "#ffffff")])
        s.layout("Dark.Treeview",
            [("Dark.Treeview.treearea", {"sticky": "nswe"})])

    #  MAP OPERATIONS
    def _place_all_markers(self):
        """Put a small green dot marker on every city."""
        if not HAS_MAP: return
        for city, (lat, lon) in CITY_COORDS.items():
            m = self.map_widget.set_marker(
                lat, lon,
                text=city,
                marker_color_circle="#34a853",
                marker_color_outside="#1e4620",
                text_color="#202124",
                font=("Segoe UI", 8, "bold"))
            self._map_markers.append(m)

    def _clear_paths_on_map(self):
        if not HAS_MAP: return
        for p in self._map_paths:
            try: p.delete()
            except: pass
        self._map_paths.clear()

    def _clear_city_markers(self):
        if not HAS_MAP: return
        for m in self._map_markers:
            try: m.delete()
            except: pass
        self._map_markers.clear()

    def _draw_path_on_map(self, path, hex_color):
        if not HAS_MAP or not path: return
        coords = [CITY_COORDS[c] for c in path if c in CITY_COORDS]
        if len(coords) < 2: return
        mp = self.map_widget.set_path(coords, color=hex_color, width=4)
        self._map_paths.append(mp)

    def _highlight_endpoints(self, path):
        if not HAS_MAP or not path: return
        start, goal = path[0], path[-1]
        if start in CITY_COORDS:
            m = self.map_widget.set_marker(
                *CITY_COORDS[start], text=start,
                marker_color_circle="#e53935",
                marker_color_outside="#7f0000",
                text_color="#ffffff",
                font=("Segoe UI", 9, "bold"))
            self._map_markers.append(m)
        if goal in CITY_COORDS:
            m = self.map_widget.set_marker(
                *CITY_COORDS[goal], text=goal,
                marker_color_circle="#1e88e5",
                marker_color_outside="#003366",
                text_color="#ffffff",
                font=("Segoe UI", 9, "bold"))
            self._map_markers.append(m)

    def _fit_map_to_path(self, path):
        if not HAS_MAP or not path: return
        lats = [CITY_COORDS[c][0] for c in path if c in CITY_COORDS]
        lons = [CITY_COORDS[c][1] for c in path if c in CITY_COORDS]
        if not lats: return
        clat = (max(lats) + min(lats)) / 2
        clon = (max(lons) + min(lons)) / 2
        span = max(max(lats)-min(lats), max(lons)-min(lons))
        zoom = max(5, min(10, int(8 - math.log2(span + 0.5))))
        self.map_widget.set_position(clat, clon)
        self.map_widget.set_zoom(zoom)

    # ──  Reset View ────────────────────────────────────────────
    def _reset_view(self):
        """
        Restore the Pakistan-overview zoom and re-draw everything so
        markers that 'disappeared' due to heavy zoom reappear cleanly.
        """
        if not HAS_MAP: return

        # 1. Delete all existing markers & paths from the widget
        self._clear_paths_on_map()
        self._clear_city_markers()

        # 2. Navigate to Pakistan overview
        self.map_widget.set_position(PAK_LAT, PAK_LON)
        self.map_widget.set_zoom(PAK_ZOOM)

        # 3. Re-draw city markers
        self.after(200, self._place_all_markers)

        # 4. Re-draw any active path(s) so they are not lost after reset
        if self._results:
            def _redraw_paths():
                for alg, (path, cost, nodes, ms) in self._results.items():
                    if path:
                        self._draw_path_on_map(path, ALG_HEX[alg])
                # Re-highlight endpoints of the last single-run path
                if self._current_path:
                    self._highlight_endpoints(self._current_path)
            self.after(250, _redraw_paths)


    #  ALGORITHM RUNNERS
    def _pair(self): return self._sv.get(), self._gv.get()

    def _run_bfs(self):
        s, g = self._pair(); self._show(*bfs(s, g), "BFS", s, g)
    def _run_dfs(self):
        s, g = self._pair(); self._show(*dfs(s, g), "DFS", s, g)
    def _run_ids(self):
        s, g = self._pair(); self._show(*ids(s, g), "IDS", s, g)
    def _run_astar(self):
        s, g = self._pair(); self._show(*astar(s, g, make_h(g)), "A*", s, g)

    def _run_all(self):
        s, g = self._pair()
        self._clear_paths_on_map()
        self._clear_city_markers()
        self._results = {}
        self._current_path = None
        for alg, fn in [
            ("BFS",  lambda: bfs(s, g)),
            ("DFS",  lambda: dfs(s, g)),
            ("IDS",  lambda: ids(s, g)),
            ("A*",   lambda: astar(s, g, make_h(g))),
        ]:
            p, c, n, ms = fn(); self._results[alg] = (p, c, n, ms)
            if p: self._draw_path_on_map(p, ALG_HEX[alg])
        self._place_all_markers()
        if "A*" in self._results:
            p, c, n, ms = self._results["A*"]
            self._highlight_endpoints(p)
            self._upd_m("A*", n, c, ms, p)
            self._fit_map_to_path(p)
            self._current_path = p
            self._current_path_alg = "A*"
        self._upd_tbl(); self._print(s, g)

    def _show(self, path, cost, nodes, ms, alg, start, goal):
        self._clear_paths_on_map()
        self._clear_city_markers()
        self._results[alg] = (path, cost, nodes, ms)
        self._current_path = path
        self._current_path_alg = alg
        self._place_all_markers()
        if path:
            self._draw_path_on_map(path, ALG_HEX[alg])
            self._highlight_endpoints(path)
            self._fit_map_to_path(path)
        self._upd_m(alg, nodes, cost, ms, path)
        self._upd_tbl(); self._print(start, goal)

    def _clear(self):
        self._clear_paths_on_map()
        self._clear_city_markers()
        self._results = {}
        self._current_path = None
        self._current_path_alg = None
        self._place_all_markers()
        for v in (self._m_alg, self._m_n, self._m_cost,
                  self._m_time, self._m_hops): v.set("—")
        self._path_var.set("Select cities and run an algorithm")
        self._tv.delete(*self._tv.get_children())

    # ── Metrics & table ─────────────────────────────────────────
    def _upd_m(self, alg, nodes, cost, ms, path):
        self._m_alg.set(alg)
        self._m_n.set(str(nodes))
        self._m_cost.set(f"{cost:,} km" if cost else "No path found")
        self._m_time.set(f"{ms:.4f} ms")
        self._m_hops.set(f"{len(path)} cities" if path else "—")
        self._path_var.set(
            "  →  ".join(path) if path else "No path found")

    def _upd_tbl(self):
        self._tv.delete(*self._tv.get_children())
        for alg in ("BFS", "DFS", "IDS", "A*"):
            if alg in self._results:
                p, c, n, ms = self._results[alg]
                self._tv.insert("", "end", values=(
                    alg, n, f"{c:,}" if c else "—", f"{ms:.3f}"))

    def _print(self, s, g):
        print(f"\n{'═'*58}\n  Route: {s}  →  {g}\n{'─'*58}")
        print(f"  {'Algo':<8}{'Nodes':>7}{'Cost':>10}{'ms':>10}")
        print(f"  {'─'*8}{'─'*7}{'─'*10}{'─'*10}")
        for alg in ("BFS", "DFS", "IDS", "A*"):
            if alg in self._results:
                p, c, n, ms = self._results[alg]
                print(f"  {alg:<8}{n:>7}{str(c)+' km':>10}{ms:>9.3f}")
        print('═'*58)


# ═══════════════════════════════════════════════════════════════
if __name__ == "__main__":
    if not HAS_MAP:
        import subprocess, sys
        print("Installing tkintermapview...")
        subprocess.check_call([sys.executable, "-m", "pip", "install",
                               "tkintermapview", "pillow"])
        import tkintermapview
        HAS_MAP = True
    App().mainloop()