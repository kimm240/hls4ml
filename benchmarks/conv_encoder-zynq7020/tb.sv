module tb;
reg clk=0;always #5 clk=~clk;reg start=0;reg [5:0] state;reg input_bit;wire [5:0] next_state;wire [1:0] code;wire done;
conv_encoder_rtl dut(.*);
integer s,b,r,p0,p1;
initial begin
 for(s=0;s<64;s=s+1)for(b=0;b<2;b=b+1)begin
 state=s;input_bit=b;r=(s<<1)|b;p0=((r>>6)^(r>>5)^(r>>4)^(r>>3)^r)&1;p1=((r>>6)^(r>>4)^(r>>3)^(r>>1)^r)&1;
 @(negedge clk);start=1;@(posedge clk);#1;if(!done || next_state!==(r&63) || code!==((p0<<1)|p1))$fatal(1,"mismatch state=%0d bit=%0d",s,b);
 end
 $display("all 128 state/input combinations passed");$finish;
end
endmodule
