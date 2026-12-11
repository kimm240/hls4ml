# Initialized upstream-like loop semantic test

This is a deterministic integer analogue of the existing ScaleHLS affine-loop-perfection test's key pattern: an outer iteration loads a value from A, the inner loop repeatedly updates that same A element using the saved value, and a suffix adds the original saved value. B and C are independently initialized. Unlike the original upstream test, this is a constructed, initialized integer case and does not contain its uninitialized auxiliary buffer.

| Flow | Mismatched elements |
|---|---:|
| Original translated C++ | 0 / 64 |
| Baseline loop perfection only | 64 / 64 |
| Baseline loop perfection then tile size 4 | 64 / 64 |
| Experimental candidate | rejects prefix load |

Inspection of the untiled generated C++ shows that the inner loop uses a stored copy of the initial value, while the suffix uses a fresh load performed on the final inner iteration. Since the inner loop updates A, this suffix operand differs from the original saved value. The candidate's rejection avoids transforming this example. This establishes a concrete semantic failure of standalone loop perfection on this constructed case, not a numerical execution of the exact original upstream test. Both baseline and candidate include additional experimental changes, although only standalone loop passes are invoked. Results are native C++ tests, not RTL or FPGA performance. `run.py` includes commands and generates the case; `result.json` gives exits and timing. No PR was sent.
