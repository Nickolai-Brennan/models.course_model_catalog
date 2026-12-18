"""Load catalog into a migrated database atomically; requires psycopg 3."""
import json
import os
from pathlib import Path
import psycopg
from psycopg.types.json import Jsonb

ROOT = Path(__file__).resolve().parents[1] / "registry"
def load(name):
    return json.loads((ROOT / name).read_text())

def main():
    # Initial seed only: duplicate IDs fail and roll back rather than overwrite.
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        with conn.cursor() as cur:
            for m in load("model_registry.yaml")["models"]:
                cur.execute("INSERT INTO registry.model VALUES (%s,%s)", (m["id"],Jsonb(m)))
            for f in load("formula_registry.yaml")["formulas"]:
                cur.execute("INSERT INTO registry.formula VALUES (%s,%s,%s)", (f["id"],f["model_id"],Jsonb(f)))
            for m in load("metric_registry.yaml")["metrics"]:
                cur.execute("INSERT INTO registry.metric VALUES (%s,%s,%s,%s)", (m["id"],m["producer"],m["unit"],Jsonb(m)))
            for b in load("source_bindings.json")["inputs"]:
                cur.execute("INSERT INTO registry.source_input VALUES (%s,%s)", (b["id"],Jsonb(b)))
            for b in load("baseline_registry.yaml")["baselines"]:
                cur.execute("INSERT INTO baselines.definition VALUES (%s,%s,%s)", (b["id"],b["formula_id"],Jsonb(b)))
            for e in load("dependency_registry.yaml")["edges"]:
                cur.execute("INSERT INTO registry.dependency VALUES (%s,%s)", (e["from"],e["to"]))
if __name__ == "__main__":
    main()
