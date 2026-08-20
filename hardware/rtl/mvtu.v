`timescale 1ns / 1ps

// Matrix-vector-threshold units for a 1024 -> 1024 -> 256 -> 7 BNN.
// Each neuron performs XNOR followed by a population count.

module L1 #(
    parameter input_size = 1024,
    parameter output_size = 1024,
    parameter threshold = 512
) (
    input wire [input_size-1:0] in,
    input wire clk, input wire rst, input wire start,
    output reg [output_size-1:0] out, output reg done
);
    (* ram_style = "block" *) reg [input_size-1:0] weights [0:output_size-1];
    initial $readmemb("layer_1_weights.hex", weights);

    localparam IDLE = 2'b00, THINKING = 2'b01, DONE = 2'b10;
    reg [1:0] state;
    reg [9:0] neuron;
    reg [input_size-1:0] xnor_result;
    reg [10:0] popcount;
    integer i;

    always @(posedge clk) begin
        if (rst) begin
            out <= {output_size{1'b0}}; done <= 1'b0;
            neuron <= 10'b0; state <= IDLE;
        end else case (state)
            IDLE: begin
                done <= 1'b0;
                if (start) begin neuron <= 10'b0; state <= THINKING; end
            end
            THINKING: begin
                popcount = 11'b0;
                xnor_result = in ~^ weights[neuron];
                for (i = 0; i < input_size; i = i + 1)
                    if (xnor_result[i]) popcount = popcount + 1'b1;
                out[neuron] <= (popcount > threshold);
                if (neuron == output_size - 1) state <= DONE;
                else neuron <= neuron + 1'b1;
            end
            DONE: begin done <= 1'b1; state <= IDLE; end
            default: state <= IDLE;
        endcase
    end
endmodule

module L2 #(
    parameter input_size = 1024,
    parameter output_size = 256,
    parameter threshold = 512
) (
    input wire [input_size-1:0] in,
    input wire clk, input wire rst, input wire start,
    output reg [output_size-1:0] out, output reg done
);
    (* ram_style = "block" *) reg [input_size-1:0] weights [0:output_size-1];
    initial $readmemb("layer_2_weights.hex", weights);

    localparam IDLE = 2'b00, THINKING = 2'b01, DONE = 2'b10;
    reg [1:0] state;
    reg [7:0] neuron;
    reg [input_size-1:0] xnor_result;
    reg [10:0] popcount;
    integer i;

    always @(posedge clk) begin
        if (rst) begin
            out <= {output_size{1'b0}}; done <= 1'b0;
            neuron <= 8'b0; state <= IDLE;
        end else case (state)
            IDLE: begin
                done <= 1'b0;
                if (start) begin neuron <= 8'b0; state <= THINKING; end
            end
            THINKING: begin
                popcount = 11'b0;
                xnor_result = in ~^ weights[neuron];
                for (i = 0; i < input_size; i = i + 1)
                    if (xnor_result[i]) popcount = popcount + 1'b1;
                out[neuron] <= (popcount > threshold);
                if (neuron == output_size - 1) state <= DONE;
                else neuron <= neuron + 1'b1;
            end
            DONE: begin done <= 1'b1; state <= IDLE; end
            default: state <= IDLE;
        endcase
    end
endmodule

module L3 #(
    parameter input_size = 256,
    parameter output_size = 7
) (
    input wire [input_size-1:0] in,
    input wire clk, input wire rst, input wire start,
    output reg [output_size-1:0] out, output reg done
);
    (* ram_style = "block" *) reg [input_size-1:0] weights [0:output_size-1];
    initial $readmemb("layer_3_weights.hex", weights);

    localparam IDLE = 2'b00, THINKING = 2'b01, DONE = 2'b10;
    reg [1:0] state;
    reg [2:0] neuron;
    reg [input_size-1:0] xnor_result;
    reg [8:0] popcount;
    reg [8:0] max_score;
    reg [2:0] best_class;
    integer i;

    always @(posedge clk) begin
        if (rst) begin
            out <= {output_size{1'b0}}; done <= 1'b0;
            neuron <= 3'b0; state <= IDLE;
            max_score <= 9'b0; best_class <= 3'b0;
        end else case (state)
            IDLE: begin
                done <= 1'b0;
                if (start) begin
                    neuron <= 3'b0; max_score <= 9'b0; best_class <= 3'b0;
                    out <= {output_size{1'b0}}; state <= THINKING;
                end
            end
            THINKING: begin
                popcount = 9'b0;
                xnor_result = in ~^ weights[neuron];
                for (i = 0; i < input_size; i = i + 1)
                    if (xnor_result[i]) popcount = popcount + 1'b1;
                if (popcount > max_score) begin
                    max_score <= popcount; best_class <= neuron;
                end
                if (neuron == output_size - 1) state <= DONE;
                else neuron <= neuron + 1'b1;
            end
            DONE: begin out[best_class] <= 1'b1; done <= 1'b1; state <= IDLE; end
            default: state <= IDLE;
        endcase
    end
endmodule
