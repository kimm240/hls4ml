module tb;
reg clk=0;always #5 clk=~clk;reg start=0;reg signed [15:0] r0,i0,r1,i1,r2,i2,r3,i3;wire signed [18:0] R0,I0,R1,I1,R2,I2,R3,I3;wire done;
fft4_rtl dut(.*);
reg [31:0] seed=1234567;integer t,k,n;integer re[0:3];integer im[0:3];integer er,ei;reg signed [18:0] rr[0:3];reg signed [18:0] ii[0:3];
function automatic [15:0] nextval();seed=seed*32'd1664525+32'd1013904223;return seed>>16;endfunction
initial begin
 for(t=0;t<256;t=t+1)begin
 r0=nextval();i0=nextval();r1=nextval();i1=nextval();r2=nextval();i2=nextval();r3=nextval();i3=nextval();
 re[0]=$signed(r0);im[0]=$signed(i0);re[1]=$signed(r1);im[1]=$signed(i1);re[2]=$signed(r2);im[2]=$signed(i2);re[3]=$signed(r3);im[3]=$signed(i3);
 @(negedge clk);start=1;@(posedge clk);#1;rr[0]=R0;ii[0]=I0;rr[1]=R1;ii[1]=I1;rr[2]=R2;ii[2]=I2;rr[3]=R3;ii[3]=I3;
 if(!done)$fatal(1,"no done");
 for(k=0;k<4;k=k+1)begin er=0;ei=0;for(n=0;n<4;n=n+1)begin case((k*n)%4)
 0:begin er=er+re[n];ei=ei+im[n];end 1:begin er=er+im[n];ei=ei-re[n];end 2:begin er=er-re[n];ei=ei-im[n];end 3:begin er=er-im[n];ei=ei+re[n];end endcase end
 if($signed(rr[k])!=er || $signed(ii[k])!=ei)$fatal(1,"mismatch t=%0d k=%0d",t,k);
 end end $display("256 4-point transforms passed against integer DFT");$finish;end
endmodule
