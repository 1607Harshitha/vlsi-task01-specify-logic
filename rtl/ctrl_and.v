// Practice controller (synthetic). y <= ~reset & enable & input_a & input_b
// Clock: rising edge. Reset: synchronous, active-high, dominant over enable/inputs.
module ctrl_and (
    input  wire clk,
    input  wire reset,
    input  wire enable,
    input  wire input_a,
    input  wire input_b,
    output reg  y
);
    always @(posedge clk) begin
        if (reset) y <= 1'b0;
        else       y <= enable & input_a & input_b;
    end
endmodule
