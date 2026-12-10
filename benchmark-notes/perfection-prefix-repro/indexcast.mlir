module {
  func.func @prefix(%out: memref<8x128xi32>) {
    %c255 = arith.constant 255 : i32
    affine.for %c = 0 to 8 {
      %channel = arith.index_cast %c : index to i32
      %offset = arith.muli %channel, %c255 : i32
      %offset_index = arith.index_cast %offset : i32 to index
      affine.for %p = 0 to 128 {
        %value = arith.index_cast %offset_index : index to i32
        affine.store %value, %out[%c, %p] : memref<8x128xi32>
      }
    }
    return
  }
}
