from pathlib import Path

from .design import SHEETS, build
from .emit import write_project

ROOT = Path(__file__).resolve().parents[2]
write_project(ROOT / "electrical" / "kicad", build(variant="B"), SHEETS)
print("wrote electrical/kicad/lens.kicad_sch and subsheets")
