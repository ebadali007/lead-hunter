"""
European Local-Language Hunting Presets (Cities of ~100k-1M population + local search terms).

Includes language codes per country and dynamic filtering by TARGET_COUNTRIES & TARGET_CATEGORIES.
"""

from typing import Any, Dict, List, Optional, Tuple

from config import settings


EUROPE_COUNTRY_META: Dict[str, Dict[str, Any]] = {
    "FR": {
        "country": "France",
        "flag": "🇫🇷",
        "language": "fr",
        "cities": [
            "Lyon, France",
            "Toulouse, France",
            "Nantes, France",
            "Strasbourg, France",
            "Montpellier, France",
            "Bordeaux, France",
            "Lille, France",
            "Rennes, France",
            "Nice, France",
        ],
        "categories": {
            "restaurants": "restaurant",
            "dentists": "dentiste",
            "hair salons": "salon de coiffure",
            "plumbers": "plombier",
            "electricians": "électricien",
            "gyms": "salle de sport",
            "hotels/b&bs": "hôtel",
        },
    },
    "ES": {
        "country": "Spain",
        "flag": "🇪🇸",
        "language": "es",
        "cities": [
            "Sevilla, Spain",
            "Valencia, Spain",
            "Málaga, Spain",
            "Zaragoza, Spain",
            "Bilbao, Spain",
            "Murcia, Spain",
            "Alicante, Spain",
            "Córdoba, Spain",
        ],
        "categories": {
            "restaurants": "restaurante",
            "dentists": "dentista",
            "hair salons": "peluquería",
            "plumbers": "fontanero",
            "electricians": "electricista",
            "gyms": "gimnasio",
            "hotels/b&bs": "hotel",
        },
    },
    "PT": {
        "country": "Portugal",
        "flag": "🇵🇹",
        "language": "pt",
        "cities": [
            "Porto, Portugal",
            "Braga, Portugal",
            "Coimbra, Portugal",
            "Funchal, Portugal",
            "Setúbal, Portugal",
            "Aveiro, Portugal",
        ],
        "categories": {
            "restaurants": "restaurante",
            "dentists": "dentista",
            "hair salons": "salão de cabeleireiro",
            "plumbers": "canalizador",
            "electricians": "eletricista",
            "gyms": "ginásio",
            "hotels/b&bs": "hotel",
        },
    },
    "PL": {
        "country": "Poland",
        "flag": "🇵🇱",
        "language": "pl",
        "cities": [
            "Kraków, Poland",
            "Wrocław, Poland",
            "Poznań, Poland",
            "Gdańsk, Poland",
            "Łódź, Poland",
            "Szczecin, Poland",
            "Lublin, Poland",
        ],
        "categories": {
            "restaurants": "restauracja",
            "dentists": "dentysta",
            "hair salons": "fryzjer",
            "plumbers": "hydraulik",
            "electricians": "elektryk",
            "gyms": "siłownia",
            "hotels/b&bs": "hotel",
        },
    },
    "CZ": {
        "country": "Czechia",
        "flag": "🇨🇿",
        "language": "cs",
        "cities": [
            "Brno, Czechia",
            "Ostrava, Czechia",
            "Plzeň, Czechia",
            "Liberec, Czechia",
            "Olomouc, Czechia",
        ],
        "categories": {
            "restaurants": "restaurace",
            "dentists": "zubař",
            "hair salons": "kadeřnictví",
            "plumbers": "instalatér",
            "electricians": "elektrikář",
            "gyms": "posilovna",
            "hotels/b&bs": "hotel",
        },
    },
    "IT": {
        "country": "Italy",
        "flag": "🇮🇹",
        "language": "it",
        "cities": [
            "Bologna, Italy",
            "Firenze, Italy",
            "Torino, Italy",
            "Verona, Italy",
            "Padova, Italy",
            "Bari, Italy",
            "Genova, Italy",
            "Palermo, Italy",
        ],
        "categories": {
            "restaurants": "ristorante",
            "dentists": "dentista",
            "hair salons": "parrucchiere",
            "plumbers": "idraulico",
            "electricians": "elettricista",
            "gyms": "palestra",
            "hotels/b&bs": "hotel",
        },
    },
    "BE": {
        "country": "Belgium",
        "flag": "🇧🇪",
        "language": "fr",
        "cities": [
            "Antwerp, Belgium",
            "Ghent, Belgium",
            "Liège, Belgium",
            "Charleroi, Belgium",
            "Bruges, Belgium",
            "Namur, Belgium",
        ],
        "categories": {
            "restaurants": "restaurant",
            "dentists": "dentiste",
            "hair salons": "salon de coiffure",
            "plumbers": "plombier",
            "electricians": "électricien",
            "gyms": "fitness",
            "hotels/b&bs": "hôtel",
        },
    },
    "IE": {
        "country": "Ireland",
        "flag": "🇮🇪",
        "language": "en",
        "cities": [
            "Cork, Ireland",
            "Galway, Ireland",
            "Limerick, Ireland",
            "Waterford, Ireland",
        ],
        "categories": {
            "restaurants": "restaurant",
            "dentists": "dentist",
            "hair salons": "hair salon",
            "plumbers": "plumber",
            "electricians": "electrician",
            "gyms": "gym",
            "hotels/b&bs": "bed and breakfast",
        },
    },
    "UK": {
        "country": "United Kingdom",
        "flag": "🇬🇧",
        "language": "en",
        "cities": [
            "Bristol, UK",
            "Leeds, UK",
            "Sheffield, UK",
            "Liverpool, UK",
            "Newcastle upon Tyne, UK",
            "Cardiff, UK",
            "Nottingham, UK",
            "Edinburgh, UK",
            "Glasgow, UK",
        ],
        "categories": {
            "restaurants": "restaurant",
            "dentists": "dentist",
            "hair salons": "hair salon",
            "plumbers": "plumber",
            "electricians": "electrician",
            "gyms": "gym",
            "hotels/b&bs": "bed and breakfast",
        },
    },
    "DE": {
        "country": "Germany (Manual Only)",
        "flag": "🇩🇪",
        "language": "de",
        "cities": ["Hamburg, Germany", "Köln, Germany", "Leipzig, Germany", "Dresden, Germany"],
        "categories": {
            "restaurants": "Restaurant",
            "dentists": "Zahnarzt",
            "hair salons": "Friseur",
            "plumbers": "Klempner",
            "electricians": "Elektriker",
            "gyms": "Fitnessstudio",
            "hotels/b&bs": "Hotel",
        },
    },
    "AT": {
        "country": "Austria (Manual Only)",
        "flag": "🇦🇹",
        "language": "de",
        "cities": ["Graz, Austria", "Linz, Austria", "Salzburg, Austria", "Innsbruck, Austria"],
        "categories": {
            "restaurants": "Restaurant",
            "dentists": "Zahnarzt",
            "hair salons": "Friseur",
            "plumbers": "Installateur",
            "electricians": "Elektriker",
            "gyms": "Fitnessstudio",
            "hotels/b&bs": "Hotel",
        },
    },
    "NL": {
        "country": "Netherlands (Manual Only)",
        "flag": "🇳🇱",
        "language": "nl",
        "cities": ["Rotterdam, Netherlands", "Utrecht, Netherlands", "Eindhoven, Netherlands", "Groningen, Netherlands"],
        "categories": {
            "restaurants": "restaurant",
            "dentists": "tandarts",
            "hair salons": "kapper",
            "plumbers": "loodgieter",
            "electricians": "elektricien",
            "gyms": "sportschool",
            "hotels/b&bs": "hotel",
        },
    },
}


def _normalize_cat_key(cat: str) -> str:
    low = (cat or "").strip().lower()
    if "dent" in low:
        return "dentists"
    if "hair" in low or "salon" in low:
        return "hair salons"
    if "plumb" in low:
        return "plumbers"
    if "electr" in low:
        return "electricians"
    if "gym" in low or "fit" in low:
        return "gyms"
    if "hotel" in low or "b&b" in low or "bed" in low:
        return "hotels/b&bs"
    return "restaurants"


def build_europe_rotation_targets(
    target_countries: Optional[str] = None,
    target_categories: Optional[str] = None,
) -> List[Dict[str, str]]:
    """
    Build interleaved European hunting targets restricted strictly to TARGET_COUNTRIES
    and TARGET_CATEGORIES, using local-language search terms per country.
    """
    raw_countries = target_countries if target_countries is not None else settings.TARGET_COUNTRIES
    raw_cats = target_categories if target_categories is not None else settings.TARGET_CATEGORIES

    countries = [c.strip().upper() for c in (raw_countries or "").split(",") if c.strip()]
    if not countries:
        countries = ["FR", "ES", "PT", "PL", "CZ", "IT", "BE", "IE", "UK"]

    cats = [c.strip() for c in (raw_cats or "").split(",") if c.strip()]
    if not cats:
        cats = ["restaurants", "dentists", "hair salons", "plumbers", "electricians", "gyms", "hotels/b&bs"]

    per_country: List[List[Dict[str, str]]] = []
    for cc in countries:
        meta = EUROPE_COUNTRY_META.get(cc)
        if not meta:
            continue
        c_list: List[Dict[str, str]] = []
        for cat in cats:
            cat_key = _normalize_cat_key(cat)
            local_term = meta["categories"].get(cat_key, cat)
            for city in meta["cities"]:
                lang = meta["language"]
                if cc == "BE" and any(fl in city.lower() for fl in ("antwerp", "ghent", "bruges")):
                    lang = "nl"
                    nl_map = EUROPE_COUNTRY_META["NL"]["categories"]
                    local_term_city = nl_map.get(cat_key, local_term)
                else:
                    local_term_city = local_term
                c_list.append(
                    {
                        "country": cc,
                        "language": lang,
                        "location": city,
                        "category": local_term_city,
                        "canonical_category": cat,
                        "query": f"{local_term_city} {city.split(',')[0]}",
                    }
                )
        if c_list:
            per_country.append(c_list)

    # Interleave across countries so rotation visits FR -> ES -> PT -> PL -> CZ -> IT -> BE -> IE -> UK
    interleaved: List[Dict[str, str]] = []
    max_len = max((len(lst) for lst in per_country), default=0)
    for idx in range(max_len):
        for lst in per_country:
            if idx < len(lst):
                interleaved.append(lst[idx])
    return interleaved


GLOBAL_LOCATIONS: Dict[str, Dict[str, Any]] = {
    code: {
        "country": meta["country"],
        "flag": meta["flag"],
        "language": meta["language"],
        "cities": meta["cities"],
    }
    for code, meta in EUROPE_COUNTRY_META.items()
}

GLOBAL_CATEGORIES: Dict[str, Dict[str, Any]] = {
    "food_dining": {"group": "Restaurants & Cafes", "icon": "🍽️", "niches": ["restaurants"]},
    "health_medical": {"group": "Dentists & Clinics", "icon": "🏥", "niches": ["dentists"]},
    "beauty_salons": {"group": "Hair Salons & Barber", "icon": "💇", "niches": ["hair salons"]},
    "home_services": {"group": "Plumbers & Electricians", "icon": "🔨", "niches": ["plumbers", "electricians"]},
    "fitness_hospitality": {"group": "Gyms & Hotels/B&Bs", "icon": "🏨", "niches": ["gyms", "hotels/B&Bs"]},
}

HOT_GLOBAL_PRESETS: List[Dict[str, str]] = [
    {"label": "🇫🇷 Lyon Dentists", "location": "Lyon, France", "category": "dentiste"},
    {"label": "🇪🇸 Sevilla Restaurants", "location": "Sevilla, Spain", "category": "restaurante"},
    {"label": "🇵🇹 Porto Hair Salons", "location": "Porto, Portugal", "category": "salão de cabeleireiro"},
    {"label": "🇵🇱 Kraków Hair Salons", "location": "Kraków, Poland", "category": "fryzjer"},
    {"label": "🇨🇿 Brno Plumbers", "location": "Brno, Czechia", "category": "instalatér"},
    {"label": "🇮🇹 Bologna Restaurants", "location": "Bologna, Italy", "category": "ristorante"},
    {"label": "🇧🇪 Ghent Electricians", "location": "Ghent, Belgium", "category": "elektricien"},
    {"label": "🇮🇪 Cork Hotels/B&Bs", "location": "Cork, Ireland", "category": "bed and breakfast"},
    {"label": "🇬🇧 Bristol Plumbers (Ltd)", "location": "Bristol, UK", "category": "plumber"},
]
