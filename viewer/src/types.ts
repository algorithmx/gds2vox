/** Parsed voxel grid data ready for rendering. */
export interface VoxelData {
  xCoords: Float64Array;
  yCoords: Float64Array;
  zCoords: Float64Array;
  voxelMap: Int32Array;
  shape: [number, number, number];
  materialMap: Map<number, string>;
}

/** Visual state for a single material. */
export interface MaterialState {
  id: number;
  name: string;
  color: [number, number, number];
  alpha: number;
  visible: boolean;
}
