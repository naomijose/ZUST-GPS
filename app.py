import html
import math

import base64
from pathlib import Path
import numpy as np

import streamlit as st
import streamlit.components.v1 as components

from campus_data import EDGES, NODES, DESTINATIONS, PATH_GEOMETRIES
from routing_engine import find_shortest_route

ROOT = Path(__file__).resolve().parent
LOGO_PATH = ROOT / "assets" / "zust_logo.png"

st.set_page_config(page_title="ZUST Navigator", page_icon=str(LOGO_PATH), layout="wide")

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=DM+Sans:wght@400;500;600;700;800&display=swap');
:root {
  --bg: #0c1020; --surface: #151b2d; --surface-raised: #1b2339;
  --line: #2b3550; --text: #f2f4ff; --muted: #9da8c5;
  --mint: #8ACBA3; --gold: #ffd166;
}
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
html, body { width:100%; max-width:100%; overflow-x:hidden; }
.stApp { color: var(--text); background: radial-gradient(ellipse at 82% 0%, #202742 0%, #0c1020 48%); }
.block-container { width:100%; max-width:2400px; box-sizing:border-box; padding:6rem clamp(2rem, 3vw, 3rem) 2rem; margin-top: 3rem;}
.brand { display:flex; align-items:center; gap:14px; min-width:0; margin:44px 0 8px; }
.brand > div:last-child { min-width:0; }
.brand-icon { width:48px; height:48px; flex:0 0 48px; display:grid; place-items:center; border-radius:15px;
  overflow:hidden; background:#f7f8f3; box-shadow:5px 5px 0 #567e43; }
.brand-icon img { width:100%; height:100%; object-fit:contain; }
.brand-title { font-size:25px; line-height:1.1; font-weight:800; letter-spacing:-.7px; color:var(--text); }
.brand-sub { margin-top:4px; max-width:100%; color:var(--muted); font:11px 'DM Mono',monospace;
  letter-spacing:1.2px; line-height:1.4; overflow-wrap:anywhere; }
.hero { display:flex; align-items:flex-start; flex-direction:column; gap:12px; margin:22px 0 22px; }
.hero-kicker, .section-kicker { color:var(--mint); font:500 12px 'DM Mono',monospace; letter-spacing:1.8px; text-transform:uppercase; }
.hero h1 { margin:6px 0 5px; font-size:clamp(32px,3.4vw,48px); line-height:1.08; letter-spacing:-1.6px; color:var(--text); }
.hero p { margin:0; max-width:560px; color:var(--muted); font-size:15px; }
.status-chip { flex:none; padding:10px 13px; border:1px solid #3e4c66; border-radius:10px; color:#c6d0e9;
  background:#151b2dcc; font:20px 'DM Mono',monospace; letter-spacing:1px; }
div[data-testid="stVerticalBlockBorderWrapper"] { padding:3px; border:1px solid var(--line); border-radius:18px; background:linear-gradient(145deg,#191f32,#13192a); }
.panel-title { margin:5px 0 17px; color:var(--text); font-size:25px; font-weight:700; letter-spacing:-.4px; }
div[data-testid="stSelectbox"] label { color:#b5bfd8; font:500 22px 'DM Mono',monospace; letter-spacing:1.2px; }
div[data-testid="stSelectbox"] label p { font-size:30px !important; }
div[data-testid="stSelectbox"] [role="group"] { min-height:50px; background:#101628;
  border:1px solid #35405c; border-radius:10px; }
div[data-testid="stSelectbox"] input { min-height:48px; color:var(--text); background:transparent;
  border:0; font-size:16px; }
.stButton button { min-height:47px; border:0; border-radius:10px; color:#14200f; background:var(--mint);
  font-size:16px; font-weight:800; line-height:1.2; transition:transform .15s,background .15s; }
.stButton button p { font-size:22px !important; }
.stButton button:hover { transform:translateY(-2px); color:#14200f; background:#c1ff91; border:0; }
.route-metrics { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:12px; }
.metric { min-height:78px; padding:12px 13px; border:1px solid #303b57; border-radius:12px; background:var(--surface-raised); }
.metric small { color:#aab5d0; font:22px 'DM Mono',monospace; letter-spacing:1px; }
.metric b { display:block; margin-top:5px; color:var(--gold); font-size:26px; line-height:1; }
.route-row { padding:11px 0; border-bottom:1px solid #2b3550; color:var(--text); font-size:14px; }
.route-row:last-child { border-bottom:0; }
.checkpoint-list { max-height:330px; overflow-y:auto; padding-right:6px;
  scrollbar-width:thin; scrollbar-color:#56617f #151b2d; }
.checkpoint-list::-webkit-scrollbar { width:6px; }
.checkpoint-list::-webkit-scrollbar-track { background:#151b2d; border-radius:8px; }
.checkpoint-list::-webkit-scrollbar-thumb { background:#56617f; border-radius:8px; }
.stMarkdown p.note, .stMarkdown span.note { color:var(--muted); font-size:22px; line-height:1.6; }
.empty-state { margin-top:15px; padding:15px; border:1px dashed #3a4561; border-radius:12px; background:#101628; }
.empty-state b { font-size:22px; color:var(--text); }
.map-shell { overflow:hidden; border:1px solid #35405c; border-radius:17px; background:#151b2d; box-shadow:0 18px 55px #0005; }
iframe[data-testid="stIFrame"] { display:block; width:100%; max-width:100%; height:auto !important;
  max-width:min(100%, calc(133.333vh - 186.667px)); margin:130px auto 0; aspect-ratio:4 / 3; }
.stElementContainer:has(iframe[data-testid="stIFrame"]) { height:auto !important; }
.legend { display:flex; gap:14px; flex-wrap:wrap; padding:12px 2px 3px; color:#bdc6dd; font:22px 'DM Mono',monospace; }
.legend span { display:flex; align-items:center; gap:7px; }
.swatch { width:10px; height:10px; display:inline-block; border:1px solid #ffffff50; }
.map-note { margin-top:8px; }
.mobile-route-summary, .mobile-prototype-note,
div[data-testid="stElementContainer"]:has(.mobile-route-summary) { display:none; }
hr { border-color:var(--line); }
@media (min-width: 1100px) {
  .brand-icon { width:64px; height:64px; flex-basis:64px; border-radius:20px; }
  .brand-title { font-size:clamp(32px, 1.5vw, 44px); }
  .brand-sub { font-size:clamp(13px, .55vw, 16px); }
  .hero { gap:16px; margin-top:26px; margin-bottom:28px; }
  .hero-kicker, .section-kicker { font-size:15px; }
  .hero h1 { font-size:clamp(44px, 2.4vw, 68px); }
  .hero p { font-size:clamp(18px, 1vw, 24px); }
  .status-chip { padding:14px 18px; font-size:14px; }
  .panel-title { font-size:30px; }
  div[data-testid="stSelectbox"] label { font-size:22px; }
  div[data-testid="stSelectbox"] label p { font-size:22px !important; }
  div[data-testid="stSelectbox"] [role="group"] { min-height:64px; }
  div[data-testid="stSelectbox"] input { min-height:62px; font-size:22px; }
  .stButton button { min-height:64px; font-size:22px; }
  .stButton button p { font-size:22px !important; }
  .metric small { font-size:22px; }
  .metric b { font-size:32px; }
  .route-row { font-size:22px; }
  .stMarkdown p.note, .stMarkdown span.note { font-size:22px; }
  .empty-state b { font-size:22px; }
  .legend { font-size:22px; }
}

@media (max-width: 1099px) {
  .block-container { padding:2rem 1.25rem 1.25rem; margin-top:0; }
  .hero { gap:8px; margin:14px 0 16px; }
  .hero-kicker, .section-kicker { font-size:10px; letter-spacing:1.2px; }
  .hero h1 { font-size:clamp(28px,4vw,36px); letter-spacing:-.8px; }
  .hero p { font-size:13px; line-height:1.45; }
  .status-chip { padding:7px 10px; font-size:12px; letter-spacing:.5px; }
  .panel-title { margin-bottom:11px; font-size:20px; }
  div[data-testid="stSelectbox"] label { font-size:14px; letter-spacing:.8px; }
  div[data-testid="stSelectbox"] label p { font-size:14px !important; }
  div[data-testid="stSelectbox"] [role="group"] { min-height:44px; }
  div[data-testid="stSelectbox"] input { min-height:42px; font-size:14px; }
  .stButton button { min-height:44px; font-size:14px; }
  .stButton button p { font-size:14px !important; }
  .metric { min-height:62px; padding:10px; }
  .metric small { font-size:14px; }
  .metric b { font-size:20px; }
  .route-row { padding:9px 0; font-size:13px; }
  .checkpoint-list { max-height:260px; }
  .stMarkdown p.note, .stMarkdown span.note { font-size:14px; line-height:1.45; }
  .empty-state b { font-size:17px; }
  .legend { gap:9px; font-size:12px; }
  iframe[data-testid="stIFrame"] { width:100%; max-width:100%; margin:0 auto; }
  div[data-baseweb="popover"] *,
  div[data-baseweb="menu"] *,
  div[role="listbox"] * { font-size:14px !important; line-height:1.35 !important; }
}
@media (max-width: 900px) {
  .stHorizontalBlock:has(.brand) { flex-direction:column; align-items:stretch; gap:1rem; }
  .stHorizontalBlock:has(.brand) > div[data-testid="stColumn"] {
    width:100% !important; max-width:100% !important; flex:0 0 auto !important;
  }
}
@media (max-width: 760px) {
  .block-container { padding:.8rem .75rem 1rem; margin-top:1.5rem; }
  .stHorizontalBlock:has(.brand) { gap:.5rem; }
  .brand { gap:9px; margin:8px 0 5px; }
  .brand-icon { width:36px; height:36px; flex-basis:36px; border-radius:10px; }
  .brand-title { font-size:18px; }
  .brand-sub { max-width:260px; font-size:8px; letter-spacing:.5px; }
  .hero { gap:6px; margin:9px 0 6px; }
  .hero-kicker, .section-kicker { font-size:9px; letter-spacing:1px; }
  .hero h1 { margin:4px 0; font-size:clamp(25px,6vw,32px); }
  .hero p { font-size:12px; line-height:1.35; }
  .status-chip { padding:5px 8px; border-radius:8px; font-size:10px; }
  .panel-title { margin:3px 0 7px; font-size:18px; }
  div[data-testid="stSelectbox"] label { font-size:12px; letter-spacing:.5px; }
  div[data-testid="stSelectbox"] label p { font-size:12px !important; }
  div[data-testid="stSelectbox"] [role="group"] { min-height:40px; }
  div[data-testid="stSelectbox"] input { min-height:38px; font-size:13px; }
  div[data-testid="stElementContainer"]:has([data-testid="stSelectbox"]) { margin-bottom:-.25rem; }
  .stButton button { min-height:40px; font-size:13px; }
  .stButton button p { font-size:13px !important; }
  .metric { min-height:54px; padding:8px; }
  .metric small { font-size:12px; }
  .metric b { font-size:17px; }
  .route-row { padding:8px 0; font-size:12px; }
  .checkpoint-list { max-height:220px; }
  .stMarkdown p.note, .stMarkdown span.note { font-size:12px; line-height:1.4; }
  .empty-state b { font-size:15px; }
  .legend { gap:7px; padding-top:8px; font-size:10px; }
  div[data-baseweb="popover"] *,
  div[data-baseweb="menu"] *,
  div[role="listbox"] * { font-size:12px !important; line-height:1.3 !important; }
}
@media (max-width: 640px) {
  .desktop-route-summary, .desktop-prototype-note { display:none !important; }
  div[data-testid="stElementContainer"]:has(.desktop-route-summary),
  div[data-testid="stElementContainer"]:has(.desktop-prototype-note) { display:none; }
  div[data-testid="stElementContainer"]:has(.mobile-route-summary) { display:block; }
  .mobile-route-summary, .mobile-prototype-note { display:block; }
  .mobile-route-summary:empty { display:none; }
}

div[data-baseweb="popover"] *,
div[data-baseweb="menu"] *,
div[role="listbox"] * {
    font-size: 22px !important;
    line-height: 1.5 !important;
}
</style>
""",
    unsafe_allow_html=True,
)

# Daylight campus map
MAP_PATH = ROOT / "assets" / "zust_map _day.jpg"

# Ground Control Points:
# (image_pixel_x, image_pixel_y, GIS_UTM_x, GIS_UTM_y)
GCPS = np.array([
    [333.892, 1045.267, 212982.761, 3346550.672],
    [232.397, 722.746, 212752.645, 3346803.112],
    [598.105, 314.599, 212931.072, 3347317.355],
    [561.063, 385.744, 212925.268, 3347246.643],
    [917.375, 135.268, 213119.135, 3347611.236],
    [818.007, 299.9, 213115.601, 3347424.141],
    [1225.472, 236.399, 213454.533, 3347648.723],
    [1382.461, 759.695, 213800.97, 3347228.323],
    [1267.218, 900.808, 213754.662, 3347047.847],
    [1373.641, 1004.879, 213879.231, 3347007.077],
    [981.974, 724.1, 213429.418, 3347104.854],
    [1014.973, 502.653, 213375.752, 3347313.55]
], dtype=float)

# Fit a smooth warp from GIS coordinates to image pixels. A single affine
# transform cannot follow the local distortions in the illustrated campus map.
GIS_ORIGIN = GCPS[:, 2:4].mean(axis=0)
GIS_SCALE = 1000.0
GCP_GIS = (GCPS[:, 2:4] - GIS_ORIGIN) / GIS_SCALE
GCP_PIXELS = GCPS[:, :2]

gcp_distances = np.linalg.norm(GCP_GIS[:, None, :] - GCP_GIS[None, :, :], axis=2)
gcp_kernel = np.zeros_like(gcp_distances)
nonzero_distances = gcp_distances > 0
gcp_kernel[nonzero_distances] = (
    gcp_distances[nonzero_distances] ** 2
    * np.log(gcp_distances[nonzero_distances])
)
gcp_affine = np.column_stack((np.ones(len(GCP_GIS)), GCP_GIS))
warp_system = np.block([
    [gcp_kernel + 0.001 * np.eye(len(GCP_GIS)), gcp_affine],
    [gcp_affine.T, np.zeros((3, 3))],
])
warp_coefficients = np.linalg.solve(
    warp_system,
    np.vstack((GCP_PIXELS, np.zeros((3, 2)))),
)


def gis_to_pixel(x, y):
    """Warp GIS UTM coordinates into the illustrated map's pixel space."""
    point = (np.array([x, y]) - GIS_ORIGIN) / GIS_SCALE
    distances = np.linalg.norm(GCP_GIS - point, axis=1)
    kernel = np.zeros_like(distances)
    nonzero_distances = distances > 0
    kernel[nonzero_distances] = (
        distances[nonzero_distances] ** 2
        * np.log(distances[nonzero_distances])
    )
    values = np.concatenate(([1.0], point))
    pixel = np.concatenate((kernel, values)) @ warp_coefficients
    return float(pixel[0]), float(pixel[1])


def eta_minutes(distance_m, speed_m_per_min=75):
    return max(1, math.ceil(distance_m / speed_m_per_min))


def make_map_label(label, x, y, map_width, label_class):
    escaped_label = html.escape(label, quote=True)
    label_width = min(430, max(176, len(label) * 13 + 84))
    center_x = min(
        max(x, label_width / 2 + 12),
        map_width - label_width / 2 - 12,
    )
    pointer_x = x - center_x
    available_text_width = label_width - 36
    text_fit = (
        f' textLength="{available_text_width}" lengthAdjust="spacingAndGlyphs"'
        if len(label) * 11.5 > available_text_width else ""
    )
    if y >= 78:
        box_y, text_y = -68, -40
        tail = f"M{pointer_x - 8:.1f},-24 L{pointer_x:.1f},-12 L{pointer_x + 8:.1f},-24"
    else:
        box_y, text_y = 24, 52
        tail = f"M{pointer_x - 8:.1f},24 L{pointer_x:.1f},12 L{pointer_x + 8:.1f},24"

    return (
        f'<g class="{label_class}" transform="translate({center_x - x:.1f} 0)" '
        'pointer-events="none">'
        f'<path d="{tail}" fill="#fffdf7" stroke="#916b4d" stroke-width="4" '
        'stroke-linecap="round" stroke-linejoin="round"/>'
        f'<rect x="{-label_width / 2:.1f}" y="{box_y}" width="{label_width}" '
        'height="44" rx="14" fill="#fffdf7ef" stroke="#916b4d" stroke-width="4"/>'
        f'<text x="0" y="{text_y}" text-anchor="middle" '
        'font-family="Arial,sans-serif" font-size="20" font-weight="700" '
        f'fill="#8b6a4b"{text_fit}>{escaped_label}</text></g>'
    )


def make_location_marker(node_id, map_width, entrance=False):
    node = NODES[node_id]
    x, y = gis_to_pixel(node["x"], node["y"])
    name = html.escape(node["name"], quote=True)
    marker_class = "location-marker entrance-marker" if entrance else "location-marker"
    hit_radius = 24 if entrance else 52
    entrance_dot = (
        '<circle class="entrance-dot" r="8" fill="#a0eaff" '
        'stroke="#ffffff" stroke-width="3" opacity="0" pointer-events="none"/>'
        if entrance else ""
    )
    return (
        f'<g class="{marker_class}" transform="translate({x:.1f} {y:.1f})" '
        f'data-map-x="{x:.1f}" data-map-y="{y:.1f}" '
        f'data-hit-radius="{hit_radius}" tabindex="0" role="button" aria-label="{name}">'
        f'<title>{name}</title>'
        f'{make_map_label(node["name"], x, y, map_width, "location-label")}'
        f'{entrance_dot}'
        '</g>'
    )


def make_route_endpoint_marker(node_id, endpoint_type):
    x, y = gis_to_pixel(NODES[node_id]["x"], NODES[node_id]["y"])
    if endpoint_type == "start":
        return (
            f'<g class="route-endpoint route-start" transform="translate({x:.1f} {y:.1f})" '
            'pointer-events="none" aria-hidden="true">'
            '<circle r="16" fill="#ffffff"/>'
            '<circle r="14" fill="#3478f6" stroke="#ffffff" stroke-width="5"/>'
            '</g>'
        )

    return (
        f'<g class="route-endpoint route-destination" transform="translate({x:.1f} {y:.1f})" '
        'pointer-events="none" aria-hidden="true">'
        '<path d="M0,0 C-7,-9 -21,-25 -21,-36 A21,21 0 0 1 21,-36 '
        'C21,-25 7,-9 0,0 Z" fill="#ED4E48" stroke="#ffffff" '
        'stroke-width="3" stroke-linejoin="round"/>'
        '<circle cx="0" cy="-36" r="6" fill="#ffffff"/>'
        '</g>'
    )


def make_building_hotspot(building_name, entrance_nodes, area_path, center, map_width):
    center_x, center_y = center
    entrance_markers = "".join(
        make_location_marker(node_id, map_width, entrance=True)
        for node_id in entrance_nodes
    )
    return (
        f'<g class="building-group" data-building="{building_name}">'
        f'<path class="building-area" d="{area_path}" fill="transparent" '
        'pointer-events="all" tabindex="0" role="button" '
        f'aria-label="{building_name}"/>'
        f'<g transform="translate({center_x:.1f} {center_y:.1f})">'
        f'{make_map_label(building_name, center_x, center_y, map_width, "building-label")}'
        '</g>'
        f'{entrance_markers}</g>'
    )


def make_smooth_route_path(points, corner_radius=14):
    smoothed_points = []
    for point in points:
        if not smoothed_points or math.dist(smoothed_points[-1], point) > 0.5:
            smoothed_points.append(point)

    if not smoothed_points:
        return ""

    commands = [f"M{smoothed_points[0][0]:.1f},{smoothed_points[0][1]:.1f}"]
    for index in range(1, len(smoothed_points) - 1):
        previous = smoothed_points[index - 1]
        current = smoothed_points[index]
        following = smoothed_points[index + 1]
        incoming_length = math.dist(previous, current)
        outgoing_length = math.dist(current, following)
        if incoming_length == 0 or outgoing_length == 0:
            continue

        offset = min(corner_radius, incoming_length * 0.4, outgoing_length * 0.4)
        before = (
            current[0] + (previous[0] - current[0]) * offset / incoming_length,
            current[1] + (previous[1] - current[1]) * offset / incoming_length,
        )
        after = (
            current[0] + (following[0] - current[0]) * offset / outgoing_length,
            current[1] + (following[1] - current[1]) * offset / outgoing_length,
        )
        commands.append(
            f"L{before[0]:.1f},{before[1]:.1f} "
            f"Q{current[0]:.1f},{current[1]:.1f} {after[0]:.1f},{after[1]:.1f}"
        )

    if len(smoothed_points) > 1:
        last = smoothed_points[-1]
        commands.append(f"L{last[0]:.1f},{last[1]:.1f}")
    return " ".join(commands)


def polyline_midpoint(points):
    if not points:
        return None

    segment_lengths = [
        math.dist(start, end)
        for start, end in zip(points[:-1], points[1:])
    ]
    total_length = sum(segment_lengths)
    if total_length == 0:
        return points[0]

    target_length = total_length / 2
    traversed = 0
    for start, end, segment_length in zip(points[:-1], points[1:], segment_lengths):
        if traversed + segment_length >= target_length:
            fraction = (target_length - traversed) / segment_length
            return (
                start[0] + (end[0] - start[0]) * fraction,
                start[1] + (end[1] - start[1]) * fraction,
            )
        traversed += segment_length

    return points[-1]


def polyline_intersects_box(points, left, top, right, bottom, padding=0):
    for start, end in zip(points[:-1], points[1:]):
        if (
            max(start[0], end[0]) + padding >= left
            and min(start[0], end[0]) - padding <= right
            and max(start[1], end[1]) + padding >= top
            and min(start[1], end[1]) - padding <= bottom
        ):
            return True
    return False



def make_campus_svg(route=None, distance_m=None):
    """Display the daylight campus map with the recommended route overlaid."""

    width, height = 1600, 1200

    image_data = base64.b64encode(MAP_PATH.read_bytes()).decode("utf-8")

    parts = [
        '<!DOCTYPE html><html><head><style>'
        'html,body{margin:0;padding:0;width:100%;height:100%;overflow:hidden}'
        'svg{display:block;width:100%;height:100%}'
        '.location-marker{cursor:pointer;outline:none}'
        '.building-area{cursor:pointer;outline:none}'
        '.location-label,.building-label{opacity:0;transition:opacity .15s;pointer-events:none}'
        '.location-marker.is-hovered .location-label,.location-marker:focus .location-label,'
        '.location-marker.is-active .location-label{opacity:1}'
        '.building-group:has(.building-area:hover) .building-label,'
        '.building-group:has(.building-area:focus) .building-label,'
        '.building-group.is-active .building-label{opacity:1}'
        '.entrance-dot{transition:opacity .15s}'
        '.building-group:hover .entrance-dot,.building-group:focus-within .entrance-dot,'
        '.building-group.is-active .entrance-dot,.building-group.entrances-visible .entrance-dot,'
        '.entrance-marker.is-hovered .entrance-dot,.entrance-marker:focus .entrance-dot,'
        '.entrance-marker.is-active .entrance-dot{opacity:1}'
        '</style></head><body>',
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'viewBox="0 0 {width} {height}" preserveAspectRatio="xMidYMid meet">',

        f'<image href="data:image/jpeg;base64,{image_data}" '
        f'x="0" y="0" width="{width}" height="{height}" '
        f'preserveAspectRatio="xMidYMid meet"/>',
    ]

    # Draw only the recommended route using the GIS path geometry.
    if route:
        route_coords = []
        for start, end in zip(route[:-1], route[1:]):
            geometry = PATH_GEOMETRIES.get((start, end))

            if geometry is None:
                geometry = PATH_GEOMETRIES.get((end, start))

            if geometry is None:
                continue

            coords = list(geometry.coords)

            # Reverse coordinates if the geometry is stored backwards
            if (start, end) not in PATH_GEOMETRIES:
                coords.reverse()

            if route_coords and math.dist(route_coords[-1], coords[0]) < 0.5:
                coords = coords[1:]
            route_coords.extend((x, y) for x, y, *_ in coords)

        pixel_coords = [gis_to_pixel(x, y) for x, y in route_coords]
        route_d = make_smooth_route_path(pixel_coords)
        if route_d:
            for stroke, stroke_width in (
                ("#e4f8ff", 20),
                ("#54ddff", 14),
            ):
                parts.append(
                    f'<path class="recommended-route" d="{route_d}" '
                    f'fill="none" stroke="{stroke}" stroke-width="{stroke_width}" '
                    f'stroke-linecap="round" stroke-linejoin="round"/>'
                )

        if route_d and distance_m is not None:
            label_x, label_y = polyline_midpoint(pixel_coords)
            bubble_width, bubble_height = 140, 62
            bubble_left = -bubble_width / 2
            bubble_right = bubble_width / 2
            preferred_side = label_y >= height / 2
            bubble_offset = None
            bubble_above = preferred_side
            for offset in range(94, max(width, height), 20):
                for above in (preferred_side, not preferred_side):
                    bubble_top = label_y - offset if above else label_y + offset - 72
                    bubble_bottom = (
                        label_y - offset + 72 if above else label_y + offset
                    )
                    if (
                        bubble_top < 8
                        or bubble_bottom > height - 8
                        or polyline_intersects_box(
                            pixel_coords,
                            label_x + bubble_left,
                            bubble_top,
                            label_x + bubble_right,
                            bubble_bottom,
                            padding=12,
                        )
                    ):
                        continue
                    bubble_offset = offset
                    bubble_above = above
                    break
                if bubble_offset is not None:
                    break
            if bubble_offset is None:
                bubble_offset = 94
            if bubble_above:
                bubble_y = -bubble_offset
                tail_y = -bubble_offset + 72
            else:
                bubble_y = bubble_offset - bubble_height
                tail_y = bubble_offset - 72
            bubble_bottom = bubble_y + bubble_height
            if bubble_above:
                bubble_path = (
                    f"M{bubble_left + 18},{bubble_y} "
                    f"Q{bubble_left},{bubble_y} {bubble_left},{bubble_y + 18} "
                    f"L{bubble_left},{bubble_bottom - 18} "
                    f"Q{bubble_left},{bubble_bottom} {bubble_left + 18},{bubble_bottom} "
                    f"L-8,{bubble_bottom} L0,{tail_y} "
                    f"L8,{bubble_bottom} L{bubble_right - 18},{bubble_bottom} "
                    f"Q{bubble_right},{bubble_bottom} {bubble_right},{bubble_bottom - 18} "
                    f"L{bubble_right},{bubble_y + 18} "
                    f"Q{bubble_right},{bubble_y} {bubble_right - 18},{bubble_y} Z"
                )
                first_text_y, second_text_y = bubble_y + 25, bubble_y + 49
            else:
                bubble_path = (
                    f"M{bubble_left + 18},{bubble_y} "
                    f"Q{bubble_left},{bubble_y} {bubble_left},{bubble_y + 18} "
                    f"L{bubble_left},{bubble_bottom - 18} "
                    f"Q{bubble_left},{bubble_bottom} {bubble_left + 18},{bubble_bottom} "
                    f"L{bubble_right - 18},{bubble_bottom} "
                    f"Q{bubble_right},{bubble_bottom} {bubble_right},{bubble_bottom - 18} "
                    f"L{bubble_right},{bubble_y + 18} "
                    f"Q{bubble_right},{bubble_y} {bubble_right - 18},{bubble_y} "
                    f"L8,{bubble_y} L0,{tail_y} "
                    f"L-8,{bubble_y} Z"
                )
                first_text_y, second_text_y = bubble_y + 25, bubble_y + 49
            text_x = bubble_left + bubble_width / 2
            parts.append(
                f'<g transform="translate({label_x:.1f} {label_y:.1f})" pointer-events="none">'
                f'<path d="{bubble_path}" fill="#fffdf7" stroke="#916b4d" stroke-width="4" '
                'stroke-linecap="round" stroke-linejoin="round"/>'
                f'<text x="{text_x:.1f}" y="{first_text_y}" text-anchor="middle" '
                f'aria-label="{distance_m:.0f} meters, {eta_minutes(distance_m)} minutes" '
                'font-family="Arial,sans-serif" font-size="22" font-weight="700" '
                'fill="#916b4d">'
                f'<tspan x="{text_x:.1f}">{distance_m:.0f} m</tspan>'
                f'<tspan x="{text_x:.1f}" y="{second_text_y}">{eta_minutes(distance_m)} min</tspan>'
                '</text></g>'
            )

    building_specs = {
        "Building A": {
            "prefix": "building a entrance",
            "area": (
                "M700,176 L716,121 L761,80 L830,68 L910,91 L965,153 "
                "L950,221 L927,281 L877,322 L797,331 L736,305 L704,250 Z"
            ),
            "label_center": (840, 204),
        },
        "Building B": {
            "prefix": "building b entrance",
            "area": (
                "M1080,250 L1095,208 L1150,178 L1217,188 L1282,224 "
                "L1310,281 L1290,341 L1247,388 L1184,393 L1125,365 L1085,323 Z"
            ),
            "label_center": (1190, 286),
        },
        "Building C": {
            "prefix": "building c entrance",
            "area": (
                "M1080,690 L1128,660 L1216,644 L1302,665 L1380,701 "
                "L1380,753 L1340,780 L1264,790 L1170,774 L1100,748 Z"
            ),
            "label_center": (1235, 720),
        },
        "Connor Canteen": {
            "prefix": "connor canteen entrance",
            "area": (
                "M650,438 L675,402 L719,390 L760,408 L795,441 "
                "L786,478 L755,513 L710,521 L675,500 L650,467 Z"
            ),
            "label_center": (810, 585),
        },
        "Experimental Building": {
            "prefix": "experimental building entrance",
            "area": (
                "M1075,492 L1090,457 L1130,434 L1177,440 L1218,463 "
                "L1254,495 L1263,535 L1230,562 L1187,572 L1140,553 L1100,538 Z"
            ),
            "label_center": (1270, 620),
        },
    }
    entrance_nodes_by_building = {name: [] for name in building_specs}
    for node_id, node in DESTINATIONS.items():
        name = node["name"].casefold()
        for building_name, spec in building_specs.items():
            if name.startswith(spec["prefix"]):
                entrance_nodes_by_building[building_name].append(node_id)
                break

    entrance_node_ids = set()
    for building_name, spec in building_specs.items():
        entrance_nodes = entrance_nodes_by_building[building_name]
        entrance_node_ids.update(entrance_nodes)
        parts.append(
            make_building_hotspot(
                building_name,
                entrance_nodes,
                spec["area"],
                spec["label_center"],
                width,
            )
        )

    for node_id in DESTINATIONS:
        if node_id not in entrance_node_ids:
            parts.append(make_location_marker(node_id, width))

    if route:
        parts.append(make_route_endpoint_marker(route[0], "start"))
        if len(route) > 1:
            parts.append(make_route_endpoint_marker(route[-1], "destination"))

    parts.append(
        '</svg><script>'
        'const svg=document.querySelector("svg");'
        'const markers=document.querySelectorAll(".location-marker");'
        'const groups=document.querySelectorAll(".building-group");'
        'const clearActive=()=>{'
        'markers.forEach((marker)=>marker.classList.remove("is-active"));'
        'groups.forEach((group)=>group.classList.remove("is-active","entrances-visible"));'
        '};'
        'const activateMarker=(marker)=>{'
        'const active=marker.classList.contains("is-active");'
        'clearActive();'
        'if(!active){'
        'marker.classList.add("is-active");'
        'const group=marker.closest(".building-group");'
        'if(group)group.classList.add("entrances-visible");'
        '}'
        '};'
        'const activateArea=(area)=>{'
        'const group=area.closest(".building-group");'
        'const active=group.classList.contains("is-active");'
        'clearActive();'
        'if(!active)group.classList.add("is-active");'
        '};'
        'const closestMarker=(event)=>{'
        'const matrix=svg.getScreenCTM();'
        'if(!matrix)return null;'
        'const point=svg.createSVGPoint();'
        'point.x=event.clientX;point.y=event.clientY;'
        'const position=point.matrixTransform(matrix.inverse());'
        'let closest=null;let closestDistance=Infinity;'
        'markers.forEach((marker)=>{'
        'const dx=position.x-Number(marker.dataset.mapX);'
        'const dy=position.y-Number(marker.dataset.mapY);'
        'const distance=Math.hypot(dx,dy);'
        'if(distance<=Number(marker.dataset.hitRadius)&&distance<closestDistance){'
        'closest=marker;closestDistance=distance;'
        '}'
        '});'
        'return closest;'
        '};'
        'svg.addEventListener("pointermove",(event)=>{'
        'const marker=closestMarker(event);'
        'markers.forEach((item)=>item.classList.toggle("is-hovered",item===marker));'
        '});'
        'svg.addEventListener("pointerleave",()=>{'
        'markers.forEach((marker)=>marker.classList.remove("is-hovered"));'
        '});'
        'svg.addEventListener("click",(event)=>{'
        'event.stopPropagation();'
        'const marker=closestMarker(event);'
        'const area=event.target.closest(".building-area");'
        'if(marker){'
        'activateMarker(marker);'
        'const markerGroup=marker.closest(".building-group");'
        'if(area&&markerGroup&&markerGroup===area.closest(".building-group"))'
        'markerGroup.classList.add("is-active");'
        'return;'
        '}'
        'if(area){activateArea(area);return;}'
        'clearActive();'
        '});'
        'markers.forEach((marker)=>{'
        'marker.addEventListener("keydown",(event)=>{'
        'if(event.key==="Enter"||event.key===" "){event.preventDefault();activateMarker(marker);}'
        '});'
        '});'
        'document.querySelectorAll(".building-area").forEach((area)=>{'
        'area.addEventListener("keydown",(event)=>{'
        'if(event.key==="Enter"||event.key===" "){event.preventDefault();activateArea(area);}'
        '});'
        '});'
        'document.addEventListener("click",(event)=>{'
        'if(!svg.contains(event.target))clearActive();'
        '});'
        '</script></body></html>'
    )
    return "".join(parts)



planner, map_column = st.columns([1.5, 2.4], gap="large")
location_names = {node_id: node["name"] for node_id, node in DESTINATIONS.items()}
location_ids = list(DESTINATIONS)

with planner:
    st.markdown(
        f'<div class="brand"><div class="brand-icon">'
        f'<img src="data:image/png;base64,{base64.b64encode(LOGO_PATH.read_bytes()).decode("utf-8")}" '
        'alt="Zhejiang University of Science and Technology emblem"></div><div>'
        '<div class="brand-title">ZUST Navigator</div>'
        '<div class="brand-sub">ZHEJIANG UNIVERSITY OF SCIENCE AND TECHNOLOGY · CAMPUS WAYFINDING</div>'
        "</div></div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="hero"><div><div class="hero-kicker">Campus field guide · daylight map edition</div>'
        '<h1>Find your next stop.</h1><p>A little more playful, a lot easier to read. '
        "Pick a place and trace the shortest walk across campus.</p></div>"
        '<div class="status-chip">▦ &nbsp; MAP SYSTEM ONLINE</div></div>',
        unsafe_allow_html=True,
    )
    with st.container(border=True):
        st.markdown(
            '<div class="section-kicker">01 / Route planner</div>'
            '<div class="panel-title">Where are you headed?</div>',
            unsafe_allow_html=True,
        )
        start = st.selectbox(
            "STARTING POINT",
            location_ids,
            index=0,
            format_func=lambda node_id: location_names[node_id],
        )

        destinations = [node_id for node_id in location_ids if node_id != start]

        end = st.selectbox(
            "DESTINATION",
            destinations,
            index=0,
            format_func=lambda node_id: location_names[node_id],
        )
        if st.button("Plot my walking route  →", use_container_width=True):
            try:
                st.session_state.route = {
                    "start": start,
                    "end": end,
                    **find_shortest_route(NODES, EDGES, start, end),
                }
                st.session_state.pop("route_error", None)
            except ValueError as error:
                st.session_state.route_error = str(error)

        result = st.session_state.get("route")
        active_route = result if result and result["start"] == start and result["end"] == end else None
        route_summary_markup = ""
        if active_route:
            distance = active_route["distance_m"]
            checkpoint_rows = []
            for index, node_id in enumerate(active_route["path"]):
                label = "Start" if index == 0 else (
                    "Destination" if index == len(active_route["path"]) - 1 else f"Checkpoint {index}"
                )
                marker = "🟩" if index == 0 else (
                    "🟥" if index == len(active_route["path"]) - 1 else "🟨"
                )
                checkpoint_rows.append(
                    f'<div class="route-row">{marker} &nbsp; <b>{html.escape(NODES[node_id]["name"])}</b>'
                    f'<br><span class="note" style="margin-left:26px">{label}</span></div>'
                )
            route_summary_markup = (
                '<div class="route-summary"><div class="route-metrics">'
                f'<div class="metric"><small>WALK TIME</small><b>{eta_minutes(distance)} min</b></div>'
                f'<div class="metric"><small>DISTANCE</small><b>{distance:.0f} m</b></div>'
                '</div><div class="section-kicker" style="margin-top:19px">Your checkpoints</div>'
                '<div class="checkpoint-list">' + "".join(checkpoint_rows) + '</div></div>'
            )
            st.markdown(
                f'<div class="desktop-route-summary">{route_summary_markup}</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div class="desktop-route-summary"><div class="empty-state"><b>Ready when you are.</b>'
                '<p class="note">Choose a starting point and destination to reveal your route on the map.</p>'
                '</div></div>',
                unsafe_allow_html=True,
            )
            route_error = st.session_state.get("route_error")
            if route_error:
                st.error(route_error)
    st.markdown(
        '<p class="note desktop-prototype-note" style="margin-top:12px">Prototype map: positions, paths and distances are '
        "schematic estimates. Confirm details against an official campus plan.</p>",
        unsafe_allow_html=True,
    )

with map_column:
    route_path = active_route["path"] if active_route else None
    route_distance = active_route["distance_m"] if active_route else None
    svg_map = make_campus_svg(route_path, route_distance)
    st.markdown('<div class="map-shell">', unsafe_allow_html=True)
    components.html(svg_map, height=680, scrolling=False)
    st.markdown("</div>", unsafe_allow_html=True)
    st.markdown(
        '<div class="legend">'
        '<span><i class="swatch" style="background:#57c6e3;border-color:#2589ad"></i>Recommended route</span>'
        '<span><i class="swatch" style="background:#a0eaff;border-radius:50%"></i>Multi-entrance nodes appear on hover</span>'
        '</div>'
        '<p class="note map-note">Only the recommended route is shown. Building footprints and '
        "walking connections are illustrative, not surveyed.</p>",
        unsafe_allow_html=True,
    )

st.markdown(
    f'<div class="mobile-route-summary">{route_summary_markup}</div>'
    '<p class="note mobile-prototype-note">Prototype map: positions, paths and distances are '
    "schematic estimates. Confirm details against an official campus plan.</p>",
    unsafe_allow_html=True,
)

st.markdown(
    '<hr><div class="note">ZUST NAVIGATOR &nbsp; / &nbsp; STUDENT DSA PROJECT'
    " &nbsp; / &nbsp; GRAPH SHORTEST PATH · HEAP PRIORITY QUEUE · STREAMLIT</div>",
    unsafe_allow_html=True,
)
