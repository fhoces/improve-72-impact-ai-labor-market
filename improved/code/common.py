"""Shared paths. Every path comes from an environment variable; nothing is hard-coded."""
import os, sys
from pathlib import Path


def need(name):
    v = os.environ.get(name)
    if not v:
        sys.exit(f"set the environment variable {name} (see section 8 of the report)")
    return Path(v).expanduser()


def author_dir():   return need("WEBB_DIR")      # the author's files from the author's data page
def ipums_file():   return need("IPUMS_FILE")    # the IPUMS USA extract, csv.gz
def xwalk_dir():    return need("XWALK_DIR")     # occ1980_occ1990dd.dta and occ2010_occ1990dd.dta


HERE = Path(__file__).resolve().parent.parent
OUT = Path(os.environ.get("OUT_DIR", HERE / "out"))
PRIVATE = Path(os.environ.get("PRIVATE_DIR", HERE / "private"))   # microdata and occupation tables: never published
OUT.mkdir(exist_ok=True, parents=True)
PRIVATE.mkdir(exist_ok=True, parents=True)
