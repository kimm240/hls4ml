module crc16_rtl(input logic clk,input logic start,input logic [15:0] state,input logic [7:0] data,output logic [15:0] result,output logic done);
logic [15:0] x;integer i;
always_comb begin x=state ^ {data,8'b0};for(i=0;i<8;i=i+1) x=x[15]? ((x<<1)^16'h1021):(x<<1);end
always_ff @(posedge clk)begin done<=start;if(start)result<=x;end
endmodule
