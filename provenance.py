"""Export the executable DAG and auditable decisions/tool observations."""
from html import escape
import json
from pathlib import Path


def export_provenance(result):
    workflow = result["workflow"]
    steps = workflow["steps"]
    nodes = [{"id": step["step_id"], "operation": step["operation"],
              "description": step["description"], "inputs": step["inputs"],
              "crs": step["crs"]} for step in steps]
    edges = [{"from": parent, "to": step["step_id"]} for step in steps for parent in step["depends_on"]]
    payload = {"nodes": nodes, "edges": edges, "decision_summary": result.get("reasoning", ""),
               "retrieved_sources": result.get("retrieval_sources", []),
               "events": result.get("execution_events", []), "warnings": result.get("warnings", [])}
    out = Path(result["outputs"]["output_dir"])
    json_path = out / "provenance.json"
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    height = len(nodes) * 110 + 40
    shapes = []
    positions = {node["id"]: 30 + i * 110 for i, node in enumerate(nodes)}
    for edge in edges:
        y1, y2 = positions[edge["from"]] + 70, positions[edge["to"]]
        shapes.append(f'<path d="M 310 {y1} C 310 {y1+20}, 310 {y2-20}, 310 {y2}" fill="none" stroke="#6c85ad" marker-end="url(#arrow)"/>')
    for node in nodes:
        y = positions[node["id"]]
        label = escape(f"{node['id']}. {node['operation']}")
        description = escape(node["description"][:78])
        shapes.append(f'<g><rect x="20" y="{y}" width="580" height="70" rx="10" fill="#14263e" stroke="#5688bd"/><text x="36" y="{y+26}" fill="white" font-size="16">{label}</text><text x="36" y="{y+49}" fill="#bfccdc" font-size="12">{description}</text></g>')
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 620 {height}" role="img" aria-label="Executed workflow dependency graph"><defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="8" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8" fill="#6c85ad"/></marker></defs>{"".join(shapes)}</svg>'
    svg_path = out / "workflow_dag.svg"
    svg_path.write_text(svg, encoding="utf-8")
    return {"provenance_json": str(json_path), "workflow_dag": str(svg_path)}
