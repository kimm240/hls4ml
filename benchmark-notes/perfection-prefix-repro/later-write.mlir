module {
  func.func @prefix(%out: memref<8x128xi32>) {
    %buf = hls.dataflow.buffer {depth = 1 : i32} : memref<8xi32>
    %c255 = arith.constant 255 : i32
    affine.for %c = 0 to 8 {
      %channel = arith.index_cast %c : index to i32
      %value = arith.muli %channel, %c255 : i32
      affine.store %value, %buf[%c] : memref<8xi32>
    }
    affine.for %c = 0 to 8 {
      %value = affine.load %buf[%c] : memref<8xi32>
      affine.for %p = 0 to 128 {
        affine.store %value, %out[%c, %p] : memref<8x128xi32>
      }
    }
    %c0 = arith.constant 0 : index
    affine.store %c255, %buf[%c0] : memref<8xi32>
    return
  }
}
