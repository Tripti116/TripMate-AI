import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from tools.location_tool import find_photon_match

attractions = ["Amber Fort", "Jaigarh Fort"]

for name in attractions:
    result = find_photon_match(name, "Jaipur", "India")

    print(f"\n{name}")
    print(result)