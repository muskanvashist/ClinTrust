"""All settings in one place."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = Path(os.environ.get("CLINTRUST_OUT", ROOT / "output"))
COLUMN_MAP = ROOT / "config" / "columns.json"

DIABETES_CODE = "44054006"
HBA1C_CODE = "4548-4"
HBA1C_THRESHOLD = 5.7
ADULT_AGE = 18
MIN_GROUP = 10
CHUNK_SIZE = 100_000

# (LOINC code, unit found) -> (standard unit, converter)
UNIT_CONVERSIONS = {
    (HBA1C_CODE, "mmol/mol"): ("%", lambda v: v * 0.09148 + 2.152),
    ("2339-0", "mmol/L"): ("mg/dL", lambda v: v * 18.016),
    ("2345-7", "mmol/L"): ("mg/dL", lambda v: v * 18.016),
    ("29463-7", "[lb_av]"): ("kg", lambda v: v * 0.453592),
    ("8302-2", "[in_i]"): ("cm", lambda v: v * 2.54),
    ("33914-3", "mL/min"): ("mL/min/{1.73_m2}", lambda v: v),
    ("10834-0", "g/dL"): ("g/L", lambda v: v * 10),
    ("1742-6", "[iU]/L"): ("U/L", lambda v: v),
    ("1920-8", "[iU]/L"): ("U/L", lambda v: v),
    ("6768-6", "[iU]/L"): ("U/L", lambda v: v),
}
