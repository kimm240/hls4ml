module fft4_rtl(input logic clk,input logic start,input logic signed [15:0] r0,i0,r1,i1,r2,i2,r3,i3,output logic signed [18:0] R0,I0,R1,I1,R2,I2,R3,I3,output logic done);
function automatic signed [18:0] ext(input logic signed [15:0] x);return {{3{x[15]}},x};endfunction
always_ff @(posedge clk)begin done<=start;if(start)begin
 R0<=ext(r0)+ext(r1)+ext(r2)+ext(r3);I0<=ext(i0)+ext(i1)+ext(i2)+ext(i3);
 R1<=ext(r0)+ext(i1)-ext(r2)-ext(i3);I1<=ext(i0)-ext(r1)-ext(i2)+ext(r3);
 R2<=ext(r0)-ext(r1)+ext(r2)-ext(r3);I2<=ext(i0)-ext(i1)+ext(i2)-ext(i3);
 R3<=ext(r0)-ext(i1)-ext(r2)+ext(i3);I3<=ext(i0)+ext(r1)-ext(i2)-ext(r3);
end end
endmodule
