# RF integer C-simulation reproduction notes

The hls4ml/QONNX experiment used the patched inputless-precision/InstanceNorm integration worktree at commit `efd12df0be34ba2b135d805f43951e3c240b5683`, hls4ml Vitis backend with fixed integer defaults `int<32>`, reuse factor 64, target `xczu7ev-ffvc1156-2-e` and 10 ns clock. The firmware generated with the precision-guarded extension on this branch was byte-identical to that of the original 220-input run. Host package versions: NumPy 2.5.5, ONNX 1.23.2, QONNX 1.0.0. Vitis HLS 2024.2 supplies arbitrary-precision headers and C simulation.

The original model and RF data are local prerequisites and are not included in this branch. SHA-256 checksums identify the files used:

| Local workspace relative path | SHA-256 |
|---|---|
| `rf/finn/rf_integer8_full.onnx` | `8d9c1aa6f6d3dade25a76ca7abbf44bdcb69a47b8efd660345e71ce2935e0865` |
| `rf/direct_integer8_finn_matched_20261210/native_220_inputs.txt` | `6cc309dd2f8b9d8d419e34872f76249c83531caab50ac446d2ea45b26871c562` |
| `rf/direct_integer8_finn_matched_20261210/native_220_outputs.txt` | `86a3c3c0ade028773b050c09301f59d21043ea79132be1b0767303145cb32665` |
| Generated `firmware/rfint.cpp` | `843a1b9cb924f7b5eba8f14316928f88583cdac34394dd042649a8a7258cc1a5` |

After generating a project through the channels-last rewrite and registered MultiThreshold extension, run:

```sh
python examples/onnx_multithreshold/run_rf_csim_portable.py \
  --project /path/to/generated/project \
  --inputs /path/to/native_220_inputs.txt \
  --expected /path/to/native_220_outputs.txt \
  --settings /tools/Xilinx/Vitis/2024.2/settings64.sh
```

The verifier writes testbench input/output files, `build_opt.tcl`, `portable_csim.log` and `portable_csim_result.json` in the supplied project, deleting an existing C-simulation output before starting. Use a dedicated project copy. Original 220-vector run matched 2,420/2,420; the parameterized script also matched 2,420/2,420 in an independent project copy, and its final stale-output guard was tested with 5 inputs (55/55). These are C-simulation results, not RTL, accuracy across a dataset, or FPGA throughput. The full HLS synthesis and queued RTL co-simulation have separate statuses.

## Parameterized project generation

From this repository root, with the matching Python dependencies installed and this source tree selected for imports, the following generates a Vitis HLS project without invoking synthesis. The script checks the QONNX channels-last graph rewrite against five supplied inputs before emitting code; it is intentionally limited to this RF model's NCHW input and supported operator subset.

```sh
PYTHONPATH="$PWD" python examples/onnx_multithreshold/generate_rf_project.py \\
  --model /path/to/rf_integer8_full.onnx \\
  --inputs /path/to/native_220_inputs.txt \\
  --output /path/to/new/output
```

Use `/path/to/new/output/project` as the `--project` argument to the C-simulation verifier above. On the benchmark host, the generator added five missing default Conv dilation attributes, verified five unchanged graph outputs, and generated five convolution plus nine MultiThreshold calls. Its emitted firmware was byte-identical to the guarded firmware used by the 220-input C-simulation experiment. The inputless-precision change on this branch is required. Selecting the incorrect editable hls4ml installation led to an inputless-node `IndexError` in one initial run, so the source-tree `PYTHONPATH` is significant. Neither source generation nor rewrite checks establish RTL or timing correctness.
