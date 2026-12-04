"""Settings that are safe to keep in a file: ship-from address, units, label format.

The EasyPost key is never written here (see keystore.py).
"""

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

LABEL_FORMATS = {
    "4x6": "4×6 label (thermal label printer)",
    "letter": "Letter-size page (home printer)",
    "qr": "QR code to print at the post office",
}
UNITS = {"lb_oz": "Pounds and ounces", "kg_g": "Kilograms and grams"}
ADDRESS_FIELDS = ("name", "company", "street1", "street2", "city", "state", "zip", "phone")
REQUIRED_ADDRESS = ("name", "street1", "city", "state", "zip")


@dataclass
class Settings:
    ship_from: dict = field(default_factory=dict)
    units: str = "lb_oz"
    label_format: str = "4x6"

    def is_complete(self) -> bool:
        return all(self.ship_from.get(f) for f in REQUIRED_ADDRESS)


def _path(folder: Path) -> Path:
    return folder / "settings.json"


def load(folder: Path) -> Settings:
    path = _path(folder)
    if not path.exists():
        return Settings()
    data = json.loads(path.read_text(encoding="utf-8"))
    return Settings(
        ship_from={k: str(data.get("ship_from", {}).get(k, "")) for k in ADDRESS_FIELDS},
        units=data.get("units") if data.get("units") in UNITS else "lb_oz",
        label_format=data.get("label_format") if data.get("label_format") in LABEL_FORMATS else "4x6",
    )


def save(folder: Path, settings: Settings) -> None:
    path = _path(folder)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(asdict(settings), indent=2), encoding="utf-8")
    tmp.replace(path)
