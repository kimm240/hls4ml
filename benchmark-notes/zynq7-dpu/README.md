# Exploratory DPU B512 synthesis on an xc7z020 candidate

Read-only JTAG enumeration found `xc7z020` through a Digilent target. This does not identify the exact board, package, speed grade, operating system or software runtime. The queued out-of-context synthesis attempts the existing DPUCZDX8G v3.0 reference RTL with its B512 settings and a candidate `xc7z020clg400-1` part. This candidate part is not confirmed as the attached chip's full part number. No programming of the attached board is performed.

The attempt is queued behind the current HLS/implementation jobs and requires at least 38 GiB available memory. It has not yet started. It may fail because of incompatible primitives, unsupported device architecture, resources or other reasons. A successful OOC synthesis would show only a shared DPU resource estimate for that candidate; it would not demonstrate placement, timing, CPU integration, a usable platform, YOLO inference or actual hardware execution. It is also not comparable to the earlier ZCU104 B4096 DPU synthesis as a same-device/same-architecture measurement.

The included queue script records current remote paths and a current process ID and must be adapted to reproduce elsewhere. No PR was submitted.
