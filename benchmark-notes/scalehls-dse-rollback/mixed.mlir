module {
  func.func @prefix(%out: memref<8x128xi32>) {
    %factor = arith.constant 100 : i32
    affine.for %c = 0 to 8 {
      affine.for %p = 0 to 128 {
        %ci = arith.index_cast %c : index to i32
        %pi = arith.index_cast %p : index to i32
        %v = arith.muli %ci, %factor : i32
        %sum = arith.addi %v, %pi : i32
        affine.store %sum, %out[%c, %p] : memref<8x128xi32>
      }
    }
    affine.for %c = 0 to 8 {
      %initial = affine.load %out[%c, 0] : memref<8x128xi32>
      affine.for %p = 0 to 128 {
        %old = affine.load %out[%c, %p] : memref<8x128xi32>
        %new = arith.addi %old, %initial : i32
        affine.store %new, %out[%c, %p] : memref<8x128xi32>
      }
    }
    return
  }
}
