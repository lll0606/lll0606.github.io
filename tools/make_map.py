"""Builds the 'Places' dot map (no country borders) and writes it into index.html.

Edit the PLACES list, then run:  python3 tools/make_map.py
Land outline: Natural Earth 1:110m land (public domain), tools/data/ne_110m_land.geojson
"""
import json, math, pathlib, html

ROOT = pathlib.Path(__file__).resolve().parent.parent
LAND = ROOT / "tools" / "data" / "ne_110m_land.geojson"
INDEX = ROOT / "index.html"

# name, country, lat, lon, kind ("lived" or "visited")
PLACES = [
    ("Dalian", "China", 38.91, 121.60, "lived"),
    ("Tianjin", "China", 39.13, 117.20, "lived"),
    ("Tarragona", "Spain", 41.12, 1.25, "lived"),
    ("Beijing", "China", 39.90, 116.40, "visited"),
    ("Shanghai", "China", 31.23, 121.47, "visited"),
    ("Xi'an", "China", 34.34, 108.94, "visited"),
    ("Barcelona", "Spain", 41.39, 2.17, "visited"),
    ("Zaragoza", "Spain", 41.65, -0.88, "visited"),
    ("Lyon", "France", 45.76, 4.84, "visited"),
    ("Paris", "France", 48.86, 2.35, "visited"),
    ("Lindau", "Germany", 47.55, 9.68, "visited"),
    ("Berlin", "Germany", 52.52, 13.40, "visited"),
    ("Delft", "the Netherlands", 52.01, 4.36, "visited"),
    ("Seville", "Spain", 37.39, -5.98, "visited"),
    ("Granada", "Spain", 37.18, -3.60, "visited"),
    ("Sicily", "Italy", 37.60, 14.10, "visited"),
    ("Naples", "Italy", 40.85, 14.27, "visited"),
    ("Aachen", "Germany", 50.78, 6.08, "visited"),
    ("Cologne", "Germany", 50.94, 6.96, "visited"),
    ("Rennes", "France", 48.11, -1.68, "visited"),
    ("Nantes", "France", 47.22, -1.55, "visited"),
    ("Andorra", "Andorra", 42.51, 1.52, "visited"),
    ("Xinjiang", "China", 43.83, 87.62, "visited"),
    ("Kunming", "China", 25.04, 102.71, "visited"),
    ("Sanya", "China", 18.25, 109.51, "visited"),
    ("Shenyang", "China", 41.80, 123.43, "visited"),
    ("Xiamen", "China", 24.48, 118.09, "visited"),
    ("San Sebastián", "Spain", 43.32, -1.98, "visited"),
    ("Bilbao", "Spain", 43.26, -2.93, "visited"),
    ("Madrid", "Spain", 40.42, -3.70, "visited"),
    ("Valencia", "Spain", 39.47, -0.38, "visited"),
    ("Zurich, Interlaken and Grindelwald", "Switzerland", 46.95, 8.20, "visited"),
]

# map window (degrees) and look
LON0, LON1, LAT0, LAT1 = -14, 146, 0, 62
STEP = 1.25          # dot spacing in degrees
K = 7.0              # pixels per degree
INK, SEA, SUN, DOT, SOFT = "#1d2733", "#1f6f9f", "#f2c230", "#b8c2ce", "#9aa6b4"


def rings():
    data = json.loads(LAND.read_text())
    for f in data["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in polys:
            yield poly[0]


def inside(lon, lat, ring):
    c = False
    j = len(ring) - 1
    for i in range(len(ring)):
        xi, yi = ring[i]; xj, yj = ring[j]
        if (yi > lat) != (yj > lat) and lon < (xj - xi) * (lat - yi) / (yj - yi + 1e-12) + xi:
            c = not c
        j = i
    return c


def xy(lat, lon):
    # equirectangular, with longitudes squeezed by cos(mid-latitude) so Europe is not stretched
    s = math.cos(math.radians((LAT0 + LAT1) / 2))
    return (lon - LON0) * K * s, (LAT1 - lat) * K


# Europe inset: box in degrees, where it sits on the map (px), and zoom factor
EU = dict(lon0=-10, lon1=17, lat0=35.5, lat1=54.5)
EU_AT = (240, 142)
EU_ZOOM = 2.1
EU_LABEL = {  # dx, dy, anchor for each city label inside the inset
    "Tarragona": (10, 16, "start"), "Barcelona": (9, -6, "start"), "Zaragoza": (-9, -6, "end"),
    "Seville": (-9, 4, "end"), "Granada": (8, 12, "start"), "Paris": (9, 4, "start"),
    "Lyon": (9, 4, "start"), "Rennes": (-9, -2, "end"), "Nantes": (-9, 10, "end"),
    "Aachen": (-9, 10, "end"), "Cologne": (9, -2, "start"), "Delft": (-9, -4, "end"),
    "Lindau": (9, 6, "start"), "Naples": (9, 4, "start"), "Sicily": (9, 6, "start"),
    "Andorra": (-8, -7, "end"),
}


def inset(rs, w, h):  # not used any more (Lulu preferred hover labels), kept for reference
    s0 = math.cos(math.radians((LAT0 + LAT1) / 2))
    z = K * EU_ZOOM
    ox, oy = EU_AT
    def ixy(lat, lon):
        return ox + (lon - EU["lon0"]) * z * s0, oy + (EU["lat1"] - lat) * z
    iw, ih = ixy(EU["lat0"], EU["lon1"])[0] - ox, ixy(EU["lat0"], EU["lon1"])[1] - oy
    out = []
    # where the inset comes from, on the main map, plus two thin leader lines
    bx0, by0 = xy(EU["lat1"], EU["lon0"]); bx1, by1 = xy(EU["lat0"], EU["lon1"])
    out.append(f'<rect x="{bx0:.1f}" y="{by0:.1f}" width="{bx1-bx0:.1f}" height="{by1-by0:.1f}" fill="none" stroke="{SOFT}" stroke-width="1.2" stroke-dasharray="3 4" rx="4"/>')
    out.append(f'<path d="M{bx1:.1f} {by0:.1f} L{ox:.1f} {oy:.1f} M{bx1:.1f} {by1:.1f} L{ox:.1f} {oy+ih:.1f}" stroke="{SOFT}" stroke-width="1" stroke-dasharray="3 4" fill="none"/>')
    out.append(f'<rect x="{ox:.1f}" y="{oy:.1f}" width="{iw:.1f}" height="{ih:.1f}" rx="12" fill="#ffffff" stroke="#dfe4ea" stroke-width="1.5"/>')
    st = 0.62
    lat = EU["lat1"] - st / 2
    d = []
    while lat > EU["lat0"]:
        lon = EU["lon0"] + st / 2
        while lon < EU["lon1"]:
            if any(inside(lon, lat, r) for r in rs):
                x, y = ixy(lat, lon); d.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.1"/>')
            lon += st
        lat -= st
    out.append(f'<g fill="#d3dae3">{"".join(d)}</g>')
    for name, country, la, lo, kind in sorted(PLACES, key=lambda p: p[4] == "lived"):
        if not (EU["lon0"] <= lo <= EU["lon1"] and EU["lat0"] <= la <= EU["lat1"]):
            continue
        x, y = ixy(la, lo)
        if kind == "lived":
            out.append(f'<g class="pin lived"><title>{html.escape(name)}, {html.escape(country)} (lived)</title><circle cx="{x:.1f}" cy="{y:.1f}" r="6.5" fill="{SUN}" stroke="{INK}" stroke-width="2"/></g>')
        else:
            out.append(f'<g class="pin"><title>{html.escape(name)}, {html.escape(country)}</title><circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{SEA}" stroke="#fff" stroke-width="1.6"/></g>')
        dx, dy, an = EU_LABEL.get(name, (8, 4, "start"))
        cls = "ilbl lived" if kind == "lived" else "ilbl"
        out.append(f'<text x="{x+dx:.1f}" y="{y+dy:.1f}" text-anchor="{an}" class="{cls}">{html.escape(name)}</text>')
    out.append(f'<text x="{ox+12:.1f}" y="{oy+20:.1f}" class="ititle">Europe</text>')
    return "".join(out)


def main():
    rs = [r for r in rings() if any(LON0 - 5 <= p[0] <= LON1 + 5 and LAT0 - 5 <= p[1] <= LAT1 + 5 for p in r)]
    w, h = xy(LAT0, LON1)
    dots = []
    lat = LAT1
    while lat >= LAT0:
        lon = LON0
        while lon <= LON1:
            if any(inside(lon, lat, r) for r in rs):
                x, y = xy(lat, lon)
                col = ""
                dl = min((math.hypot(lon - p[3], lat - p[2]) for p in PLACES if p[4] == "lived"), default=99)
                dv = min((math.hypot(lon - p[3], lat - p[2]) for p in PLACES), default=99)
                if dl < 3.2:
                    col = ' fill="#f3cf5e"'
                elif dv < 2.6:
                    col = ' fill="#7fb3d6"'
                dots.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.5"{col}/>')
            lon += STEP
        lat -= STEP
    pins = []
    # journey: the places lived, in order, joined by dashed arcs with a little plane
    JOURNEY = [p for p in PLACES if p[4] == "lived"]
    YEARS = {"Dalian": "2013", "Tianjin": "2017", "Tarragona": "2023"}
    arcs = []
    for (n1, _, la1, lo1, _), (n2, _, la2, lo2, _) in zip(JOURNEY, JOURNEY[1:]):
        x1, y1 = xy(la1, lo1); x2, y2 = xy(la2, lo2)
        mx, my = (x1 + x2) / 2, min(y1, y2) - 0.18 * abs(x2 - x1) - 14
        arcs.append(f'<path d="M{x1:.1f} {y1:.1f} Q {mx:.1f} {my:.1f} {x2:.1f} {y2:.1f}" fill="none" stroke="{SEA}" stroke-width="2" stroke-dasharray="5 6" stroke-linecap="round"/>')
        if abs(x2 - x1) > 200:
            tx, ty = 0.25 * x1 + 0.5 * mx + 0.25 * x2, 0.25 * y1 + 0.5 * my + 0.25 * y2
            ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
            arcs.append(f'<g transform="translate({tx:.1f} {ty:.1f}) rotate({ang:.0f})"><path d="M-9 -7 L11 0 L-9 7 L-4 0 Z" fill="#fff" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/></g>')
    MAIN_LABEL = {  # small labels on the main map: dx, dy, anchor
        "Shanghai": (9, 4, "start"), "Xi'an": (-9, 4, "end"), "Kunming": (-9, 4, "end"),
        "Sanya": (9, 5, "start"), "Xinjiang": (0, -11, "middle"), "Shenyang": (9, -5, "start"),
    }
    labels = []
    for name, country, la, lo, kind in PLACES:
        if name in MAIN_LABEL:
            x, y = xy(la, lo); dx, dy, an = MAIN_LABEL[name]
            labels.append(f'<text x="{x+dx:.1f}" y="{y+dy:.1f}" text-anchor="{an}" class="mlbl">{html.escape(name)}</text>')
    for name, country, la, lo, kind in JOURNEY:
        if name == "Tarragona":
            continue
        x, y = xy(la, lo)
        dx, anchor = (14, "start") if name != "Tianjin" else (-14, "end")
        dy = -12 if name == "Tianjin" else 22 if name == "Dalian" else -14
        labels.append(f'<text x="{x+dx:.1f}" y="{y+dy:.1f}" text-anchor="{anchor}" class="lbl">{html.escape(name)} <tspan class="yr">{YEARS.get(name, "")}</tspan></text>')
    LIVED_YEARS = {"Dalian": "lived 2013 to 2017", "Tianjin": "lived 2017 to 2023", "Tarragona": "living here since 2023"}
    for name, country, la, lo, kind in sorted(PLACES, key=lambda p: p[4] != "lived"):  # visited pins on top
        x, y = xy(la, lo)
        label = f"{name}, {country}" if name != country else name
        if kind == "lived":
            label += " · " + LIVED_YEARS.get(name, "lived")
        label = html.escape(label, quote=True)
        if kind == "lived":
            dot = f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8" fill="{SUN}" stroke="{INK}" stroke-width="2"/>'
        else:
            dot = f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" fill="{SEA}" stroke="#fff" stroke-width="2"/>'
        pins.append(f'<g class="pin{" lived" if kind == "lived" else ""}" data-name="{label}" tabindex="0"><circle cx="{x:.1f}" cy="{y:.1f}" r="13" fill="transparent"/>{dot}</g>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" role="img" aria-label="Map of places Lulu has lived in and visited">'
           f'<g fill="{DOT}">{"".join(dots)}</g>{"".join(arcs)}{"".join(pins)}</svg>')
    countries = sorted({p[1] for p in PLACES}, key=lambda c: c.replace("the ", ""))
    block = (f'<!-- places:start (generated by tools/make_map.py) -->\n    <div class="map">{svg}</div>\n'
             f'    <p class="map-key"><span class="k lived"></span>lived <span class="k visited"></span>visited</p>\n'
             f'    <p class="map-note">Travel more, feel more.</p>\n    <!-- places:end -->')
    t = INDEX.read_text(encoding="utf-8")
    a, b = t.index("<!-- places:start"), t.index("<!-- places:end -->") + len("<!-- places:end -->")
    INDEX.write_text(t[:a] + block + t[b:], encoding="utf-8")
    print(f"updated index.html: {len(dots)} dots, {len(PLACES)} places, {len(countries)} countries:", ", ".join(countries))


if __name__ == "__main__":
    main()
