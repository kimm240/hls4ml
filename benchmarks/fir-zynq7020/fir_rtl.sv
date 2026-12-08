module fir_rtl(input logic clk,input logic start,input logic signed [15:0] x0,x1,x2,x3,x4,x5,x6,x7,output logic signed [31:0] result,output logic done);
logic signed [31:0] acc;
always_comb acc = 32'sd3*x0-32'sd5*x1+32'sd9*x2+32'sd16*x3+32'sd16*x4+32'sd9*x5-32'sd5*x6+32'sd3*x7;
always_ff @(posedge clk) begin done<=start; if(start) result<=acc; end
endmodule
