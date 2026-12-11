# DSE non-unsafe failure check

A float-multiply kernel carries an input IR attribute whose name matches the old prototype's marker. With DSP budget 0, the explicit-status compiler returned exit 1 and did not emit the unsafe-loop rollback remark. With the same input and DSP budget 256, the pipeline succeeded, retained the attribute, and reported an estimated 24 DSP.

The zero-budget run emitted no diagnostic, so the result is consistent with resource-constraint failure but does not by itself prove the exact failing internal stage. This is one non-unsafe failure check, not comprehensive error-path coverage. DSP is a compiler estimate, not measured FPGA utilization. Files and times are recorded in `result.json`; reproduce by running `run.py` followed by `control.py` in the original workspace. No RTL or PR.
