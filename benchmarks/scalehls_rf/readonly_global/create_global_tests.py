from pathlib import Path
p=Path('/home/user/ai-toolchain-benchmark-20261208/engines/scalehls-readonly-global')
header='''module {
  memref.global "private" @table : memref<4xi32> = dense<[1, 2, 3, 4]>
'''
read='''  func.func @global_test(%arg0: memref<4xi32>, %arg1: memref<4xi32>) {
    %w = memref.get_global @table : memref<4xi32>
    affine.for %i = 0 to 4 {
      %a = affine.load %arg0[%i] : memref<4xi32>
      %b = affine.load %w[%i] : memref<4xi32>
      %c = arith.addi %a, %b : i32
      affine.store %c, %arg1[%i] : memref<4xi32>
    }
    return
  }
}
'''
write='''  func.func @global_test(%arg0: memref<4xi32>, %arg1: memref<4xi32>) {
    %w = memref.get_global @table : memref<4xi32>
    affine.for %i = 0 to 4 {
      %a = affine.load %arg0[%i] : memref<4xi32>
      affine.store %a, %w[%i] : memref<4xi32>
      %b = affine.load %w[%i] : memref<4xi32>
      affine.store %b, %arg1[%i] : memref<4xi32>
    }
    return
  }
}
'''
(p/'readonly.mlir').write_text(header+read)
(p/'mutable.mlir').write_text(header+write)
(p/'declared_constant.mlir').write_text(header.replace('"private" @','"private" constant @')+read)
