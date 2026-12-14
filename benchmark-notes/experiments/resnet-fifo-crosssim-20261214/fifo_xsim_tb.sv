`timescale 1ns/1ps
module tb;
reg clk=0,rst_n=0,iv=0,ordy=0,finish=0;reg [31:0] idat=0;wire irdy,ov;wire [31:0] odat;
lint_top dut(.ap_clk(clk),.ap_rst_n(rst_n),.m_axis_0_tready(ordy),.s_axis_0_tvalid(iv),.sim_finish(finish),.s_axis_0_tdata(idat),.m_axis_0_tdata(odat),.m_axis_0_tvalid(ov),.s_axis_0_tready(irdy));
reg [31:0] words[0:150527];integer sent=0,received=0,cycles=0,errors=0;
always #5 clk=~clk;
initial begin
 $readmemh("/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn/realcal_verilator_io_preparation2_20261214/input_words.hex",words);
 repeat(40) @(negedge clk);rst_n=1;
 while(received<150528 && cycles<1000000) begin
  @(negedge clk);
  iv=(sent<150528)&&(cycles%7!=0);idat=words[(sent<150528)?sent:150527];ordy=(cycles%11!=0);
  @(posedge clk);
  if(iv && irdy)sent=sent+1;
  if(ov && ordy)begin
   if(odat !== words[received])begin errors=errors+1;if(errors<5)$display("FAIL idx=%0d",received);end
   received=received+1;
  end
  cycles=cycles+1;
 end
 if(errors || sent!=150528 || received!=150528)$fatal(1,"TEST_FAIL sent=%0d received=%0d errors=%0d cycles=%0d",sent,received,errors,cycles);
 $display("TEST_PASS sent=%0d received=%0d cycles=%0d",sent,received,cycles);$finish;
end
endmodule
