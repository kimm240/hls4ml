module lint_top(input ap_clk,ap_rst_n,m_axis_0_tready,s_axis_0_tvalid,sim_finish,
input [31:0] s_axis_0_tdata,output [31:0] m_axis_0_tdata,output m_axis_0_tvalid,s_axis_0_tready);
wire [2:0] count,maxcount;
fifo #(.DEPTH(2),.DATA_WIDTH(32)) dut(.clk(ap_clk),.rst(!ap_rst_n),
.idat(s_axis_0_tdata),.ivld(s_axis_0_tvalid),.irdy(s_axis_0_tready),
.odat(m_axis_0_tdata),.ovld(m_axis_0_tvalid),.ordy(m_axis_0_tready),.count(count),.maxcount(maxcount));
endmodule
