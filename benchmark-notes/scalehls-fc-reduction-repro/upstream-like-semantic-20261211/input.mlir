module {
  func.func @prefix(%a: memref<8x8xi32>, %b: memref<8x8xi32>, %c: memref<8x8xi32>) {
    affine.for %i = 0 to 8 {
      affine.for %j = 0 to 8 {
        %saved = affine.load %a[%i, %j] : memref<8x8xi32>
        affine.for %k = 0 to 8 {
          %bv = affine.load %b[%i, %k] : memref<8x8xi32>
          %cv = affine.load %c[%k, %j] : memref<8x8xi32>
          %x = arith.muli %saved, %bv : i32
          %y = arith.muli %x, %cv : i32
          %old = affine.load %a[%i, %j] : memref<8x8xi32>
          %new = arith.addi %old, %y : i32
          affine.store %new, %a[%i, %j] : memref<8x8xi32>
        }
        %last = affine.load %a[%i, %j] : memref<8x8xi32>
        %done = arith.addi %last, %saved : i32
        affine.store %done, %a[%i, %j] : memref<8x8xi32>
      }
    }
    return
  }
}
