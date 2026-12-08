module sobel_rtl(input logic clk, input logic start, input logic [7:0] p0,p1,p2,p3,p5,p6,p7,p8, output logic [10:0] result, output logic done);
logic signed [11:0] gx, gy;
logic [11:0] ax, ay;
always_comb begin
 gx = $signed({4'b0,p2}) + ($signed({4'b0,p5}) <<< 1) + $signed({4'b0,p8}) - $signed({4'b0,p0}) - ($signed({4'b0,p3}) <<< 1) - $signed({4'b0,p6});
 gy = $signed({4'b0,p6}) + ($signed({4'b0,p7}) <<< 1) + $signed({4'b0,p8}) - $signed({4'b0,p0}) - ($signed({4'b0,p1}) <<< 1) - $signed({4'b0,p2});
 ax = gx < 0 ? -gx : gx; ay = gy < 0 ? -gy : gy;
end
always_ff @(posedge clk) begin done <= start; if (start) result <= ax + ay; end
endmodule
