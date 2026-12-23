# WASM modules

Read from the module headers and embedded Rust panic paths. See data/functions/ for the per-function table.

| File | Bytes | Functions | Imports | Exports | Source paths | Crates |
|---|---|---|---|---|---|---|
| `bloxd_wasm_anim_bg.6dcf9ea4611d16378247.wasm` | 429,398 | 258 | 5 | 10 | 14 | 2 |
| `bloxd_wasm_models_bg.36951db0017d361d559a.wasm` | 479,877 | 290 | 5 | 22 | 39 | 3 |
| `bloxd_wasm_recorder_bg.d485df8f5d4c6ce76628.wasm` | 193,793 | 424 | 5 | 26 | 17 | 3 |
| `bloxd_wasm_replay_bg.7fe94c3dc0fb27a1229d.wasm` | 361,898 | 366 | 5 | 35 | 12 | 3 |
| `bloxd_wasm_shader_pack_bg.e5a7eadbf1b8ddceb204.wasm` | 355,276 | 276 | 10 | 30 | 19 | 3 |
| `bloxd_wasm_textures_bg.18745d4b44e351f8b357.wasm` | 228,118 | 296 | 3 | 39 | 24 | 4 |
| `bloxd_wasm_webgl1_bg.1e74776b90bd4595b26b.wasm` | 5,510,730 | 3,205 | 289 | 182 | 43 | 7 |
| `bloxd_wasm_webgl_bg.8cf5c30dcec8ae9083db.wasm` | 6,835,000 | 3,366 | 307 | 186 | 44 | 7 |
| `bloxd_wasm_webgpu_bg.c543be8a6e4ceb5ec3fb.wasm` | 6,311,978 | 3,425 | 398 | 185 | 56 | 6 |
| `bloxd_wasm_workers_bg.6aba240116b2e491598a.wasm` | 506,922 | 347 | 6 | 63 | 13 | 2 |

## bloxd_wasm_anim_bg.6dcf9ea4611d16378247.wasm

SHA-256 `6f849d9c182c0faa0be396880417f5e7c4a2bfce458771d023d8e2f35abddcd6`

**Crates:** dlmalloc 0.2.14, hashbrown 0.17.1

```text
dlmalloc-0.2.14/src/dlmalloc.rs
hashbrown-0.17.1/src/raw.rs
src/fmt.rs
src/panicking.rs
src/raw_vec/mod.rs
src/rust/library/alloc/src/str.rs
src/rust/library/alloc/src/string.rs
src/rust/library/core/src/slice/index.rs
src/rust/library/core/src/slice/mod.rs
src/rust/library/core/src/str/pattern.rs
src/slice/memchr.rs
src/str/mod.rs
src/str/pattern.rs
src/sys/sync/rwlock/no_threads.rs
```

## bloxd_wasm_models_bg.36951db0017d361d559a.wasm

SHA-256 `ce3f20827477061bd38e91919f31f69ddf5f63954c1bb5a71862be113d24ca48`

**Crates:** dlmalloc 0.2.14, draco-core 2.5.0, hashbrown 0.17.1

```text
core-2.5.0/src/ans.rs
core-2.5.0/src/attribute_octahedron_transform.rs
core-2.5.0/src/attribute_quantization_transform.rs
core-2.5.0/src/corner_table.rs
core-2.5.0/src/corner_traversal.rs
core-2.5.0/src/decoder_buffer.rs
core-2.5.0/src/edgebreaker_connectivity_decoder.rs
core-2.5.0/src/math_utils.rs
core-2.5.0/src/mesh.rs
core-2.5.0/src/mesh_attribute_corner_table.rs
core-2.5.0/src/mesh_decoder.rs
core-2.5.0/src/mesh_edgebreaker_decoder.rs
core-2.5.0/src/mesh_edgebreaker_traversal_valence_decoder.rs
core-2.5.0/src/point_cloud.rs
core-2.5.0/src/prediction_scheme.rs
core-2.5.0/src/prediction_scheme_constrained_multi_parallelogram.rs
core-2.5.0/src/prediction_scheme_delta.rs
core-2.5.0/src/prediction_scheme_geometric_normal.rs
core-2.5.0/src/prediction_scheme_normal_octahedron_canonicalized_decoding_transform.rs
core-2.5.0/src/prediction_scheme_parallelogram.rs
core-2.5.0/src/prediction_scheme_tex_coords_portable.rs
core-2.5.0/src/prediction_scheme_wrap.rs
core-2.5.0/src/rans_symbol_decoder.rs
core-2.5.0/src/sequential_generic_attribute_decoder.rs
core-2.5.0/src/sequential_integer_attribute_decoder.rs
dlmalloc-0.2.14/src/dlmalloc.rs
hashbrown-0.17.1/src/raw.rs
src/fmt.rs
src/panicking.rs
src/raw_vec/mod.rs
src/rust/library/alloc/src/collections/btree/navigate.rs
src/rust/library/alloc/src/collections/btree/node.rs
src/rust/library/alloc/src/string.rs
src/rust/library/alloc/src/sync.rs
src/rust/library/core/src/iter/adapters/step_by.rs
src/rust/library/core/src/slice/sort/stable/quicksort.rs
src/slice/sort/shared/smallsort.rs
src/sync.rs
src/sys/sync/rwlock/no_threads.rs
```

## bloxd_wasm_recorder_bg.d485df8f5d4c6ce76628.wasm

SHA-256 `9d99761186d18cc043e759de6804b6dc855cb707add0965578ad185706893632`

**Crates:** dlmalloc 0.2.14, hashbrown 0.17.1, miniz_oxide 0.9.1

```text
dlmalloc-0.2.14/src/dlmalloc.rs
hashbrown-0.17.1/src/raw.rs
miniz_oxide-0.9.1/src/deflate/buffer.rs
miniz_oxide-0.9.1/src/deflate/core.rs
miniz_oxide-0.9.1/src/deflate/stored.rs
src/fmt.rs
src/panicking.rs
src/raw_vec/mod.rs
src/rust/library/alloc/src/collections/vec_deque/mod.rs
src/rust/library/alloc/src/raw_vec/mod.rs
src/rust/library/alloc/src/string.rs
src/rust/library/alloc/src/vec/mod.rs
src/rust/library/core/src/slice/index.rs
src/rust/library/core/src/slice/sort/select.rs
src/rust/library/std/src/thread/local.rs
src/sys/sync/rwlock/no_threads.rs
src/vec/mod.rs
```

## bloxd_wasm_replay_bg.7fe94c3dc0fb27a1229d.wasm

SHA-256 `d5a85dd719e2785bcaba0f10922dd299af9daf6a6b09b2f1bb256d398ae4063b`

**Crates:** dlmalloc 0.2.14, hashbrown 0.17.1, miniz_oxide 0.9.1

```text
dlmalloc-0.2.14/src/dlmalloc.rs
hashbrown-0.17.1/src/raw.rs
miniz_oxide-0.9.1/src/inflate/core.rs
miniz_oxide-0.9.1/src/inflate/output_buffer.rs
src/fmt.rs
src/panicking.rs
src/raw_vec/mod.rs
src/rust/library/alloc/src/string.rs
src/rust/library/core/src/slice/index.rs
src/rust/library/core/src/slice/iter.rs
src/slice/sort/shared/smallsort.rs
src/sys/sync/rwlock/no_threads.rs
```

## bloxd_wasm_shader_pack_bg.e5a7eadbf1b8ddceb204.wasm

SHA-256 `80947b7b0efa3c4d5c4968979c77c82288f6c3c1804f29e66d000b365e44bb13`

**Crates:** dlmalloc 0.2.14, hashbrown 0.17.1, js-sys 0.3.106

```text
dlmalloc-0.2.14/src/dlmalloc.rs
hashbrown-0.17.1/src/raw.rs
src/fmt.rs
src/fmt/mod.rs
src/panicking.rs
src/raw_vec/mod.rs
src/rust/library/alloc/src/str.rs
src/rust/library/alloc/src/string.rs
src/rust/library/core/src/cell/once.rs
src/rust/library/core/src/slice/sort/stable/quicksort.rs
src/rust/library/core/src/str/pattern.rs
src/rust/library/std/src/sync/once.rs
src/slice/sort/shared/smallsort.rs
src/str.rs
src/str/mod.rs
src/str/pattern.rs
src/sys/sync/rwlock/no_threads.rs
src/unicode/unicode_data.rs
sys-0.3.106/src/futures/jspi.rs
```

## bloxd_wasm_textures_bg.18745d4b44e351f8b357.wasm

SHA-256 `b6a16d90710ed98f0b18fdc4649b0217140e4edf8c7ece8b5e55185a590f7024`

**Crates:** dlmalloc 0.2.14, fdeflate 0.3.7, hashbrown 0.17.1, png 0.18.1

```text
dlmalloc-0.2.14/src/dlmalloc.rs
fdeflate-0.3.7/src/compress.rs
fdeflate-0.3.7/src/decompress.rs
fdeflate-0.3.7/src/huffman.rs
hashbrown-0.17.1/src/raw.rs
png-0.18.1/src/adam7.rs
png-0.18.1/src/common.rs
png-0.18.1/src/decoder/mod.rs
png-0.18.1/src/decoder/read_decoder.rs
png-0.18.1/src/decoder/stream.rs
png-0.18.1/src/decoder/transform.rs
png-0.18.1/src/decoder/transform/palette.rs
png-0.18.1/src/decoder/unfiltering_buffer.rs
png-0.18.1/src/decoder/zlib.rs
png-0.18.1/src/text_metadata.rs
src/fmt.rs
src/panicking.rs
src/raw_vec/mod.rs
src/rust/library/alloc/src/str.rs
src/rust/library/alloc/src/string.rs
src/rust/library/core/src/iter/adapters/step_by.rs
src/rust/library/core/src/slice/index.rs
src/rust/library/core/src/slice/iter.rs
src/sys/sync/rwlock/no_threads.rs
```

## bloxd_wasm_webgl1_bg.1e74776b90bd4595b26b.wasm

SHA-256 `1d97cb9a46c78d80f3988de9e33db874bbd2f7cd537f2b9410e45296355854e4`

**Crates:** bytemuck 1.25.2, dlmalloc 0.2.14, glow 0.17.0, hashbrown 0.17.1, js-sys 0.3.106, miniz_oxide 0.9.1, once_cell 1.21.4

```text
bytemuck-1.25.2/src/internal.rs
dlmalloc-0.2.14/src/dlmalloc.rs
glow-0.17.0/src/version.rs
glow-0.17.0/src/web_sys.rs
hashbrown-0.17.1/src/raw.rs
miniz_oxide-0.9.1/src/inflate/core.rs
miniz_oxide-0.9.1/src/inflate/output_buffer.rs
once_cell-1.21.4/src/lib.rs
src/fmt.rs
src/fmt/mod.rs
src/panicking.rs
src/raw_vec/mod.rs
src/rc.rs
src/rust/library/alloc/src/collections/vec_deque/mod.rs
src/rust/library/alloc/src/raw_vec/mod.rs
src/rust/library/alloc/src/str.rs
src/rust/library/alloc/src/string.rs
src/rust/library/alloc/src/sync.rs
src/rust/library/alloc/src/vec/mod.rs
src/rust/library/core/src/cell.rs
src/rust/library/core/src/cell/once.rs
src/rust/library/core/src/char/methods.rs
src/rust/library/core/src/io/write.rs
src/rust/library/core/src/slice/index.rs
src/rust/library/core/src/slice/mod.rs
src/rust/library/core/src/slice/sort/select.rs
src/rust/library/core/src/slice/sort/stable/quicksort.rs
src/rust/library/core/src/str/pattern.rs
src/rust/library/std/src/sync/once.rs
src/rust/library/std/src/sys/sync/mutex/no_threads.rs
src/rust/library/std/src/thread/local.rs
src/slice/memchr.rs
src/slice/sort/shared/smallsort.rs
src/str/mod.rs
src/str/pattern.rs
src/sync.rs
src/sys/sync/rwlock/no_threads.rs
src/vec/mod.rs
sys-0.3.106/src/futures/jspi.rs
sys-0.3.106/src/futures/mod.rs
sys-0.3.106/src/futures/queue.rs
sys-0.3.106/src/futures/task/singlethread.rs
sys-0.3.106/src/lib.rs
```

## bloxd_wasm_webgl_bg.8cf5c30dcec8ae9083db.wasm

SHA-256 `aa9b1155bcfef1821d46a4c5ed09c54531e8ce0f35fa697681ac06e0069e9498`

**Crates:** bytemuck 1.25.2, dlmalloc 0.2.14, glow 0.17.0, hashbrown 0.17.1, js-sys 0.3.106, miniz_oxide 0.9.1, once_cell 1.21.4

```text
bytemuck-1.25.2/src/internal.rs
dlmalloc-0.2.14/src/dlmalloc.rs
glow-0.17.0/src/version.rs
glow-0.17.0/src/web_sys.rs
hashbrown-0.17.1/src/raw.rs
miniz_oxide-0.9.1/src/inflate/core.rs
miniz_oxide-0.9.1/src/inflate/output_buffer.rs
once_cell-1.21.4/src/lib.rs
src/fmt.rs
src/fmt/mod.rs
src/panicking.rs
src/raw_vec/mod.rs
src/rc.rs
src/rust/library/alloc/src/collections/vec_deque/mod.rs
src/rust/library/alloc/src/raw_vec/mod.rs
src/rust/library/alloc/src/str.rs
src/rust/library/alloc/src/string.rs
src/rust/library/alloc/src/sync.rs
src/rust/library/alloc/src/vec/mod.rs
src/rust/library/core/src/cell.rs
src/rust/library/core/src/cell/once.rs
src/rust/library/core/src/char/methods.rs
src/rust/library/core/src/io/write.rs
src/rust/library/core/src/slice/index.rs
src/rust/library/core/src/slice/mod.rs
src/rust/library/core/src/slice/sort/select.rs
src/rust/library/core/src/slice/sort/stable/quicksort.rs
src/rust/library/core/src/str/pattern.rs
src/rust/library/std/src/sync/once.rs
src/rust/library/std/src/sync/once_lock.rs
src/rust/library/std/src/sys/sync/mutex/no_threads.rs
src/rust/library/std/src/thread/local.rs
src/slice/memchr.rs
src/slice/sort/shared/smallsort.rs
src/str/mod.rs
src/str/pattern.rs
src/sync.rs
src/sys/sync/rwlock/no_threads.rs
src/vec/mod.rs
sys-0.3.106/src/futures/jspi.rs
sys-0.3.106/src/futures/mod.rs
sys-0.3.106/src/futures/queue.rs
sys-0.3.106/src/futures/task/singlethread.rs
sys-0.3.106/src/lib.rs
```

## bloxd_wasm_webgpu_bg.c543be8a6e4ceb5ec3fb.wasm

SHA-256 `215b9fce81f96f024a3e02e474d85a82191dc3d53b0a04c05587d30973d69c5e`

**Crates:** bytemuck 1.25.2, dlmalloc 0.2.14, hashbrown 0.17.1, js-sys 0.3.106, miniz_oxide 0.9.1, once_cell 1.21.4

```text
bytemuck-1.25.2/src/internal.rs
dlmalloc-0.2.14/src/dlmalloc.rs
hashbrown-0.17.1/src/raw.rs
miniz_oxide-0.9.1/src/inflate/core.rs
miniz_oxide-0.9.1/src/inflate/output_buffer.rs
once_cell-1.21.4/src/lib.rs
patches/wgpu/src/api/adapter.rs
patches/wgpu/src/api/buffer.rs
patches/wgpu/src/api/instance.rs
patches/wgpu/src/api/surface.rs
patches/wgpu/src/backend/webgpu.rs
patches/wgpu/src/backend/webgpu/webgpu_sys/gen_GpuDeviceLostReason.rs
patches/wgpu/src/backend/webgpu/webgpu_sys/gen_GpuFeatureName.rs
patches/wgpu/src/backend/webgpu/webgpu_sys/gen_GpuTextureFormat.rs
patches/wgpu/src/util/init.rs
src/fmt.rs
src/fmt/mod.rs
src/mesh_entry/build.rs
src/panicking.rs
src/raw_vec/mod.rs
src/rc.rs
src/rust/library/alloc/src/collections/vec_deque/mod.rs
src/rust/library/alloc/src/raw_vec/mod.rs
src/rust/library/alloc/src/str.rs
src/rust/library/alloc/src/string.rs
src/rust/library/alloc/src/sync.rs
src/rust/library/alloc/src/vec/mod.rs
src/rust/library/core/src/cell.rs
src/rust/library/core/src/cell/once.rs
src/rust/library/core/src/char/methods.rs
src/rust/library/core/src/future/ready.rs
src/rust/library/core/src/io/write.rs
src/rust/library/core/src/slice/index.rs
src/rust/library/core/src/slice/mod.rs
src/rust/library/core/src/slice/sort/select.rs
src/rust/library/core/src/slice/sort/stable/quicksort.rs
src/rust/library/core/src/str/pattern.rs
src/rust/library/std/src/sync/once.rs
src/rust/library/std/src/sync/once_lock.rs
src/rust/library/std/src/sys/sync/mutex/no_threads.rs
src/rust/library/std/src/sys/sync/once/no_threads.rs
src/rust/library/std/src/thread/local.rs
src/slice/memchr.rs
src/slice/sort/shared/smallsort.rs
src/str.rs
src/str/mod.rs
src/str/pattern.rs
src/sync.rs
src/sys/sync/rwlock/no_threads.rs
src/unicode/unicode_data.rs
src/vec/mod.rs
sys-0.3.106/src/futures/jspi.rs
sys-0.3.106/src/futures/mod.rs
sys-0.3.106/src/futures/queue.rs
sys-0.3.106/src/futures/task/singlethread.rs
sys-0.3.106/src/lib.rs
```

## bloxd_wasm_workers_bg.6aba240116b2e491598a.wasm

SHA-256 `216cb6ea49d65edf1573b2acb70e83ac98f4893ec6d868f83766d49b97b514bc`

**Crates:** dlmalloc 0.2.14, hashbrown 0.17.1

```text
dlmalloc-0.2.14/src/dlmalloc.rs
hashbrown-0.17.1/src/raw.rs
src/fmt.rs
src/panicking.rs
src/raw_vec/mod.rs
src/rust/library/alloc/src/raw_vec/mod.rs
src/rust/library/alloc/src/string.rs
src/rust/library/core/src/slice/index.rs
src/rust/library/core/src/slice/iter.rs
src/rust/library/std/src/thread/local.rs
src/slice/sort/shared/smallsort.rs
src/sys/sync/rwlock/no_threads.rs
src/vec/mod.rs
```
