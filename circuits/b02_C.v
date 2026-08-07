// Automatically generated from BENCH

module b02_C(
    
    LINEA,
    STATO_REG_2__SCAN_IN,
    STATO_REG_1__SCAN_IN,
    STATO_REG_0__SCAN_IN,
    U33,
    U38,
    U32,
    U31
);

input  LINEA, STATO_REG_2__SCAN_IN, STATO_REG_1__SCAN_IN, STATO_REG_0__SCAN_IN;
output  U33, U38, U32, U31;
wire U34, U35, U36, U37, U39, U40, U41, U42, U43, U44, U45, U46, U47, U48, U49, U50, U51, U52;

and and_0(U31, U35, U37, STATO_REG_2__SCAN_IN);
nand nand_1(U32, U48, U47);
nand nand_2(U33, U42, U41);
not not_3(U34, STATO_REG_2__SCAN_IN);
not not_4(U35, STATO_REG_0__SCAN_IN);
not not_5(U36, LINEA);
not not_6(U37, STATO_REG_1__SCAN_IN);
nand nand_7(U38, U52, U51);
nand nand_8(U39, U50, U49, U35);
or or_9(U40, LINEA, STATO_REG_2__SCAN_IN);
nand nand_10(U41, U40, STATO_REG_0__SCAN_IN);
nand nand_11(U42, U39, STATO_REG_1__SCAN_IN);
or or_12(U43, LINEA, STATO_REG_1__SCAN_IN);
nand nand_13(U44, U34, U43);
nand nand_14(U45, LINEA, U34);
nand nand_15(U46, U45, STATO_REG_0__SCAN_IN);
or or_16(U47, LINEA, STATO_REG_2__SCAN_IN, STATO_REG_0__SCAN_IN);
nand nand_17(U48, U46, U37);
nand nand_18(U49, LINEA, U34);
nand nand_19(U50, U36, STATO_REG_2__SCAN_IN);
nand nand_20(U51, U44, STATO_REG_0__SCAN_IN);
nand nand_21(U52, U34, U35, STATO_REG_1__SCAN_IN);

endmodule
