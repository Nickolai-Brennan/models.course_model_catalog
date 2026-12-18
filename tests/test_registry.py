"""Persistent catalog integrity checks; standard library only."""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
def load(name):
    return json.loads((ROOT / "registry" / name).read_text())

class RegistryTests(unittest.TestCase):
    def test_integrity(self):
        models = load("model_registry.yaml")["models"]
        formulas = load("formula_registry.yaml")["formulas"]
        metrics = load("metric_registry.yaml")
        baselines = load("baseline_registry.yaml")["baselines"]
        graph = load("dependency_registry.yaml")
        bindings = load("source_bindings.json")
        ids = {f["id"] for f in formulas}
        self.assertEqual(len(formulas), 50)
        self.assertEqual(ids, {f"F{i}" for i in range(251, 301)})
        self.assertEqual(len(models), 10)
        self.assertEqual(len({m["id"] for m in models}), 10)
        owned = [f for m in models for f in m["formula_ids"]]
        self.assertEqual(sorted(owned), sorted(ids))
        owner = {f:m["id"] for m in models for f in m["formula_ids"]}
        self.assertTrue(all((ROOT / m["document"]).is_file() for m in models))
        outputs = {m["id"]:m for m in metrics["metrics"]}
        inputs = {i["id"] for i in metrics["source_inputs"]}
        self.assertEqual(len(outputs), 50)
        self.assertEqual(len(inputs), 51)
        self.assertEqual(len(bindings["inputs"]), len(inputs))
        self.assertEqual({b["id"] for b in bindings["inputs"]}, inputs)
        self.assertEqual({b["id"] for b in bindings["outputs"]}, set(outputs))
        baseline_map = {b["id"]:b for b in baselines}
        edges = set()
        for f in formulas:
            self.assertEqual(owner[f["id"]], f["model_id"])
            self.assertEqual(outputs[f["output_metric_id"]]["producer"], f["id"])
            self.assertLessEqual(set(f["source_inputs"]), inputs)
            for b in f["baseline_ids"]:
                self.assertEqual(baseline_map[b]["formula_id"], f["id"])
            for d in f["dependencies"]:
                self.assertIn(d, ids)
                edges.add((d,f["id"]))
        self.assertEqual(edges, {(e["from"],e["to"]) for e in graph["edges"]})
        order = graph["execution_order"]
        self.assertEqual(len(order), 50)
        self.assertEqual(set(order), ids)
        positions = {f:i for i,f in enumerate(order)}
        self.assertTrue(all(positions[a]<positions[b] for a,b in edges))

if __name__ == "__main__":
    unittest.main()
