"""Loads data/brands.csv: official domains and keywords for the 10 brands."""
import csv

from backend import config


def load_brands(path=None) -> list:
    """Return one dict per brand; official_domains split on ';'."""
    rows = []
    with open(path or config.BRANDS_CSV, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            r["official_domains"] = [d.strip().lower() for d in r["official_domains"].split(";") if d.strip()]
            r["keywords"] = [k.strip().lower() for k in r["keywords"].split(";") if k.strip()]
            rows.append(r)
    return rows


def find_official(host: str, brands=None):
    """Return the brand whose official domain matches host (or a subdomain of it), else None."""
    for b in brands if brands is not None else load_brands():
        for d in b["official_domains"]:
            if host == d or host.endswith("." + d):
                return b
    return None


def find_brand_by_name(name: str, brands=None):
    """Return the brand matching a claimed brand name or keyword, else None."""
    if not name:
        return None
    n = name.strip().lower()
    for b in brands if brands is not None else load_brands():
        if n == b["brand"].lower() or n in b["keywords"]:
            return b
    return None
