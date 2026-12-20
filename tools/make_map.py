"""Builds the zoomable 'Places' map (dots only, no country borders).

Edit the PLACES list, then run:  python3 tools/make_map.py
It writes assets/map.js (land mask + places + drawing code) and the map block in index.html.
Land outline: Natural Earth 1:50m land (public domain), tools/data/ne_50m_land.geojson
The map window reaches down to the equator so the whole South China Sea is included.
"""
import base64, hashlib, json, math, pathlib, re
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parent.parent
LAND = ROOT / "tools" / "data" / "ne_50m_land.geojson"
JS_OUT = ROOT / "assets" / "map.js"
CODE = ROOT / "tools" / "map_code.js"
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
    ("Guizhou", "China", 26.65, 106.63, "visited"),
    ("Qinhuangdao", "China", 39.94, 119.60, "visited"),
    ("Jinan", "China", 36.65, 117.12, "visited"),
    ("Penglai", "China", 37.81, 120.76, "visited"),
    ("Mallorca", "Spain", 39.62, 2.95, "visited"),
    ("San Sebastián", "Spain", 43.32, -1.98, "visited"),
    ("Bilbao", "Spain", 43.26, -2.93, "visited"),
    ("Madrid", "Spain", 40.42, -3.70, "visited"),
    ("Valencia", "Spain", 39.47, -0.38, "visited"),
    ("Zurich, Interlaken and Grindelwald", "Switzerland", 46.95, 8.20, "visited"),
]

LIVED_NOTE = {"Dalian": "lived 2013 to 2017", "Tianjin": "lived 2017 to 2023", "Tarragona": "living here since 2023"}
LIVED_NOTE_ZH = {"Dalian": "2013 至 2017 年在这里生活", "Tianjin": "2017 至 2023 年在这里生活", "Tarragona": "2023 年起在这里生活"}
LIVED_NOTE_ES = {"Dalian": "viví aquí de 2013 a 2017", "Tianjin": "viví aquí de 2017 a 2023", "Tarragona": "vivo aquí desde 2023"}
COUNTRY = {"China": ("中国", "China"), "Spain": ("西班牙", "España"), "France": ("法国", "Francia"), "Germany": ("德国", "Alemania"),
           "Italy": ("意大利", "Italia"), "the Netherlands": ("荷兰", "Países Bajos"), "Andorra": ("安道尔", "Andorra"), "Switzerland": ("瑞士", "Suiza")}
CITY = {  # English name: (Chinese, Spanish)
    "Dalian": ("大连", "Dalian"), "Tianjin": ("天津", "Tianjin"), "Tarragona": ("塔拉戈纳", "Tarragona"), "Beijing": ("北京", "Pekín"),
    "Shanghai": ("上海", "Shanghái"), "Xi'an": ("西安", "Xi'an"), "Barcelona": ("巴塞罗那", "Barcelona"), "Zaragoza": ("萨拉戈萨", "Zaragoza"),
    "Lyon": ("里昂", "Lyon"), "Paris": ("巴黎", "París"), "Lindau": ("林道", "Lindau"), "Berlin": ("柏林", "Berlín"), "Delft": ("代尔夫特", "Delft"),
    "Seville": ("塞维利亚", "Sevilla"), "Granada": ("格拉纳达", "Granada"), "Sicily": ("西西里", "Sicilia"), "Naples": ("那不勒斯", "Nápoles"),
    "Aachen": ("亚琛", "Aquisgrán"), "Cologne": ("科隆", "Colonia"), "Rennes": ("雷恩", "Rennes"), "Nantes": ("南特", "Nantes"),
    "Andorra": ("安道尔", "Andorra"), "Xinjiang": ("新疆", "Xinjiang"), "Kunming": ("昆明", "Kunming"), "Sanya": ("三亚", "Sanya"),
    "Shenyang": ("沈阳", "Shenyang"), "Xiamen": ("厦门", "Xiamen"), "Guizhou": ("贵州", "Guizhou"), "Qinhuangdao": ("秦皇岛", "Qinhuangdao"), "Jinan": ("济南", "Jinan"), "Penglai": ("蓬莱", "Penglai"), "Mallorca": ("马略卡岛", "Mallorca"), "San Sebastián": ("圣塞巴斯蒂安", "San Sebastián"),
    "Bilbao": ("毕尔巴鄂", "Bilbao"), "Madrid": ("马德里", "Madrid"), "Valencia": ("瓦伦西亚", "Valencia"),
    "Zurich, Interlaken and Grindelwald": ("苏黎世、因特拉肯和格林德瓦", "Zúrich, Interlaken y Grindelwald"),
}

LON0, LON1, LAT0, LAT1 = -14, 146, 0, 62   # map window in degrees
CELL = 0.2                                  # land mask resolution in degrees


def land_mask():
    w, h = round((LON1 - LON0) / CELL), round((LAT1 - LAT0) / CELL)
    im = Image.new("1", (w, h), 0)
    d = ImageDraw.Draw(im)
    to_px = lambda ring: [((lon - LON0) / CELL, (LAT1 - lat) / CELL) for lon, lat in ring]
    data = json.loads(LAND.read_text())
    for f in data["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in polys:
            ring = poly[0]
            if max(p[0] for p in ring) < LON0 - 1 or min(p[0] for p in ring) > LON1 + 1:
                continue
            d.polygon(to_px(ring), fill=1)
            for hole in poly[1:]:
                d.polygon(to_px(hole), fill=0)
    bits = im.tobytes()          # 1-bit rows, padded to whole bytes
    return w, h, base64.b64encode(bits).decode()


def stamp_version(path, name):
    """Give index.html a new ?v= for this file whenever its content changes, so browsers never show an old copy."""
    index = path.parent.parent / "index.html"
    v = hashlib.sha1(path.read_bytes()).hexdigest()[:8]
    t = index.read_text(encoding="utf-8")
    index.write_text(re.sub(r"assets/" + re.escape(name) + r"\?v=[0-9a-zA-Z]+", "assets/" + name + "?v=" + v, t), encoding="utf-8")


def main():
    w, h, b64 = land_mask()
    places = []
    for name, country, lat, lon, kind in PLACES:
        cz, ce = CITY.get(name, (name, name)); kz, ke = COUNTRY.get(country, (country, country))
        en = f"{name}, {country}" if name != country else name
        zh = cz if name == country or kz == "中国" else kz + cz
        es = f"{ce}, {ke}" if name != country else ce
        if kind == "lived":
            en += " \u00b7 " + LIVED_NOTE.get(name, "lived")
            zh += " \u00b7 " + LIVED_NOTE_ZH.get(name, "在这里生活过")
            es += " \u00b7 " + LIVED_NOTE_ES.get(name, "viví aquí")
        places.append({"n": {"en": en, "zh": zh, "es": es}, "lat": lat, "lon": lon, "k": kind})
    journey = [{"lat": p[2], "lon": p[3]} for p in PLACES if p[4] == "lived"]
    cfg = {"lon0": LON0, "lon1": LON1, "lat0": LAT0, "lat1": LAT1, "cell": CELL, "w": w, "h": h, "mask": b64,
           "places": places, "journey": journey}
    JS_OUT.write_text("/* generated by tools/make_map.py */\nvar MAPCFG = " + json.dumps(cfg, ensure_ascii=False) + ";\n" + CODE.read_text(encoding="utf-8"), encoding="utf-8")
    block = ('<!-- places:start (generated by tools/make_map.py) -->\n'
             '    <div class="map" id="placesMap">\n'
             '      <canvas></canvas><div class="map-pins"></div><div class="map-tip"></div>\n'
             '      <div class="map-ctrl"><button type="button" data-z="in" aria-label="Zoom in">+</button>'
             '<button type="button" data-z="out" aria-label="Zoom out">&minus;</button>'
             '<button type="button" data-z="reset" aria-label="Reset map">&#8634;</button></div>\n'
             '    </div>\n'
             '    <p class="map-key"><span class="k lived"></span><span data-i18n="mk_lived">lived</span> <span class="k visited"></span><span data-i18n="mk_visited">visited</span>'
             '<span class="map-hint" data-i18n="mk_hint">drag to move, pinch or use + and &minus; to zoom</span></p>\n'
             '    <p class="map-note" data-i18n="mk_note">Travel more, feel more.</p>\n'
             '    <!-- places:end -->')
    t = INDEX.read_text(encoding="utf-8")
    a, b = t.index("<!-- places:start"), t.index("<!-- places:end -->") + len("<!-- places:end -->")
    INDEX.write_text(t[:a] + block + t[b:], encoding="utf-8")
    countries = sorted({p[1] for p in PLACES}, key=lambda c: c.replace("the ", ""))
    print(f"map.js: mask {w}x{h}, {len(PLACES)} places, {len(countries)} countries:", ", ".join(countries), f"({JS_OUT.stat().st_size//1024} KB)")


if __name__ == "__main__":
    main()
    stamp_version(JS_OUT, "map.js")
