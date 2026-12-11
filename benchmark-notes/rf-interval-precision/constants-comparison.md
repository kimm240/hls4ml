# Comparison of generated hls4ml and integer-reference constants

The local [comparison script](compare_reference_constants.py) verified the
nine threshold arrays and final dense bias are identical in element order.
The five convolution weight arrays and dense weight array contain the same
multisets of values, but appear in different orders in the generated HLS
files. This is consistent with layout transformations but multiset equality
does not prove that the weights are mapped to the same channels or that
all intermediate values match.

The separately recorded interval analysis therefore remains a hypothesis
for hls4ml accumulator optimization, not a formal proof about the generated
graph. C simulation checks on 220 real inputs and 32 synthetic extreme
inputs passed; larger C simulation and synthesis are pending. This script
requires the local generated project and uncommitted reference weights.
