`timescale 1ns/1ps
module tb;
reg clk=0,ce=1,rst=1;reg [33:0] a=0;reg [23:0] b=0;reg [57:0] c=0;reg [26:0] d=0;
wire [57:0] p_ref,p_new,pcout_ref,pcout_new;wire [3:0] carryout_ref,carryout_new;
always #5 clk=~clk;
DSP58 #(.AMULTSEL("AD"),.AREG(1),.BREG(2),.ACASCREG(1),.BCASCREG(1),.ADREG(1),.ALUMODEREG(0),.CREG(1),.DREG(1),.INMODEREG(1),.MREG(1),.OPMODEREG(1),.PREG(1),.CARRYINREG(0),.CARRYINSELREG(0)) reference(.A(a),.ACIN('0),.ALUMODE('0),.ASYNC_RST(rst),.B(b),.BCIN('0),.C(c),.CARRYCASCIN('0),.CARRYIN('0),.CARRYINSEL('0),.CEA1(ce),.CEA2(ce),.CEAD(ce),.CEALUMODE(ce),.CEB1(ce),.CEB2(ce),.CEC(ce),.CECARRYIN(ce),.CECTRL(ce),.CED(ce),.CEINMODE(ce),.CEM(ce),.CEP(ce),.CLK(clk),.D(d),.INMODE(5'b00001),.MULTSIGNIN('0),.NEGATE('0),.OPMODE(9'b000000101),.PCIN('0),.RSTA(rst),.RSTALLCARRYIN(rst),.RSTALUMODE(rst),.RSTB(rst),.RSTC(rst),.RSTCTRL(rst),.RSTD(rst),.RSTINMODE(rst),.RSTM(rst),.RSTP(rst),.ACOUT(),.BCOUT(),.CARRYCASCOUT(),.CARRYOUT(carryout_ref),.MULTSIGNOUT(),.OVERFLOW(),.P(p_ref),.PATTERNBDETECT(),.PATTERNDETECT(),.PCOUT(pcout_ref),.UNDERFLOW(),.XOROUT());
DSP58_probe #(.AMULTSEL("AD"),.AREG(1),.BREG(2),.ACASCREG(1),.BCASCREG(1),.ADREG(1),.ALUMODEREG(0),.CREG(1),.DREG(1),.INMODEREG(1),.MREG(1),.OPMODEREG(1),.PREG(1),.CARRYINREG(0),.CARRYINSELREG(0)) candidate(.A(a),.ACIN('0),.ALUMODE('0),.ASYNC_RST(rst),.B(b),.BCIN('0),.C(c),.CARRYCASCIN('0),.CARRYIN('0),.CARRYINSEL('0),.CEA1(ce),.CEA2(ce),.CEAD(ce),.CEALUMODE(ce),.CEB1(ce),.CEB2(ce),.CEC(ce),.CECARRYIN(ce),.CECTRL(ce),.CED(ce),.CEINMODE(ce),.CEM(ce),.CEP(ce),.CLK(clk),.D(d),.INMODE(5'b00001),.MULTSIGNIN('0),.NEGATE('0),.OPMODE(9'b000000101),.PCIN('0),.RSTA(rst),.RSTALLCARRYIN(rst),.RSTALUMODE(rst),.RSTB(rst),.RSTC(rst),.RSTCTRL(rst),.RSTD(rst),.RSTINMODE(rst),.RSTM(rst),.RSTP(rst),.ACOUT(),.BCOUT(),.CARRYCASCOUT(),.CARRYOUT(carryout_new),.MULTSIGNOUT(),.OVERFLOW(),.P(p_new),.PATTERNBDETECT(),.PATTERNDETECT(),.PCOUT(pcout_new),.UNDERFLOW(),.XOROUT());
integer i,errors=0,known=0,changes=0;reg [57:0] lastp=0;reg [31:0] seed=32'h12345678;
initial begin
 for(i=0;i<1024;i=i+1) begin
  @(negedge clk); rst=(i<16 || (i%179==0));ce=(i%11!=0);
  seed=seed*32'd1664525+32'd1013904223;a=seed;
  seed=seed*32'd1664525+32'd1013904223;b=seed;
  seed=seed*32'd1664525+32'd1013904223;c={seed,seed};
  seed=seed*32'd1664525+32'd1013904223;d=seed;
  @(posedge clk);#1;
  if(i>50) begin
   if ((^p_ref)!==1'bx) begin known=known+1; if (p_ref != lastp) changes=changes+1; lastp=p_ref; end
   if(p_ref !== p_new || pcout_ref !== pcout_new || carryout_ref !== carryout_new) begin
    $display("FAIL cycle=%0d ref=%h candidate=%h",i,p_ref,p_new);errors=errors+1;
   end
  end
 end
 if(errors!=0 || known<500 || changes<10) $fatal(1,"TEST_FAIL errors=%0d known=%0d",errors,known);
 $display("TEST_PASS cycles=1024 known=%0d changes=%0d",known,changes);$finish;
end
endmodule
