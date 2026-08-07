"""
Conversor BENCH -> Verilog

Autor: ChatGPT

Características:
    - Genérico
    - Aceita qualquer quantidade de INPUT
    - Aceita qualquer quantidade de OUTPUT
    - Aceita qualquer tipo de porta lógica
    - Aceita portas com N entradas
    - Ignora comentários
"""

import re
from pathlib import Path
import os

from scripts import dir 

class BenchParser:

    def __init__(self):

        self.inputs = []
        self.outputs = []
        self.gates = []

        self.signals = set()

    def parse(self, filename):

        input_re = re.compile(r"INPUT\s*\(\s*([^)]+)\s*\)")
        output_re = re.compile(r"OUTPUT\s*\(\s*([^)]+)\s*\)")
        gate_re = re.compile(
            r"(\w+)\s*=\s*([A-Za-z0-9_]+)\s*\((.*)\)"
        )

        with open(filename, "r") as f:

            for line in f:

                line = line.strip()

                if line == "":
                    continue

                if line.startswith("#"):
                    continue

                m = input_re.match(line)
                if m:
                    name = m.group(1).strip()
                    self.inputs.append(name)
                    self.signals.add(name)
                    continue

                m = output_re.match(line)
                if m:
                    name = m.group(1).strip()
                    self.outputs.append(name)
                    self.signals.add(name)
                    continue

                m = gate_re.match(line)

                if m:

                    out = m.group(1).strip()
                    gate = m.group(2).strip().lower()

                    ins = [
                        x.strip()
                        for x in m.group(3).split(",")
                        if x.strip()
                    ]

                    self.gates.append(
                        {
                            "output": out,
                            "gate": gate,
                            "inputs": ins,
                        }
                    )

                    self.signals.add(out)

                    for i in ins:
                        self.signals.add(i)

    def write_verilog(self, outfile):

        wires = sorted(
            self.signals
            - set(self.inputs)
            - set(self.outputs)
        )

        module_name = Path(outfile).stem

        with open(outfile, "w") as f:

            f.write("// Automatically generated from BENCH\n\n")

            #ports = self.inputs + self.outputs
            ports = list(dict.fromkeys(self.inputs + self.outputs))

            f.write(f"module {module_name}(\n")

            for i, p in enumerate(ports):

                comma = "," if i != len(ports)-1 else ""

                f.write(f"    {p}{comma}\n")

            f.write(");\n\n")

            if self.inputs:
                f.write(
                    "input "
                    + ", ".join(self.inputs)
                    + ";\n"
                )

            if self.outputs:
                f.write(
                    "output "
                    + ", ".join(self.outputs)
                    + ";\n"
                )

            if wires:
                f.write(
                    "wire "
                    + ", ".join(wires)
                    + ";\n"
                )

            f.write("\n")

            for idx, gate in enumerate(self.gates):

                gate_name = gate["gate"]

                instance = f"{gate_name}_{idx}"

                args = [gate["output"]] + gate["inputs"]

                f.write(
                    f"{gate_name} {instance}("
                    + ", ".join(args)
                    + ");\n"
                )

            f.write("\nendmodule\n")


if __name__ == "__main__":

    
    benchs = dir.get_files("./parser")

    for file in benchs:
        arquivo_bench = f"./parser/{file}"
        name_to_save = os.path.splitext(file)[0] + ".v"
        arquivo_verilog = f"./circuits/{name_to_save}"

        bp = BenchParser()

        print(f"Lendo benchmark: {arquivo_bench}")

        bp.parse(arquivo_bench)

        print(f"Gerando Verilog: {arquivo_verilog}")

        bp.write_verilog(arquivo_verilog)

        print("Conversão concluída com sucesso!")