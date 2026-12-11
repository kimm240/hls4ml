FROM chhzh123/allo@sha256:0e2bde6dc9e72c287bd31f7d3991c99358c2233197940f0504957a1a02bcec71
SHELL ["/bin/bash", "-c"]
COPY requirements.txt /tmp/allo-requirements.txt
RUN source /root/miniconda/etc/profile.d/conda.sh && conda activate allo && python -m pip install --no-cache-dir -r /tmp/allo-requirements.txt && python -m pip install --no-cache-dir torch==2.15.0+cpu --index-url https://download.pytorch.org/whl/cpu && python -m pip freeze > /tmp/allo-runtime-freeze.txt
