import type { VoxelData, MaterialState } from "./types";

export function createMockVoxelData(options: Partial<VoxelData> = {}): VoxelData {
  const nx = options.shape?.[0] ?? 3;
  const ny = options.shape?.[1] ?? 3;
  const nz = options.shape?.[2] ?? 3;

  return {
    xCoords: options.xCoords ?? new Float64Array([0, 10, 20, 30].slice(0, nx + 1)),
    yCoords: options.yCoords ?? new Float64Array([0, 10, 20, 30].slice(0, ny + 1)),
    zCoords: options.zCoords ?? new Float64Array([0, 5, 10].slice(0, nz + 1)),
    voxelMap: options.voxelMap ?? new Int32Array(nx * ny * nz).fill(0).map((_, i) => (i % 5 === 0 ? 1 : 0)),
    shape: [nx, ny, nz],
    materialMap: options.materialMap ?? new Map([[0, "air"], [1, "metal"]]),
  };
}

export function createMockFile(name: string, content: Uint8Array | string, type = "application/octet-stream"): File {
  const blob = new Blob([content as BlobPart], { type });
  const file = new File([blob], name, { type });
  
  if (!file.arrayBuffer) {
    Object.defineProperty(file, "arrayBuffer", {
      value: async function(): Promise<ArrayBuffer> {
        return new Promise((resolve) => {
          const reader = new FileReader();
          reader.onloadend = () => resolve(reader.result as ArrayBuffer);
          reader.readAsArrayBuffer(this);
        });
      },
    });
  }
  
  return file;
}
