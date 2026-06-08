# RUN THIS TCL SCRIPT WITH: > yosys -c synth.tcl
# Bring yosys commands to tcl
yosys -import

# Input parameters. Period in picoseconds.
set period 1
set constr "constr.tcl"
set input "ISCAS85/c432"

set library "ed_Nangate.lib"
#set library "sky130_fd_sc_hs__tt_025C_1v80.lib"

read_verilog "${input}.v"

# Flatten design. A flattened design joins all modules in one (e.g., say a verilog has multiple submodules)
synth -flatten

# Logic optimizations and minifications
opt
opt_clean -purge

# Prepares the flip-flips which will be used for sequential cells -- allows abc to find the net/clock to optimize
dfflibmap -prepare -liberty ${library}

# Logic mapping. -dff is timing opt. -constr is input and output cap. -D period in picoseconds
abc -dff -constr ${constr} -liberty ${library} -D ${period}

# Finally changes the flip-flip to library cells
dfflibmap -liberty ${library}

# Final optimizations
opt
opt_clean -purge

set circuit [file tail $input]

write_verilog -noattr -noexpr -nohex -nodec "circuits/${circuit}-${period}.v"

