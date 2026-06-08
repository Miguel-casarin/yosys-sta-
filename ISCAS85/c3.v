// Verilog
// c17
// Ninputs 5
// Noutputs 2
// NtotalGates 6
// NAND2 6

module c17 (N1,N2,N3,N4,N22);

input N1,N2,N3,N4;

output N22;

wire N10,N11;

and AND_1 (N10, N1, N2);
and AND_2 (N11, N10, N3);
and AND_3 (N22, N11, N4);

endmodule
