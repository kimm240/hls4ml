module {
  func.func @prefix(%out: memref<8x128xi32>) {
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
