# DO NOT LOAD THIS FILE. TO BE USED WITH ABC -constr

# Inputs are considered driven but a BUF_X4
set_driving_cell BUF_X4
#set_driving_cell sky130_fd_sc_hs__buf_4

# Outputs are considered connected to the D pin of a DFF_X1, which has a capacitance of 1.140290 pF
set_load 1.140290
#set_load 114.0290
