module tb;
reg clk=0;always #5 clk=~clk;reg start=0;reg [15:0] state=16'hffff;reg [7:0] data;wire [15:0] result;wire done;
crc16_rtl dut(.*);
integer i;initial begin
 for(i=0;i<9;i=i+1) begin data=8'h31+i;@(negedge clk);start=1;@(posedge clk);#1;if(!done)$fatal(1,"missing done");state=result;end
 if(state!==16'h29b1)$fatal(1,"CRC mismatch %x",state);$display("CRC-16/CCITT-FALSE check vector passed (29b1)");$finish;end
endmodule
