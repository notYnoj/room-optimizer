import sys
from pathlib import Path

EXT_ROOT = Path(__file__).resolve()
print(EXT_ROOT)
if str(EXT_ROOT.parents[1]) not in sys.path:
    sys.path.insert(0, str(EXT_ROOT.parents[1]))