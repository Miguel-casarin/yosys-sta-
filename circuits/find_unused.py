import re
import sys

def main(filename):
    with open(filename, 'r') as f:
        content = f.read()

    # Find module declaration
    module_match = re.search(r'module\s+\w+\s*\((.*?)\);', content, re.DOTALL)
    if not module_match:
        print("Module not found")
        return
    ports_str = module_match.group(1)
    
    ports = [p.strip() for p in ports_str.replace('\n', '').split(',') if p.strip()]

    # Find inputs, outputs, wires
    inputs = set(re.findall(r'input\s+(\w+);', content))
    outputs = set(re.findall(r'output\s+(\w+);', content))
    wires = set(re.findall(r'wire\s+(\w+);', content))

    # All signals
    all_signals = inputs | outputs | wires

    # Find all used signals in cell instantiations
    # A cell instantiation looks like:
    # sky130_fd_sc_hd__nand2_1 _7901_ ( .A(N123), .B(N456), .Y(N789) );
    # Actually, any word character sequence could be a signal if it appears inside a parenthesis after a dot-port,
    # or just find all word character sequences that match signal names in the body.
    # The body is everything after the declarations.
    # To be safe, let's find all words in the file.
    # But wait, `wire _0000_;` the wire name itself is a word.
    
    # We can just count the occurrences of each signal in the file.
    # If a signal appears in `input N1;` and `wire N1;` and nowhere else, its count is 2.
    # Wait, `module c5315(N1, ...)` also has `N1`, so count is 3.
    # So if count is exactly 2 or 3, and it's not in the body anywhere else, it's unused.
    # Let's write a better parser.

    # Remove module declaration and all input/output/wire declarations to get the body.
    body = content
    body = re.sub(r'module\s+\w+\s*\((.*?)\);', '', body, flags=re.DOTALL)
    body = re.sub(r'input\s+\w+;', '', body)
    body = re.sub(r'output\s+\w+;', '', body)
    body = re.sub(r'wire\s+\w+;', '', body)
    body = re.sub(r'/\*.*?\*/', '', body, flags=re.DOTALL)
    body = re.sub(r'//.*', '', body)

    # Now find all words in the body
    used_words = set(re.findall(r'\b\w+\b', body))

    unused_ports = []
    unused_wires = []

    for port in ports:
        if port not in used_words:
            unused_ports.append(port)
            
    for wire in wires:
        if wire not in used_words:
            unused_wires.append(wire)

    print("Unused ports:", unused_ports)
    print("Unused wires:", unused_wires)

main('c7552.v')
