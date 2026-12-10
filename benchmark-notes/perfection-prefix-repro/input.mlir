module {
  func.func @prefix(%out: memref<8x128xi32>) {
    %c255 = arith.constant 255 : i32
    affine.for %c = 0 to 8 {
      %channel = arith.index_cast %c : index to i32
      %offset = arith.muli %channel, %c255 : i32
      affine.for %p = 0 to 128 {
        affine.store %offset, %out[%c, %p] : memref<8x128xi32>
      }
    }
    return
  }
}
