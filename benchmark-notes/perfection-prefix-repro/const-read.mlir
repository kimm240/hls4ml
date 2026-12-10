module {
  func.func @prefix(%out: memref<8x128xi32>) {
    %table = hls.dataflow.const_buffer {value = dense<[0, 255, 510, 765, 1020, 1275, 1530, 1785]> : tensor<8xi32>} : memref<8xi32>
    affine.for %c = 0 to 8 {
      %value = affine.load %table[%c] : memref<8xi32>
      affine.for %p = 0 to 128 {
        affine.store %value, %out[%c, %p] : memref<8x128xi32>
      }
    }
    return
  }
}
