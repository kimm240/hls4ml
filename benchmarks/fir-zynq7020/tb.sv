module tb;
reg clk=0; always #5 clk=~clk;
reg start=0; reg signed [15:0] x0,x1,x2,x3,x4,x5,x6,x7;
wire signed [31:0] result; wire done;
fir_rtl dut(.*);
integer i,refval; reg [31:0] seed=1234567;
function automatic [15:0] nextval(); seed=seed*32'd1664525+32'd1013904223;return seed>>16;endfunction
initial begin
 for(i=0;i<1000;i=i+1) begin
 x0=nextval();x1=nextval();x2=nextval();x3=nextval();x4=nextval();x5=nextval();x6=nextval();x7=nextval();
 refval=3*$signed(x0)-5*$signed(x1)+9*$signed(x2)+16*$signed(x3)+16*$signed(x4)+9*$signed(x5)-5*$signed(x6)+3*$signed(x7);
 @(negedge clk);start=1;@(posedge clk);#1;if(!done || result!==refval) $fatal(1,"mismatch %d got %d expected %d",i,result,refval);
 end
 $display("1000 random windows passed");$finish;
end
endmodule
