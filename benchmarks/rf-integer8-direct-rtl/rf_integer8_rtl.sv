`timescale 1ns/1ps
module rf_integer8_rtl (
    input logic clk, rst, in_we, start,
    input logic [7:0] in_addr,
    input logic signed [7:0] in_data,
    output logic done,
    input logic [3:0] out_addr,
    output logic signed [31:0] out_data
);
    logic signed [7:0] conv_weights [0:815];
    logic signed [31:0] conv_thresholds [0:10199];
    logic signed [31:0] skip_thresholds [0:509];
    logic signed [31:0] sum_thresholds [0:509];
    logic signed [7:0] fc_weights [0:11263];
    logic signed [31:0] fc_biases [0:10];
    initial begin
        $readmemh("conv_weights.mem", conv_weights);
        $readmemh("conv_thresholds.mem", conv_thresholds);
        $readmemh("skip_thresholds.mem", skip_thresholds);
        $readmemh("sum_thresholds.mem", sum_thresholds);
        $readmemh("fc_weights.mem", fc_weights);
        $readmemh("fc_biases.mem", fc_biases);
    end
    logic signed [15:0] inp [0:255], head [0:1023], act [0:1023], branch [0:1023];
    logic signed [15:0] r1 [0:1023], r2 [0:1023];
    logic signed [31:0] outputs [0:10];
    assign out_data = out_addr < 11 ? outputs[out_addr] : 32'sd0;
    typedef enum logic [2:0] {IDLE, CONV, CONV_THRESHOLD, SKIP_THRESHOLD, SUM_THRESHOLD, FC} state_t;
    state_t state;
    integer stage, oc, pos, ic, k, lo, hi, fc_i, fc_o;
    logic signed [31:0] acc;

    function automatic integer weight_base(input integer st);
        case (st)
            0: weight_base = 0;
            1: weight_base = 48;
            2: weight_base = 240;
            4: weight_base = 432;
            5: weight_base = 624;
            default: weight_base = 0;
        endcase
    endfunction
    function automatic integer threshold_base(input integer st);
        case (st)
            0: threshold_base = 0;
            1: threshold_base = 2040;
            2: threshold_base = 4080;
            4: threshold_base = 6120;
            5: threshold_base = 8160;
            default: threshold_base = 0;
        endcase
    endfunction
    function automatic logic signed [15:0] source_value(input integer st, input integer channel, input integer p);
        if (p < 0 || p >= 128) source_value = 0;
        else case (st)
            0: source_value = inp[channel*128+p];
            1: source_value = head[channel*128+p];
            2: source_value = act[channel*128+p];
            4: source_value = r1[channel*128+p];
            5: source_value = act[channel*128+p];
            default: source_value = 0;
        endcase
    endfunction
    always_ff @(posedge clk) begin : control
        integer channels, idx, mid, stbase;
        logic signed [31:0] product;
        if (rst) begin
            state <= IDLE; done <= 0; stage <= 0;
            oc <= 0; pos <= 0; ic <= 0; k <= 0; lo <= 0; hi <= 0; fc_i <= 0; fc_o <= 0; acc <= 0;
        end else begin
            if (in_we && state == IDLE) inp[in_addr] <= {{8{in_data[7]}}, in_data};
            case (state)
                IDLE: if (start) begin
                    done <= 0; stage <= 0; oc <= 0; pos <= 0; ic <= 0; k <= 0; acc <= 0; state <= CONV;
                end
                CONV: begin
                    channels = stage == 0 ? 2 : 8;
                    idx = weight_base(stage) + (oc * channels + ic) * 3 + k;
                    product = $signed(source_value(stage, ic, pos + k - 1)) * $signed(conv_weights[idx]);
                    acc <= acc + product;
                    if (k == 2) begin
                        k <= 0;
                        if (ic == channels - 1) begin
                            ic <= 0; lo <= 0; hi <= 255; state <= CONV_THRESHOLD;
                        end else ic <= ic + 1;
                    end else k <= k + 1;
                end
                CONV_THRESHOLD: begin
                    if (lo < hi) begin
                        mid = (lo + hi) / 2;
                        if ($signed(acc) >= $signed(conv_thresholds[threshold_base(stage) + oc*255 + mid])) lo <= mid + 1;
                        else hi <= mid;
                    end else begin
                        case (stage)
                            0: head[oc*128+pos] <= lo;
                            1,4: act[oc*128+pos] <= lo;
                            2,5: branch[oc*128+pos] <= lo - 128;
                            default: ;
                        endcase
                        acc <= 0;
                        if (pos == 127 && oc == 7) begin
                            pos <= 0; oc <= 0;
                            case (stage)
                                0: begin stage <= 1; state <= CONV; end
                                1: begin stage <= 2; state <= CONV; end
                                2: begin stage <= 3; lo <= 0; hi <= 255; acc <= $signed(head[0]); state <= SKIP_THRESHOLD; end
                                4: begin stage <= 5; state <= CONV; end
                                5: begin stage <= 6; lo <= 0; hi <= 255; acc <= $signed(r1[0]); state <= SKIP_THRESHOLD; end
                                default: state <= IDLE;
                            endcase
                        end else begin
                            if (pos == 127) begin pos <= 0; oc <= oc + 1; end else pos <= pos + 1;
                            state <= CONV;
                        end
                    end
                end
                SKIP_THRESHOLD: begin
                    stbase = stage == 3 ? 0 : 255;
                    if (lo < hi) begin
                        mid = (lo + hi) / 2;
                        if ($signed(acc) >= $signed(skip_thresholds[stbase + mid])) lo <= mid + 1;
                        else hi <= mid;
                    end else begin
                        acc <= $signed(branch[oc*128+pos]) + lo;
                        lo <= 0; hi <= 255; state <= SUM_THRESHOLD;
                    end
                end
                SUM_THRESHOLD: begin
                    stbase = stage == 3 ? 0 : 255;
                    if (lo < hi) begin
                        mid = (lo + hi) / 2;
                        if ($signed(acc) >= $signed(sum_thresholds[stbase + mid])) lo <= mid + 1;
                        else hi <= mid;
                    end else begin
                        if (stage == 3) r1[oc*128+pos] <= lo; else r2[oc*128+pos] <= lo;
                        if (pos == 127 && oc == 7) begin
                            oc <= 0; pos <= 0;
                            if (stage == 3) begin stage <= 4; acc <= 0; state <= CONV; end
                            else begin stage <= 7; fc_i <= 0; fc_o <= 0; acc <= fc_biases[0]; state <= FC; end
                        end else begin
                            if (pos == 127) begin
                                pos <= 0; oc <= oc + 1;
                                if (stage == 3) acc <= $signed(head[(oc+1)*128]); else acc <= $signed(r1[(oc+1)*128]);
                            end else begin
                                pos <= pos + 1;
                                if (stage == 3) acc <= $signed(head[oc*128+pos+1]); else acc <= $signed(r1[oc*128+pos+1]);
                            end
                            lo <= 0; hi <= 255; state <= SKIP_THRESHOLD;
                        end
                    end
                end
                FC: begin
                    product = $signed(r2[fc_i]) * $signed(fc_weights[fc_i*11+fc_o]);
                    if (fc_i == 1023) begin
                        outputs[fc_o] <= acc + product;
                        if (fc_o == 10) begin done <= 1; state <= IDLE; end
                        else begin fc_o <= fc_o + 1; fc_i <= 0; acc <= fc_biases[fc_o+1]; end
                    end else begin fc_i <= fc_i + 1; acc <= acc + product; end
                end
                default: state <= IDLE;
            endcase
        end
    end
endmodule
