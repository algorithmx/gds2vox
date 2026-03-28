import JSZip from "jszip";
import type { VoxelData } from "./types";

interface NpyArray {
  data: Float64Array | Int32Array | Uint8Array;
  shape: number[];
  dtype: string;
}

export async function loadNpz(file: File): Promise<VoxelData> {
  const buffer = await file.arrayBuffer();
  const zip = await JSZip.loadAsync(buffer);

  const arrays = new Map<string, NpyArray>();
  
  for (const [filename, zipEntry] of Object.entries(zip.files)) {
    if (!filename.endsWith('.npy') || zipEntry.dir) continue;
    
    const arrayName = filename.slice(0, -4);
    const content = await zipEntry.async("uint8array");
    const arr = parseNpy(content);
    arrays.set(arrayName, arr);
  }

  const xCoords = getFloat64Array(arrays, "x_coords");
  const yCoords = getFloat64Array(arrays, "y_coords");
  const zCoords = getFloat64Array(arrays, "z_coords");
  const voxelMap = getInt32Array(arrays, "voxel_map");
  const ids = getInt32Array(arrays, "material_ids");
  const names = getStringArray(arrays, "material_names");

  // Build material map
  const materialMap = new Map<number, string>();
  for (let i = 0; i < ids.length; i++) {
    materialMap.set(ids[i], names[i]);
  }

  const shape: [number, number, number] = [
    xCoords.length - 1,
    yCoords.length - 1,
    zCoords.length - 1,
  ];

  return { xCoords, yCoords, zCoords, voxelMap, shape, materialMap };
}

function parseNpy(data: Uint8Array): NpyArray {
  const view = new DataView(data.buffer, data.byteOffset, data.byteLength);
  
  // Check magic: 0x93 'N' 'U' 'M' 'P' 'Y'
  if (data[0] !== 0x93 || data[1] !== 0x4E || data[2] !== 0x55 || 
      data[3] !== 0x4D || data[4] !== 0x50 || data[5] !== 0x59) {
    throw new Error("Invalid .npy magic number");
  }
  
  const major = data[6];
  const minor = data[7];
  
  let headerLen: number;
  let headerOffset: number;
  if (major === 1) {
    headerLen = view.getUint16(8, true);
    headerOffset = 10;
  } else if (major === 2) {
    headerLen = view.getUint32(8, true);
    headerOffset = 12;
  } else {
    throw new Error(`Unsupported .npy version: ${major}.${minor}`);
  }
  
  const headerBytes = data.slice(headerOffset, headerOffset + headerLen);
  const header = new TextDecoder("ascii").decode(headerBytes);
  
  // Parse header dict
  const descrMatch = header.match(/'descr':\s*'([<|]?)([^']+)'/);
  const shapeMatch = header.match(/'shape':\s*\(([^)]*)\)/);
  
  if (!descrMatch || !shapeMatch) {
    throw new Error(`Failed to parse .npy header: ${header.slice(0, 100)}`);
  }
  
  const byteOrder = descrMatch[1];
  const dtype = descrMatch[2];
  const shape = shapeMatch[1].split(",").map(s => parseInt(s.trim(), 10)).filter(n => !isNaN(n));
  
  const dataOffset = headerOffset + headerLen;
  const numElements = shape.reduce((a, b) => a * b, 1) || 1;
  
  // Parse data based on dtype
  let result: Float64Array | Int32Array | Uint8Array;
  
  if (dtype === "f8") {
    result = new Float64Array(data.buffer, data.byteOffset + dataOffset, numElements);
  } else if (dtype === "i4") {
    result = new Int32Array(data.buffer, data.byteOffset + dataOffset, numElements);
  } else if (dtype.startsWith("S")) {
    // Byte string - return as Uint8Array for manual decoding
    const itemSize = parseInt(dtype.slice(1), 10);
    result = data.slice(dataOffset, dataOffset + numElements * itemSize);
  } else {
    throw new Error(`Unsupported dtype: ${dtype}`);
  }
  
  return { data: result, shape, dtype: byteOrder + dtype };
}

function getFloat64Array(arrays: Map<string, NpyArray>, name: string): Float64Array {
  const arr = arrays.get(name);
  if (!arr) throw new Error(`Missing "${name}" in NPZ file`);
  if (!arr.dtype.endsWith("f8")) throw new Error(`Expected float64 for "${name}", got ${arr.dtype}`);
  return arr.data as Float64Array;
}

function getInt32Array(arrays: Map<string, NpyArray>, name: string): Int32Array {
  const arr = arrays.get(name);
  if (!arr) throw new Error(`Missing "${name}" in NPZ file`);
  if (!arr.dtype.endsWith("i4")) throw new Error(`Expected int32 for "${name}", got ${arr.dtype}`);
  return arr.data as Int32Array;
}

function getStringArray(arrays: Map<string, NpyArray>, name: string): string[] {
  const arr = arrays.get(name);
  if (!arr) throw new Error(`Missing "${name}" in NPZ file`);
  if (!arr.dtype.startsWith("|S") && !arr.dtype.startsWith("<S")) {
    throw new Error(`Expected bytes for "${name}", got ${arr.dtype}`);
  }
  
  const data = arr.data as Uint8Array;
  const itemSize = parseInt(arr.dtype.slice(2), 10);
  const count = arr.shape[0] || 1;
  
  const decoder = new TextDecoder("utf-8");
  const results: string[] = [];
  
  for (let i = 0; i < count; i++) {
    const start = i * itemSize;
    let end = start + itemSize;
    // Find null terminator
    for (let j = start; j < end; j++) {
      if (data[j] === 0) {
        end = j;
        break;
      }
    }
    results.push(decoder.decode(data.slice(start, end)));
  }
  
  return results;
}
