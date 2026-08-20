`timescale 1ns / 1ps

module tb_pop;
    reg clk = 1'b0;
    reg [1023:0] x;
    wire [10:0] y;
    wire majority;

    pop uut (.x(x), .clk(clk), .y(y), .z(majority));
    always #5 clk = ~clk;

    initial begin
        x = {1024{1'b0}};
        #20;
        if (y !== 0 || majority !== 0) $fatal(1, "zero-vector check failed");

        x = {1024{1'b1}};
        #20;
        if (y !== 1024 || majority !== 1) $fatal(1, "one-vector check failed");

        $display("PASS: population-count checks completed");
        $finish;
    end
endmodule
