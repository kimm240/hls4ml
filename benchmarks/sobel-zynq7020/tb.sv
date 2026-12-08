module tb;
reg clk=0; always #5 clk=~clk;
reg start=0; reg [7:0] p0,p1,p2,p3,p5,p6,p7,p8;
wire [10:0] result; wire done;
sobel_rtl dut(.*);
integer i,x,y,refval; reg [31:0] seed=1234567;
function automatic [7:0] nextval(); seed=seed*32'd1664525+32'd1013904223;return seed>>24;endfunction
initial begin
 for(i=0;i<1000;i=i+1) begin
 p0=nextval();p1=nextval();p2=nextval();p3=nextval();void'(nextval());p5=nextval();p6=nextval();p7=nextval();p8=nextval();
 x=integer'(p2)+2*integer'(p5)+integer'(p8)-integer'(p0)-2*integer'(p3)-integer'(p6);
 y=integer'(p6)+2*integer'(p7)+integer'(p8)-integer'(p0)-2*integer'(p1)-integer'(p2);refval=(x<0?-x:x)+(y<0?-y:y);
 @(negedge clk);start=1;@(posedge clk);#1;if(!done || result!==refval[10:0]) $fatal(1,"mismatch %d got %d expected %d",i,result,refval);
 end
 $display("1000 random windows passed");$finish;
end
endmodule
