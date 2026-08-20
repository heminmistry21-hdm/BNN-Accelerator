`timescale 1ns / 1ps
//////////////////////////////////////////////////////////////////////////////////
// Company: 
// Engineer: 
// 
// Create Date: 14.07.2026 13:21:47
// Design Name: 
// Module Name: uart_rx
// Project Name: 
// Target Devices: 
// Tool Versions: 
// Description: 
// 
// Dependencies: 
// 
// Revision:
// Revision 0.01 - File Created
// Additional Comments:
// 
//////////////////////////////////////////////////////////////////////////////////


module uart_rx #(
    parameter CLKS_PER_BIT = 217
)(
    input wire clk,
    input wire rst,
    input wire rx,
    output reg [7:0] rx_byte,
    output reg byte_ready
);

    localparam IDLE  = 3'b000;
    localparam START = 3'b001;
    localparam DATA  = 3'b010;
    localparam STOP  = 3'b011;
    localparam CLEAN = 3'b100;
    
    reg [2:0] state;
    reg [9:0] clk_count;
    reg [2:0] bit_index; // 8 bits total (0 to 7)
    
    always @(posedge clk) begin
        if (rst) begin
            state <= IDLE;
            clk_count <= 0;
            bit_index <= 0;
            rx_byte <= 8'b0;
            byte_ready <= 1'b0;
        end else begin
            case (state)
                
                IDLE: begin
                    byte_ready <= 1'b0;
                    clk_count <= 0;
                    bit_index <= 0;
                    // UART line goes low to signal a start bit
                    if (rx == 1'b0) begin 
                        state <= START;
                    end
                end
                
                START: begin
                    // Wait until the middle of the start bit to sample
                    if (clk_count == (CLKS_PER_BIT - 1) / 2) begin
                        if (rx == 1'b0) begin
                            clk_count <= 0;
                            state <= DATA;
                        end else begin
                            state <= IDLE; // False alarm
                        end
                    end else begin
                        clk_count <= clk_count + 1;
                    end
                end
                
                DATA: begin
                    // Wait for a full bit period to sample the middle of the data bit
                    if (clk_count == CLKS_PER_BIT - 1) begin
                        clk_count <= 0;
                        rx_byte[bit_index] <= rx; // Store the bit
                        
                        if (bit_index < 7) begin
                            bit_index <= bit_index + 1;
                        end else begin
                            state <= STOP;
                        end
                    end else begin
                        clk_count <= clk_count + 1;
                    end
                end
                
                STOP: begin
                    // Wait for a full bit period for the stop bit
                    if (clk_count == CLKS_PER_BIT - 1) begin
                        byte_ready <= 1'b1; // Signal that a full byte is ready!
                        clk_count <= 0;
                        state <= CLEAN;
                    end else begin
                        clk_count <= clk_count + 1;
                    end
                end
                
                CLEAN: begin
                    // Pull the flag down so we don't trigger the buffer twice
                    byte_ready <= 1'b0; 
                    state <= IDLE;
                end
                
                default: state <= IDLE;
                
            endcase
        end
    end

endmodule