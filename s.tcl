yosys -import
read_liberty ed_Nangate.lib
read_verilog c2670.v

hierarchy -top c2670

proc
opt

techmap
abc -liberty ed_Nangate.lib

clean
opt_clean

write_verilog limpo.v