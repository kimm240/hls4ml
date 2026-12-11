# AgRefactor HLS-agent initial evaluation

[AgRefactor](https://github.com/Williamzou0123/AgRefactor) is an agent workflow for converting C/C++ kernels to Vitis HLS code and optionally optimizing them. Checked out upstream commit `e3cb81b4ed53eec60fbf2cf5092267bda3882e82` on 2026-12-11; clone wall 2.08 s. Python `compileall` for flow and opt exited 0 in 0.05 s. Neither is a functional validation.

The flow requires an OpenAI-compatible model endpoint and credentials; none were present in the remote process environment. Its ag2, OpenAI, dotenv, chromadb and sentence-transformers modules were also absent from the existing isolated environment. No model call, agent run, HLS code generation, synthesis, latency or API cost is claimed. The README specifies Vitis HLS 2023.2; the installed environment and device need compatibility testing. No license file was found in the repository root, so the upstream source is not redistributed here.

The `flow/tools/csynth.py` implementation inspected at the pinned commit hardcodes an Alveo U200 part, a 200 MHz target and a default 300 s timeout. Those defaults do not match our ZCU104 comparison or the request to avoid a synthesis time limit.

A standard-library-only isolated mock executed the actual parsed `run_csynth` function with a simulated nonzero tool return and no report. Without a synthesizability marker it returned `csynth_failed`; adding the intermediate marker to a fake log caused `succeeded`. This demonstrates a possible false-success classification in that code path; it does not demonstrate an actual Vitis failure or a full agent run. The first probe attempt failed due to a missing mocked type, then a shell quoting attempt failed; the corrected probe passes. See `run.py` and `result.json`; the test imports no upstream dependencies and expects the separately cloned source at the path in the script.

Before including a run in the tool comparison, configure the same part and clock, capture full subprocess status and reports, treat intermediate synthesizability as distinct from completed synthesis, supply a model endpoint, and record model calls, cost and elapsed development time.
