#!/bin/bash
set -u
r=/home/user/ai-toolchain-benchmark-20261208
p=$r/engines/allo-persistent-runtime-20261212
echo waiting_for_stitch > "$p/status.txt"
while ps -p 1965576 -o args= | grep -q -E '[r]ealcal_full_stitch_attempt_20261212/(launch.sh|run.py)'; do sleep 20; done
while true; do
 a=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo);s=$(awk '/^SwapFree:/ {print $2}' /proc/meminfo);d=$(df -Pk "$r" | awk 'NR==2 {print $4}')
 if [ "$a" -ge 12582912 ] && [ "$s" -ge 10485760 ] && [ "$d" -ge 52428800 ]; then break; fi
 echo waiting_for_resources > "$p/status.txt";sleep 30
done
echo building_image > "$p/status.txt"
date -u +%FT%TZ > "$p/build_start_utc.txt"
/usr/bin/time -p -o "$p/build_time.txt" docker build --memory 6g --cpu-period 100000 --cpu-quota 200000 -t codex-allo-rf-runtime:20261212 "$p" > "$p/build.log" 2>&1
code=$?;echo "$code" > "$p/build_exit.txt"
if [ "$code" -ne 0 ]; then echo build_failed > "$p/status.txt";exit "$code";fi
echo running_model > "$p/status.txt"
date -u +%FT%TZ > "$p/run_start_utc.txt"
/usr/bin/time -p -o "$p/run_time.txt" docker run --rm --network none --memory 6g --cpus 2 --pids-limit 256 --cap-drop ALL --security-opt no-new-privileges --group-add "$(id -g user)" --mount "type=bind,src=$r,dst=/workspace,readonly" --mount "type=bind,src=$r/engines/allo-build-isolated-20261211,dst=/allo-source,readonly" --mount "type=bind,src=$r/engines/allo-rf-squarepool-20261212,dst=/workspace/engines/allo-rf-squarepool-20261212" --workdir /workspace/engines/allo-rf-squarepool-20261212 --entrypoint /bin/bash codex-allo-rf-runtime:20261212 -c 'source /root/miniconda/etc/profile.d/conda.sh && conda activate allo && export LLVM_BUILD_DIR=/root/llvm-project/build PYTHONPATH=/allo-source PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 && python /workspace/engines/allo-rf-squarepool-20261212/run.py' > "$p/run.log" 2>&1
code=$?;echo "$code" > "$p/run_exit.txt";echo "exit=$code" > "$p/status.txt"
date -u +%FT%TZ > "$p/finish_utc.txt"
