module lint_top(input ap_clk,ap_rst_n,m_axis_0_tready,s_axis_0_tvalid,sim_finish,
input [31:0] s_axis_0_tdata, output [31:0] m_axis_0_tdata, output m_axis_0_tvalid, s_axis_0_tready);
reg valid=0;reg [31:0] data=0;reg [7:0] count=0;
assign s_axis_0_tready=(!valid || m_axis_0_tready) && count%3!=0;
assign m_axis_0_tvalid=valid;assign m_axis_0_tdata=data;
always @(posedge ap_clk) if(!ap_rst_n) begin valid<=0;count<=0;end else begin
 count<=count+1;
 if(s_axis_0_tvalid && s_axis_0_tready)begin valid<=1;data<=s_axis_0_tdata^32'h5a5aa5a5;end
 else if(m_axis_0_tvalid && m_axis_0_tready)valid<=0;
end
endmodule
