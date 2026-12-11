# SmallCloudNet priority memory guard

The concurrent SmallCloudNet synthesis's clang process grew beyond 19 GiB RSS on the 62 GiB host. A dedicated process-tree guard started on 2026-12-11 and monitors its specific root process identity. If system MemAvailable falls below 30 GiB, it pauses only that synthesis tree; it resumes above 34 GiB. The existing more general guards remain active. The guard records every pause/resume and its process IDs in `timing/smallcloud_priority_guard.json` on the remote host. It was watching with no events at the time of writing.

SIGSTOP retains a process's memory; recovery depends on other work ending or memory becoming available. A pause can therefore be lengthy and may need investigation. Synthesis elapsed wall time includes any waiting and contention; neither a live status file nor a paused process is a completed synthesis result.
