"""Development check in a full checkout with the historical iztro adapter installed.

The original gate exercises 60/48/4096/12 historical inputs. Its first 11 values
are archived constants. The remaining six are recalculated, including replay.
"""

from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from solo.runtime import use_local_packages

use_local_packages()
from scripts import validate_traditional_algorithms_complete_v1 as gate

if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without Python -O to keep historical assertions enabled.")
    gate.ROOT = ROOT  # fixture remains in /tests/fixtures
    protected = json.loads(
        (ROOT / "docs/handoff/project-manifest.json").read_text(encoding="utf-8")
    )["protected_hashes"]
    archived = json.loads(gate.FIXTURE.read_text(encoding="utf-8"))
    fields = (
        "upstream_lock_hash",
        "bazi_v1_hash",
        "ziwei_v1_hash",
        "liuyao_v1_hash",
        "composite_v1_hash",
        "replay_output_hash",
    )
    if (
        len(protected) != 17
        or archived["historical_hashes"] + [archived[f] for f in fields] != protected
    ):
        raise SystemExit("Protected list drift")
    sys.exit(gate.main())
