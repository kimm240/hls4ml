# YOLOv5n raw detection heads for hls4ml

The cleaned original YOLOv5n ONNX graph has 236 nodes. Its registered-name
inventory against the experimental hls4ml checkout found three Split and
three Pow nodes without registered handlers. These occur in the decoded
detection output path. Registered names do not establish supported shapes,
attributes or successful conversion.

The [extraction script](extract_raw_heads.py) keeps the model through its
three original detection convolutions and excludes CPU decode and NMS. The
result has 199 ONNX nodes and no unregistered operator names in this check.
The first extraction failed because ONNX extractor rejected two quantization
annotations. They belonged to tensors eliminated with the decoded-output
path; the retry removed only those annotations and verified neither tensor
is used by the retained graph. Re-extraction produced identical graph hashes.

On one simply resized COCO128 image, ONNX Runtime outputs for all three
extracted heads matched the original graph's corresponding intermediate
values exactly: 1,632,000 + 408,000 + 102,000 values. This checks only one
CPU input and excludes decode/NMS; it is not an FPGA run or dataset accuracy.

Direct hls4ml config parsing failed because the ONNX convolutions are
channels-first. The first qonnx channels-last attempt failed on four duplicate
ValueInfo entries created by extraction. Their types matched the corresponding
graph ports; removing only the duplicate metadata allowed a retry to start.
The channels-last conversion was still running when this note was written,
with a 6 GiB virtual-memory cap. No successful hls4ml conversion, HLS or
RTL result is claimed.

The scripts require local model, dataset and Python dependencies; no weights
or image data are included. Extraction and evaluation timings are recorded
locally and do not represent independent agent development time.
