module conv_encoder_rtl(input logic clk,input logic start,input logic [5:0] state,input logic input_bit,output logic [5:0] next_state,output logic [1:0] code,output logic done);
logic [6:0] r;
always_comb r={state,input_bit};
always_ff @(posedge clk) begin
 done<=start;
 if(start) begin next_state<=r[5:0];code[1]<=^(r & 7'o171);code[0]<=^(r & 7'o133);end
end
endmodule
