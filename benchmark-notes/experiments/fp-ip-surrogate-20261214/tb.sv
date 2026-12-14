module tb;
reg clk=0,ce=0,valid=0,valid_b=0; reg [31:0] a=0,b=0;
wire av,mv,cv; wire [31:0] ao,mo,co;
wire aav,mmv,ccv; wire [31:0] aao,mmo,cco; integer errors=0;
always #5 clk=~clk;
ElementwiseAdd_hls_0_fadd_32ns_32ns_32_4_full_dsp_1_ip add_i(.aclk(clk),.aclken(ce),.s_axis_a_tvalid(valid),.s_axis_a_tdata(a),.s_axis_b_tvalid(valid_b),.s_axis_b_tdata(b),.m_axis_result_tvalid(av),.m_axis_result_tdata(ao));
ElementwiseMul_hls_0_fmul_32ns_32ns_32_3_max_dsp_1_ip mul_i(.aclk(clk),.aclken(ce),.s_axis_a_tvalid(valid),.s_axis_a_tdata(a),.s_axis_b_tvalid(valid_b),.s_axis_b_tdata(b),.m_axis_result_tvalid(mv),.m_axis_result_tdata(mo));
ElementwiseMul_hls_0_sitofp_32s_32_4_no_dsp_1_ip conv_i(.aclk(clk),.aclken(ce),.s_axis_a_tvalid(valid),.s_axis_a_tdata(a),.m_axis_result_tvalid(cv),.m_axis_result_tdata(co));
fp_surrogate #(.C_HAS_ADD(1),.C_HAS_B(1),.C_LATENCY(2)) cand_a(.aclk(clk),.aclken(ce),.s_axis_a_tvalid(valid),.s_axis_a_tdata(a),.s_axis_b_tvalid(valid_b),.s_axis_b_tdata(b),.m_axis_result_tvalid(aav),.m_axis_result_tdata(aao));
fp_surrogate #(.C_HAS_MULTIPLY(1),.C_HAS_B(1),.C_LATENCY(1)) cand_m(.aclk(clk),.aclken(ce),.s_axis_a_tvalid(valid),.s_axis_a_tdata(a),.s_axis_b_tvalid(valid_b),.s_axis_b_tdata(b),.m_axis_result_tvalid(mmv),.m_axis_result_tdata(mmo));
fp_surrogate #(.C_HAS_FIX_TO_FLT(1),.C_LATENCY(2)) cand_c(.aclk(clk),.aclken(ce),.s_axis_a_tvalid(valid),.s_axis_a_tdata(a),.s_axis_b_tvalid(1'b0),.s_axis_b_tdata(b),.m_axis_result_tvalid(ccv),.m_axis_result_tdata(cco));
reg [31:0] vals[0:15]; integer i,seed;
initial begin
 vals[0]=32'h00000000; vals[1]=32'h80000000; vals[2]=32'h3f800000; vals[3]=32'hbf800000;
 vals[4]=32'h00000001; vals[5]=32'h00800000; vals[6]=32'h7f7fffff; vals[7]=32'hff7fffff;
 vals[8]=32'h7f800000; vals[9]=32'hff800000; vals[10]=32'h7fc00000; vals[11]=32'h7f800001;
 vals[12]=32'h00000801; vals[13]=32'hffffffff; vals[14]=32'h7fffffff; vals[15]=32'h80000000;
 seed=32'h12345678;
 for(i=0;i<2048;i=i+1) begin
  @(negedge clk);
  ce=(i%7 != 2); valid=(i%5 != 3); valid_b=(i%11 != 4);
  if(i<256) begin a=vals[i%16]; b=vals[(i/16)%16]; end
  else begin seed=seed*32'd1664525+32'd1013904223; a=seed; seed=seed*32'd1664525+32'd1013904223; b=seed; end
  @(posedge clk); #1;
  if(i>8) begin
    if(av !== aav || (av && ao !== aao)) begin $display("FAIL add cycle=%0d refv=%b gotv=%b ref=%h got=%h",i,av,aav,ao,aao);errors=errors+1; end
    if(mv !== mmv || (mv && mo !== mmo)) begin $display("FAIL mul cycle=%0d refv=%b gotv=%b ref=%h got=%h",i,mv,mmv,mo,mmo);errors=errors+1; end
    if(cv !== ccv || (cv && co !== cco)) begin $display("FAIL conv cycle=%0d refv=%b gotv=%b ref=%h got=%h",i,cv,ccv,co,cco);errors=errors+1; end
  end
 end
 if(errors!=0) $fatal(1,"TEST_FAIL errors=%0d",errors);
 $display("TEST_PASS cycles=2048");$finish;
end
endmodule
