# Additional 4,400-input evaluation

After tuning on the previously inspected 220 inputs, we selected 20 new examples per modulation/SNR stratum from RadioML2016.10a. The original training script permuted each stratum with RandomState(42) and used positions 0–99 for training and validation; this evaluation uses positions 100–119. It verifies SHA-256 of every selected row against all 22,000 original positions 0–99: zero overlaps. The calibration samples are drawn from those original positions. This is a new split from the same corpus, not an independent dataset or evidence of generalization to other radios.

| Model/host inference path | Correct/4400 | Accuracy | Same class as FP32 |
|---|---:|---:|---:|
| Original ONNX FP32 | 1304 | 29.64% | 100% |
| Vitis AI 1.3 quantizer, default calibration with equalization and bias correction disabled | 908 | 20.64% | 2332/4400 (53.00%) |
| Vitis AI 1.3 quantizer, per-layer max-range calibration with same options | 1177 | 26.75% | 2834/4400 (64.41%) |
| Native C++ integer model previously verified against FINN on 220 other inputs | 1260 | 28.64% | 3686/4400 (83.77%) |

The FINN proxy and Vitis AI models use different quantization schemes. The proxy was checked against its prior 220 reference results again, but it was not compared with FINN RTL on these 4,400 inputs. The Vitis AI results are quantizer host simulations, not the compiled DPU model. The XIR compiled model was separately inspected: all ten chosen activation fixed-point positions match its corresponding fused operator outputs. That metadata agreement does not establish numerical execution equivalence.

Data construction plus ONNX CPU reference took 2.758 s; full quantizer evaluation took 4.159 s default and 4.121 s max-range, each including Docker startup; the FINN proxy stage took 1.205 s including 0.913 s in its native executable. Loaded-host measurements are experiment wall times, **not FPGA latency or agent development time**. SNR breakdown for max-range is stored in the JSON file. The 220-example set informed quantizer tuning, but this 4,400-example set did not drive those decisions.
