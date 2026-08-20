`timescale 1ns / 1ps

// Standalone population-count helper used by tb_pop.v.
module pop (
    input wire [1023:0] x,
    input wire clk,
    output reg [10:0] y,
    output reg z
);
    integer i;
    reg [10:0] count;
    always @(posedge clk) begin
        count = 11'b0;
        for (i = 0; i < 1024; i = i + 1)
            if (x[i]) count = count + 1'b1;
        y <= count;
        z <= (count > 11'd512);
    end
endmodule
