module {
  func.func @prefix(%weights: memref<8xi32>, %out: memref<8x128xi32>) {
    affine.for %c = 0 to 8 {
      %value = affine.load %weights[%c] : memref<8xi32>
      affine.for %p = 0 to 128 {
        affine.store %value, %out[%c, %p] : memref<8x128xi32>
      }
    }
    return
  }
}
