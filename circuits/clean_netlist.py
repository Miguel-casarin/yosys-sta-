#!/usr/bin/env python3
"""
clean_netlist.py

Remove disconnected fragments from a flat gate-level Verilog netlist
(one module, only standard-cell instances, no assign statements, no buses).

Instances are recognized using the actual cell library (a JSON file mapping
cell name -> area, e.g. areas.json) instead of a hardcoded list of gate
types, so any cell in the library is recognized, not just a handful of
primitives.

Builds a graph over nets where every instance links all of its connected
nets together. Runs union-find to find connected components, keeps only
the gates/nets belonging to the largest component, and rewrites the
module/input/output/wire declarations to match.

Usage:
    python clean_netlist.py input.v output.v areas.json
"""

import json
import re
import sys
from collections import defaultdict


class UnionFind:
    def __init__(self):
        self.parent = {}

    def find(self, x):
        self.parent.setdefault(x, x)
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, x, y):
        rx, ry = self.find(x), self.find(y)
        if rx != ry:
            self.parent[rx] = ry


def strip_comments(text):
    lines = []
    for line in text.splitlines():
        idx = line.find("//")
        lines.append(line if idx == -1 else line[:idx])
    return "\n".join(lines)


def split_statements(text):
    """Split the module body (between 'module' and 'endmodule') into
    ';'-terminated statements, ignoring whitespace."""
    stmts = []
    for chunk in text.split(";"):
        chunk = chunk.strip()
        if chunk:
            stmts.append(chunk)
    return stmts


def load_cell_library(path):
    """Load a {cell_name: area} JSON file and return the set of valid
    cell/gate type names. This is the source of truth for what counts
    as an instance line, instead of a hardcoded gate-type list."""
    with open(path, "r") as f:
        data = json.load(f)
    return set(data.keys())


def parse_netlist(src, cell_types):
    text = strip_comments(src)

    mod_match = re.search(r"\bmodule\s+(\w+)\s*\((.*?)\)\s*;", text, re.S)
    if not mod_match:
        raise ValueError("Could not find module declaration")
    module_name = mod_match.group(1)
    port_order = [p.strip() for p in mod_match.group(2).split(",") if p.strip()]

    body_start = mod_match.end()
    end_match = re.search(r"\bendmodule\b", text)
    body_end = end_match.start() if end_match else len(text)
    body = text[body_start:body_end]

    inputs, outputs, wires = [], [], []
    instances = []  # (gate_type, inst_name, [nets...])

    for stmt in split_statements(body):
        m = re.match(r"^(input|output|wire)\s+(.*)$", stmt, re.S)
        if m:
            kind, names = m.groups()
            names = [n.strip() for n in names.split(",") if n.strip()]
            if kind == "input":
                inputs.extend(names)
            elif kind == "output":
                outputs.extend(names)
            else:
                wires.extend(names)
            continue

        # A remaining "<type> <instance_name> (<ports>);" statement is a
        # cell instance only if <type> is an actual cell name from the
        # library JSON - this replaces any hardcoded gate-type list, so
        # every cell the library defines is recognized, not just a
        # hand-picked subset.
        m = re.match(r"^(\w+)\s+(\w+)\s*\((.*)\)\s*$", stmt, re.S)
        if m:
            gtype, iname, args = m.groups()
            if gtype not in cell_types:
                raise ValueError(
                    f"Cell type '{gtype}' (instance '{iname}') is not in the "
                    f"library JSON - not recognized as a valid instance: "
                    f"{stmt[:80]}..."
                )
            nets = [n.strip() for n in args.split(",") if n.strip()]
            instances.append((gtype, iname, nets))
            continue

        raise ValueError(f"Could not parse statement: {stmt[:80]}...")

    return {
        "module_name": module_name,
        "port_order": port_order,
        "inputs": inputs,
        "outputs": outputs,
        "wires": wires,
        "instances": instances,
    }


def find_largest_component(instances):
    uf = UnionFind()
    for _, _, nets in instances:
        if not nets:
            continue
        first = nets[0]
        uf.find(first)
        for n in nets[1:]:
            uf.union(first, n)

    # size components by number of gate instances (this is what
    # "maior parte do circuito" should mean - the bulk of the logic)
    comp_gate_count = defaultdict(int)
    comp_net_count = defaultdict(set)
    for _, _, nets in instances:
        if not nets:
            continue
        root = uf.find(nets[0])
        comp_gate_count[root] += 1
        comp_net_count[root].update(nets)

    if not comp_gate_count:
        raise ValueError("No gate instances found in netlist")

    largest_root = max(comp_gate_count, key=lambda r: comp_gate_count[r])
    return uf, largest_root, comp_gate_count, comp_net_count


def clean_netlist(parsed):
    instances = parsed["instances"]
    uf, largest_root, comp_gate_count, comp_net_count = find_largest_component(instances)

    kept_instances = [
        (gtype, iname, nets)
        for gtype, iname, nets in instances
        if nets and uf.find(nets[0]) == largest_root
    ]

    used_nets = set()
    for _, _, nets in kept_instances:
        used_nets.update(nets)

    new_inputs = [n for n in parsed["inputs"] if n in used_nets]
    new_outputs = [n for n in parsed["outputs"] if n in used_nets]
    io_set = set(new_inputs) | set(new_outputs)
    new_wires = sorted(
        (used_nets - io_set),
        key=lambda n: (len(n), n),
    )
    # preserve original wire declaration order where possible, append any
    # remaining used-but-undeclared nets (shouldn't normally happen) at the end
    original_wire_order = [w for w in parsed["wires"] if w in used_nets and w not in io_set]
    leftover = [w for w in new_wires if w not in original_wire_order]
    new_wires = original_wire_order + leftover

    new_port_order = [p for p in parsed["port_order"] if p in io_set]

    dropped_gate_count = len(instances) - len(kept_instances)

    stats = {
        "num_components": len(comp_gate_count),
        "component_sizes": sorted(comp_gate_count.values(), reverse=True),
        "kept_gates": len(kept_instances),
        "dropped_gates": dropped_gate_count,
        "kept_inputs": len(new_inputs),
        "dropped_inputs": len(parsed["inputs"]) - len(new_inputs),
        "kept_outputs": len(new_outputs),
        "dropped_outputs": len(parsed["outputs"]) - len(new_outputs),
        "kept_wires": len(new_wires),
        "dropped_wires": len(parsed["wires"]) - len(new_wires),
    }

    return {
        "module_name": parsed["module_name"],
        "port_order": new_port_order,
        "inputs": new_inputs,
        "outputs": new_outputs,
        "wires": new_wires,
        "instances": kept_instances,
    }, stats


def format_name_list(names, per_line=10, indent="    "):
    lines = []
    for i in range(0, len(names), per_line):
        chunk = names[i:i + per_line]
        line = ", ".join(chunk)
        if i + per_line < len(names):
            line += ","
        lines.append(indent + line)
    return lines


def emit_verilog(cleaned):
    module_name = cleaned["module_name"]

    port_str = ",\n              ".join(
        ", ".join(cleaned["port_order"][i:i + 10])
        for i in range(0, len(cleaned["port_order"]), 10)
    )
    lines = [f"module {module_name} ({port_str});", ""]

    if cleaned["inputs"]:
        in_str = ",\n      ".join(
            ", ".join(cleaned["inputs"][i:i + 10])
            for i in range(0, len(cleaned["inputs"]), 10)
        )
        lines.append(f"input {in_str};")
        lines.append("")

    if cleaned["outputs"]:
        out_str = ",\n       ".join(
            ", ".join(cleaned["outputs"][i:i + 10])
            for i in range(0, len(cleaned["outputs"]), 10)
        )
        lines.append(f"output {out_str};")
        lines.append("")

    if cleaned["wires"]:
        wire_str = ",\n     ".join(
            ", ".join(cleaned["wires"][i:i + 10])
            for i in range(0, len(cleaned["wires"]), 10)
        )
        lines.append(f"wire {wire_str};")
        lines.append("")

    for gtype, iname, nets in cleaned["instances"]:
        lines.append(f"{gtype} {iname} ({', '.join(nets)});")

    lines.append("")
    lines.append("endmodule")
    return "\n".join(lines) + "\n"


def main():
    if len(sys.argv) != 4:
        print("Usage: python clean_netlist.py <input.v> <output.v> <library.json>")
        sys.exit(1)

    in_path, out_path, lib_path = sys.argv[1], sys.argv[2], sys.argv[3]

    cell_types = load_cell_library(lib_path)

    with open(in_path, "r") as f:
        src = f.read()

    parsed = parse_netlist(src, cell_types)
    cleaned, stats = clean_netlist(parsed)
    out_text = emit_verilog(cleaned)

    with open(out_path, "w") as f:
        f.write(out_text)

    print(f"Connected components found: {stats['num_components']}")
    print(f"Component sizes (gate count), largest first: {stats['component_sizes']}")
    print(f"Kept {stats['kept_gates']} gates, dropped {stats['dropped_gates']} gates")
    print(f"Kept {stats['kept_inputs']} inputs, dropped {stats['dropped_inputs']} inputs")
    print(f"Kept {stats['kept_outputs']} outputs, dropped {stats['dropped_outputs']} outputs")
    print(f"Kept {stats['kept_wires']} wires, dropped {stats['dropped_wires']} wires")
    print(f"Cleaned netlist written to {out_path}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, FileNotFoundError, json.JSONDecodeError) as e:
        print(f"Error: {e}")
        sys.exit(1)