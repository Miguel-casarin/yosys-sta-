import re

def process_verilog(filename):
    with open(filename, 'r') as f:
        content = f.read()

    # Find the module declaration
    module_match = re.search(r'module\s+(\w+)\s*\((.*?)\);', content, re.DOTALL)
    if not module_match:
        print("Module not found")
        return
        
    module_name = module_match.group(1)
    ports_str = module_match.group(2)
    
    ports = [p.strip() for p in ports_str.replace('\n', '').split(',') if p.strip()]

    # Extract declarations
    inputs = set(re.findall(r'^\s*input\s+(\w+);', content, re.MULTILINE))
    outputs = set(re.findall(r'^\s*output\s+(\w+);', content, re.MULTILINE))
    wires = set(re.findall(r'^\s*wire\s+(\w+);', content, re.MULTILINE))

    # Identify the body (everything after the declarations)
    # Actually, we can just remove all module and signal declarations to find body
    body = content
    body = re.sub(r'module\s+\w+\s*\((.*?)\);', '', body, flags=re.DOTALL)
    body = re.sub(r'^\s*input\s+\w+;\n?', '', body, flags=re.MULTILINE)
    body = re.sub(r'^\s*output\s+\w+;\n?', '', body, flags=re.MULTILINE)
    body = re.sub(r'^\s*wire\s+\w+;\n?', '', body, flags=re.MULTILINE)
    body = re.sub(r'/\*.*?\*/', '', body, flags=re.DOTALL)
    body = re.sub(r'//.*', '', body)

    # Now find all words in the body (these are the used signals)
    used_words = set(re.findall(r'\b\w+\b', body))

    # Filter out unused signals
    used_ports = [p for p in ports if p in used_words]
    
    unused_inputs = [i for i in inputs if i not in used_words]
    unused_outputs = [o for o in outputs if o not in used_words]
    unused_wires = [w for w in wires if w not in used_words]
    
    # We will reconstruct the file line by line to preserve formatting as much as possible
    with open(filename, 'r') as f:
        lines = f.readlines()
        
    new_lines = []
    in_module_decl = False
    module_decl_lines = []
    
    for line in lines:
        if not in_module_decl and line.startswith('module '):
            in_module_decl = True
            module_decl_lines.append(line)
            if ');' in line:
                in_module_decl = False
                # Reconstruct module declaration
                decl = "".join(module_decl_lines)
                match = re.search(r'(module\s+\w+\s*\()(.*?)(\);)', decl, re.DOTALL)
                
                # Format ports: 8 ports per line, like original if possible, but simple comma separation is fine
                formatted_ports = []
                for i in range(0, len(used_ports), 20):
                    formatted_ports.append(", ".join(used_ports[i:i+20]))
                
                new_decl = match.group(1) + "\n  " + "\n, ".join(formatted_ports) + "\n" + match.group(3) + "\n"
                new_lines.append(new_decl)
            continue
            
        if in_module_decl:
            module_decl_lines.append(line)
            if ');' in line:
                in_module_decl = False
                # Reconstruct module declaration
                decl = "".join(module_decl_lines)
                match = re.search(r'(module\s+\w+\s*\()(.*?)(\);)', decl, re.DOTALL)
                
                formatted_ports = []
                for i in range(0, len(used_ports), 20):
                    formatted_ports.append(", ".join(used_ports[i:i+20]))
                
                new_decl = match.group(1) + "\n  " + "\n, ".join(formatted_ports) + "\n" + match.group(3) + "\n"
                new_lines.append(new_decl)
            continue
            
        # Match input/output/wire declarations
        m_input = re.match(r'^\s*input\s+(\w+);', line)
        if m_input and m_input.group(1) not in used_words:
            continue
            
        m_output = re.match(r'^\s*output\s+(\w+);', line)
        if m_output and m_output.group(1) not in used_words:
            continue
            
        m_wire = re.match(r'^\s*wire\s+(\w+);', line)
        if m_wire and m_wire.group(1) not in used_words:
            continue
            
        new_lines.append(line)
        
    with open(filename, 'w') as f:
        f.writelines(new_lines)
        
    print(f"Removed {len(ports) - len(used_ports)} unused ports")
    print(f"Removed {len(unused_inputs)} unused inputs")
    print(f"Removed {len(unused_outputs)} unused outputs")
    print(f"Removed {len(unused_wires)} unused wires")

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Uso: python3 clean_script.py <arquivo.v>")
    else:
        process_verilog(sys.argv[1])
