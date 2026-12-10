module {
  func.func @prefix(%out: memref<8x128xi32>) {
    %buf = hls.dataflow.buffer {depth = 1 : i32} : memref<8xi32>
    %one = arith.constant 1 : i32
    affine.for %c = 0 to 8 {
      affine.store %one, %buf[%c] : memref<8xi32>
    }
    affine.for %c = 0 to 8 {
      %value = affine.load %buf[%c] : memref<8xi32>
      affine.for %p = 0 to 128 {
        affine.store %value, %out[%c, %p] : memref<8x128xi32>
        affine.store %one, %buf[%c] : memref<8xi32>
      }
    }
    return
  }
}
