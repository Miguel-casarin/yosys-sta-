// Automatically generated from BENCH

module b01_C(
    LINE1,
    LINE2,
    
    STATO_REG_2__SCAN_IN,
    STATO_REG_1__SCAN_IN,
    STATO_REG_0__SCAN_IN,
    
    U45,
    U36,
    U35,
    U44,
    U34
);

input LINE1, LINE2,  STATO_REG_2__SCAN_IN, STATO_REG_1__SCAN_IN, STATO_REG_0__SCAN_IN; 
output   U45, U36, U35, U44, U34;
wire U37, U38, U39, U40, U41, U42, U43, U46, U47, U48, U49, U50, U51, U52, U53, U54, U55, U56, U57, U58, U59, U60, U61, U62, U63, U64, U65, U66, U67, U68, U69, U70, U71, U72, U73;

and and_0(U34, U38, STATO_REG_1__SCAN_IN, STATO_REG_0__SCAN_IN);
nand nand_1(U35, U68, U67, U66, U65);
nand nand_2(U36, U57, U55, U56);
or or_3(U37, LINE2, LINE1);
not not_4(U38, STATO_REG_2__SCAN_IN);
not not_5(U39, STATO_REG_1__SCAN_IN);
not not_6(U40, LINE2);
not not_7(U41, LINE1);
not not_8(U42, STATO_REG_0__SCAN_IN);
nand nand_9(U43, U42, STATO_REG_1__SCAN_IN);
nand nand_10(U44, U73, U72);
nand nand_11(U45, U60, U59);
nand nand_12(U46, U70, U69);
nand nand_13(U47, LINE1, LINE2);
nand nand_14(U48, U43, STATO_REG_2__SCAN_IN);
not not_15(U49, U37);
nand nand_16(U50, U49, U42);
not not_17(U51, U47);
not not_18(U52, U43);
nand nand_19(U53, U47, U43);
nand nand_20(U54, U47, STATO_REG_2__SCAN_IN);
nand nand_21(U55, U39, U47, STATO_REG_0__SCAN_IN);
nand nand_22(U56, U52, U54);
nand nand_23(U57, U62, U61, STATO_REG_2__SCAN_IN);
not not_24(U58, U48);
nand nand_25(U59, U53, U38);
nand nand_26(U60, U50, U39, STATO_REG_2__SCAN_IN);
nand nand_27(U61, U49, STATO_REG_1__SCAN_IN);
nand nand_28(U62, U37, U42);
nand nand_29(U63, U47, STATO_REG_0__SCAN_IN);
nand nand_30(U64, U51, U42);
nand nand_31(U65, U64, U63, U39, U38);
nand nand_32(U66, U43, U37, STATO_REG_2__SCAN_IN);
nand nand_33(U67, U34, U47);
nand nand_34(U68, U51, U52);
nand nand_35(U69, LINE1, U40);
nand nand_36(U70, LINE2, U41);
not not_37(U71, U46);
nand nand_38(U72, U58, U71);
nand nand_39(U73, U46, U48);

endmodule
