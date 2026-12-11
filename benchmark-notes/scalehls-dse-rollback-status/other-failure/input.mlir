module {
  func.func @compute(%x: memref<16xf32>, %y: memref<16xf32>, %z: memref<16xf32>) attributes {scalehls.experimental_unsafe_band} {
    affine.for %i = 0 to 16 {
      %a = affine.load %x[%i] : memref<16xf32>
      %b = affine.load %y[%i] : memref<16xf32>
      %v = arith.mulf %a, %b : f32
      affine.store %v, %z[%i] : memref<16xf32>
    }
    return
  }
}
