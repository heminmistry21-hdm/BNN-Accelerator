`timescale 1ns / 1ps

module tb_BNN;
    reg [1023:0] input_image;
    reg clk = 1'b0;
    reg rst = 1'b1;
    reg start = 1'b0;
    wire done;
    wire [6:0] predicted_class;
    reg [1023:0] test_memory [0:0];

    top_BNN uut (
        .in_img(input_image), .clk(clk), .rst(rst), .start(start),
        .done(done), .out_classified(predicted_class)
    );

    always #5 clk = ~clk;

    initial begin
        $readmemb("test_image.hex", test_memory);
        input_image = test_memory[0];
        #100 rst = 1'b0;
        #10 start = 1'b1;
        #10 start = 1'b0;
        wait (done === 1'b1);
        #10;

        $display("Neural Network Processing Complete!");
        $display("Predicted Class Output: %b", predicted_class);
        if ((predicted_class == 7'b0) ||
            ((predicted_class & (predicted_class - 1'b1)) != 7'b0)) begin
            $display("FAIL: classifier output is not one-hot");
            $fatal(1);
        end
        if (predicted_class !== 7'b1000000) begin
            $display("FAIL: bundled test vector changed its expected classification");
            $fatal(1);
        end
        $display("PASS: classifier produced a valid one-hot result");
        $finish;
    end

    initial begin
        #20000;
        $display("FAIL: simulation timed out");
        $fatal(1);
    end
endmodule
