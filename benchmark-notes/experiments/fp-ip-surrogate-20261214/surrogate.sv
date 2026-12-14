module fp_surrogate #(
 parameter C_XDEVICEFAMILY = "zynquplus",
 parameter C_PART = "xczu7ev-ffvc1156-2-e",
 parameter C_HAS_ADD = 0,
 parameter C_HAS_SUBTRACT = 0,
 parameter C_HAS_MULTIPLY = 0,
 parameter C_HAS_DIVIDE = 0,
 parameter C_HAS_SQRT = 0,
 parameter C_HAS_COMPARE = 0,
 parameter C_HAS_FIX_TO_FLT = 0,
 parameter C_HAS_FLT_TO_FIX = 0,
 parameter C_HAS_FLT_TO_FLT = 0,
 parameter C_HAS_RECIP = 0,
 parameter C_HAS_RECIP_SQRT = 0,
 parameter C_HAS_ABSOLUTE = 0,
 parameter C_HAS_LOGARITHM = 0,
 parameter C_HAS_EXPONENTIAL = 0,
 parameter C_HAS_FMA = 0,
 parameter C_HAS_FMS = 0,
 parameter C_HAS_UNFUSED_MULTIPLY_ADD = 0,
 parameter C_HAS_UNFUSED_MULTIPLY_SUB = 0,
 parameter C_HAS_UNFUSED_MULTIPLY_ACCUMULATOR_A = 0,
 parameter C_HAS_UNFUSED_MULTIPLY_ACCUMULATOR_S = 0,
 parameter C_HAS_ACCUMULATOR_A = 0,
 parameter C_HAS_ACCUMULATOR_S = 0,
 parameter C_HAS_ACCUMULATOR_PRIMITIVE_A = 0,
 parameter C_HAS_ACCUMULATOR_PRIMITIVE_S = 0,
 parameter C_A_WIDTH = 32,
 parameter C_A_FRACTION_WIDTH = 24,
 parameter C_B_WIDTH = 32,
 parameter C_B_FRACTION_WIDTH = 24,
 parameter C_C_WIDTH = 32,
 parameter C_C_FRACTION_WIDTH = 24,
 parameter C_RESULT_WIDTH = 32,
 parameter C_RESULT_FRACTION_WIDTH = 24,
 parameter C_COMPARE_OPERATION = 8,
 parameter C_LATENCY = 2,
 parameter C_OPTIMIZATION = 1,
 parameter C_MULT_USAGE = 2,
 parameter C_BRAM_USAGE = 0,
 parameter C_RATE = 1,
 parameter C_ACCUM_INPUT_MSB = 32,
 parameter C_ACCUM_MSB = 32,
 parameter C_ACCUM_LSB = -31,
 parameter C_HAS_UNDERFLOW = 0,
 parameter C_HAS_OVERFLOW = 0,
 parameter C_HAS_INVALID_OP = 0,
 parameter C_HAS_DIVIDE_BY_ZERO = 0,
 parameter C_HAS_ACCUM_OVERFLOW = 0,
 parameter C_HAS_ACCUM_INPUT_OVERFLOW = 0,
 parameter C_HAS_ACLKEN = 1,
 parameter C_HAS_ARESETN = 0,
 parameter C_THROTTLE_SCHEME = 3,
 parameter C_HAS_A_TUSER = 0,
 parameter C_HAS_A_TLAST = 0,
 parameter C_HAS_B = 0,
 parameter C_HAS_B_TUSER = 0,
 parameter C_HAS_B_TLAST = 0,
 parameter C_HAS_C = 0,
 parameter C_HAS_C_TUSER = 0,
 parameter C_HAS_C_TLAST = 0,
 parameter C_HAS_OPERATION = 0,
 parameter C_HAS_OPERATION_TUSER = 0,
 parameter C_HAS_OPERATION_TLAST = 0,
 parameter C_HAS_RESULT_TUSER = 0,
 parameter C_HAS_RESULT_TLAST = 0,
 parameter C_TLAST_RESOLUTION = 0,
 parameter C_A_TDATA_WIDTH = 32,
 parameter C_A_TUSER_WIDTH = 1,
 parameter C_B_TDATA_WIDTH = 32,
 parameter C_B_TUSER_WIDTH = 1,
 parameter C_C_TDATA_WIDTH = 32,
 parameter C_C_TUSER_WIDTH = 1,
 parameter C_OPERATION_TDATA_WIDTH = 8,
 parameter C_OPERATION_TUSER_WIDTH = 1,
 parameter C_RESULT_TDATA_WIDTH = 32,
 parameter C_RESULT_TUSER_WIDTH = 1,
 parameter C_FIXED_DATA_UNSIGNED = 0
)(
 input wire aclk,aclken,aresetn,
 input wire s_axis_a_tvalid, output wire s_axis_a_tready, input wire [C_A_TDATA_WIDTH-1:0] s_axis_a_tdata,input wire [C_A_TUSER_WIDTH-1:0] s_axis_a_tuser,input wire s_axis_a_tlast,
 input wire s_axis_b_tvalid, output wire s_axis_b_tready, input wire [C_B_TDATA_WIDTH-1:0] s_axis_b_tdata,input wire [C_B_TUSER_WIDTH-1:0] s_axis_b_tuser,input wire s_axis_b_tlast,
 input wire s_axis_c_tvalid, output wire s_axis_c_tready, input wire [C_C_TDATA_WIDTH-1:0] s_axis_c_tdata,input wire [C_C_TUSER_WIDTH-1:0] s_axis_c_tuser,input wire s_axis_c_tlast,
 input wire s_axis_operation_tvalid, output wire s_axis_operation_tready, input wire [C_OPERATION_TDATA_WIDTH-1:0] s_axis_operation_tdata,input wire [C_OPERATION_TUSER_WIDTH-1:0] s_axis_operation_tuser,input wire s_axis_operation_tlast,
 output wire m_axis_result_tvalid,input wire m_axis_result_tready,output wire [C_RESULT_TDATA_WIDTH-1:0] m_axis_result_tdata,output wire [C_RESULT_TUSER_WIDTH-1:0] m_axis_result_tuser,output wire m_axis_result_tlast
);
 import "DPI-C" function int unsigned fp_add(input int unsigned a,input int unsigned b);
 import "DPI-C" function int unsigned fp_mul(input int unsigned a,input int unsigned b);
 import "DPI-C" function int unsigned fp_sitofp(input int unsigned a);
 initial begin
  if ((C_HAS_ADD+C_HAS_MULTIPLY+C_HAS_FIX_TO_FLT)!=1 || C_A_WIDTH!=32 || C_RESULT_WIDTH!=32 || C_LATENCY<1 || C_HAS_ARESETN!=0 || C_THROTTLE_SCHEME!=3)
   $fatal(1,"unsupported floating point IP configuration");
 end
 wire v_in=s_axis_a_tvalid && (C_HAS_B ? s_axis_b_tvalid : 1'b1);
 reg [31:0] d[0:C_LATENCY-1]; reg v[0:C_LATENCY-1]; integer k;
 always @(posedge aclk) if (aclken) begin
  v[0] <= v_in;
  if(v_in) begin
   if(C_HAS_ADD) d[0] <= fp_add(s_axis_a_tdata,s_axis_b_tdata);
   else if(C_HAS_MULTIPLY) d[0] <= fp_mul(s_axis_a_tdata,s_axis_b_tdata);
   else d[0] <= fp_sitofp(s_axis_a_tdata);
  end
  for(k=1;k<C_LATENCY;k=k+1) begin v[k]<=v[k-1]; if(v[k-1]) d[k]<=d[k-1]; end
 end
 assign m_axis_result_tvalid=v[C_LATENCY-1];assign m_axis_result_tdata=d[C_LATENCY-1];
 assign s_axis_a_tready=1'b1;assign s_axis_b_tready=1'b1;assign s_axis_c_tready=1'b1;assign s_axis_operation_tready=1'b1;
 assign m_axis_result_tuser='0;assign m_axis_result_tlast=1'b0;
endmodule
