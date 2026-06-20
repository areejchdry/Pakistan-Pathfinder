# 🗺️ Pakistan Pathfinding Solver

An interactive AI pathfinding application built in Python that visualizes and compares four search algorithms across a 31-city map of Pakistan in real time.

---

## 📸 Preview

> Interactive map with live algorithm visualization, metrics panel, and side-by-side comparison table.

---

## 🚀 Features

- **4 Search Algorithms** — BFS, DFS, IDS, and A* (f = g + h)
- **Interactive Map** — Real Pakistan map with 31 cities using `tkintermapview`
- **Live Metrics** — Tracks nodes explored, path cost (km), execution time (ms), and cities in path
- **Algorithm Comparison Table** — Run all 4 algorithms at once and compare results side by side
- **Street & Satellite View** — Toggle between map styles
- **Custom Start & Goal** — Select any two cities from the dropdown

---

## 🧠 Algorithms Implemented

| Algorithm | Type | Optimal? | Complete? |
|-----------|------|----------|-----------|
| BFS | Uninformed | ✅ (unweighted) | ✅ |
| DFS | Uninformed | ❌ | ✅ |
| IDS | Uninformed | ✅ (unweighted) | ✅ |
| A* | Informed (heuristic) | ✅ | ✅ |

> A* uses straight-line distance as the heuristic (h), combined with actual path cost (g), giving f = g + h.

---

## 🏙️ Cities Included (31)

Islamabad, Rawalpindi, Lahore, Karachi, Peshawar, Quetta, Multan, Faisalabad, Sialkot, Gujranwala, Sargodha, Bahawalpur, Sukkur, Larkana, Hyderabad, Nawabshah, Mirpur Khas, Dera Ghazi Khan, Dera Ismail Khan, Zhob, Turbat, Gwadar, Khuzdar, Swat, Abbottabad, Muzaffarabad, Murree, Skardu, Attock, Sahiwal, Kasur

---

## 🛠️ Installation

### Prerequisites
- Python 3.8+
- pip

### Install Dependencies

```bash
pip install tkintermapview
```

### Run the Application

```bash
python AI-Pathfinder.py
```

---

## 📖 How to Use

1. Select a **Start City** from the dropdown
2. Select a **Goal City** from the dropdown
3. Click any single algorithm button to run it individually, or click **Run ALL 4 Algorithms** to compare
4. View the path drawn on the map and check the **Live Metrics** panel on the right
5. Scroll the **Comparison Table** to see all algorithms ranked by nodes, cost, and speed

---

## 📚 Course

**CSC Artificial Intelligence** — University of Engineering and Technology (UET), Lahore

---

## 👤 Author

**Areej Chaudhary** — 2nd Year CS Student, UET Lahore  
📧 chaudharyareej7@gmail.com  
🔗 [GitHub](https://github.com/areejchdry123)