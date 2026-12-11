# ScaleHLS loop perfection: mutable prefix reproducer

The experimental guard rejects a mutable prefix read in the existing loop-perfection test. A minimal related case demonstrates why this rejection can be necessary: the baseline pass recomputes a value after the inner loop modifies its backing memory, changing program results. This is a native C++ semantic test, not RTL simulation or hardware synthesis. It does not prove the combined experimental patch is generally correct or establish that every rejected program is unsafe.

## Reproducer

Input `input.mlir`:

```mlir
module {
  func.func @prefix(%a: memref<1x1xf32>) {
    affine.for %i = 0 to 1 {
      affine.for %j = 0 to 1 {
        %old = affine.load %a[%i, %j] : memref<1x1xf32>
        affine.for %k = 0 to 2 {
          %current = affine.load %a[%i, %j] : memref<1x1xf32>
          %one = arith.constant 1.0 : f32
          %next = arith.addf %current, %one : f32
          affine.store %next, %a[%i, %j] : memref<1x1xf32>
        }
        %final = affine.load %a[%i, %j] : memref<1x1xf32>
        %sum = arith.addf %final, %old : f32
        affine.store %sum, %a[%i, %j] : memref<1x1xf32>
      }
    }
    return
  }
}
```

MLIR input SHA-256 `fd25fa24f826f2446995177df4ba610cbef0145d0804e4857322a552f09d2f73`. Baseline optimizer was a previously built ScaleHLS optimizer based on commit `b69f334c9c122fad3759fcf388d3f039689b6fc0` (binary SHA-256 `2cca4303d47836ef8b3e43dcbf139b84ebc2e6aa4b45f4e10941de618dcceeaa`). Its source worktree has no diff in `AffineLoopPerfection.cpp`; this does not independently prove binary-to-source provenance. The candidate clean-built experimental optimizer rejects the input with “unsafe loop perfection”.

```sh
scalehls-qor-opt -scalehls-affine-loop-perfection input.mlir > baseline.mlir
scalehls-prov-translate -scalehls-emit-hlscpp input.mlir > original.cpp
scalehls-prov-translate -scalehls-emit-hlscpp baseline.mlir > baseline.cpp
g++ -O1 -Wno-unknown-pragmas -I /tools/Xilinx/Vitis/2024.2/include original.cpp tb.cpp -o original
g++ -O1 -Wno-unknown-pragmas -I /tools/Xilinx/Vitis/2024.2/include baseline.cpp tb.cpp -o baseline
```

Testbench `tb.cpp`:

```cpp
#include <cstdio>
void prefix(float a[1][1]);
int main() {
  float cases[] = {0.0f, 1.0f, -2.0f, 100.0f};
  for (float x : cases) {
    float a[1][1] = {{x}};
    prefix(a);
    std::printf("%.1f %.1f\n", x, a[0][0]);
  }
}
```

| Input | Original | Transformed |
|---:|---:|---:|
| 0 | 2 | 3 |
| 1 | 4 | 5 |
| -2 | -2 | -1 |
| 100 | 202 | 203 |

The original retains the pre-loop value for the final addition; transformed code reloads it each inner iteration, so the final iteration uses an already modified value. This is a defined, initialized example. Local raw artifacts, stderr, binaries and results are in `engines/scalehls-mutable-prefix-repro-20261212/`. This note is stored in the existing hls4ml benchmark fork as evidence, not as a ScaleHLS upstream PR.

## Skip-unsafe experiment

A separate previously built experimental standalone pass skips the rejected band instead of failing the entire pass. On this reproducer the pass, C++ emission, native compilation and execution all succeeded, and all four outputs matched the original. The existing upstream loop-perfection input also exited zero with the standalone pass. Its original FileCheck expects the old transformed IR, so exit zero does not mean that check passes. This is not a full DSE fix or broad semantic validation.

Skip optimizer SHA-256: `8001416afa9f671dd21154d31925d2d61d6087bf9c2ed73fdf3ea19c35da8944`. Local commands and outputs are retained in `engines/scalehls-mutable-prefix-repro-20261212/result.json`; experimental source and patch are in `engines/scalehls-skip-unsafe-20261211/`.

## Full DSE rollback experiment

The separate clean-built experimental typed-status DSE rollback optimizer (`c4460647f46606a4bc6df0ab906ce187d200143c5641de6b457e1cf548febe8a`) was run on the same `input.mlir` using `-scalehls-dse-pipeline=top-func=prefix target-spec=<existing EuroSAT target config>`. Its log records that an unsafe loop was found and the original function restored. Emission, native compile and execution succeeded; all 4/4 results matched the unoptimized original. Measured shared-host stages: optimizer 0.055 s, emission 0.014 s, native compile 3.292 s, execution 0.002 s. This experiment checks one minimal example and is neither agent development time nor RTL/device latency. The full DSE remains experimental.

Previously recorded complementary evidence: a mixed safe/unsafe loop example passed native 1024-element checks and 3-transaction Vitis HLS C/RTL co-simulation; separately the full RF generated native C++ passed 2420/2420 scores on 220 cases. These are distinct experiments and do not establish full RF RTL correctness. Remote results: `rf/scalehls_dse_status_stronger_20261211/result.json`, `rf/scalehls_dse_status_mixed_3tx_cosim_20261211/result.json` and `rf/scalehls_dse_status_validation_20261211/result.json`.
