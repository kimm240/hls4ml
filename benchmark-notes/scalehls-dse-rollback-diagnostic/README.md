# Experimental DSE rollback instrumentation

This diagnostic-only build logs whether each loop band changes during DSE before an unsafe band is encountered. In the constructed mixed-loop case, the log records band 0 accepted and changed, then band 1 rejected without change. The rollback remark appeared, the resulting IR matched pre-DSE text after removing known hardware metadata, and native C++ matched 1,024/1,024 expected outputs. Thus this test actually exercised rollback after a prior band mutation, rather than merely testing a transformable loop in isolation.

The instrumentation changes compiler logging, and this is one constructed case rather than general correctness proof. Prebuilt MLIR/LLVM dependencies are reused; removed attributes may affect hardware. This is not RTL, FPGA latency, or proof of all DSE paths. See `result.json`, `full_dse.log`, `instrumentation.patch`, and `build_result.json`. No PR was sent.
