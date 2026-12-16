# ZUST Campus GPS Navigation System

An interactive campus navigation website for Zhejiang Sci-Tech University (Xiaoheshan Campus).

🔗 **Live Demo:** [ZUST Campus GPS](https://zust-gps-ynqug6reykvf6yigxttpfy.streamlit.app/)

## Features
- Interactive campus map with location markers.
- Start and destination selection.
- Graph-based walking route calculation.
- Dijkstra's algorithm for shortest-path finding.
- Visual route display on the campus map.
- Browser-based GPS location support.

## Technologies
- **Python & Streamlit** – Application and user interface.
- **Graph Theory** – Represents campus locations as nodes and walkable paths as edges.
- **Dijkstra's Algorithm** – Calculates shortest walking routes.
- **GeoPandas, Shapely & PyProj** – Geographic data processing and coordinate transformation.
- **NumPy** – Thin Plate Spline (TPS) coordinate mapping.
- **HTML, CSS & JavaScript** – Map visualization, styling and browser interactions.

## Run Locally

```bash
git clone https://github.com/naomijose/ZUST-GPS.git
cd ZUST-GPS
pip install -r requirements.txt
streamlit run app.py
```

## Purpose

This project combines graph theory, GIS, and web development to provide an accessible campus navigation solution for students, staff, and visitors.

**Developed as a student project for Zhejiang Sci-Tech University.**
