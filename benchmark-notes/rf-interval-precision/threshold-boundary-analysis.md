# Threshold boundary analysis

The [checker](check_threshold_boundaries.py) reads the nine generated
threshold arrays and models their binary search. It confirms each per-channel
threshold sequence is sorted and checks 32,732 unique combinations of
channel and boundary representative: each threshold, one integer below and
above, and signed 32-bit extremes. It compares the modeled result with an
independent count of thresholds less than or equal to the input, including
the configured output bias. All comparisons passed.

This is a Python model of the algorithm and selected header fragments, not
a run of the actual C++ for every case or a proof of RTL. Some representatives
are outside a narrower HLS input type's range; they test the mathematical
search rule only, not cast behavior. The generated local HLS project and its
threshold files are required to rerun the check.
