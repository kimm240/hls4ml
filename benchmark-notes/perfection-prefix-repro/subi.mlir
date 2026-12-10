module {
  func.func @prefix(%out: memref<8x128xi32>) {
    %c255 = arith.constant 255 : i32
    %zero = arith.constant 0 : i32
    affine.for %c = 0 to 8 {
      %channel = arith.index_cast %c : index to i32
      %offset = arith.muli %channel, %c255 : i32
      %held = arith.subi %offset, %zero : i32
      affine.for %p = 0 to 128 {
        affine.store %held, %out[%c, %p] : memref<8x128xi32>
      }
    }
    return
  }
}
