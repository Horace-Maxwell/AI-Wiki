const TILE = 4;
const SHADER = `
@group(0) @binding(0) var<storage, read> a: array<f32>;
@group(0) @binding(1) var<storage, read> b: array<f32>;
@group(0) @binding(2) var<storage, read_write> c: array<f32>;
@group(0) @binding(3) var<uniform> dims: vec4<u32>;
var<workgroup> ta: array<array<f32, 4>, 4>;
var<workgroup> tb: array<array<f32, 4>, 4>;
@compute @workgroup_size(4, 4)
fn main(@builtin(workgroup_id) group: vec3<u32>,
        @builtin(local_invocation_id) local: vec3<u32>) {
  let row = group.y * 4u + local.y;
  let col = group.x * 4u + local.x;
  var total = 0.0;
  for (var start = 0u; start < dims.z; start += 4u) {
    ta[local.y][local.x] = 0.0;
    tb[local.y][local.x] = 0.0;
    if (row < dims.x && start + local.x < dims.z) {
      ta[local.y][local.x] = a[row * dims.z + start + local.x];
    }
    if (start + local.y < dims.z && col < dims.y) {
      tb[local.y][local.x] = b[(start + local.y) * dims.y + col];
    }
    workgroupBarrier();
    for (var k = 0u; k < 4u; k += 1u) {
      total += ta[local.y][k] * tb[k][local.x];
    }
    workgroupBarrier();
  }
  if (row < dims.x && col < dims.y) { c[row * dims.y + col] = total; }
}`;

function inputs(a, b) {
  for (const matrix of [a,b]) {
    if (!Array.isArray(matrix) || matrix.length < 1 || matrix.length > 32 ||
        !Array.isArray(matrix[0]) || matrix[0].length < 1 || matrix[0].length > 32) {
      throw new Error('Use nonempty matrices with at most 32 rows and columns.');
    }
    const width = matrix[0].length;
    for (let i=0; i<matrix.length; i++) {
      const row=matrix[i];
      if (!Array.isArray(row) || row.length !== width) throw new Error('Use dense rectangular matrices.');
      for(let j=0;j<width;j++) {
        if (!Number.isInteger(row[j]) || Math.abs(row[j]) > 8) {
          throw new Error('Use dense matrices of integers in [-8,8].');
        }
      }
    }
  }
  if (a[0].length !== b.length) throw new Error('Inner dimensions must match.');
  return {m:a.length, k:b.length, n:b[0].length};
}

export function multiplyCPU(a,b) {
  const {m,k,n} = inputs(a,b);
  return Array.from({length:m}, (_,i) => Array.from({length:n}, (_,j) => {
    let total=0;
    for(let h=0;h<k;h++) total+=a[i][h]*b[h][j];
    return total;
  }));
}

export async function multiplyGPU(a,b) {
  const {m,k,n} = inputs(a,b);
  const av=new Float32Array(a.flat()), bv=new Float32Array(b.flat());
  if (!globalThis.navigator?.gpu) throw new Error('WebGPU is unavailable.');
  const adapter = await navigator.gpu.requestAdapter();
  if (!adapter) throw new Error('No WebGPU adapter is available.');
  const device = await adapter.requestDevice();
  const buffers=[];
  let scope=true;
  device.pushErrorScope('validation');
  try {
    const make = (size,usage) => {
      const buffer=device.createBuffer({size,usage});buffers.push(buffer);return buffer;
    };
    const ab=make(m*k*4,GPUBufferUsage.STORAGE|GPUBufferUsage.COPY_DST);
    const bb=make(k*n*4,GPUBufferUsage.STORAGE|GPUBufferUsage.COPY_DST);
    const cb=make(m*n*4,GPUBufferUsage.STORAGE|GPUBufferUsage.COPY_SRC);
    const db=make(16,GPUBufferUsage.UNIFORM|GPUBufferUsage.COPY_DST);
    const read=make(m*n*4,GPUBufferUsage.COPY_DST|GPUBufferUsage.MAP_READ);
    device.queue.writeBuffer(ab,0,av);
    device.queue.writeBuffer(bb,0,bv);
    device.queue.writeBuffer(db,0,new Uint32Array([m,n,k,0]));
    const module=device.createShaderModule({code:SHADER});
    const pipeline=await device.createComputePipelineAsync({layout:'auto',compute:{module,entryPoint:'main'}});
    const group=device.createBindGroup({layout:pipeline.getBindGroupLayout(0),entries:
      [ab,bb,cb,db].map((buffer,binding)=>({binding,resource:{buffer}}))});
    const encoder=device.createCommandEncoder();
    const pass=encoder.beginComputePass();pass.setPipeline(pipeline);pass.setBindGroup(0,group);
    pass.dispatchWorkgroups(Math.ceil(n/TILE),Math.ceil(m/TILE));pass.end();
    encoder.copyBufferToBuffer(cb,0,read,0,m*n*4);device.queue.submit([encoder.finish()]);
    await read.mapAsync(GPUMapMode.READ);
    const values=new Float32Array(read.getMappedRange()).slice();read.unmap();
    const error=await device.popErrorScope();scope=false;
    if(error) throw new Error(error.message);
    return {matrix:Array.from({length:m},(_,i)=>Array.from(values.slice(i*n,(i+1)*n))),
      workgroups:[Math.ceil(n/TILE),Math.ceil(m/TILE)],invocationsPerGroup:TILE*TILE};
  } finally {
    if(scope) await device.popErrorScope().catch(()=>{});
    for(const buffer of buffers) buffer.destroy();
    device.destroy();
  }
}
