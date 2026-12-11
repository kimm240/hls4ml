# Comparison of generated hls4ml and integer-reference constants

The local [comparison script](compare_reference_constants.py) verified all
nine threshold arrays and the final dense bias are identical in element order.
It also compared the full weight arrays after explicit transformations:

- Five convolution arrays match element by element after changing the
  reference layout from [output, input channel, kernel] to
  [output, kernel, input channel].
- The dense array matches element by element after transposing the reference
  [input, output] layout to [output, input].

This verifies the observed array correspondence, but does not prove that
each HLS kernel consumes those arrays with the expected indexing, or that
all intermediate values match. The separately recorded interval analysis
therefore remains an optimization hypothesis for the generated graph.
Full-model C simulation matched all 48,400 reference and board scores;
RTL and synthesis are pending. The script requires the local generated
project and uncommitted reference weights.
