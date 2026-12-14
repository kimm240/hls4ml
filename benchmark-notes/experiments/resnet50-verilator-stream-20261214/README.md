# Experimental ResNet-50 simulation stream driver

This directory records an experiment, not a completed FPGA or full-network result. The whole-network Verilator build and the separate XSim run are still in progress. The prospective Verilator model uses restricted floating-point and DSP simulations whose whole-network equivalence is not established.

`prepare.py` calls FINN's `prep_rtlsim_io_dict` on the same one-image input and stitched model used in the XSim attempt. It transposes NCHW to NHWC on CPU, writes 150,528 32-bit FLOAT32 words and verifies unpacking back to the input tensor. Expected output is 1,000 FLOAT32 words. The CPU QONNX reference and input artifacts live on the experiment machine; the script assumes the workspace layout under `/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn/`. It does not itself run RTL.

`driver.cpp` sends words using AXI-stream valid/ready, reads output while asserting ready, records simulation cycle count and has an idle-cycle watchdog. It assumes a 32-bit interface and uses a 40-cycle reset. It has not yet run against the full design. A five-word mock model injects input backpressure; data and order matched in a 9-cycle driver test. Reproduce this small test with Verilator:

```sh
verilator --cc --exe --build --top-module lint_top --timing -Wno-fatal mock.sv driver.cpp
./obj_dir/Vlint_top input.hex output.hex 5 1000
python3 -c 'from pathlib import Path; a=[int(x,16) for x in Path("input.hex").read_text().split()]; b=[int(x,16) for x in Path("output.hex").read_text().split()]; assert b==[x^0x5a5aa5a5 for x in a]; print("MOCK_PASS")'
```

`compare.py` unpacks the output via FINN, reports exact matches, maximum absolute error and top-1 versus the saved CPU reference. Self-tests using the reference encoded as output passed 1,000/1,000; a deliberately changed bit was detected (999/1,000). These are comparator tests, not RTL inference. A mismatch is recorded in the JSON `state`; the caller must inspect it rather than relying only on the exit code. Output throughput, resource utilization, physical timing, end-to-end latency and model accuracy cannot be inferred from these tests.

## Memory-file provenance

A local scan of the generated Verilator C++ found 266 distinct literal `VL_READMEM_N` paths across 1,106 C++ sources; all were absolute paths and all 266 existed. Their SHA-256 hashes and paths were saved in the remote `realcal_verilator_memory_manifest2_20261214/manifest.json`, whose SHA-256 was `c0b662d77eb7326d920885e269a3e7653cc379d0bedde7b0f37a9f7da569bf10`. The recorded scanner and verifier assume this remote workspace layout; the environment-specific manifest and weight contents are not in this branch. A recheck found no changed files. The queued full-inference launcher will verify them before and after its run.

This only covers literal `VL_READMEM_N` calls found by the scanner. It does not establish that every model weight is covered, that the values match the separately compiled XSim model, or that the experimental simulator is equivalent to hardware.

## Static comparison with XSim project sources

The listed XSim project had 1,698 source files and no missing source paths. A textual scan found 76 distinct literal readmem paths, all also present in the 266 generated Verilator paths. Of the remaining 190 Verilator paths, 54 occur as complete parameter strings in the XSim sources; the other 136 have threshold-file names assembled from 17 prefixes present in those sources. The thresholding source uses a formatted filename in its readmem call.

This is a static source comparison, not an observation of elaborated instances, loop coverage, data loaded or file contents at XSim execution time. It does not prove that XSim and Verilator loaded the same 266 files or values. The environment-specific scanners are `xsim_memory_scan.py` and `threshold_prefix_check.py`; their original artifacts are in remote `realcal_xsim_verilator_memory_crosscheck_20261214/`.
