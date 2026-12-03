"""Exercise 2: read a real transaction from a public explorer.

    python lab6/exercises/inspect_tx.py <txid>             # fetches https://mempool.space/api/tx/<txid>
    python lab6/exercises/inspect_tx.py --file tx.json     # a JSON file saved from that same URL
Needs your explorer.py (multisig_policy; change_guess for the last line).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from explorer import describe, normalize  # noqa: E402

if len(sys.argv) == 3 and sys.argv[1] == "--file":
    raw = json.loads(Path(sys.argv[2]).read_text())
elif len(sys.argv) == 2:
    import requests
    r = requests.get(f"https://mempool.space/api/tx/{sys.argv[1]}", timeout=20)
    r.raise_for_status()
    raw = r.json()
else:
    raise SystemExit(__doc__)
print(describe(normalize(raw)))
if raw.get("status", {}).get("confirmed"):
    print(f"  confirmed in block {raw['status']['block_height']}")
