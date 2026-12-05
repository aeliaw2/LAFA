import pycountry

MANUAL_FIXES = {
    "China, mainland": "CHN",
    "China": None,  
}


def m49_to_iso3(code):
    """Turn a UN numeric code like '004 into an ISO3 code like AFG."""
    code = str(code).replace("'", "").strip().zfill(3)
    country = pycountry.countries.get(numeric=code)
    return country.alpha_3 if country else None


def name_to_iso3(name):
    """Turn a country name into an ISO3 code. Returns None if not found."""
    name = str(name).strip()
    if name in MANUAL_FIXES:
        return MANUAL_FIXES[name]
    try:
        return pycountry.countries.lookup(name).alpha_3
    except LookupError:
        return None


def is_iso3_country(code):
    """True if the code is a real country code (False for WLD, AFE, etc.)."""
    return pycountry.countries.get(alpha_3=str(code).strip()) is not None


if __name__ == "__main__":
    print(m49_to_iso3("'004"))              # AFG
    print(name_to_iso3("China, mainland"))  # CHN
    print(is_iso3_country("AFE"))           # False