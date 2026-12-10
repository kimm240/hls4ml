from pathlib import Path
import hashlib, json, shutil
import numpy as np
import onnx
from onnx import numpy_helper

root = Path('/home/user/ai-toolchain-benchmark-20261208')
out = root / 'rf/direct_rtl_integer8_20261210'
model_path = root / 'rf/finn/rf_integer8_full.onnx'
model = onnx.load(model_path)
a = {x.name: numpy_helper.to_array(x).reshape(-1) for x in model.graph.initializer}
groups = {
    'conv_weights.mem': (8, ['head_w', 'res1_c1_w', 'res1_c2_w', 'res2_c1_w', 'res2_c2_w']),
    'conv_thresholds.mem': (32, ['head_th', 'res1_c1_th', 'res1_c2_th', 'res2_c1_th', 'res2_c2_th']),
    'skip_thresholds.mem': (32, ['res1_skip_th', 'res2_skip_th']),
    'sum_thresholds.mem': (32, ['res1_th', 'res2_th']),
    'fc_weights.mem': (8, ['fc_weight']),
    'fc_biases.mem': (32, ['fc_bias']),
}
for filename, (bits, names) in groups.items():
    arr = np.concatenate([a[name] for name in names])
    assert np.isfinite(arr).all() and np.equal(arr, np.rint(arr)).all()
    assert arr.min() >= -(2 ** (bits-1)) and arr.max() < 2 ** (bits-1)
    (out / filename).write_text(''.join(f'{int(x) & ((1 << bits)-1):0{bits//4}x}\n' for x in arr))
shutil.copy2('/tmp/codex_rf_integer8_rtl.sv', out / 'rf_integer8_rtl.sv')
shutil.copy2(root / 'rf/direct_integer8_finn_matched_20261210/fixtures.txt', out / 'fixtures.txt')
(out / 'tb.sv').write_text('''`timescale 1ns/1ps
module tb;
    logic clk=0, rst=1, in_we=0, start=0;
    logic [7:0] in_addr=0;
    logic signed [7:0] in_data=0;
    logic done;
    logic [3:0] out_addr=0;
    logic signed [31:0] out_data;
    integer fd, rc, v, sample, i, expected[0:10], cycles;
    rf_integer8_rtl dut(.*);
    always #5 clk = ~clk;
    initial begin
        fd=$fopen("fixtures.txt", "r");
        if (!fd) $fatal(1, "fixture file missing");
        repeat (4) @(negedge clk);
        rst=0;
        for (sample=0; sample<5; sample=sample+1) begin
            for (i=0; i<256; i=i+1) begin
                rc=$fscanf(fd, "%d", v);
                if (rc!=1) $fatal(1, "missing input sample=%0d index=%0d", sample, i);
                @(negedge clk); in_we=1; in_addr=i; in_data=v;
            end
            for (i=0; i<11; i=i+1) begin
                rc=$fscanf(fd, "%d", expected[i]);
                if (rc!=1) $fatal(1, "missing reference sample=%0d index=%0d", sample, i);
            end
            @(negedge clk); in_we=0; start=1;
            @(negedge clk); start=0; cycles=0;
            while (!done && cycles < 3000000) begin @(negedge clk); cycles=cycles+1; end
            if (!done) $fatal(1, "watchdog sample=%0d cycles=%0d", sample, cycles);
            for (i=0; i<11; i=i+1) begin
                out_addr=i; #1;
                if ($signed(out_data) !== expected[i])
                    $fatal(1, "mismatch sample=%0d output=%0d got=%0d expected=%0d", sample, i, $signed(out_data), expected[i]);
            end
            $display("sample=%0d cycles=%0d outputs=11 matched",sample,cycles);
        end
        $fclose(fd);
        $display("TEST_PASS 5 inputs, 55 integer outputs match QONNX");
        $finish;
    end
endmodule
''')
(out / 'manifest.json').write_text(json.dumps(dict(model_sha256=hashlib.sha256(model_path.read_bytes()).hexdigest(),
    source='same FINN integer graph and five held-out inputs', rtl_scope='full model, custom local input/output register interface',
    caveat='testbench and ROM data local; no AXI or CPU transfer, 5 samples not exhaustive'), indent=2)+'\n')
print('Generated model-specific RTL ROM data and self-checking testbench')
