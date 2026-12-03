from datetime import datetime
import math
import re
import os
from urllib.parse import quote
from html import unescape
import io
import json
import zipfile
import xml.etree.ElementTree as ET
import requests
import streamlit as st

st.set_page_config(page_title="AUTO PRO WORLD", page_icon="🔥", layout="wide")

LANGS = {
    "Русский 🇷🇺": {"t1": "Маршрут и топливо", "s1": "Расстояние, расход и стоимость", "t2": "🛃 2. РАСТАМОЖКА", "s2": "Год 1900–2026 и мотор", "t3": "⛽ 3. ЦЕНЫ АЗС", "s3": "Логотипы и поиск рядом", "t4": "🧭 4. КАРТА", "s4": "Режим держателя + GPS", "make": "1. Марка", "model": "2. Модель", "rest": "3. Кузов (Дорест/Рест)", "eng": "4. Двигатель", "fuel": "Топливо", "cons": "Расход (л/100км)", "curr": "Валюта", "spd": "Ср. скорость (км/ч)", "from": "Откуда", "to": "Куда", "calc": "Рассчитать путь", "dist": "Расстояние", "time": "Время в пути", "liters": "Уйдёт топлива", "cost": "Стоимость поездки"},
    "Українська 🇺🇦": {"t1": "🔥 1. КАЛЬКУЛЯТОР", "s1": "Відстань, літри та ціна", "t2": "🛃 2. РОЗМИТНЕННЯ", "s2": "Рік 1900–2026 та мотор", "t3": "⛽ 3. ЦІНИ АЗС", "s3": "Логотипи та пошук поруч", "t4": "🧭 4. КАРТА", "s4": "Режим тримача + GPS", "make": "1. Марка", "model": "2. Модель", "rest": "3. Кузов (Дорест/Рест)", "eng": "4. Двигун", "fuel": "Пальне", "cons": "Витрата (л/100км)", "curr": "Валюта", "spd": "Сер. швидкість (км/год)", "from": "Звідки", "to": "Куди", "calc": "Розрахувати шлях", "dist": "Відстань", "time": "Час у дорозі", "liters": "Піде пального", "cost": "Вартість поїздки"},
    "English 🇬🇧": {"t1": "🔥 1. TRIP CALC", "s1": "Distance, fuel & cost", "t2": "🛃 2. CUSTOMS", "s2": "Year 1900–2026 & engine", "t3": "⛽ 3. FUEL PRICES", "s3": "Brands & nearby search", "t4": "🧭 4. DRIVE MAP", "s4": "Car mount + GPS speed", "make": "1. Make", "model": "2. Model", "rest": "3. Body (Pre/Facelift)", "eng": "4. Engine", "fuel": "Fuel", "cons": "Consumption (L/100km)", "curr": "Currency", "spd": "Avg speed (km/h)", "from": "From", "to": "To", "calc": "Calculate Trip", "dist": "Distance", "time": "Travel time", "liters": "Fuel needed", "cost": "Trip cost"},
    "Polski 🇵🇱": {"t1": "🔥 1. KALKULATOR", "s1": "Dystans, paliwo i koszt", "t2": "🛃 2. AKCYZA / CŁO", "s2": "Rok 1900–2026 i silnik", "t3": "⛽ 3. CENY STACJI", "s3": "Marki i stacje w pobliżu", "t4": "🧭 4. MAPA JAZDY", "s4": "Uchwyt + prędkość GPS", "make": "1. Marka", "model": "2. Model", "rest": "3. Nadwozie", "eng": "4. Silnik", "fuel": "Paliwo", "cons": "Spalanie (L/100km)", "curr": "Waluta", "spd": "Prędkość śr.", "from": "Skąd", "to": "Dokąd", "calc": "Oblicz trasę", "dist": "Dystans", "time": "Czas jazdy", "liters": "Zużycie paliwa", "cost": "Koszt podróży"},
    "Deutsch 🇩🇪": {"t1": "🔥 1. RECHNER", "s1": "Strecke, Kraftstoff & Preis", "t2": "🛃 2. ZOLLRECHNER", "s2": "Baujahr 1900–2026", "t3": "⛽ 3. TANKSTELLEN", "s3": "Marken & Umkreissuche", "t4": "🧭 4. FAHRKARTE", "s4": "Halterung + GPS Tacho", "make": "1. Marke", "model": "2. Modell", "rest": "3. Karosserie", "eng": "4. Motor", "fuel": "Kraftstoff", "cons": "Verbrauch (L/100km)", "curr": "Währung", "spd": "Tempo", "from": "Von", "to": "Nach", "calc": "Route berechnen", "dist": "Entfernung", "time": "Fahrzeit", "liters": "Kraftstoffbedarf", "cost": "Fahrtkosten"},
    "Español 🇪🇸": {"t1": "🔥 1. CALCULADORA", "s1": "Distancia, litros y precio", "t2": "🛃 2. ADUANAS", "s2": "Año 1900–2026 y motor", "t3": "⛽ 3. GASOLINERAS", "s3": "Marcas y búsqueda cerca", "t4": "🧭 4. MAPA AUTO", "s4": "Soporte + GPS velocímetro", "make": "1. Marca", "model": "2. Modelo", "rest": "3. Carrocería", "eng": "4. Motor", "fuel": "Combustible", "cons": "Consumo (L/100km)", "curr": "Moneda", "spd": "Velocidad", "from": "Origen", "to": "Destino", "calc": "Calcular ruta", "dist": "Distancia", "time": "Tiempo", "liters": "Combustible", "cost": "Costo total"},
    "Français 🇫🇷": {"t1": "🔥 1. CALCULATEUR", "s1": "Distance, litres et prix", "t2": "🛃 2. DOUANE AUTO", "s2": "Année 1900–2026", "t3": "⛽ 3. STATIONS", "s3": "Prix et recherche proche", "t4": "🧭 4. CARTE GPS", "s4": "Mode voiture + compteur", "make": "1. Marque", "model": "2. Modèle", "rest": "3. Carrosserie", "eng": "4. Moteur", "fuel": "Carburant", "cons": "Conso (L/100km)", "curr": "Devise", "spd": "Vitesse", "from": "Départ", "to": "Arrivée", "calc": "Calculer", "dist": "Distance", "time": "Temps", "liters": "Carburant", "cost": "Coût du trajet"},
}

st.markdown("""<style>
    .stApp { background:radial-gradient(ellipse at 4% -8%, rgba(199,239,91,.13), transparent 32%), radial-gradient(ellipse at 96% 14%, rgba(74,190,164,.075), transparent 31%), linear-gradient(150deg,#0b100d 0%,#101813 48%,#0b100d 100%); }
    [data-testid="stHeader"] { background:transparent; }
    .block-container { max-width:1160px; padding-top:1.1rem; padding-bottom:2.5rem; }
    .block-container { animation:page-enter .35s ease-out both; }
    @keyframes page-enter { from { opacity:.7; transform:translateY(5px); } to { opacity:1; transform:translateY(0); } }
    .brand { display:flex; align-items:center; gap:12px; min-height:46px; color:#f0f2ed; font-size:21px; font-weight:750; letter-spacing:.04em; }
    .brand-mark { display:grid; place-items:center; width:40px; height:40px; border-radius:14px; background:linear-gradient(145deg,#e1fa8d,#b1db48); color:#172010; font-size:19px; box-shadow:0 6px 22px rgba(191,231,85,.2); }
    .brand-sub { color:#a9b6a9; font-size:12px; font-weight:450; letter-spacing:0; margin-top:2px; }
    .section-heading { position:relative; overflow:hidden; border:1px solid #3a4a3c; border-left:3px solid #c8eb63; background:linear-gradient(105deg,rgba(35,49,35,.95),rgba(20,29,24,.92) 68%,rgba(20,39,34,.84)); border-radius:17px; padding:17px 20px; margin:8px 0 20px; color:#f2f5ed; font-size:17px; font-weight:740; box-shadow:0 14px 36px rgba(0,0,0,.2); }
    .res-grid { display:grid; grid-template-columns:repeat(2,minmax(0,1fr)); gap:10px; margin-top:12px; }
    .res-card { background:linear-gradient(145deg,rgba(30,42,31,.96),rgba(18,25,20,.98)); border:1px solid #334136; border-radius:17px; padding:16px; min-width:0; box-shadow:0 10px 26px rgba(0,0,0,.17); transition:transform .2s ease,border-color .2s ease,box-shadow .2s ease; }
    .res-card:hover { transform:translateY(-2px); border-color:#899c59; box-shadow:0 14px 30px rgba(0,0,0,.23); }
    .res-lbl { font-size:11px; color:#a6b1a6; letter-spacing:.045em; }
    .res-val { font-size:clamp(18px,4vw,23px); font-weight:750; color:#edf1eb; overflow-wrap:anywhere; }
    .res-val.hl { color:#d6f36a; }
    .trip-results { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:10px; margin-top:12px; }
    .stButton>button { min-height:44px; border-radius:12px; font-weight:650; transition:transform .16s ease, box-shadow .16s ease, background-color .16s ease; }
    .stButton>button:hover { transform:translateY(-1px); box-shadow:0 5px 16px rgba(0,0,0,.2); }
    html { scroll-behavior:smooth; }
    @media (prefers-reduced-motion: reduce) { *, *::before, *::after { scroll-behavior:auto !important; animation:none !important; transition:none !important; } }
    [data-testid="stSegmentedControl"] { margin:9px 0 20px; padding:4px; border:1px solid #29372d; border-radius:15px; background:rgba(14,21,16,.8); box-shadow:0 8px 24px rgba(0,0,0,.16); }
    [data-testid="stSegmentedControl"] button { min-height:44px; border-radius:11px; font-weight:650; transition:background .18s ease,color .18s ease,transform .18s ease; }
    [data-testid="stSegmentedControl"] button[aria-checked="true"] { background:linear-gradient(140deg,#d7f274,#b5dc4b); color:#182014; box-shadow:0 4px 16px rgba(185,224,75,.17); }
    [data-testid="stWidgetLabel"] p { color:#c0c9bd; font-weight:600; }
    div[data-baseweb="input"] input, div[data-baseweb="select"] > div, div[data-baseweb="textarea"] textarea { border-color:#354438; }
    .stLinkButton a, .stButton button { border-radius:13px; }
    [data-testid="stMetric"] { background:#171e18; border:1px solid #29332b; border-radius:14px; padding:14px; }
    @media (max-width:700px) { .block-container { padding-left:.8rem; padding-right:.8rem; padding-top:.65rem; } .brand { font-size:18px; } .trip-results { grid-template-columns:repeat(2,minmax(0,1fr)); gap:8px; } .res-grid { grid-template-columns:1fr; } .section-heading { padding:13px 15px; } [data-testid="stSegmentedControl"] button { min-height:42px; font-size:12px; padding-left:5px; padding-right:5px; } }
</style>""", unsafe_allow_html=True)
@st.cache_data(ttl=1800)
@st.cache_data(ttl=600)
def get_live_azs_prices():
    networks = {
        "OKKO": {"bg": "#008542", "fg": "#ffffff", "a95": None, "dt": None, "lpg": None, "curr": "грн", "region": "Украина", "slug": "okko"},
        "WOG": {"bg": "#009639", "fg": "#ffed00", "a95": None, "dt": None, "lpg": None, "curr": "грн", "region": "Украина", "slug": "wog"},
        "UPG": {"bg": "#1e3a8a", "fg": "#38bdf8", "a95": None, "dt": None, "lpg": None, "curr": "грн", "region": "Украина", "slug": "upg"},
        "SOCAR": {"bg": "#0f172a", "fg": "#ef4444", "a95": None, "dt": None, "lpg": None, "curr": "грн", "region": "Украина", "slug": "socar"},
        "SHELL": {"bg": "#fbce07", "fg": "#dd1d21", "a95": None, "dt": None, "lpg": None, "curr": "грн", "region": "Украина", "slug": "shell"},
        "УКРНАФТА": {"bg": "#0284c7", "fg": "#ffffff", "a95": None, "dt": None, "lpg": None, "curr": "грн", "region": "Украина", "slug": "ukrnafta"},
        "БРСМ-НАФТА": {"bg": "#dc2626", "fg": "#ffffff", "a95": None, "dt": None, "lpg": None, "curr": "грн", "region": "Украина", "slug": "brsm-nafta"},
        "ORLEN (EU)": {"bg": "#e11d48", "fg": "#ffffff", "a95": None, "dt": None, "lpg": None, "curr": "€", "region": "Польша / EU", "slug": ""},
        "ARAL / BP (EU)": {"bg": "#1d4ed8", "fg": "#ffffff", "a95": None, "dt": None, "lpg": None, "curr": "€", "region": "Германия / EU", "slug": ""},
        "CIRCLE K (EU)": {"bg": "#b91c1c", "fg": "#facc15", "a95": None, "dt": None, "lpg": None, "curr": "€", "region": "Европа", "slug": ""},
    }
    country_by_network = {
        "OKKO": "Украина",
        "WOG": "Украина",
        "UPG": "Украина",
        "SOCAR": "Украина",
        "SHELL": "Украина",
        "УКРНАФТА": "Украина",
        "БРСМ-НАФТА": "Украина",
        "ORLEN (EU)": "Польша",
        "ARAL / BP (EU)": "Германия",
        "CIRCLE K (EU)": "Европа (страна не указана)",
    }
    for network_name, info in networks.items():
        info["country"] = country_by_network[network_name]

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "uk-UA,uk;q=0.9,ru;q=0.8",
    }
    # Источник 1: Общая сводная таблица цен по операторам Украины (Minfin)
    try:
        r_all = requests.get("https://minfin.com.ua", headers=headers, timeout=6)
        if r_all.status_code == 200:
            txt = re.sub(r"<[^>]+>", " ", r_all.text)
            txt = re.sub(r"\s+", " ", txt)
            patterns = {
                "OKKO": r"OKKO\s+(\d{2,3}[.,]\d{2})\s+(\d{2,3}[.,]\d{2})\s+(\d{2,3}[.,]\d{2})",
                "WOG": r"WOG\s+(\d{2,3}[.,]\d{2})\s+(\d{2,3}[.,]\d{2})\s+(\d{2,3}[.,]\d{2})",
                "UPG": r"UPG\s+(\d{2,3}[.,]\d{2})\s+(\d{2,3}[.,]\d{2})\s+(\d{2,3}[.,]\d{2})",
                "SOCAR": r"SOCAR\s+(\d{2,3}[.,]\d{2})\s+(\d{2,3}[.,]\d{2})\s+(\d{2,3}[.,]\d{2})",
                "SHELL": r"Shell\s+(\d{2,3}[.,]\d{2})\s+(\d{2,3}[.,]\d{2})\s+(\d{2,3}[.,]\d{2})",
                "УКРНАФТА": r"Укрнафта\s+(\d{2,3}[.,]\d{2})\s+(\d{2,3}[.,]\d{2})\s+(\d{2,3}[.,]\d{2})",
                "БРСМ-НАФТА": r"БРСМ-Нафта\s+(\d{2,3}[.,]\d{2})\s+(\d{2,3}[.,]\d{2})\s+(\d{2,3}[.,]\d{2})",
            }
            for net_k, pat in patterns.items():
                m = re.search(pat, txt, re.I)
                if m:
                    vals = [float(x.replace(",", ".")) for x in m.groups()]
                    if len(vals) >= 3:
                        networks[net_k]["a95"] = vals[0]
                        networks[net_k]["dt"] = vals[1]
                        networks[net_k]["lpg"] = vals[2]
                        networks[net_k]["region"] = f"Live ({datetime.now().strftime('%H:%M')})"
    except Exception:
        pass

    # Источник 2: Индивидуальные страницы сетей (если сводная не отдала)
    for key, info in networks.items():
        slug = info.get("slug")
        if not slug or "Live" in info["region"]:
            continue
        try:
            resp = requests.get(f"https://minfin.com.ua{slug}/", headers=headers, timeout=5)
            if resp.status_code == 200:
                clean_h = re.sub(r"<[^>]+>", " ", resp.text)
                m_a95 = re.search(r"А-95\s+(\d{2,3}[.,]\d{2})", clean_h)
                m_dt = re.search(r"Дизельное топливо\s+(\d{2,3}[.,]\d{2})", clean_h)
                m_lpg = re.search(r"Газ автомобильный\s+(\d{2,3}[.,]\d{2})", clean_h)
                if m_a95:
                    networks[key]["a95"] = float(m_a95.group(1).replace(",", "."))
                if m_dt:
                    networks[key]["dt"] = float(m_dt.group(1).replace(",", "."))
                if m_lpg:
                    networks[key]["lpg"] = float(m_lpg.group(1).replace(",", "."))
                if m_a95 or m_dt:
                    networks[key]["region"] = f"Live ({datetime.now().strftime('%H:%M')})"
        except Exception:
            pass
    return networks

AZS_NETWORKS = get_live_azs_prices()


@st.cache_data(ttl="30m")
def get_ukraine_city_prices():
    response = requests.get(
        "https://www.nefterynok.info/en/fuel-prices",
        headers={"User-Agent": "AutoPro/2.0 (fuel price display; source attribution shown in app)"},
        timeout=12,
    )
    response.raise_for_status()
    page = response.text
    plain_text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", page))
    plain_text = unescape(plain_text)
    updated_match = re.search(r"Latest price update:\s*(\d{2}\.\d{2}\.\d{4}\s+\d{2}:\d{2})", plain_text, re.I)
    city_rows = {}

    for table_match in re.finditer(r"<table\b[^>]*>(.*?)</table>", page, re.I | re.S):
        table_html = table_match.group(1)
        caption_match = re.search(r"<caption\b[^>]*>(.*?)</caption>", table_html, re.I | re.S)
        if not caption_match:
            continue
        caption = unescape(re.sub(r"<[^>]+>", " ", caption_match.group(1)))
        city_match = re.search(r"Retail fuel prices in\s+(.+?),\s*UAH per litre", caption, re.I)
        if not city_match:
            continue
        city = city_match.group(1).strip()
        rows = []
        for row_match in re.finditer(r"<tr\b[^>]*data-operator-row[^>]*>(.*?)</tr>", table_html, re.I | re.S):
            row_html = row_match.group(1)
            name_match = re.search(r"<span\b[^>]*class=\"[^\"]*\boperator-name\b[^\"]*\"[^>]*>(.*?)</span>", row_html, re.I | re.S)
            if not name_match:
                continue
            network = unescape(re.sub(r"<[^>]+>", "", name_match.group(1))).strip()
            prices = {"a95": None, "a92": None, "diesel": None, "lpg": None}
            for price_match in re.finditer(
                r"<span\b(?=[^>]*class=\"[^\"]*\bfuel-price\b[^\"]*\")(?=[^>]*data-fuel=\"([^\"]+)\")[^>]*>(.*?)</span>",
                row_html,
                re.I | re.S,
            ):
                fuel_code = price_match.group(1).lower()
                value = unescape(re.sub(r"<[^>]+>", "", price_match.group(2))).strip().replace(",", ".")
                if fuel_code in prices and value not in {"", "-", "—"}:
                    try:
                        prices[fuel_code] = float(value)
                    except ValueError:
                        pass
            rows.append({"network": network, "prices": prices})
        if rows:
            city_rows[city] = rows

    if not city_rows:
        raise ValueError("Источник не вернул таблицы цен по городам")
    return {
        "cities": city_rows,
        "updated_at": updated_match.group(1) if updated_match else None,
        "fetched_at": datetime.now().strftime("%d.%m.%Y %H:%M"),
    }


@st.cache_data(ttl=1800, show_spinner=False)
def get_city_network_fuel_price(city, network_name, fuel_type):
    fuel_key = {"Бензин": "a95", "Дизель": "diesel", "Газ": "lpg"}.get(fuel_type)
    if not fuel_key:
        return None
    try:
        data = get_ukraine_city_prices()
    except Exception:
        return None
    city = city if city in data["cities"] else next(iter(data["cities"]), None)
    if not city:
        return None
    aliases = {"укрнафта": "ukrnafta", "брсм-нафта": "брсм-нафта", "brsm-nafta": "брсм-нафта"}
    wanted = aliases.get(network_name.casefold(), network_name.casefold())
    for row in data["cities"].get(city, []):
        candidate = aliases.get(row["network"].casefold(), row["network"].casefold())
        if candidate == wanted:
            price = row["prices"].get(fuel_key)
            if price is not None:
                return {"price": float(price), "city": city, "updated_at": data.get("updated_at")}
    return None


@st.cache_data(ttl=600, show_spinner=False)
def get_ukraine_network_average_prices():
    url = "https://index.minfin.com.ua/ua/markets/fuel/tm/"
    response = requests.get(url, headers={"User-Agent": "AutoProWorld/7.0"}, timeout=12)
    response.raise_for_status()
    html = response.text
    aliases = {
        "окко": "OKKO", "okko": "OKKO", "wog": "WOG", "upg": "UPG", "socar": "SOCAR",
        "shell": "SHELL", "укрнафта": "УКРНАФТА", "ukrnafta": "УКРНАФТА",
        "брсм-нафта": "БРСМ-НАФТА", "брсм": "БРСМ-НАФТА",
    }
    result = {}
    for row in re.findall(r"<tr\b[^>]*>(.*?)</tr>", html, re.I | re.S):
        cells = re.findall(r"<td\b[^>]*>(.*?)</td>", row, re.I | re.S)
        if len(cells) < 7:
            continue
        label = re.sub(r"<[^>]+>", " ", cells[0])
        label = re.sub(r"\s+", " ", unescape(label)).strip().casefold()
        network = aliases.get(label)
        if not network:
            continue
        values = []
        for cell in cells[1:]:
            clean = re.sub(r"<[^>]+>", " ", cell).replace("&nbsp;", " ")
            match = re.search(r"(\d{1,3}(?:[ ,.]\d{2})?)", clean)
            values.append(float(match.group(1).replace(" ", "").replace(",", ".")) if match else None)
        if len(values) >= 6:
            result[network] = {"a95": values[2], "dt": values[4], "lpg": values[5]}
    return result


def haversine_km(c1, c2):
    R = 6371.0
    lat1, lon1, lat2, lon2 = math.radians(c1[0]), math.radians(c1[1]), math.radians(c2[0]), math.radians(c2[1])
    dlat, dlon = lat2 - lat1, lon2 - lon1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

@st.cache_data(ttl=86400, show_spinner=False)
def geocode_place(query):
    query = (query or "").strip()
    if len(query) < 2:
        return None
    try:
        response = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": query, "count": 5, "language": "ru", "format": "json"},
            headers={"User-Agent": "AutoProWorld/7.0"},
            timeout=8,
        )
        response.raise_for_status()
        results = response.json().get("results", [])
        if not results:
            return None
        results.sort(key=lambda item: (item.get("name", "").casefold() == query.casefold(), item.get("population", 0)), reverse=True)
        place = results[0]
        return {
            "coordinates": (float(place["latitude"]), float(place["longitude"])),
            "country_code": place.get("country_code"),
            "country": place.get("country"),
            "name": place.get("name"),
        }
    except (requests.RequestException, ValueError, KeyError, TypeError):
        return None


def geocode_city(query):
    place = geocode_place(query)
    return place["coordinates"] if place else None


@st.cache_data(ttl=21600, show_spinner=False)
def get_driving_route(point_a, point_b):
    coordinates = f"{point_a[1]},{point_a[0]};{point_b[1]},{point_b[0]}"
    try:
        response = requests.get(
            f"https://router.project-osrm.org/route/v1/driving/{coordinates}",
            params={"overview": "full", "geometries": "geojson", "steps": "false"},
            headers={"User-Agent": "AutoProWorld/7.0"},
            timeout=25,
        )
        response.raise_for_status()
        data = response.json()
        if data.get("code") != "Ok" or not data.get("routes"):
            return None
        route = data["routes"][0]
        return {"distance_km": round(float(route["distance"]) / 1000, 1), "coordinates": route["geometry"]["coordinates"]}
    except (requests.RequestException, ValueError, KeyError, TypeError):
        return None


@st.cache_data(ttl=86400, show_spinner=False)
def decode_vehicle_vin(vin):
    response = requests.get(
        f"https://vpic.nhtsa.dot.gov/api/vehicles/DecodeVinValuesExtended/{quote(vin)}",
        params={"format": "json"}, timeout=18,
        headers={"User-Agent": "AutoProWorld/8.0"},
    )
    response.raise_for_status()
    rows = response.json().get("Results", [])
    return rows[0] if rows else {}


@st.cache_data(ttl=86400, show_spinner=False)
def get_model_recalls(make, model, year):
    response = requests.get(
        "https://api.nhtsa.gov/recalls/recallsByVehicle",
        params={"make": make, "model": model, "modelYear": year}, timeout=18,
        headers={"User-Agent": "AutoProWorld/8.0"},
    )
    response.raise_for_status()
    return response.json().get("results", [])


def get_regcheck_vehicle(kind, value, username, country_method=None):
    """Vehicle-only lookups through RegCheck; never return registry owner fields to the UI."""
    if kind == "vin":
        url = "https://www.regcheck.org.uk/api/reg.asmx/VinCheck"
        params = {"Vin": value, "username": username}
    else:
        operation = country_method or "Check"
        url = f"https://www.regcheck.org.uk/api/reg.asmx/{operation}"
        params = {"RegistrationNumber": value, "username": username}
    response = requests.post(url, data=params, timeout=20, headers={"User-Agent": "AutoProWorld/9.0"})
    response.raise_for_status()
    root = ET.fromstring(response.content)
    payload = None
    for node in root.iter():
        if node.tag.split("}")[-1].casefold() in ("vehiclejson", "vincheckresult") and node.text:
            payload = json.loads(node.text)
            break
    if payload is None:
        raise ValueError("Поставщик не вернул распознанные данные автомобиля.")
    return payload


def vehicle_only_fields(payload):
    """Whitelist technical attributes; omit owner, address, insurance and legal/financial data."""
    nested = payload.get("vehicleJson") if isinstance(payload.get("vehicleJson"), dict) else {}
    source = {**payload, **nested}

    def value_of(key):
        value = source.get(key)
        if isinstance(value, dict):
            value = value.get("CurrentTextValue") or value.get("Value")
        if value is None or isinstance(value, (dict, list)):
            return None
        return str(value).strip()

    fields = [
        ("Марка", ("MakeDescription", "CarMake", "Make")),
        ("Модель", ("ModelDescription", "CarModel", "Model")),
        ("Описание", ("Description",)), ("Год", ("RegistrationYear", "ModelYear")),
        ("Двигатель", ("Engine", "EngineDescription")),
        ("Объём", ("EngineSize", "DisplacementL")),
        ("Мощность", ("Power",)), ("Топливо", ("FuelType", "FuelTypePrimary")),
        ("Кузов", ("BodyStyle", "BodyClass")),
        ("Коробка", ("Transmission", "TransmissionStyle")),
        ("Привод", ("Drive", "DriveType")), ("Цвет", ("Colour", "Color")),
        ("Страна производства", ("Country",)),
    ]
    result = []
    for label, keys in fields:
        value = next((value_of(key) for key in keys if value_of(key)), None)
        if value:
            result.append((label, value))
    return result


def _amadeus_city_code(access_token, query, api_root):
    query = query.strip()
    if re.fullmatch(r"[A-Za-z]{3}", query):
        return query.upper()
    response = requests.get(
        f"{api_root}/v1/reference-data/locations",
        headers={"Authorization": f"Bearer {access_token}"},
        params={"keyword": query, "subType": "CITY,AIRPORT", "page[limit]": 10},
        timeout=18,
    )
    response.raise_for_status()
    locations = response.json().get("data", [])
    locations.sort(key=lambda row: (row.get("subType") != "CITY", row.get("name", "").casefold() != query.casefold()))
    return locations[0].get("iataCode") if locations else None


def search_amadeus_flights(client_id, client_secret, origin, destination, depart_date, adults, return_date=None, api_root="https://api.amadeus.com"):
    token_response = requests.post(
        f"{api_root}/v1/security/oauth2/token",
        data={"grant_type": "client_credentials", "client_id": client_id, "client_secret": client_secret},
        headers={"Content-Type": "application/x-www-form-urlencoded"}, timeout=18,
    )
    token_response.raise_for_status()
    access_token = token_response.json().get("access_token")
    if not access_token:
        raise ValueError("Amadeus не вернул токен доступа.")
    origin_code = _amadeus_city_code(access_token, origin, api_root)
    destination_code = _amadeus_city_code(access_token, destination, api_root)
    if not origin_code or not destination_code:
        raise ValueError("Не нашёл аэропорт для одного из городов. Попробуй ввести код IATA из 3 букв, например BER.")
    params = {
        "originLocationCode": origin_code, "destinationLocationCode": destination_code,
        "departureDate": depart_date.isoformat(), "adults": adults, "max": 8, "currencyCode": "EUR",
    }
    if return_date:
        params["returnDate"] = return_date.isoformat()
    response = requests.get(
        f"{api_root}/v2/shopping/flight-offers",
        headers={"Authorization": f"Bearer {access_token}"}, params=params, timeout=25,
    )
    response.raise_for_status()
    payload = response.json()
    carriers = payload.get("dictionaries", {}).get("carriers", {})
    offers = []
    for offer in payload.get("data", []):
        itineraries = offer.get("itineraries", [])
        outbound = itineraries[0] if itineraries else {}
        segments = outbound.get("segments", [])
        if not segments:
            continue
        first, last = segments[0], segments[-1]
        offers.append({
            "origin": first.get("departure", {}).get("iataCode", origin_code),
            "destination": last.get("arrival", {}).get("iataCode", destination_code),
            "depart_at": first.get("departure", {}).get("at", ""),
            "arrive_at": last.get("arrival", {}).get("at", ""),
            "airline": carriers.get(first.get("carrierCode"), first.get("carrierCode", "Авиакомпания")),
            "stops": max(0, len(segments) - 1),
            "duration": outbound.get("duration", ""),
            "price": offer.get("price", {}).get("grandTotal", offer.get("price", {}).get("total", "—")),
            "currency": offer.get("price", {}).get("currency", "EUR"),
            "passengers": len(offer.get("travelerPricings", [])) or adults,
        })
    offers.sort(key=lambda item: float(item["price"]) if str(item["price"]).replace(".", "", 1).isdigit() else float("inf"))
    return origin_code, destination_code, offers


def search_ferrygate(key, origin, destination, travel_date, passengers, vehicle_make="", vehicle_model=""):
    base_url = "https://api.ferrygate.com/api"
    headers = {"Authorization": f"Bearer {key}", "Accept-Language": "en"}
    routes_response = requests.get(f"{base_url}/journey", headers=headers, timeout=20)
    routes_response.raise_for_status()
    routes = routes_response.json()

    def route_text(route, side):
        port = route.get(side) or {}
        return " ".join(str(part) for part in (port.get("port_name"), port.get("city"), port.get("port_code")) if part).casefold()

    from_query, to_query = origin.strip().casefold(), destination.strip().casefold()
    candidates = []
    for route in routes:
        route_name = str(route.get("name", "")).casefold()
        from_text, to_text = route_text(route, "origin"), route_text(route, "destination")
        if from_query in from_text and to_query in to_text or from_query in route_name and to_query in route_name:
            candidates.append(route)
    if not candidates:
        raise ValueError("Не нашёл паромный маршрут в каталоге. Введи названия портов, а не городов вдали от моря.")

    vehicle_code = None
    if vehicle_make and vehicle_model:
        vehicle_response = requests.get(f"{base_url}/vehicle-data", headers=headers, timeout=20)
        vehicle_response.raise_for_status()
        vehicle_rows = vehicle_response.json()
        make_norm, model_norm = vehicle_make.casefold(), vehicle_model.casefold()
        found_vehicle = next((row for row in vehicle_rows if (row.get("brand", {}).get("name", "").casefold() == make_norm and row.get("model", "").casefold() == model_norm)), None)
        if not found_vehicle:
            raise ValueError(f"В каталоге паромного перевозчика не нашёл {vehicle_make} {vehicle_model}; поиск с машиной не запущен.")
        vehicle_code = found_vehicle.get("code")

    results = []
    for route in candidates[:12]:
        schedule_response = requests.get(f"{base_url}/journey/{quote(str(route.get('id', '')))}", headers=headers, timeout=20)
        schedule_response.raise_for_status()
        schedule_rows = schedule_response.json()
        outward = next((row for row in schedule_rows if row.get("direction") == "Outward"), {}) if isinstance(schedule_rows, list) else {}
        departure = next((item for item in outward.get("departure", []) if item.get("depart") == travel_date.isoformat()), None)
        if not departure:
            continue
        passenger_rows = [{"order": i + 1, "type": "Adult", "param": "A"} for i in range(passengers)]
        request_body = {"request": {
            "company": (route.get("provider") or {}).get("name", ""),
            "depart_code": (route.get("origin") or {}).get("port_code", ""),
            "arrive_code": (route.get("destination") or {}).get("port_code", ""),
            "out_journey_id": route.get("id"), "out_at": departure.get("depart"),
            "out_time": departure.get("time"),
        }, "passengers": passenger_rows}
        if vehicle_code:
            request_body["vehicle"] = {"code": vehicle_code}
        availability_response = requests.post(f"{base_url}/availability", headers={**headers, "Content-Type": "application/json"}, json=request_body, timeout=25)
        availability_response.raise_for_status()
        availabilities = availability_response.json()
        for item in availabilities if isinstance(availabilities, list) else []:
            tariffs = item.get("tariffs", [])
            ticket_tariff = next((tariff for tariff in tariffs if tariff.get("type") == "Ticket"), tariffs[0] if tariffs else {})
            results.append({
                "route": route.get("name", "Паромный маршрут"),
                "operator": ((item.get("company") or {}).get("title") or (item.get("company") or {}).get("name") or "Перевозчик"),
                "ship": item.get("ship_name", ""),
                "depart_at": item.get("depart_at", ""), "arrive_at": item.get("arrive_at", ""),
                "duration": item.get("duration"), "price": ticket_tariff.get("amount"),
                "currency": ticket_tariff.get("currency", ""), "vehicle": bool(vehicle_code),
                "available": item.get("places", []),
            })
    results.sort(key=lambda item: float(item["price"]) if item.get("price") is not None else float("inf"))
    return results


@st.cache_data(ttl=31536000, show_spinner=False)
def get_country_boundaries():
    url = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_admin_0_countries.geojson"
    response = requests.get(url, headers={"User-Agent": "AutoProWorld/7.0"}, timeout=20)
    response.raise_for_status()
    features = response.json().get("features", [])
    boundaries = []
    for feature in features:
        props = feature.get("properties", {})
        code = props.get("ISO_A2_EH") or props.get("ISO_A2")
        if not code or code == "-99":
            continue
        geometry = feature.get("geometry") or {}
        polygons = geometry.get("coordinates", [])
        if geometry.get("type") == "Polygon":
            polygons = [polygons]
        for polygon in polygons:
            if not polygon or not polygon[0]:
                continue
            ring = polygon[0]
            xs, ys = [point[0] for point in ring], [point[1] for point in ring]
            boundaries.append((code, props.get("NAME_RU") or props.get("ADMIN") or code, min(xs), min(ys), max(xs), max(ys), ring))
    return boundaries


def _point_in_ring(lon, lat, ring):
    inside = False
    j = len(ring) - 1
    for i, point in enumerate(ring):
        xi, yi = point[0], point[1]
        xj, yj = ring[j][0], ring[j][1]
        if (yi > lat) != (yj > lat):
            crossing = (xj - xi) * (lat - yi) / ((yj - yi) or 1e-12) + xi
            if lon < crossing:
                inside = not inside
        j = i
    return inside


def _country_at(lon, lat, boundaries):
    for code, name, min_x, min_y, max_x, max_y, ring in boundaries:
        if min_x <= lon <= max_x and min_y <= lat <= max_y and _point_in_ring(lon, lat, ring):
            return code
    return None


def _route_point_at(target_km, route_points, cumulative_km):
    import bisect
    i = max(1, bisect.bisect_left(cumulative_km, target_km))
    i = min(i, len(route_points) - 1)
    start, end = cumulative_km[i - 1], cumulative_km[i]
    fraction = 0 if end == start else (target_km - start) / (end - start)
    return (route_points[i - 1][0] + (route_points[i][0] - route_points[i - 1][0]) * fraction,
            route_points[i - 1][1] + (route_points[i][1] - route_points[i - 1][1]) * fraction)


@st.cache_data(ttl=21600, show_spinner=False)
def get_country_segments(route_coordinates, distance_km):
    boundaries = get_country_boundaries()
    points = [(float(lat), float(lon)) for lon, lat in route_coordinates]
    if len(points) < 2 or distance_km <= 0:
        return []
    cumulative = [0.0]
    for a, b in zip(points, points[1:]):
        cumulative.append(cumulative[-1] + haversine_km(a, b))
    length = cumulative[-1]
    if length <= 0:
        return []
    sample_step = 10.0
    segments = {}
    sample_count = max(1, math.ceil(distance_km / sample_step))
    for index in range(sample_count):
        start_km = distance_km * index / sample_count
        end_km = distance_km * (index + 1) / sample_count
        point = _route_point_at(((start_km + end_km) / 2) * length / distance_km, points, cumulative)
        code = _country_at(point[1], point[0], boundaries) or "??"
        segments[code] = segments.get(code, 0.0) + end_km - start_km
    names = {code: name for code, name, *_ in boundaries}
    return [{"country_code": code, "country": names.get(code, code), "distance_km": round(km, 1)} for code, km in segments.items()]


@st.cache_data(ttl=86400, show_spinner=False)
def get_eu_fuel_prices():
    url = "https://energy.ec.europa.eu/document/download/906e60ca-8b6a-44e7-8589-652854d2fd3f_en?filename=Weekly_Oil_Bulletin_Prices_History_maticni_4web.xlsx"
    response = requests.get(url, headers={"User-Agent": "AutoProWorld/7.0"}, timeout=30)
    response.raise_for_status()
    workbook = zipfile.ZipFile(io.BytesIO(response.content))
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    strings = []
    if "xl/sharedStrings.xml" in workbook.namelist():
        shared = ET.fromstring(workbook.read("xl/sharedStrings.xml"))
        strings = ["".join(node.text or "" for node in item.findall(".//m:t", ns)) for item in shared.findall("m:si", ns)]

    def column_index(cell_ref):
        value = 0
        for char in cell_ref:
            if char.isalpha():
                value = value * 26 + ord(char.upper()) - 64
            else:
                break
        return value

    sheet = ET.fromstring(workbook.read("xl/worksheets/sheet1.xml"))
    rows = sheet.find("m:sheetData", ns).findall("m:row", ns)
    header_values = {}
    if rows:
        for cell in rows[0].findall("m:c", ns):
            value = cell.find("m:v", ns)
            if value is not None:
                text = value.text or ""
                if cell.attrib.get("t") == "s":
                    try:
                        text = strings[int(text)]
                    except (ValueError, IndexError):
                        text = ""
                header_values[column_index(cell.attrib["r"])] = text
    country_cols = {}
    for row in rows[3:]:
        row_values = {}
        for cell in row.findall("m:c", ns):
            value = cell.find("m:v", ns)
            if value is None:
                continue
            text = value.text or ""
            if cell.attrib.get("t") == "s":
                try:
                    text = strings[int(text)]
                except (ValueError, IndexError):
                    continue
            row_values[column_index(cell.attrib["r"])] = text
        date_serial = row_values.get(1)
        if not date_serial:
            continue
        try:
            date = datetime(1899, 12, 30) + __import__("datetime").timedelta(days=float(date_serial))
        except (ValueError, OverflowError):
            continue
        current = {}
        for col, code in row_values.items():
            if col < 2 or not re.fullmatch(r"[A-Z]{2}_", str(code)):
                continue
            has_exchange_rate = "exchange_rate" in str(header_values.get(col + 1, ""))
            first_price_col = col + (2 if has_exchange_rate else 1)
            def per_litre(offset):
                try:
                    return float(row_values[first_price_col + offset]) / 1000
                except (ValueError, TypeError, KeyError):
                    return None
            petrol, diesel, lpg = per_litre(0), per_litre(1), per_litre(5)
            if petrol is None and diesel is None and lpg is None:
                continue
            current[code[:2]] = {"petrol": petrol, "diesel": diesel, "lpg": lpg}
        if current:
            country_cols = {"date": date.strftime("%d.%m.%Y"), "prices": current}
            break
    if not country_cols:
        raise ValueError("В бюллетене ЕС не нашлись актуальные цены")
    return country_cols
def find_nearby_azs(lat, lon, brand_name=None):
    query = f'[out:json][timeout:10];node["amenity"="fuel"](around:6000,{lat},{lon});out body;'
    try:
        elements = requests.post("https://overpass-api.de", data={"data": query}, timeout=10).json().get("elements", [])
    except Exception:
        return []
    res = []
    for el in elements:
        tags = el.get("tags", {})
        name = tags.get("name") or tags.get("brand") or "АЗС"
        brand = tags.get("brand", "")
        title = f"{brand} ({name})" if brand and brand.lower() not in name.lower() else name
        if brand_name and brand_name != "ВСЕ":
            b_clean = brand_name.split(" ")[0].lower()
            if b_clean not in title.lower() and b_clean not in tags.get("operator", "").lower(): continue
        res.append({"name": title, "lat": el.get("lat"), "lon": el.get("lon"), "km": round(haversine_km((lat, lon), (el.get("lat"), el.get("lon"))), 2)})
    res.sort(key=lambda x: x["km"])
    return res
GENS_STD = {
    "Дорестайлинг": {
        "1.0 – 1.4 Бензин (75–110 л.с.)": ("Бензин", 6.2),
        "1.5 – 1.6 Бензин (105–130 л.с.)": ("Бензин", 7.2),
        "1.8 – 2.0 Бензин / Turbo (140–211 л.с.)": ("Бензин", 8.6),
        "2.4 – 3.5 V6 Бензин (170–306 л.с.)": ("Бензин", 11.8),
        "4.0 – 6.2 V8 Бензин (286–510 л.с.)": ("Бензин", 16.8),
        "1.4 – 1.6 Дизель TDI / dCi / CRDi / HDi": ("Дизель", 5.1),
        "2.0 – 2.2 Дизель TDI / CDI / CRDi": ("Дизель", 6.5),
        "2.5 – 3.0 Дизель V6 / Бус / Джип": ("Дизель", 9.0),
        "ГБО Пропан (Газ)": ("Газ", 10.4),
        "Гибрид (Hybrid)": ("Бензин", 5.4),
        "Электромобиль (EV)": ("Электро (кВт·ч)", 17.5),
    },
    "Рестайлинг": {
        "1.0 – 1.4 Бензин / Turbo (95–150 л.с.)": ("Бензин", 5.8),
        "1.5 – 1.6 Бензин / Turbo (120–180 л.с.)": ("Бензин", 6.8),
        "1.8 – 2.0 Бензин / Turbo (180–252 л.с.)": ("Бензин", 8.1),
        "2.4 – 3.5 V6 Бензин (249–340 л.с.)": ("Бензин", 11.1),
        "4.0 – 6.2 V8 Бензин (435–612 л.с.)": ("Бензин", 16.0),
        "1.5 – 1.6 Дизель TDI / dCi / CRDi / HDi": ("Дизель", 4.8),
        "2.0 – 2.2 Дизель TDI / CDI / CRDi": ("Дизель", 6.0),
        "2.5 – 3.0 Дизель V6 / Бус / Джип": ("Дизель", 8.5),
        "ГБО Пропан (Газ)": ("Газ", 9.8),
        "Гибрид (Hybrid / PHEV)": ("Бензин", 5.1),
        "Электромобиль (EV)": ("Электро (кВт·ч)", 16.8),
    },
}

def get_weight_factor(model_name):
    m = model_name.lower()
    if any(k in m for k in ["land cruiser", "patrol", "tahoe", "suburban", "escalade", "yukon", "navigator", "expedition", "sequoia", "tundra", "ram", "f-150", "silverado", "g-class", "gls", "x7", "q7", "q8", "gx", "lx", "mohave", "pajero"]):
        return 1.28
    if any(k in m for k in ["sprinter", "crafter", "master", "boxer", "jumper", "ducato", "daily", "transit", "viano", "vito", "v-class", "transporter", "multivan", "caravelle", "trafic", "vivaro", "h-1", "starex", "carnival", "sienna", "odyssey"]):
        return 1.22
    if any(k in m for k in ["x5", "x6", "gle", "ml", "glc", "q5", "touareg", "cayenne", "macan", "xc90", "xc60", "discovery", "range rover", "sorento", "santa fe", "highlander", "prado", "rx", "fx", "qx", "cx-9", "pilot", "explorer", "grand cherokee"]):
        return 1.15
    if any(k in m for k in ["smart", "matiz", "spark", "picanto", "i10", "i20", "yaris", "micra", "clio", "fabia", "polo", "corsa", "fiesta", "208", "c3", "500", "panda", "swift"]):
        return 0.84
    return 1.0

WORLD_CARS = {}
WORLD_CARS.update({
    "Mercedes-Benz": {
        "Viano": {"W639 Дорестайлинг": {"2.0 CDI (109/116 л.с.)": ("Дизель", 7.8), "2.2 CDI (150 л.с.)": ("Дизель", 8.2), "3.0 V6 CDI (204 л.с.)": ("Дизель", 9.4), "3.5 V6 Бензин": ("Бензин", 13.5)}, "W639 Рестайлинг": {"2.0 CDI (136 л.с.)": ("Дизель", 7.4), "2.2 CDI (163 л.с.)": ("Дизель", 7.7), "3.0 V6 CDI (224 л.с.)": ("Дизель", 9.1)}},
        "Vito": {"W639 Дорестайлинг": {"109 / 111 / 115 CDI 2.2": ("Дизель", 8.0), "120 CDI 3.0 V6": ("Дизель", 9.4)}, "W639 Рестайлинг": {"110 / 113 / 116 CDI 2.2": ("Дизель", 7.6), "122 CDI 3.0 V6": ("Дизель", 9.1)}, "W447 Дорест / Рест": {"111 / 114 / 116 / 119 CDI": ("Дизель", 6.8)}},
        "V-Class": GENS_STD, "Sprinter": GENS_STD, "A-Class": GENS_STD, "B-Class": GENS_STD, "C-Class": GENS_STD, "CLA": GENS_STD, "CLS": GENS_STD, "E-Class": GENS_STD, "S-Class": GENS_STD, "GLA": GENS_STD, "GLB": GENS_STD, "GLC": GENS_STD, "GLE / ML": GENS_STD, "GL / GLS": GENS_STD, "G-Class": GENS_STD, "AMG GT": GENS_STD, "EQC / EQE / EQS": GENS_STD,
    },
    "BMW": {"1 Series": GENS_STD, "2 Series": GENS_STD, "3 Series": GENS_STD, "4 Series": GENS_STD, "5 Series": GENS_STD, "6 Series": GENS_STD, "7 Series": GENS_STD, "8 Series": GENS_STD, "M3 / M4 / M5": GENS_STD, "X1": GENS_STD, "X2": GENS_STD, "X3": GENS_STD, "X4": GENS_STD, "X5": GENS_STD, "X6": GENS_STD, "X7": GENS_STD, "Z4": GENS_STD, "i3 / i4 / i5 / i7 / iX": GENS_STD},
    "Audi": {"80 / 100": GENS_STD, "A1": GENS_STD, "A3": GENS_STD, "A4": GENS_STD, "A5": GENS_STD, "A6": GENS_STD, "A7": GENS_STD, "A8": GENS_STD, "S4 / S5 / S6 / S8": GENS_STD, "RS4 / RS6 / RS7": GENS_STD, "Q2": GENS_STD, "Q3": GENS_STD, "Q4 e-tron": GENS_STD, "Q5": GENS_STD, "Q7": GENS_STD, "Q8": GENS_STD, "TT": GENS_STD, "R8": GENS_STD, "e-tron": GENS_STD},
    "Volkswagen": {"Transporter": {"T5 Дорестайлинг": {"1.9 TDI": ("Дизель", 7.5), "2.5 TDI": ("Дизель", 8.8)}, "T5 Рестайлинг / T6": {"2.0 TDI": ("Дизель", 7.8), "2.0 BiTDI": ("Дизель", 8.7)}}, "Multivan": GENS_STD, "Caravelle": GENS_STD, "Crafter": GENS_STD, "Caddy": GENS_STD, "Polo": GENS_STD, "Golf": GENS_STD, "Jetta": GENS_STD, "Passat": GENS_STD, "Passat CC / Arteon": GENS_STD, "Beetle": GENS_STD, "Scirocco": GENS_STD, "Touran": GENS_STD, "Sharan": GENS_STD, "T-Cross": GENS_STD, "T-Roc": GENS_STD, "Tiguan": GENS_STD, "Touareg": GENS_STD, "Amarok": GENS_STD, "Phaeton": GENS_STD, "ID.3 / ID.4 / ID.6": GENS_STD},
    "Skoda": {"Fabia": GENS_STD, "Roomster": GENS_STD, "Rapid": GENS_STD, "Scala": GENS_STD, "Octavia": GENS_STD, "Superb": GENS_STD, "Yeti": GENS_STD, "Kamiq": GENS_STD, "Karoq": GENS_STD, "Kodiaq": GENS_STD, "Enyaq": GENS_STD},
    "Seat": {"Ibiza": GENS_STD, "Cordoba": GENS_STD, "Leon": GENS_STD, "Toledo": GENS_STD, "Altea": GENS_STD, "Arona": GENS_STD, "Ateca": GENS_STD, "Tarraco": GENS_STD, "Alhambra": GENS_STD},
    "Porsche": {"Boxster / Cayman": GENS_STD, "911": GENS_STD, "Panamera": GENS_STD, "Macan": GENS_STD, "Cayenne": GENS_STD, "Taycan": GENS_STD},
    "Opel": {"Corsa": GENS_STD, "Meriva": GENS_STD, "Astra": GENS_STD, "Vectra": GENS_STD, "Signum": GENS_STD, "Insignia": GENS_STD, "Zafira": GENS_STD, "Mokka": GENS_STD, "Crossland": GENS_STD, "Grandland": GENS_STD, "Antara": GENS_STD, "Combo": GENS_STD, "Vivaro": GENS_STD, "Movano": GENS_STD},
    "Renault": {"Clio": GENS_STD, "Symbol": GENS_STD, "Logan": GENS_STD, "Sandero": GENS_STD, "Megane": GENS_STD, "Fluence": GENS_STD, "Scenic / Grand Scenic": GENS_STD, "Laguna": GENS_STD, "Talisman": GENS_STD, "Espace": GENS_STD, "Captur": GENS_STD, "Arkana": GENS_STD, "Kadjar": GENS_STD, "Koleos": GENS_STD, "Duster": GENS_STD, "Kangoo": GENS_STD, "Trafic": GENS_STD, "Master": GENS_STD, "Zoe": GENS_STD},
    "Peugeot": {"107 / 108": GENS_STD, "206 / 207 / 208": GENS_STD, "301": GENS_STD, "307 / 308": GENS_STD, "407 / 408": GENS_STD, "508": GENS_STD, "607": GENS_STD, "2008": GENS_STD, "3008": GENS_STD, "5008": GENS_STD, "Partner / Rifter": GENS_STD, "Expert / Traveller": GENS_STD, "Boxer": GENS_STD},
    "Citroen": {"C1 / C2 / C3": GENS_STD, "C-Elysee": GENS_STD, "C4 / C4 Cactus": GENS_STD, "C4 Picasso / SpaceTourer": GENS_STD, "C5": GENS_STD, "C5 Aircross": GENS_STD, "Berlingo": GENS_STD, "Jumpy": GENS_STD, "Jumper": GENS_STD},
    "Fiat": {"500 / 500X / 500L": GENS_STD, "Panda": GENS_STD, "Punto": GENS_STD, "Bravo": GENS_STD, "Linea": GENS_STD, "Tipo": GENS_STD, "Doblo": GENS_STD, "Fiorino / Qubo": GENS_STD, "Scudo": GENS_STD, "Ducato": GENS_STD},
    "Alfa Romeo": {"147": GENS_STD, "156": GENS_STD, "159": GENS_STD, "MiTo": GENS_STD, "Giulietta": GENS_STD, "Giulia": GENS_STD, "Stelvio": GENS_STD, "Tonale": GENS_STD},
    "Volvo": {"C30": GENS_STD, "S40 / V40": GENS_STD, "V50": GENS_STD, "S60 / V60": GENS_STD, "V70 / XC70": GENS_STD, "S80": GENS_STD, "S90 / V90": GENS_STD, "XC40": GENS_STD, "XC60": GENS_STD, "XC90": GENS_STD},
    "Land Rover": {"Freelander": GENS_STD, "Discovery Sport": GENS_STD, "Discovery": GENS_STD, "Range Rover Evoque": GENS_STD, "Range Rover Velar": GENS_STD, "Range Rover Sport": GENS_STD, "Range Rover": GENS_STD, "Defender": GENS_STD},
    "Jaguar": {"X-Type": GENS_STD, "S-Type": GENS_STD, "XE": GENS_STD, "XF": GENS_STD, "XJ": GENS_STD, "E-Pace": GENS_STD, "F-Pace": GENS_STD, "I-Pace": GENS_STD, "F-Type": GENS_STD},
    "Mini": {"One / Cooper": GENS_STD, "Clubman": GENS_STD, "Countryman": GENS_STD},
    "Smart": {"ForTwo": GENS_STD, "ForFour": GENS_STD},
    "Iveco": {"Daily": GENS_STD},
    "Bentley": {"Continental GT": GENS_STD, "Flying Spur": GENS_STD, "Bentayga": GENS_STD},
    "Rolls-Royce": {"Ghost": GENS_STD, "Wraith": GENS_STD, "Cullinan": GENS_STD, "Phantom": GENS_STD},
    "Maserati": {"Ghibli": GENS_STD, "Quattroporte": GENS_STD, "Levante": GENS_STD, "Grecale": GENS_STD},
    "Ferrari": {"458 / 488 / F8": GENS_STD, "Roma / Portofino": GENS_STD, "812 Superfast": GENS_STD, "Purosangue": GENS_STD},
    "Lamborghini": {"Gallardo / Huracan": GENS_STD, "Aventador / Revuelto": GENS_STD, "Urus": GENS_STD},
})
WORLD_CARS.update({
    "Toyota": {"Yaris": GENS_STD, "Auris": GENS_STD, "Corolla": GENS_STD, "Avensis": GENS_STD, "Camry": GENS_STD, "Avalon": GENS_STD, "Prius": GENS_STD, "C-HR": GENS_STD, "RAV4": GENS_STD, "Venza": GENS_STD, "Highlander": GENS_STD, "4Runner": GENS_STD, "Fortuner": GENS_STD, "Land Cruiser Prado": GENS_STD, "Land Cruiser 100 / 200": GENS_STD, "Land Cruiser 300": GENS_STD, "Sequoia": GENS_STD, "Hilux": GENS_STD, "Tacoma": GENS_STD, "Tundra": GENS_STD, "Sienna": GENS_STD, "Supra": GENS_STD},
    "Lexus": {"CT 200h": GENS_STD, "IS": GENS_STD, "ES": GENS_STD, "GS": GENS_STD, "LS": GENS_STD, "UX": GENS_STD, "NX": GENS_STD, "RX": GENS_STD, "GX": GENS_STD, "LX": GENS_STD},
    "Honda": {"Jazz / Fit": GENS_STD, "Civic": GENS_STD, "Accord": GENS_STD, "Insight": GENS_STD, "Legend": GENS_STD, "HR-V": GENS_STD, "CR-V": GENS_STD, "Pilot": GENS_STD, "Odyssey": GENS_STD, "Ridgeline": GENS_STD},
    "Acura": {"ILX": GENS_STD, "Integra": GENS_STD, "TLX": GENS_STD, "TSX": GENS_STD, "RDX": GENS_STD, "MDX": GENS_STD, "ZDX": GENS_STD},
    "Nissan": {"Micra": GENS_STD, "Note": GENS_STD, "Tiida": GENS_STD, "Almera": GENS_STD, "Sentra": GENS_STD, "Altima": GENS_STD, "Maxima": GENS_STD, "Leaf": GENS_STD, "Juke": GENS_STD, "Qashqai": GENS_STD, "Rogue": GENS_STD, "X-Trail": GENS_STD, "Murano": GENS_STD, "Pathfinder": GENS_STD, "Patrol": GENS_STD, "Navara": GENS_STD, "Primastar": GENS_STD},
    "Infiniti": {"Q30 / QX30": GENS_STD, "G35 / G37": GENS_STD, "Q50": GENS_STD, "Q60": GENS_STD, "M35 / Q70": GENS_STD, "EX35 / QX50": GENS_STD, "JX35 / QX60": GENS_STD, "FX35 / FX37 / QX70": GENS_STD, "QX56 / QX80": GENS_STD},
    "Mazda": {"Mazda 2": GENS_STD, "Mazda 3": GENS_STD, "Mazda 5": GENS_STD, "Mazda 6": GENS_STD, "CX-3": GENS_STD, "CX-30": GENS_STD, "CX-5": GENS_STD, "CX-7": GENS_STD, "CX-9": GENS_STD, "CX-60": GENS_STD},
    "Mitsubishi": {"Colt": GENS_STD, "Lancer": GENS_STD, "Galant": GENS_STD, "ASX": GENS_STD, "Eclipse Cross": GENS_STD, "Outlander": GENS_STD, "Pajero Sport": GENS_STD, "Pajero Wagon": GENS_STD, "L200": GENS_STD},
    "Subaru": {"Impreza": GENS_STD, "Legacy": GENS_STD, "Outback": GENS_STD, "XV / Crosstrek": GENS_STD, "Forester": GENS_STD, "Tribeca": GENS_STD, "Ascent": GENS_STD},
    "Suzuki": {"Swift": GENS_STD, "Ignis": GENS_STD, "SX4 / S-Cross": GENS_STD, "Vitara": GENS_STD, "Grand Vitara": GENS_STD, "Jimny": GENS_STD},
    "Hyundai": {"Getz": GENS_STD, "i10": GENS_STD, "i20": GENS_STD, "i30": GENS_STD, "i40": GENS_STD, "Accent": GENS_STD, "Elantra": GENS_STD, "Sonata": GENS_STD, "Grandeur": GENS_STD, "Ioniq / Ioniq 5": GENS_STD, "Matrix": GENS_STD, "Kona": GENS_STD, "ix35": GENS_STD, "Tucson": GENS_STD, "Santa Fe": GENS_STD, "ix55 / Veracruz": GENS_STD, "Palisade": GENS_STD, "H-1 / Starex": GENS_STD},
    "Kia": {"Picanto": GENS_STD, "Rio": GENS_STD, "Venga": GENS_STD, "Ceed / ProCeed": GENS_STD, "Cerato / Forte": GENS_STD, "Magentis": GENS_STD, "Optima / K5": GENS_STD, "Opirus / Cadenza": GENS_STD, "Stinger": GENS_STD, "Soul": GENS_STD, "Carens": GENS_STD, "Niro": GENS_STD, "Seltos": GENS_STD, "Sportage": GENS_STD, "Sorento": GENS_STD, "Mohave": GENS_STD, "Telluride": GENS_STD, "Carnival": GENS_STD, "EV6 / EV9": GENS_STD},
    "Genesis": {"G70": GENS_STD, "G80": GENS_STD, "G90": GENS_STD, "GV60": GENS_STD, "GV70": GENS_STD, "GV80": GENS_STD},
    "SsangYong": {"Tivoli": GENS_STD, "Korando": GENS_STD, "Actyon": GENS_STD, "Kyron": GENS_STD, "Rexton": GENS_STD, "Rodius": GENS_STD},
})
WORLD_CARS.update({
    "Ford": {"Ka": GENS_STD, "Fiesta": GENS_STD, "Fusion (EU)": GENS_STD, "Focus": GENS_STD, "C-Max": GENS_STD, "S-Max": GENS_STD, "Galaxy": GENS_STD, "Mondeo": GENS_STD, "Fusion (USA)": GENS_STD, "Mustang": GENS_STD, "Mustang Mach-E": GENS_STD, "EcoSport": GENS_STD, "Kuga / Escape": GENS_STD, "Edge": GENS_STD, "Explorer": GENS_STD, "Expedition": GENS_STD, "Bronco": GENS_STD, "Maverick": GENS_STD, "Ranger": GENS_STD, "F-150": GENS_STD, "Transit Connect": GENS_STD, "Transit Custom": GENS_STD, "Transit": GENS_STD},
    "Chevrolet": {"Spark": GENS_STD, "Aveo": GENS_STD, "Lacetti": GENS_STD, "Cruze": GENS_STD, "Epica": GENS_STD, "Malibu": GENS_STD, "Impala": GENS_STD, "Camaro": GENS_STD, "Corvette": GENS_STD, "Orlando": GENS_STD, "Trax": GENS_STD, "Equinox": GENS_STD, "Captiva": GENS_STD, "Trailblazer": GENS_STD, "Traverse": GENS_STD, "Tahoe": GENS_STD, "Suburban": GENS_STD, "Silverado": GENS_STD, "Bolt EV": GENS_STD},
    "Dodge": {"Dart": GENS_STD, "Avenger": GENS_STD, "Charger": GENS_STD, "Challenger": GENS_STD, "Caliber": GENS_STD, "Journey": GENS_STD, "Durango": GENS_STD, "Grand Caravan": GENS_STD},
    "Chrysler": {"200": GENS_STD, "300 / 300C": GENS_STD, "Pacifica": GENS_STD, "Town & Country": GENS_STD},
    "Jeep": {"Renegade": GENS_STD, "Compass": GENS_STD, "Patriot": GENS_STD, "Cherokee": GENS_STD, "Grand Cherokee": GENS_STD, "Wrangler": GENS_STD, "Gladiator": GENS_STD},
    "RAM": {"1500": GENS_STD, "2500": GENS_STD, "3500": GENS_STD},
    "Cadillac": {"ATS": GENS_STD, "CTS": GENS_STD, "CT5": GENS_STD, "SRX": GENS_STD, "XT4": GENS_STD, "XT5": GENS_STD, "XT6": GENS_STD, "Escalade": GENS_STD},
    "GMC": {"Terrain": GENS_STD, "Acadia": GENS_STD, "Yukon": GENS_STD, "Sierra 1500": GENS_STD},
    "Lincoln": {"MKZ": GENS_STD, "Continental": GENS_STD, "MKC": GENS_STD, "Corsair": GENS_STD, "MKX / Nautilus": GENS_STD, "Aviator": GENS_STD, "Navigator": GENS_STD},
    "Buick": {"Encore": GENS_STD, "Regal": GENS_STD, "LaCrosse": GENS_STD, "Envision": GENS_STD, "Enclave": GENS_STD},
    "Tesla": {"Model 3": GENS_STD, "Model Y": GENS_STD, "Model S": GENS_STD, "Model X": GENS_STD, "Cybertruck": GENS_STD},
    "Rivian": {"R1T": GENS_STD, "R1S": GENS_STD},
    "Lucid": {"Air": GENS_STD},
    "Polestar": {"Polestar 2": GENS_STD, "Polestar 3": GENS_STD, "Polestar 4": GENS_STD},
    "BYD": {"Dolphin": GENS_STD, "Atto 3": GENS_STD, "Seal": GENS_STD, "Han": GENS_STD, "Tang": GENS_STD, "Song Plus": GENS_STD},
    "Geely": {"CK / MK": GENS_STD, "Emgrand 7": GENS_STD, "Coolray": GENS_STD, "Atlas Pro": GENS_STD, "Monjaro": GENS_STD},
    "Chery": {"Amulet": GENS_STD, "Tiggo 2 / 4": GENS_STD, "Tiggo 7 Pro": GENS_STD, "Tiggo 8 Pro": GENS_STD},
    "Haval": {"Jolion": GENS_STD, "F7 / F7x": GENS_STD, "H6": GENS_STD, "Dargo": GENS_STD, "H9": GENS_STD},
    "Zeekr": {"001": GENS_STD, "007": GENS_STD, "009": GENS_STD, "X": GENS_STD},
    "Li Auto (Lixiang)": {"L6": GENS_STD, "L7": GENS_STD, "L8": GENS_STD, "L9": GENS_STD},
    "Nio": {"ET5": GENS_STD, "ET7": GENS_STD, "ES6": GENS_STD, "ES8": GENS_STD},
    "XPeng": {"P7": GENS_STD, "G6": GENS_STD, "G9": GENS_STD},
    "Exeed": {"LX": GENS_STD, "TXL": GENS_STD, "VX": GENS_STD, "RX": GENS_STD},
    "Omoda": {"C5": GENS_STD, "S5": GENS_STD},
    "Tank": {"300": GENS_STD, "500": GENS_STD},
    "Voyah": {"Free": GENS_STD, "Dream": GENS_STD},
    "Daewoo": {"Matiz": GENS_STD, "Sens": GENS_STD, "Lanos": GENS_STD, "Nexia": GENS_STD, "Nubira": GENS_STD},
    "Lada (ВАЗ)": {"2109 / 21099": GENS_STD, "2110 / 2112": GENS_STD, "Priora": GENS_STD, "Kalina / Granta": GENS_STD, "Vesta": GENS_STD, "Largus": GENS_STD, "Niva 4x4": GENS_STD},
})


def make_generation(options):
    return {
        engine: {
            "fuel": fuel,
            "consumption": consumption,
            "gearboxes": gearboxes,
            "drives": drives,
        }
        for engine, fuel, consumption, gearboxes, drives in options
    }


FWD = ["Передний (FWD)"]
RWD = ["Задний (RWD)"]
AWD = ["Полный (AWD / 4×4)"]
FWD_AWD = FWD + AWD
RWD_AWD = RWD + AWD
GENERIC_GEARBOXES = ["Механика", "Автомат", "Вариатор (CVT)", "Робот (DCT / DSG)"]

MODEL_POWERTRAINS = {
    ("Peugeot", "3008"): {
        "2009–2013": make_generation([
            ("1.6 VTi · 120 л.с.", "Бензин", 7.4, ["5-ступ. механика", "4-ступ. автомат"], FWD),
            ("1.6 THP · 156 л.с.", "Бензин", 7.4, ["6-ступ. механика", "6-ступ. автомат"], FWD),
            ("1.6 HDi / e-HDi · 110–112 л.с.", "Дизель", 5.2, ["6-ступ. механика", "6-ступ. робот"], FWD),
            ("2.0 HDi · 150–163 л.с.", "Дизель", 6.2, ["6-ступ. механика", "6-ступ. автомат"], FWD_AWD),
            ("2.0 HDi HYbrid4 · 200 л.с. (163 + 37)", "Дизель", 3.8, ["6-ступ. роботизированная BMP6"], AWD),
        ]),
        "2014–2016": make_generation([
            ("1.6 VTi · 120 л.с.", "Бензин", 7.2, ["5-ступ. механика", "6-ступ. автомат"], FWD),
            ("1.6 THP · 155–165 л.с.", "Бензин", 7.0, ["6-ступ. механика", "6-ступ. автомат"], FWD),
            ("1.6 HDi / BlueHDi · 115–120 л.с.", "Дизель", 4.8, ["6-ступ. механика", "6-ступ. робот"], FWD),
            ("2.0 HDi · 150–163 л.с.", "Дизель", 5.8, ["6-ступ. механика", "6-ступ. автомат"], FWD_AWD),
        ]),
        "2017–2023": make_generation([
            ("1.2 PureTech · 130 л.с.", "Бензин", 6.0, ["6-ступ. механика", "8-ступ. автомат"], FWD),
            ("1.6 THP · 165 л.с.", "Бензин", 6.3, ["6-ступ. автомат"], FWD),
            ("1.5 BlueHDi · 130 л.с.", "Дизель", 4.7, ["6-ступ. механика", "8-ступ. автомат"], FWD),
            ("2.0 BlueHDi · 150–180 л.с.", "Дизель", 5.2, ["6-ступ. механика", "8-ступ. автомат"], FWD),
        ]),
    },
    ("Toyota", "Corolla"): {
        "2013–2018": make_generation([
            ("1.6 Valvematic · 132 л.с.", "Бензин", 6.7, ["Механика", "Вариатор (CVT)"], FWD),
            ("1.8 Hybrid · 136 л.с.", "Бензин", 4.7, ["Гибридный e-CVT"], FWD),
            ("1.4 D-4D · 90 л.с.", "Дизель", 4.7, ["Механика"], FWD),
        ]),
        "2019–2025": make_generation([
            ("1.6 Valvematic · 122 л.с.", "Бензин", 6.6, ["Механика", "Вариатор (CVT)"], FWD),
            ("1.8 Hybrid · 122 л.с.", "Бензин", 4.5, ["Гибридный e-CVT"], FWD),
            ("2.0 Hybrid · 184 л.с.", "Бензин", 4.8, ["Гибридный e-CVT"], FWD),
        ]),
    },
    ("Toyota", "Camry"): {
        "2012–2017": make_generation([
            ("2.5 · 181 л.с.", "Бензин", 8.5, ["6-ступ. автомат"], FWD),
            ("3.5 V6 · 249 л.с.", "Бензин", 10.2, ["6-ступ. автомат"], FWD),
            ("2.5 Hybrid · 200 л.с.", "Бензин", 5.8, ["Гибридный e-CVT"], FWD),
        ]),
        "2018–2025": make_generation([
            ("2.5 · 200 л.с.", "Бензин", 7.8, ["8-ступ. автомат"], FWD),
            ("3.5 V6 · 301 л.с.", "Бензин", 9.8, ["8-ступ. автомат"], FWD),
            ("2.5 Hybrid · 218 л.с.", "Бензин", 5.2, ["Гибридный e-CVT"], FWD),
        ]),
    },
    ("Toyota", "RAV4"): {
        "2013–2018": make_generation([
            ("2.0 Valvematic · 146 л.с.", "Бензин", 7.8, ["Механика", "Вариатор (CVT)"], FWD_AWD),
            ("2.5 · 180 л.с.", "Бензин", 8.5, ["6-ступ. автомат"], FWD_AWD),
            ("2.2 D-4D · 150 л.с.", "Дизель", 6.5, ["Механика", "6-ступ. автомат"], FWD_AWD),
        ]),
        "2019–2025": make_generation([
            ("2.0 · 173 л.с.", "Бензин", 7.2, ["Механика", "Вариатор (CVT)"], FWD_AWD),
            ("2.5 Hybrid · 218 л.с.", "Бензин", 5.8, ["Гибридный e-CVT"], FWD_AWD),
            ("2.5 Plug-in Hybrid · 306 л.с.", "Бензин", 2.0, ["Гибридный e-CVT"], AWD),
        ]),
    },
    ("Honda", "Civic"): {
        "2012–2015": make_generation([
            ("1.8 i-VTEC · 142 л.с.", "Бензин", 6.8, ["Механика", "5-ступ. автомат"], FWD),
            ("2.2 i-DTEC · 150 л.с.", "Дизель", 5.0, ["Механика"], FWD),
        ]),
        "2016–2021": make_generation([
            ("1.0 VTEC Turbo · 126 л.с.", "Бензин", 5.7, ["Механика", "Вариатор (CVT)"], FWD),
            ("1.5 VTEC Turbo · 182 л.с.", "Бензин", 6.4, ["Механика", "Вариатор (CVT)"], FWD),
            ("1.6 i-DTEC · 120 л.с.", "Дизель", 4.8, ["Механика", "9-ступ. автомат"], FWD),
        ]),
        "2022–2025": make_generation([
            ("2.0 e:HEV Hybrid · 184 л.с.", "Бензин", 4.8, ["Гибридный e-CVT"], FWD),
            ("1.5 VTEC Turbo · 180 л.с.", "Бензин", 6.5, ["Вариатор (CVT)"], FWD),
        ]),
    },
    ("Honda", "Accord"): {
        "2013–2017": make_generation([
            ("2.4 i-VTEC · 185 л.с.", "Бензин", 8.4, ["Механика", "Вариатор (CVT)"], FWD),
            ("3.5 V6 · 278 л.с.", "Бензин", 10.0, ["6-ступ. автомат"], FWD),
            ("2.0 Hybrid · 196 л.с.", "Бензин", 5.7, ["Гибридный e-CVT"], FWD),
        ]),
        "2018–2025": make_generation([
            ("1.5 VTEC Turbo · 192 л.с.", "Бензин", 7.0, ["Вариатор (CVT)"], FWD),
            ("2.0 VTEC Turbo · 252 л.с.", "Бензин", 8.4, ["10-ступ. автомат"], FWD),
            ("2.0 Hybrid · 204 л.с.", "Бензин", 5.0, ["Гибридный e-CVT"], FWD),
        ]),
    },
    ("Volkswagen", "Golf"): {
        "2013–2019": make_generation([
            ("1.0 TSI · 110 л.с.", "Бензин", 5.3, ["Механика", "DSG"], FWD),
            ("1.4 TSI · 150 л.с.", "Бензин", 6.0, ["Механика", "DSG"], FWD),
            ("2.0 TDI · 150 л.с.", "Дизель", 4.8, ["Механика", "DSG"], FWD),
            ("2.0 TSI GTI · 230 л.с.", "Бензин", 7.5, ["Механика", "DSG"], FWD),
        ]),
        "2020–2025": make_generation([
            ("1.5 TSI · 150 л.с.", "Бензин", 5.7, ["Механика", "DSG"], FWD),
            ("2.0 TDI · 150 л.с.", "Дизель", 4.7, ["DSG"], FWD),
            ("1.4 eHybrid · 204 л.с.", "Бензин", 1.5, ["Гибридный DSG"], FWD),
            ("2.0 TSI GTI · 245 л.с.", "Бензин", 7.4, ["DSG"], FWD),
        ]),
    },
    ("Volkswagen", "Passat"): {
        "2015–2019": make_generation([
            ("1.4 TSI · 150 л.с.", "Бензин", 6.2, ["Механика", "DSG"], FWD),
            ("2.0 TSI · 190 л.с.", "Бензин", 7.2, ["DSG"], FWD_AWD),
            ("2.0 TDI · 150 л.с.", "Дизель", 5.0, ["Механика", "DSG"], FWD),
        ]),
        "2020–2025": make_generation([
            ("1.5 TSI · 150 л.с.", "Бензин", 6.0, ["DSG"], FWD),
            ("2.0 TDI · 150 л.с.", "Дизель", 5.1, ["DSG"], FWD),
            ("1.4 GTE Plug-in Hybrid · 218 л.с.", "Бензин", 1.8, ["Гибридный DSG"], FWD),
        ]),
    },
    ("BMW", "3 Series"): {
        "2012–2018": make_generation([
            ("320i 2.0 Turbo · 184 л.с.", "Бензин", 6.8, ["Механика", "8-ступ. автомат"], RWD_AWD),
            ("330i 2.0 Turbo · 252 л.с.", "Бензин", 7.1, ["8-ступ. автомат"], RWD_AWD),
            ("320d 2.0 · 190 л.с.", "Дизель", 5.0, ["Механика", "8-ступ. автомат"], RWD_AWD),
        ]),
        "2019–2025": make_generation([
            ("320i 2.0 Turbo · 184 л.с.", "Бензин", 6.7, ["8-ступ. автомат"], RWD_AWD),
            ("330i 2.0 Turbo · 258 л.с.", "Бензин", 7.0, ["8-ступ. автомат"], RWD_AWD),
            ("320d 2.0 · 190 л.с.", "Дизель", 5.0, ["8-ступ. автомат"], RWD_AWD),
            ("330e Plug-in Hybrid · 292 л.с.", "Бензин", 1.8, ["8-ступ. автомат"], RWD_AWD),
        ]),
    },
    ("BMW", "5 Series"): {
        "2010–2016": make_generation([
            ("520i 2.0 Turbo · 184 л.с.", "Бензин", 7.2, ["8-ступ. автомат"], RWD_AWD),
            ("520d 2.0 · 190 л.с.", "Дизель", 5.3, ["8-ступ. автомат"], RWD_AWD),
            ("530d 3.0 · 258 л.с.", "Дизель", 6.5, ["8-ступ. автомат"], RWD_AWD),
        ]),
        "2017–2025": make_generation([
            ("530i 2.0 Turbo · 252 л.с.", "Бензин", 7.3, ["8-ступ. автомат"], RWD_AWD),
            ("520d 2.0 · 190 л.с.", "Дизель", 5.1, ["8-ступ. автомат"], RWD_AWD),
            ("530e Plug-in Hybrid · 292 л.с.", "Бензин", 2.0, ["8-ступ. автомат"], RWD_AWD),
        ]),
    },
    ("Ford", "Focus"): {
        "2012–2018": make_generation([
            ("1.0 EcoBoost · 125 л.с.", "Бензин", 5.8, ["Механика", "6-ступ. автомат"], FWD),
            ("1.5 EcoBoost · 150 л.с.", "Бензин", 6.5, ["Механика", "6-ступ. автомат"], FWD),
            ("1.5 TDCi · 120 л.с.", "Дизель", 4.6, ["Механика", "6-ступ. автомат"], FWD),
        ]),
        "2019–2025": make_generation([
            ("1.0 EcoBoost · 125 л.с.", "Бензин", 5.5, ["Механика", "8-ступ. автомат"], FWD),
            ("1.5 EcoBlue · 120 л.с.", "Дизель", 4.7, ["Механика", "8-ступ. автомат"], FWD),
            ("2.3 EcoBoost ST · 280 л.с.", "Бензин", 7.8, ["Механика"], FWD),
        ]),
    },
    ("Ford", "F-150"): {
        "2015–2020": make_generation([
            ("2.7 EcoBoost V6 · 325 л.с.", "Бензин", 12.0, ["10-ступ. автомат"], RWD + AWD),
            ("3.5 EcoBoost V6 · 375 л.с.", "Бензин", 12.8, ["10-ступ. автомат"], RWD + AWD),
            ("5.0 V8 · 395 л.с.", "Бензин", 13.8, ["10-ступ. автомат"], RWD + AWD),
        ]),
        "2021–2025": make_generation([
            ("2.7 EcoBoost V6 · 325 л.с.", "Бензин", 11.5, ["10-ступ. автомат"], RWD + AWD),
            ("3.5 PowerBoost Hybrid · 430 л.с.", "Бензин", 10.8, ["10-ступ. автомат"], RWD + AWD),
            ("5.0 V8 · 400 л.с.", "Бензин", 13.2, ["10-ступ. автомат"], RWD + AWD),
        ]),
    },
    ("Hyundai", "Tucson"): {
        "2015–2020": make_generation([
            ("1.6 T-GDI · 177 л.с.", "Бензин", 7.7, ["Механика", "7-ступ. DCT"], FWD_AWD),
            ("2.0 MPI · 150 л.с.", "Бензин", 8.2, ["Механика", "6-ступ. автомат"], FWD_AWD),
            ("2.0 CRDi · 185 л.с.", "Дизель", 6.5, ["8-ступ. автомат"], FWD_AWD),
        ]),
        "2021–2025": make_generation([
            ("1.6 T-GDI · 180 л.с.", "Бензин", 7.4, ["7-ступ. DCT"], FWD_AWD),
            ("1.6 Hybrid · 230 л.с.", "Бензин", 6.1, ["6-ступ. автомат"], FWD_AWD),
            ("1.6 Plug-in Hybrid · 265 л.с.", "Бензин", 1.5, ["6-ступ. автомат"], AWD),
        ]),
    },
    ("Kia", "Sportage"): {
        "2016–2021": make_generation([
            ("1.6 GDI · 132 л.с.", "Бензин", 7.5, ["Механика"], FWD),
            ("1.6 T-GDI · 177 л.с.", "Бензин", 7.8, ["7-ступ. DCT"], FWD_AWD),
            ("2.0 CRDi · 185 л.с.", "Дизель", 6.5, ["8-ступ. автомат"], FWD_AWD),
        ]),
        "2022–2025": make_generation([
            ("1.6 T-GDI · 180 л.с.", "Бензин", 7.2, ["7-ступ. DCT"], FWD_AWD),
            ("1.6 Hybrid · 230 л.с.", "Бензин", 6.0, ["6-ступ. автомат"], FWD_AWD),
            ("1.6 Plug-in Hybrid · 265 л.с.", "Бензин", 1.6, ["6-ступ. автомат"], AWD),
        ]),
    },
    ("Nissan", "Leaf"): {
        "2011–2017": make_generation([
            ("24 kWh · 109 л.с.", "Электро (кВт·ч)", 17.5, ["Редуктор, 1 передача"], FWD),
            ("30 kWh · 109 л.с.", "Электро (кВт·ч)", 17.2, ["Редуктор, 1 передача"], FWD),
        ]),
        "2018–2025": make_generation([
            ("40 kWh · 150 л.с.", "Электро (кВт·ч)", 17.0, ["Редуктор, 1 передача"], FWD),
            ("62 kWh e+ · 217 л.с.", "Электро (кВт·ч)", 18.0, ["Редуктор, 1 передача"], FWD),
        ]),
    },
    ("Tesla", "Model 3"): {
        "2017–2020": make_generation([
            ("Standard Range · 50 kWh", "Электро (кВт·ч)", 15.5, ["Редуктор, 1 передача"], RWD),
            ("Long Range AWD · 75 kWh", "Электро (кВт·ч)", 16.5, ["Редуктор, 1 передача"], AWD),
            ("Performance AWD · 75 kWh", "Электро (кВт·ч)", 17.5, ["Редуктор, 1 передача"], AWD),
        ]),
        "2021–2025": make_generation([
            ("RWD · 60 kWh", "Электро (кВт·ч)", 14.5, ["Редуктор, 1 передача"], RWD),
            ("Long Range AWD · 79 kWh", "Электро (кВт·ч)", 15.5, ["Редуктор, 1 передача"], AWD),
            ("Performance AWD · 79 kWh", "Электро (кВт·ч)", 16.5, ["Редуктор, 1 передача"], AWD),
        ]),
    },
    ("Tesla", "Model Y"): {
        "2020–2025": make_generation([
            ("RWD · 60 kWh", "Электро (кВт·ч)", 15.5, ["Редуктор, 1 передача"], RWD),
            ("Long Range AWD · 79 kWh", "Электро (кВт·ч)", 16.5, ["Редуктор, 1 передача"], AWD),
            ("Performance AWD · 79 kWh", "Электро (кВт·ч)", 17.5, ["Редуктор, 1 передача"], AWD),
        ]),
    },
    ("BYD", "Seal"): {
        "2022–2025": make_generation([
            ("RWD · 61 kWh", "Электро (кВт·ч)", 15.5, ["Редуктор, 1 передача"], RWD),
            ("Long Range RWD · 82 kWh", "Электро (кВт·ч)", 16.0, ["Редуктор, 1 передача"], RWD),
            ("AWD · 82 kWh", "Электро (кВт·ч)", 18.0, ["Редуктор, 1 передача"], AWD),
        ]),
    },
    ("BYD", "Atto 3"): {
        "2022–2025": make_generation([
            ("Standard Range · 49.9 kWh", "Электро (кВт·ч)", 16.0, ["Редуктор, 1 передача"], FWD),
            ("Extended Range · 60.5 kWh", "Электро (кВт·ч)", 16.5, ["Редуктор, 1 передача"], FWD),
        ]),
    },
    ("Geely", "Coolray"): {
        "2018–2025": make_generation([
            ("1.5 Turbo · 177 л.с.", "Бензин", 7.2, ["7-ступ. DCT"], FWD),
            ("1.5 Turbo · 147 л.с.", "Бензин", 6.8, ["7-ступ. DCT"], FWD),
        ]),
    },
    ("Haval", "H6"): {
        "2017–2020": make_generation([
            ("1.5 Turbo · 150 л.с.", "Бензин", 8.5, ["Механика", "7-ступ. DCT"], FWD_AWD),
            ("2.0 Turbo · 190 л.с.", "Бензин", 9.2, ["7-ступ. DCT"], AWD),
        ]),
        "2021–2025": make_generation([
            ("1.5 Turbo · 150 л.с.", "Бензин", 8.2, ["7-ступ. DCT"], FWD),
            ("2.0 Turbo · 204 л.с.", "Бензин", 9.0, ["7-ступ. DCT"], AWD),
            ("1.5 Hybrid · 243 л.с.", "Бензин", 5.5, ["Гибридный DHT"], FWD),
        ]),
    },
    ("Skoda", "Octavia"): {
        "2013–2019": make_generation([
            ("1.4 TSI · 150 л.с.", "Бензин", 5.8, ["Механика", "DSG"], FWD),
            ("1.8 TSI · 180 л.с.", "Бензин", 6.8, ["DSG"], FWD_AWD),
            ("2.0 TDI · 150 л.с.", "Дизель", 4.7, ["Механика", "DSG"], FWD),
        ]),
        "2020–2025": make_generation([
            ("1.5 TSI · 150 л.с.", "Бензин", 5.6, ["Механика", "DSG"], FWD),
            ("2.0 TDI · 150 л.с.", "Дизель", 4.8, ["DSG"], FWD),
            ("1.4 iV Plug-in Hybrid · 204 л.с.", "Бензин", 1.6, ["Гибридный DSG"], FWD),
        ]),
    },
    ("Renault", "Duster"): {
        "2010–2017": make_generation([
            ("1.6 бензин · 105 л.с.", "Бензин", 7.6, ["Механика"], FWD_AWD),
            ("2.0 бензин · 135 л.с.", "Бензин", 8.6, ["Механика", "4-ступ. автомат"], AWD),
            ("1.5 dCi · 110 л.с.", "Дизель", 5.5, ["Механика"], FWD_AWD),
        ]),
        "2018–2025": make_generation([
            ("1.3 TCe · 150 л.с.", "Бензин", 7.0, ["Механика", "Вариатор (CVT)"], FWD_AWD),
            ("1.5 Blue dCi · 115 л.с.", "Дизель", 5.2, ["Механика"], FWD_AWD),
            ("1.6 SCe · 114 л.с.", "Бензин", 7.5, ["Механика"], FWD_AWD),
        ]),
    },
    ("Mazda", "CX-5"): {
        "2012–2016": make_generation([
            ("2.0 Skyactiv-G · 150 л.с.", "Бензин", 7.2, ["Механика", "6-ступ. автомат"], FWD_AWD),
            ("2.2 Skyactiv-D · 150 л.с.", "Дизель", 5.5, ["Механика", "6-ступ. автомат"], FWD_AWD),
        ]),
        "2017–2025": make_generation([
            ("2.0 Skyactiv-G · 165 л.с.", "Бензин", 7.4, ["Механика", "6-ступ. автомат"], FWD_AWD),
            ("2.5 Skyactiv-G · 194 л.с.", "Бензин", 8.0, ["6-ступ. автомат"], FWD_AWD),
            ("2.2 Skyactiv-D · 184 л.с.", "Дизель", 6.0, ["6-ступ. автомат"], FWD_AWD),
        ]),
    },
    ("Subaru", "Forester"): {
        "2013–2018": make_generation([
            ("2.0i · 150 л.с.", "Бензин", 7.5, ["Механика", "Lineartronic CVT"], AWD),
            ("2.0 XT Turbo · 240 л.с.", "Бензин", 8.8, ["Lineartronic CVT"], AWD),
            ("2.0D · 147 л.с.", "Дизель", 6.0, ["Механика"], AWD),
        ]),
        "2019–2025": make_generation([
            ("2.0i e-Boxer · 150 л.с.", "Бензин", 7.0, ["Lineartronic CVT"], AWD),
            ("2.5i · 185 л.с.", "Бензин", 7.8, ["Lineartronic CVT"], AWD),
        ]),
    },
}

WORLD_CARS.update({
    "Dacia": {"Logan": GENS_STD, "Sandero": GENS_STD, "Duster": GENS_STD, "Jogger": GENS_STD, "Spring": GENS_STD},
    "Cupra": {"Formentor": GENS_STD, "Leon": GENS_STD, "Born": GENS_STD, "Tavascan": GENS_STD},
    "Abarth": {"500 / 595 / 695": GENS_STD, "600e": GENS_STD},
    "DS Automobiles": {"DS 3": GENS_STD, "DS 4": GENS_STD, "DS 7": GENS_STD, "DS 9": GENS_STD},
    "Lancia": {"Ypsilon": GENS_STD, "Delta": GENS_STD, "Thema": GENS_STD},
    "Alpine": {"A110": GENS_STD, "A290": GENS_STD},
    "Aston Martin": {"Vantage": GENS_STD, "DB11 / DB12": GENS_STD, "DBX": GENS_STD},
    "McLaren": {"570S": GENS_STD, "720S": GENS_STD, "Artura": GENS_STD},
    "Lotus": {"Elise": GENS_STD, "Evora": GENS_STD, "Emira": GENS_STD, "Eletre": GENS_STD},
    "Ineos": {"Grenadier": GENS_STD, "Fusilier": GENS_STD},
    "Koenigsegg": {"Jesko": GENS_STD, "Regera": GENS_STD, "Gemera": GENS_STD},
    "Rimac": {"Nevera": GENS_STD},
    "Vauxhall": {"Corsa": GENS_STD, "Astra": GENS_STD, "Mokka": GENS_STD, "Grandland": GENS_STD},
    "Daihatsu": {"Mira": GENS_STD, "Sirion": GENS_STD, "Terios": GENS_STD, "Xenia": GENS_STD},
    "Isuzu": {"D-Max": GENS_STD, "MU-X": GENS_STD},
    "Mitsuoka": {"Viewt": GENS_STD, "Buddy": GENS_STD, "Orochi": GENS_STD},
    "Tata": {"Tiago": GENS_STD, "Tigor": GENS_STD, "Nexon": GENS_STD, "Harrier": GENS_STD, "Safari": GENS_STD},
    "Mahindra": {"Thar": GENS_STD, "Scorpio N": GENS_STD, "XUV 3XO": GENS_STD, "XUV700": GENS_STD},
    "Maruti Suzuki": {"Swift": GENS_STD, "Baleno": GENS_STD, "Dzire": GENS_STD, "Brezza": GENS_STD, "Ertiga": GENS_STD},
    "Proton": {"Saga": GENS_STD, "Persona": GENS_STD, "X50": GENS_STD, "X70": GENS_STD, "S70": GENS_STD},
    "Perodua": {"Axia": GENS_STD, "Myvi": GENS_STD, "Bezza": GENS_STD, "Ativa": GENS_STD},
    "VinFast": {"VF 3": GENS_STD, "VF 6": GENS_STD, "VF 7": GENS_STD, "VF 8": GENS_STD, "VF 9": GENS_STD},
    "Great Wall": {"Poer / Cannon": GENS_STD, "Ora 03": GENS_STD, "Wingle": GENS_STD},
    "Changan": {"Alsvin": GENS_STD, "CS55 Plus": GENS_STD, "CS75 Plus": GENS_STD, "Deepal S07": GENS_STD},
    "Dongfeng": {"Aeolus": GENS_STD, "M-Hero 917": GENS_STD, "Nammi 01": GENS_STD, "Rich 6": GENS_STD},
    "GAC": {"GS3": GENS_STD, "GS8": GENS_STD, "Aion Y": GENS_STD, "Aion V": GENS_STD},
    "Hongqi": {"H5": GENS_STD, "H9": GENS_STD, "HS5": GENS_STD, "E-HS9": GENS_STD},
    "FAW": {"Bestune T77": GENS_STD, "Bestune T99": GENS_STD, "Hongqi H5": GENS_STD, "Hongqi E-HS9": GENS_STD},
    "MG": {"MG 3": GENS_STD, "MG 4": GENS_STD, "MG 5": GENS_STD, "ZS": GENS_STD, "HS": GENS_STD},
    "JAC": {"J7": GENS_STD, "JS4": GENS_STD, "T8": GENS_STD, "e-JS4": GENS_STD},
    "Leapmotor": {"T03": GENS_STD, "C10": GENS_STD, "C16": GENS_STD},
    "Seres": {"3": GENS_STD, "5": GENS_STD, "7": GENS_STD},
    "Wuling": {"Hongguang Mini EV": GENS_STD, "Bingo": GENS_STD, "Starlight": GENS_STD},
    "Baojun": {"Yep": GENS_STD, "KiWi EV": GENS_STD, "RC-5": GENS_STD},
    "Roewe": {"i5": GENS_STD, "D7": GENS_STD, "RX5": GENS_STD, "Marvel R": GENS_STD},
    "AITO": {"M5": GENS_STD, "M7": GENS_STD, "M9": GENS_STD},
    "Denza": {"D9": GENS_STD, "N7": GENS_STD, "Z9 GT": GENS_STD},
    "Yangwang": {"U8": GENS_STD, "U9": GENS_STD, "U7": GENS_STD},
    "Xiaomi Auto": {"SU7": GENS_STD, "YU7": GENS_STD},
    "BAIC": {"Beijing X3": GENS_STD, "Beijing X7": GENS_STD, "BJ40": GENS_STD},
    "Aiways": {"U5": GENS_STD, "U6": GENS_STD},
    "UAZ": {"Patriot": GENS_STD, "Hunter": GENS_STD, "Profi": GENS_STD},
    "Moskvich": {"3": GENS_STD, "3e": GENS_STD, "6": GENS_STD, "8": GENS_STD},
    "Aurus": {"Senat": GENS_STD, "Komendant": GENS_STD},
    "Iran Khodro": {"Tara": GENS_STD, "Dena": GENS_STD, "Samand": GENS_STD},
    "SAIPA": {"Shahin": GENS_STD, "Quick": GENS_STD, "Saina": GENS_STD},
    "Togg": {"T10X": GENS_STD, "T10F": GENS_STD},
    "Karma": {"Revero": GENS_STD, "GS-6": GENS_STD},
})


def catalog_key(value):
    return re.sub(r"[^\w]", "", str(value).casefold())


@st.cache_data(ttl=7 * 24 * 3600, show_spinner="Обновляю мировой список марок…")
def get_vpic_car_makes():
    try:
        response = requests.get(
            "https://vpic.nhtsa.dot.gov/api/vehicles/GetMakesForVehicleType/car",
            params={"format": "json"},
            headers={"User-Agent": "AutoProWorld/7.0"},
            timeout=7,
        )
        response.raise_for_status()
        results = response.json().get("Results", [])
        return sorted({
            str(row.get("MakeName", "")).strip()
            for row in results
            if str(row.get("MakeName", "")).strip()
        }, key=str.casefold)
    except (requests.RequestException, ValueError, TypeError):
        return []


@st.cache_data(ttl=7 * 24 * 3600, show_spinner="Загружаю модели этой марки…")
def get_vpic_models(make):
    try:
        response = requests.get(
            f"https://vpic.nhtsa.dot.gov/api/vehicles/GetModelsForMake/{quote(make, safe='')}",
            params={"format": "json"},
            headers={"User-Agent": "AutoProWorld/7.0"},
            timeout=7,
        )
        response.raise_for_status()
        results = response.json().get("Results", [])
        return sorted({
            str(row.get("Model_Name", "")).strip()
            for row in results
            if str(row.get("Model_Name", "")).strip()
        }, key=str.casefold)
    except (requests.RequestException, ValueError, TypeError):
        return []


def get_makes():
    local_makes = list(WORLD_CARS)
    seen = {catalog_key(make) for make in local_makes}
    api_makes = [make for make in get_vpic_car_makes() if catalog_key(make) not in seen]
    return ["— Выберите марку —"] + sorted(local_makes + api_makes, key=str.casefold)


def get_models(make):
    if not make or make == "— Выберите марку —":
        return ["— Сначала выберите марку —"]
    local_models = list(WORLD_CARS.get(make, {}))
    if local_models:
        return sorted(local_models, key=str.casefold)
    return get_vpic_models(make) or ["Модели не найдены в каталоге"]
for k, v in [("active_tab", "trip"), ("route_pts", []), ("active_azs", "OKKO"), ("nearby_list", [])]:
    if k not in st.session_state: st.session_state[k] = v


def _ap_brand_badge(mk):
    s = str(mk)
    if not s or s.startswith("?") or s.startswith("-"):
        return s
    m = s.strip().lower()
    icons = {
        "mercedes-benz": "?", "bmw": "??", "audi": "?", "volkswagen": "??",
        "toyota": "??", "lexus": "??", "skoda": "??", "renault": "??",
        "peugeot": "??", "citroen": "??", "ford": "??", "opel": "?",
        "hyundai": "??", "kia": "??", "nissan": "?", "mazda": "??",
        "honda": "??", "volvo": "???", "porsche": "??", "ferrari": "??",
        "lamborghini": "??", "tesla": "?", "zeekr": "?", "byd": "?",
        "chevrolet": "?", "dodge": "??", "jeep": "???", "land rover": "??",
        "mitsubishi": "??", "subaru": "?", "suzuki": "??", "fiat": "????",
        "alfa romeo": "??", "jaguar": "??", "mini": "??", "smart": "?"
    }
    return f"{icons.get(m, '??')}  {s}"

def _ap_logo_html(mk):
    s = str(mk).strip()
    if not s or s.startswith("?") or s.startswith("-"):
        return ""
    slug = s.lower().replace(" ", "-").replace("_", "-")
    fixes = {"mercedes-benz": "mercedes-benz", "alfa romeo": "alfa-romeo", "aston martin": "aston-martin", "land rover": "land-rover", "rolls-royce": "rolls-royce"}
    slug = fixes.get(s.lower(), slug)
    u = f"https://githubusercontent.com{slug}.png"
    return f"<div style='display:inline-flex;align-items:center;gap:10px;background:#1b2217;border:1px solid #65a30d;border-radius:10px;padding:6px 14px;margin:4px 0 8px 0;'><img src='{u}' onerror=\"this.style.display='none'\" style='height:32px;width:auto;object-fit:contain;'><b style='color:#d9f99d;font-size:15px;'>{s}</b></div>"

ALL_MAKES = get_makes()
l_col1, l_col2 = st.columns([3.5, 1])
with l_col1: st.markdown("<div class='brand'><span class='brand-mark'>A</span><span>AUTO PRO<div class='brand-sub'>Планируй поездку проще</div></span></div>", unsafe_allow_html=True)
with l_col2: sel_lang = st.selectbox("🌐 Language", list(LANGS.keys()), index=0, label_visibility="collapsed")
L = LANGS[sel_lang]


@st.fragment(run_every="30m")
def render_azs_price_section():
    st.markdown(f"<div class='section-heading'>{L['t3']}</div>", unsafe_allow_html=True)
    country_options = list(dict.fromkeys(info["country"] for info in AZS_NETWORKS.values()))
    selected_country = st.selectbox("Страна", country_options, key="azs_country")
    refresh_col, status_col = st.columns([1, 2])
    with refresh_col:
        refresh_prices = st.button("🔄 Проверить цены", key="refresh_real_prices", width="stretch")
    with status_col:
        st.caption("Автопроверка раз в 30 минут; источник может обновлять прайсы реже.")
    if refresh_prices:
        get_ukraine_city_prices.clear()
        get_live_azs_prices.clear()
        get_eu_fuel_prices.clear()
        get_ukraine_network_average_prices.clear()
        st.rerun()

    if selected_country != "Украина":
        st.info("Для этой страны пока нет подключённого источника проверенных актуальных цен. Примерные цифры не показываю.")
        return

    try:
        with st.spinner("Загружаю цены из источника…"):
            source_data = get_ukraine_city_prices()
    except Exception:
        st.error("Не удалось получить свежие цены. Попробуйте обновить позже.")
        return

    city_labels = {"Kyiv": "Киев", "Kharkiv": "Харьков", "Lviv": "Львов", "Odesa": "Одесса", "Dnipro": "Днепр", "Poltava": "Полтава"}
    city_options = {city_labels.get(city, city): city for city in source_data["cities"]}
    selected_city_label = st.selectbox("Город", list(city_options), key="azs_city")
    selected_city = city_options[selected_city_label]
    st.caption(
        f"[Источник: НафтоРынок](https://www.nefterynok.info/en/fuel-prices) · "
        f"Цены сетей в городе, а не гарантированная цена каждой конкретной АЗС. "
        f"Последняя публикация источника: {source_data['updated_at'] or 'время не указано'} · "
        "источник обновляется до пяти раз в неделю."
    )

    aliases = {
        "ukrnafta": "УКРНАФТА",
        "брсм": "БРСМ-НАФТА",
        "brsm": "БРСМ-НАФТА",
        "shell": "SHELL",
    }
    rows = source_data["cities"].get(selected_city, [])
    grid_cols = st.columns(3)
    for index, row in enumerate(rows):
        source_name = row["network"]
        network_name = aliases.get(source_name.casefold(), source_name)
        prices = row["prices"]

        def price_text(value):
            return f"{value:g} грн/л" if value is not None else "нет данных"

        with grid_cols[index % len(grid_cols)]:
            with st.container(border=True):
                st.markdown(f"**{network_name}**")
                st.caption(selected_city_label)
                st.write(f"А-95: {price_text(prices['a95'])}")
                st.write(f"А-92: {price_text(prices['a92'])}")
                st.write(f"Дизель: {price_text(prices['diesel'])}")
                st.write(f"Газ: {price_text(prices['lpg'])}")
                if network_name in AZS_NETWORKS and st.button(
                    f"Выбрать {network_name}",
                    key=f"sel_live_azs_{selected_city}_{network_name}",
                    width="stretch",
                ):
                    st.session_state.active_azs = network_name
                    st.session_state.trip_station_network = network_name
                    st.rerun()

nav_labels = {"trip": "Маршрут", "vehicle": "Автомобиль", "tickets": "Билеты", "customs": "Растаможка", "azs": "Цены АЗС"}
if st.session_state.active_tab not in nav_labels:
    st.session_state.active_tab = "trip"
selected_tab = st.segmented_control(
    "Раздел приложения",
    options=list(nav_labels),
    format_func=lambda value: nav_labels[value],
    key="main_navigation",
    default=st.session_state.active_tab,
    width="stretch",
)
if selected_tab and selected_tab != st.session_state.active_tab:
    st.session_state.active_tab = selected_tab
if st.session_state.active_tab == "trip":
    st.markdown(f"<div class='section-heading'>{L['t1']} <span style='color:#a6b1a6;font-weight:500'>· {st.session_state.active_azs}</span></div>", unsafe_allow_html=True)
    route_origin_query = st.session_state.get("trip_from_city", "Харьков")
    route_destination_query = st.session_state.get("trip_to_city", "Львов")
    route_origin_place = geocode_place(route_origin_query) if route_origin_query.strip() else None
    route_destination_place = geocode_place(route_destination_query) if route_destination_query.strip() else None
    route_country_codes = {
        place["country_code"] for place in (route_origin_place, route_destination_place)
        if place and place.get("country_code")
    }
    c1, c2, c3, c4, c5 = st.columns([1, 1.1, 0.8, 1.25, 1.2])
    with c1:
        sel_make = st.selectbox(f"Марка ({len(ALL_MAKES)-1})", ALL_MAKES, index=0, format_func=_ap_brand_badge, key="trip_make")
    models_for_sel = get_models(sel_make)
    _lh = _ap_logo_html(sel_make)
    if _lh: st.markdown(_lh, unsafe_allow_html=True)
    with c2:
        sel_model = st.selectbox(f"Модель ({len(models_for_sel)})", models_for_sel, key=f"trip_model_{sel_make}")
    model_key = (sel_make, sel_model)
    detailed_generations = MODEL_POWERTRAINS.get(model_key)
    gens_map = WORLD_CARS[sel_make][sel_model] if (sel_make in WORLD_CARS and sel_model in WORLD_CARS[sel_make]) else GENS_STD
    with c3:
        default_year = 2012 if model_key == ("Peugeot", "3008") else 2018
        model_year = st.number_input("Год выпуска", min_value=1900, max_value=2026, value=default_year, step=1, key=f"trip_year_{sel_make}_{sel_model}")
    generation_options = list(detailed_generations) if detailed_generations else list(gens_map)
    sel_rest = generation_options[0]
    if detailed_generations:
        for generation in generation_options:
            years = re.search(r"(\d{4})[–-](\d{4})", generation)
            if years and int(years.group(1)) <= model_year <= int(years.group(2)):
                sel_rest = generation
                break
        else:
            bounds = [(abs(model_year - int(m.group(1))), key) for key in generation_options if (m := re.search(r"(\d{4})[–-](\d{4})", key))]
            if bounds:
                sel_rest = min(bounds, key=lambda item: item[0])[1]
    else:
        facelift = next((option for option in generation_options if "рест" in option.casefold()), generation_options[-1])
        pre_facelift = next((option for option in generation_options if "дорест" in option.casefold()), generation_options[0])
        sel_rest = pre_facelift if model_year <= 2013 else facelift
    engine_map = detailed_generations[sel_rest] if detailed_generations else gens_map[sel_rest]
    with c4:
        sel_eng = st.selectbox(L["eng"], list(engine_map), format_func=_ap_enrich_eng, key=f"trip_engine_{sel_make}_{sel_model}_{sel_rest}")
    engine_profile = engine_map[sel_eng]
    gearbox_options = engine_profile["gearboxes"] if detailed_generations else (["Редуктор, 1 передача"] if engine_profile[0] == "Электро (кВт·ч)" else GENERIC_GEARBOXES)
    drive_options = engine_profile["drives"] if detailed_generations else ["Передний (FWD)", "Задний (RWD)", "Полный (AWD / 4×4)"]
    w_factor = 1.0 if detailed_generations else get_weight_factor(sel_model)
    with c5:
        gearbox = st.selectbox("Коробка передач", gearbox_options, key=f"gearbox_{sel_make}_{sel_model}_{sel_rest}_{sel_eng}")
    p1, p2, p3, p4 = st.columns([1.1, 1.1, 1.35, 1])
    with p1:
        sel_drive = st.selectbox("Привод", drive_options, key=f"drive_{sel_make}_{sel_model}_{sel_rest}_{sel_eng}")
    station_options = [name for name, info in AZS_NETWORKS.items() if info.get("country") == "Украина"]
    if "trip_station_network" not in st.session_state:
        st.session_state.trip_station_network = st.session_state.active_azs
    with p3:
        selected_station = st.selectbox("Сеть АЗС в Украине", station_options, index=station_options.index(st.session_state.active_azs) if st.session_state.active_azs in station_options else 0, key="trip_station_network")
    st.session_state.active_azs = selected_station
    with p4:
        avg_spd = st.number_input(L["spd"], 20, 250, 90, 5, key="trip_avg_spd")
    fuel_type = engine_profile["fuel"] if detailed_generations else engine_profile[0]
    drive_factor = 1.08 if "Полный" in sel_drive else (1.03 if "Задний" in sel_drive else 1.0)
    gearbox_factor = 1.04 if "автомат" in gearbox.casefold() else (1.02 if "вариатор" in gearbox.casefold() or "cvt" in gearbox.casefold() else (1.03 if "робот" in gearbox.casefold() or "dct" in gearbox.casefold() or "dsg" in gearbox.casefold() else 1.0))
    raw_cons = engine_profile["consumption"] if detailed_generations else engine_profile[1]
    def_cons = raw_cons * w_factor * drive_factor * gearbox_factor
    if avg_spd < 60:
        spd_factor = 1.12 + (60 - avg_spd) * 0.003
    elif avg_spd <= 100:
        spd_factor = 1.12 - (avg_spd - 60) * 0.0055
    else:
        spd_factor = 0.90 + (avg_spd - 100) * (0.008 if w_factor >= 1.15 else 0.006)
    auto_cons_spd = round(def_cons * spd_factor, 1)
    if detailed_generations:
        consumption_note = "Расход рассчитан по выбранному мотору и скорректирован по коробке, приводу и средней скорости."
    else:
        consumption_note = "Для этой модели нет подробной базы моторов; расход — ориентир по классу двигателя, коробке, приводу и скорости."
    st.caption(f"{sel_make} {sel_model} · {model_year} · {sel_rest} · {sel_eng} · {consumption_note}")
    with p2:
        cons_100 = st.number_input(L["cons"], 1.0, 60.0, float(auto_cons_spd), 0.1, key=f"c100_{sel_make}_{sel_model}_{model_year}_{sel_rest}_{sel_eng}_{gearbox}_{sel_drive}_{avg_spd}")

    r1, r2, r3 = st.columns([1.3, 1.3, 0.8])
    with r1:
        from_city = st.text_input(L["from"], value="Харьков", placeholder="Харьков, Украина / New York, USA", key="trip_from_city")
    with r2:
        to_city = st.text_input(L["to"], value="Львов", placeholder="Львов, Украина / Los Angeles, USA", key="trip_to_city")
    with r3:
        st.markdown("<div style='padding-top:28px;'></div>", unsafe_allow_html=True)
        calc_clicked = st.button(L["calc"], width="stretch")

    route_query = (from_city.strip(), to_city.strip())
    if calc_clicked or route_query != st.session_state.get("last_route_query"):
        st.session_state.last_route_query = route_query
        st.session_state.route_pts = []
        if all(route_query):
            pt_a, pt_b = geocode_city(route_query[0]), geocode_city(route_query[1])
            if pt_a and pt_b:
                st.session_state.route_pts = [pt_a, pt_b]
            elif calc_clicked:
                st.warning("Не нашёл один из городов. Добавьте страну, например: Springfield, Illinois, USA.")
        elif calc_clicked:
            st.warning("Введите город отправления и город назначения.")

    route_data = None
    if len(st.session_state.route_pts) == 2:
        p_a, p_b = st.session_state.route_pts
        route_data = get_driving_route(p_a, p_b)
        if not route_data or route_data["distance_km"] <= 0:
            st.warning("Не удалось построить автомобильный маршрут. Проверьте города и укажите страну, если есть совпадения.")

    if route_data and route_data["distance_km"] > 0:
        trip_km = route_data["distance_km"]
        need_liters = trip_km * cons_100 / 100
        hrs = trip_km / avg_spd
        unit_lbl = "кВт·ч" if "Электро" in fuel_type else "л"
        with st.spinner("Определяю страны вдоль маршрута и загружаю цены…"):
            try:
                country_segments = get_country_segments(route_data["coordinates"], trip_km)
            except (requests.RequestException, ValueError, KeyError, TypeError, zipfile.BadZipFile):
                country_segments = []
            try:
                eu_prices = get_eu_fuel_prices()
            except (requests.RequestException, ValueError, KeyError, zipfile.BadZipFile):
                eu_prices = None

        st.markdown(f"""
        <div class='trip-results'>
            <div class='res-card'><div class='res-lbl'>Маршрут и время</div><div class='res-val hl'>{trip_km:,.0f} км</div><div style='font-size:12px;color:#a6b1a6;margin-top:3px'>{int(hrs)} ч {int((hrs-int(hrs))*60)} мин · средняя скорость {avg_spd} км/ч</div></div>
            <div class='res-card'><div class='res-lbl'>Расход топлива</div><div class='res-val hl'>{need_liters:,.1f} {unit_lbl}</div><div style='font-size:12px;color:#a6b1a6;margin-top:3px'>{cons_100} {unit_lbl}/100 км · {fuel_type}</div></div>
            <div class='res-card'><div class='res-lbl'>Страны на пути</div><div class='res-val'>{len(country_segments) if country_segments else '—'}</div><div style='font-size:12px;color:#a6b1a6;margin-top:3px'>цены показаны по каждой стране</div></div>
            <div class='res-card'><div class='res-lbl'>Выбранная сеть</div><div class='res-val'>{selected_station}</div><div style='font-size:12px;color:#a6b1a6;margin-top:3px'>цена этой сети — для украинского участка</div></div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("### Расходы по странам")
        st.caption("Границы рассчитаны по автомобильной линии с шагом около 10 км. В ЕС указана недельная средняя цена страны. В Украине берётся цена выбранной сети по городу, а если её нет — средняя цена этой сети по стране. Это оценка маршрута, не прайс конкретной колонки.")
        country_currencies = {"AT":"€","BE":"€","BG":"лв","CY":"€","CZ":"Kč","DE":"€","DK":"kr","EE":"€","ES":"€","FI":"€","FR":"€","GR":"€","HR":"€","HU":"Ft","IE":"€","IT":"€","LT":"€","LU":"€","LV":"€","MT":"€","NL":"€","PL":"zł","PT":"€","RO":"lei","SE":"kr","SI":"€","SK":"€","UA":"грн"}
        eu_country_codes = set((eu_prices or {}).get("prices", {}))
        fuel_price_key = {"Бензин":"petrol", "Дизель":"diesel", "Газ":"lpg"}.get(fuel_type)
        city_aliases = {"харьков":"Kharkiv", "харків":"Kharkiv", "kharkiv":"Kharkiv", "бохум":"Bochum", "bochum":"Bochum", "киев":"Kyiv", "київ":"Kyiv", "kyiv":"Kyiv", "львов":"Lviv", "львів":"Lviv", "lviv":"Lviv", "одесса":"Odesa", "одеса":"Odesa", "odesa":"Odesa", "днепр":"Dnipro", "дніпро":"Dnipro", "dnipro":"Dnipro", "полтава":"Poltava", "poltava":"Poltava"}
        origin_label = from_city.strip().casefold()
        route_origin_city = next((city for alias, city in city_aliases.items() if alias in origin_label), st.session_state.get("azs_city", "Kyiv"))
        ua_quote = get_city_network_fuel_price(route_origin_city, selected_station, fuel_type)
        network_price_key = {"Бензин":"a95", "Дизель":"dt", "Газ":"lpg"}.get(fuel_type)
        ua_network_fallback = None
        if not ua_quote and network_price_key:
            try:
                ua_network_fallback = get_ukraine_network_average_prices().get(selected_station, {}).get(network_price_key)
            except requests.RequestException:
                ua_network_fallback = None
        country_cols = st.columns(3)
        known_costs = []
        if not country_segments:
            st.warning("Не удалось определить страны линии. Проверьте сетевое подключение и постройте маршрут ещё раз.")
        for index, segment in enumerate(country_segments):
            code = segment["country_code"]
            segment_liters = segment["distance_km"] * cons_100 / 100
            price = None
            unit_price = None
            currency = country_currencies.get(code, "местная валюта")
            source_note = "Проверенная цена пока недоступна"
            if fuel_price_key and code == "UA" and ua_quote:
                unit_price = ua_quote["price"]
                currency = "грн"
                price = unit_price * segment_liters
                source_note = f"{selected_station} · {ua_quote['city']} · обновление источника: {ua_quote['updated_at'] or 'дата не указана'}"
            elif fuel_price_key and code == "UA" and ua_network_fallback is not None:
                unit_price = ua_network_fallback
                currency = "грн"
                price = unit_price * segment_liters
                source_note = f"{selected_station} · средняя цена сети по Украине · [Minfin](https://index.minfin.com.ua/ua/markets/fuel/tm/)"

            elif fuel_price_key and code in eu_country_codes and eu_prices:
                unit_price = eu_prices["prices"][code].get(fuel_price_key)
                if unit_price is not None:
                    price = unit_price * segment_liters
                    currency = country_currencies.get(code, "валюта страны")
                    source_note = f"Средняя по стране · бюллетень ЕС от {eu_prices['date']}"
            with country_cols[index % len(country_cols)]:
                with st.container(border=True):
                    st.markdown(f"**{segment['country']}**")
                    st.caption(f"{segment['distance_km']:,.0f} км по стране · {segment_liters:,.1f} {unit_lbl}")
                    if price is not None:
                        st.markdown(f"<div style='font-size:23px;font-weight:750;color:#d6f36a'>{price:,.2f} {currency}</div>", unsafe_allow_html=True)
                        st.caption(f"Цена за литр: {unit_price:.3f} {currency} · {source_note}")
                        known_costs.append((code, price, currency))
                    else:
                        st.markdown("**Цена пока недоступна**")
                        st.caption(source_note if fuel_price_key else "Для электричества нет сопоставимого источника цены на этом маршруте.")
        if known_costs:
            st.caption("Расходы даны отдельно в валюте каждой страны. Общую сумму не складываю между валютами без актуального курса.")
        with st.expander("🛣️ Платные дороги на маршруте", expanded=True):
            st.caption("Проверяю правила для легкового автомобиля. Цена конкретного участка зависит от выбранной дороги, класса авто и даты поездки.")
            for segment in country_segments:
                code, country = segment["country_code"], segment["country"]
                if code == "UA":
                    st.write(f"**{country} · ориентир 0 грн** — для легковых авто на обычных дорогах общего пользования. [Пояснение Минразвития Украины](https://mininfra.gov.ua/news/platni-dorohy-tekhnichnyi-ta-prydorozhnii-kontrol-mify-ta-fakty-pro-ievrointehratsiiu-u-transporti)")
                elif code == "DE":
                    st.write(f"**{country} · 0 € для легкового авто** на федеральных дорогах; грузовая система Toll Collect не рассчитывает цену для обычной легковой машины. [Сайт Toll Collect](https://www.toll-collect.de/en/toll_collect/toll.html)")
                elif code == "PL":
                    st.write(f"**{country} · возможна плата на отдельных концессионных участках**. Полная цена по этому треку не определена, поэтому сумму не выдумываю. [Оператор A2](https://www.autostrada-a2.pl/en/tolls/) · [официальный e-TOLL: карта сети и калькулятор](https://etoll.gov.pl/en/toll-road-network/)")
                elif code == "CZ":
                    st.write(f"**{country} · проверь электронную виньетку**, если маршрут включает платную автомагистраль. [Официальный магазин eDalnice](https://edalnice.cz/en/index.html)")
                else:
                    st.write(f"**{country} · тариф не посчитан автоматически.** Для этой страны пока нет подключённого официального калькулятора по участкам; проверь виньетку/платные дороги у оператора или дорожного ведомства.")
            st.caption("Для Польши, Чехии и остальных стран точная сумма требует определения конкретных платных отрезков. Геометрия маршрута показывает страны, но не гарантирует данные тарифного оператора.")
        if any(segment["country_code"] == "??" for segment in country_segments):
            st.info("Часть линии проходит по территории, которую не удалось уверенно отнести к стране в открытой карте границ.")
        st.caption("Источники: [Еженедельный бюллетень цен топлива Еврокомиссии](https://energy.ec.europa.eu/data-and-analysis/weekly-oil-bulletin_en) · [городские цены сетей Украины](https://www.nefterynok.info/en/fuel-prices) · автомобильный маршрут OpenStreetMap/OSRM.")
elif st.session_state.active_tab == "vehicle":
    st.markdown("<div class='section-heading'>История и комплектация автомобиля</div>", unsafe_allow_html=True)
    st.write("Базовые характеристики по VIN или номеру регистрации. Данные приходят из справочников стран и могут отличаться по полноте.")
    with st.expander("Подключить международный справочник"):
        regcheck_username = st.text_input("Имя пользователя RegCheck", key="regcheck_username", placeholder="Нужно для запросов вне США")
        st.caption("RegCheck заявляет поддержку более 50 стран. Для использования нужен аккаунт и кредиты; доступность полей зависит от страны. Номер отправляется провайдеру только после нажатия кнопки поиска.")
        st.caption("[Регистрация и справка RegCheck](https://www.regcheck.org.uk/data/api-docs.aspx) · Поиск выводит только характеристики машины: сведения о владельце, адреса и юридические данные скрыты.")
    regcheck_username = st.session_state.get("regcheck_username", "").strip()
    with st.form("vin_lookup_form"):
        vin_input = st.text_input("VIN (17 символов)", max_chars=17, placeholder="Например, VIN из свидетельства о регистрации")
        vin_submit = st.form_submit_button("Проверить VIN", width="stretch")
    if vin_submit:
        vin = re.sub(r"\s+", "", vin_input).upper()
        if not re.fullmatch(r"[A-HJ-NPR-Z0-9]{17}", vin):
            st.error("Проверь VIN: нужно ровно 17 символов; буквы I, O и Q в VIN не используются.")
        else:
            try:
                if regcheck_username:
                    with st.spinner("Ищу VIN в международном справочнике…"):
                        payload = get_regcheck_vehicle("vin", vin, regcheck_username)
                    shown = vehicle_only_fields(payload)
                    if shown:
                        cols = st.columns(3)
                        for index, (label, value) in enumerate(shown):
                            with cols[index % 3]:
                                st.metric(label, value[:80])
                        st.caption("Источник: международный справочник RegCheck. Полнота зависит от страны и конкретного автомобиля; это не подтверждённая история ДТП, владельцев, пробега или ремонтов.")
                    else:
                        st.info("Международный справочник не вернул технические характеристики для этого VIN.")
                else:
                    with st.spinner("Запрашиваю декодер NHTSA…"):
                        decoded = decode_vehicle_vin(vin)
                    if not decoded or decoded.get("ErrorCode", "0") not in ("0", "0,0"):
                        st.warning(decoded.get("ErrorText") or "NHTSA не распознал этот VIN. Для автомобилей других рынков подключи международный справочник выше.")
                    else:
                        values = [("Марка", decoded.get("Make")), ("Модель", decoded.get("Model")), ("Год", decoded.get("ModelYear")), ("Кузов", decoded.get("BodyClass")), ("Двигатель", " · ".join(filter(None, [decoded.get("DisplacementL"), decoded.get("EngineCylinders"), decoded.get("EngineModel")] ))), ("Топливо", decoded.get("FuelTypePrimary")), ("Коробка", decoded.get("TransmissionStyle")), ("Привод", decoded.get("DriveType")), ("Завод", decoded.get("PlantCity"))]
                        shown = [(label, str(value)) for label, value in values if value]
                        if shown:
                            cols = st.columns(3)
                            for index, (label, value) in enumerate(shown):
                                with cols[index % 3]: st.metric(label, value[:80])
                        make, model, year = decoded.get("Make"), decoded.get("Model"), decoded.get("ModelYear")
                        if make and model and year:
                            try:
                                recalls = get_model_recalls(make, model, year)
                                st.markdown("### Отзывные кампании для модели и года")
                                if recalls:
                                    for recall in recalls[:12]:
                                        title = recall.get("Component") or "Отзывная кампания"
                                        with st.expander(f"{title} · {recall.get('NHTSACampaignNumber', '')}"):
                                            st.write(recall.get("Summary") or "Описание отсутствует")
                                            if recall.get("Consequence"): st.caption(f"Риск: {recall['Consequence']}")
                                            if recall.get("Remedy"): st.caption(f"Что сделать: {recall['Remedy']}")
                                    st.caption("Список относится к модели и году выпуска, а не подтверждает, что отзыв открыт именно для этого VIN.")
                                else:
                                    st.success("В базе NHTSA для этой модели и года отзывные кампании не найдены.")
                            except requests.RequestException:
                                st.info("Характеристики получены, но сервис отзывных кампаний сейчас недоступен.")
                        st.caption("Источник: [NHTSA vPIC](https://vpic.nhtsa.dot.gov/api/). Декодер лучше покрывает машины для рынка США и не содержит подтверждённую историю ДТП, владельцев, пробега или ремонтов.")
            except (requests.RequestException, ValueError, ET.ParseError, json.JSONDecodeError):
                st.error("Не получилось получить данные. Проверь имя пользователя и доступ к справочнику, затем попробуй ещё раз.")

    plate_countries = {
        "Великобритания": "Check", "Албания": "CheckAlbania", "Аргентина": "CheckArgentina", "Австралия": "CheckAustralia", "Австрия": "CheckAustria", "Бельгия": "CheckBelgium", "Боливия": "CheckBolivia", "Бразилия": "CheckBrazil", "Канада": "CheckCanada", "Чили": "CheckChile", "Китай": "CheckChina", "Колумбия": "CheckColombia", "Коста-Рика": "CheckCostaRica", "Хорватия": "CheckCroatia", "Кипр": "CheckCyprus", "Чехия": "CheckCzechRepublic", "Дания": "CheckDenmark", "Эквадор": "CheckEcuador", "Эстония": "CheckEstonia", "Финляндия": "CheckFinland", "Франция": "CheckFrance", "Германия (номер KBA)": "CheckGermany", "Греция": "CheckGreece", "Венгрия": "CheckHungary", "Исландия": "CheckIceland", "Индия": "CheckIndia", "Индонезия": "CheckIndonesia", "Ирландия": "CheckIreland", "Израиль": "CheckIsrael", "Италия": "CheckItaly", "Латвия": "CheckLatvia", "Ливан": "CheckLebanon", "Литва": "CheckLithuania", "Малайзия": "CheckMalaysia", "Мальта": "CheckMalta", "Мексика": "CheckMexico", "Нидерланды": "CheckNetherlands", "Новая Зеландия": "CheckNewZealand", "Нигерия": "CheckNigeria", "Норвегия": "CheckNorway", "Оман": "CheckOman", "Пакистан": "CheckPakistan", "Перу": "CheckPeru", "Польша": "CheckPoland", "Португалия": "CheckPortugal", "Румыния": "CheckRomania", "Россия": "CheckRussia", "Сингапур": "CheckSingapore", "Словакия": "CheckSlovakia", "Словения": "CheckSlovenia", "ЮАР": "CheckSouthAfrica", "Испания": "CheckSpain", "Шри-Ланка": "CheckSriLanka", "Швеция": "CheckSweden", "Швейцария": "CheckSwitzerland", "Тайвань": "CheckTaiwan", "Тунис": "CheckTunisia", "ОАЭ": "CheckUAE", "США": "CheckUSA", "Украина": "CheckUkraine"
    }
    st.markdown("### Поиск автомобиля по госномеру")
    st.caption("Поиск доступен для стран, перечисленных в справочнике. Некоторые рынки принимают специальные регистрационные коды, а не обычный номер. Перед отправкой номер и выбранная страна передаются RegCheck по защищённому соединению; приложение показывает только сведения об автомобиле.")
    with st.form("plate_lookup_form"):
        plate_col1, plate_col2 = st.columns([1, 2])
        with plate_col1:
            selected_plate_country = st.selectbox("Страна регистрации", list(plate_countries), key="plate_country")
        with plate_col2:
            plate_input = st.text_input("Госномер", max_chars=18, placeholder="Например, YY07 XHH", key="plate_input")
        plate_submit = st.form_submit_button("Найти автомобиль", width="stretch")
    if plate_submit:
        plate = re.sub(r"\s+", "", plate_input).upper()
        if not regcheck_username:
            st.warning("Сначала укажи имя пользователя RegCheck в блоке «Подключить международный справочник».")
        elif not plate or not re.fullmatch(r"[A-ZА-ЯЁ0-9-]{2,18}", plate):
            st.error("Проверь номер: используй от 2 до 18 букв, цифр или дефисов.")
        else:
            try:
                with st.spinner(f"Ищу автомобиль · {selected_plate_country}…"):
                    payload = get_regcheck_vehicle("plate", plate, regcheck_username, plate_countries[selected_plate_country])
                shown = vehicle_only_fields(payload)
                if shown:
                    cols = st.columns(3)
                    for index, (label, value) in enumerate(shown):
                        with cols[index % 3]: st.metric(label, value[:80])
                else:
                    st.info("По этому номеру не удалось получить характеристики. Проверь страну и формат номера.")
            except (requests.RequestException, ValueError, ET.ParseError, json.JSONDecodeError):
                st.error("Справочник не нашёл автомобиль или временно недоступен. Проверь страну, формат номера и баланс аккаунта.")
    st.caption("RegCheck: [документация и список стран](https://www.regcheck.org.uk/api/reg.asmx) · Для VIN без подключения остаётся [NHTSA vPIC](https://vpic.nhtsa.dot.gov/api/), которая лучше покрывает американские автомобили.")

elif st.session_state.active_tab == "tickets":
    st.markdown("<div class='section-heading'>Билеты и перевозка автомобиля</div>", unsafe_allow_html=True)
    st.write("Ищи расписание и цены здесь — результаты появятся ниже, без перехода на сайт бронирования.")
    t1, t2, t3 = st.columns(3)
    with t1: ticket_from = st.text_input("Откуда", placeholder="Город, аэропорт или порт", key="ticket_from")
    with t2: ticket_to = st.text_input("Куда", placeholder="Город, аэропорт или порт", key="ticket_to")
    with t3: ticket_date = st.date_input("Дата поездки", key="ticket_date")
    passengers = st.number_input("Пассажиры", min_value=1, max_value=8, value=1, step=1, key="ticket_passengers")
    b1, b2 = st.columns(2)
    with b1:
        st.markdown("#### ✈️ Самолёт")
        st.caption("Результаты будут показаны в приложении. Для живых предложений подключи production-ключ Amadeus.")
        with st.expander("Настроить источник авиарейсов"):
            amadeus_id = st.text_input("Amadeus API Key", type="password", key="amadeus_client_id")
            amadeus_secret = st.text_input("Amadeus API Secret", type="password", key="amadeus_client_secret")
            amadeus_environment = st.selectbox("Среда API", ["Боевая — реальные предложения", "Тестовая — демонстрационные данные"], key="amadeus_environment")
            round_trip = st.checkbox("Искать туда и обратно", key="ticket_round_trip")
            return_date = st.date_input("Дата возвращения", key="ticket_return_date") if round_trip else None
            st.caption("Ключи не записываются в файл приложения. При поиске они отправляются только в API Amadeus.")
            st.caption("[Получить ключи разработчика Amadeus](https://developers.amadeus.com/) · В тестовой среде цены могут быть демонстрационными.")
        if st.button("Найти авиарейсы", key="search_flights_in_app", width="stretch"):
            if not ticket_from.strip() or not ticket_to.strip():
                st.warning("Укажи город или аэропорт отправления и прибытия.")
            elif not amadeus_id or not amadeus_secret:
                st.warning("Сначала добавь API Key и API Secret в настройках поиска.")
            else:
                api_root = "https://test.api.amadeus.com" if amadeus_environment.startswith("Тестовая") else "https://api.amadeus.com"
                try:
                    with st.spinner("Ищу варианты перелёта…"):
                        flight_from_code, flight_to_code, flight_offers = search_amadeus_flights(
                            amadeus_id, amadeus_secret, ticket_from, ticket_to, ticket_date,
                            int(passengers), return_date, api_root,
                        )
                    st.markdown(f"##### {flight_from_code} → {flight_to_code} · {ticket_date.isoformat()}")
                    if not flight_offers:
                        st.info("По этому направлению и дате предложений не найдено.")
                    for offer in flight_offers:
                        depart_time = offer["depart_at"].replace("T", " ")
                        arrive_time = offer["arrive_at"].replace("T", " ")
                        with st.container(border=True):
                            fcols = st.columns([1.1, 1, 1])
                            fcols[0].markdown(f"**{offer['airline']}**")
                            fcols[0].caption(f"{offer['stops']} пересадок · {offer['duration']}")
                            fcols[1].markdown(f"{offer['origin']} → {offer['destination']}")
                            fcols[1].caption(f"{depart_time} — {arrive_time}")
                            fcols[2].markdown(f"### {offer['price']} {offer['currency']}")
                            fcols[2].caption(f"за {offer['passengers']} пассажир(а/ов)")
                    if flight_offers:
                        st.caption("Цены взяты из выбранной среды Amadeus; перед покупкой тариф и наличие нужно подтвердить у продавца.")
                except requests.HTTPError as exc:
                    status = exc.response.status_code if exc.response is not None else "?"
                    st.error(f"Amadeus ответил ошибкой {status}. Проверь ключи и среду API.")
                except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
                    st.error(f"Не получилось выполнить поиск рейса: {exc}")
    with b2:
        st.markdown("#### ⛴️ Паром с автомобилем")
        st.caption("Ищи расписание и цену в приложении, включая доступность выбранной модели авто.")
        with st.expander("Настроить источник паромов"):
            ferrygate_key = st.text_input("FerryGate API Key", type="password", key="ferrygate_api_key")
            ferry_has_car = st.checkbox("Перевозить автомобиль", value=True, key="ferry_has_car")
            trip_make = st.session_state.get("trip_make", "")
            trip_model = st.session_state.get(f"trip_model_{trip_make}", "") if trip_make else ""
            ferry_make = st.text_input("Марка автомобиля", value=trip_make if trip_make != "— Выберите марку —" else "", key="ferry_car_make") if ferry_has_car else ""
            ferry_model = st.text_input("Модель автомобиля", value=trip_model if trip_model not in ("", "— Сначала выберите марку —") else "", key="ferry_car_model") if ferry_has_car else ""
            st.caption("Ключ FerryGate передаётся только API поставщика. Для маршрутов нужны порты из каталога перевозчика.")
            st.caption("[Документация FerryGate API](https://ferrygate.com/fr/docs/api-reference) · поиск требует ключ партнёра.")
        if st.button("Найти паромы", key="search_ferries_in_app", width="stretch"):
            if not ticket_from.strip() or not ticket_to.strip():
                st.warning("Укажи порт отправления и порт прибытия.")
            elif not ferrygate_key:
                st.warning("Сначала добавь ключ FerryGate в настройках поиска.")
            elif ferry_has_car and (not ferry_make.strip() or not ferry_model.strip()):
                st.warning("Укажи марку и модель автомобиля для проверки места на пароме.")
            else:
                try:
                    with st.spinner("Проверяю паромные рейсы и наличие места…"):
                        ferry_offers = search_ferrygate(
                            ferrygate_key, ticket_from, ticket_to, ticket_date, int(passengers),
                            ferry_make.strip() if ferry_has_car else "",
                            ferry_model.strip() if ferry_has_car else "",
                        )
                    if not ferry_offers:
                        st.info("На эту дату доступных паромов не найдено.")
                    for offer in ferry_offers:
                        with st.container(border=True):
                            st.markdown(f"**{offer['route']}** · {offer['operator']}")
                            if offer["ship"]: st.caption(f"Судно: {offer['ship']}")
                            ferry_cols = st.columns([1.15, 1, 1])
                            ferry_cols[0].markdown(f"{offer['depart_at']} → {offer['arrive_at']}")
                            ferry_cols[0].caption(f"Длительность: {offer['duration'] or 'не указана'} мин")
                            ferry_cols[1].markdown(f"Авто: {'место найдено' if offer['vehicle'] else 'пешие пассажиры'}")
                            ferry_cols[1].caption(f"Свободные варианты мест: {len(offer['available'])}")
                            ferry_cols[2].markdown(f"### {offer['price'] if offer['price'] is not None else 'Цена по запросу'} {offer['currency']}")
                            ferry_cols[2].caption("тариф на всех пассажиров")
                    if ferry_offers:
                        st.caption("Это результаты поиска, не бронь. Перед покупкой уточни окончательную цену и размеры машины у перевозчика.")
                except requests.HTTPError as exc:
                    status = exc.response.status_code if exc.response is not None else "?"
                    st.error(f"FerryGate ответил ошибкой {status}. Проверь ключ партнёра и доступ к маршруту.")
                except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
                    st.error(f"Не получилось найти паром: {exc}")
    st.markdown("### Проверка габаритов для конкретного парома")
    st.caption("Лимиты различаются у судов и маршрутов. Перепиши ограничения из выбранного рейса: проверка ниже сравнит их с габаритами машины.")
    v1, v2, v3 = st.columns(3)
    with v1:
        car_length = st.number_input("Длина авто, см", 250, 1200, 450, 1, key="car_length")
        ferry_length = st.number_input("Лимит длины, см", 250, 2000, 500, 1, key="ferry_length")
    with v2:
        car_height = st.number_input("Высота авто, см", 100, 500, 165, 1, key="car_height")
        ferry_height = st.number_input("Лимит высоты, см", 100, 800, 200, 1, key="ferry_height")
    with v3:
        car_width = st.number_input("Ширина авто, см", 100, 400, 180, 1, key="car_width")
        ferry_width = st.number_input("Лимит ширины, см", 100, 600, 250, 1, key="ferry_width")
    if car_length <= ferry_length and car_height <= ferry_height and car_width <= ferry_width:
        st.success("По указанным габаритам автомобиль проходит заданные лимиты. Подтверди класс авто и топливо в правилах перевозчика.")
    else:
        st.error("Один или несколько габаритов превышают указанные лимиты этого рейса.")
    st.caption("Проверка габаритов ориентировочная и не заменяет правила перевозчика. [Как Direct Ferries оформляет бронирование с авто](https://www.directferries.co.uk/travel-info/booking-faqs).")

elif st.session_state.active_tab == "customs":
    st.markdown(f"<div class='section-heading'>{L['t2']} <span style='color:#a6b1a6;font-weight:500'>· 1900–2026</span></div>", unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    with c1: c_make = st.selectbox("Марка авто", ALL_MAKES, format_func=_ap_brand_badge, key="cs_make")
    with c2: c_model = st.selectbox("Модель авто", get_models(c_make), key="cs_model")
    with c3: c_year = st.number_input("Год выпуска", 1900, 2026, 2018, 1, key="cs_year")
    c_gens = WORLD_CARS[c_make][c_model] if (c_make in WORLD_CARS and c_model in WORLD_CARS[c_make]) else GENS_STD
    with c4: c_rest = st.selectbox("Кузов", list(c_gens.keys()), key="cs_rest")

    c5, c6, c7, c8 = st.columns(4)
    with c5: c_eng = st.selectbox("Двигатель", list(c_gens[c_rest].keys()), key="cs_eng")
    with c6: c_price_eur = st.number_input("Цена в Европе (EUR)", 100, 500000, 11500, 500)
    def_fuel, _ = c_gens[c_rest][c_eng]
    with c7: c_fuel_type = st.selectbox("Тип топлива", ["Бензин", "Дизель", "Газ", "Электро (кВт·ч)"], index=["Бензин", "Дизель", "Газ", "Электро (кВт·ч)"].index(def_fuel), key="cs_ft")
    with c8: c_cc = st.number_input("Объём (куб.см)", 0, 10000, 1968 if def_fuel != "Электро (кВт·ч)" else 0, 50)

    age_years = min(15, max(1, 2026 - c_year))
    base_rate = (50.0 if c_cc <= 3000 else 100.0) if c_fuel_type in ["Бензин", "Газ"] else (75.0 if c_cc <= 3500 else 150.0)
    excise_eur = base_rate * (c_cc / 1000.0) * age_years
    duty_eur = c_price_eur * 0.10
    vat_eur = (c_price_eur + excise_eur + duty_eur) * 0.20
    if c_fuel_type == "Электро (кВт·ч)": excise_eur, duty_eur, vat_eur = 100.0, 0.0, 0.0
    tot_c = excise_eur + duty_eur + vat_eur
    st.markdown(f"<div class='res-grid'><div class='res-card'><div class='res-lbl'>Автомобиль</div><div class='res-val'>{c_make} {c_model} ({c_year})</div></div><div class='res-card'><div class='res-lbl'>Акциз</div><div class='res-val hl'>{excise_eur:,.0f} EUR</div></div><div class='res-card'><div class='res-lbl'>Пошлина + НДС</div><div class='res-val'>{(duty_eur + vat_eur):,.0f} EUR</div></div><div class='res-card'><div class='res-lbl'>РАСТАМОЖКА / ПОД КЛЮЧ</div><div class='res-val hl'>{tot_c:,.0f} / {(c_price_eur + tot_c):,.0f} EUR</div></div></div>", unsafe_allow_html=True)

elif st.session_state.active_tab == "azs":
    render_azs_price_section()
