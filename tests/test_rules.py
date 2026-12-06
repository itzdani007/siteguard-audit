import json
from pathlib import Path

def test_it_eu_rules_have_provenance():
    data=json.loads((Path(__file__).parents[1]/"siteguard/rules/it_eu.json").read_text())
    assert data["status"]=="experimental"
    assert data["references"] and data["rules"]
    assert all(r.get("reference_ids") for r in data["rules"])
