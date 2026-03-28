import * as THREE from "three";
import type { VoxelData, MaterialState } from "./types";

export function buildVoxelMesh(
  data: VoxelData,
  materials: Map<number, MaterialState>,
  xScale = 1,
  yScale = 1,
  zScale = 20,
): { mesh: THREE.InstancedMesh; count: number } {
  const [nx, ny, nz] = data.shape;
  const { xCoords, yCoords, zCoords, voxelMap } = data;

  // Collect visible voxels
  const visibleVoxels: Array<{ i: number; j: number; k: number; mid: number }> = [];

  // Voxel map uses Fortran order (column-major): index = i + j*nx + k*nx*ny
  for (let k = 0; k < nz; k++) {
    for (let j = 0; j < ny; j++) {
      for (let i = 0; i < nx; i++) {
        const mid = voxelMap[i + j * nx + k * nx * ny];
        if (mid === 0) continue;
        const state = materials.get(mid);
        if (state?.visible) {
          visibleVoxels.push({ i, j, k, mid });
        }
      }
    }
  }

  const count = visibleVoxels.length;
  
  // Debug: log first few voxels
  if (count > 0) {
    console.log(`Building mesh with ${count} voxels, scales: X=${xScale} Y=${yScale} Z=${zScale}`);
    // Log materials
    console.log('Materials:', Array.from(materials.entries()).map(([id, s]) => 
      `${id}:${s.name}=rgb(${s.color.map(c => Math.round(c*255)).join(',')})`
    ));
  }

  if (count === 0) {
    return {
      mesh: new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial(), 0),
      count: 0,
    };
  }

  // Create a group to hold all voxel meshes
  const group = new THREE.Group();
  
  // Use simple BoxGeometry for each voxel
  const geometry = new THREE.BoxGeometry(1, 1, 1);

  for (let idx = 0; idx < visibleVoxels.length; idx++) {
    const { i, j, k, mid } = visibleVoxels[idx];
    const state = materials.get(mid);
    if (!state) {
      console.warn(`Material ${mid} not found in materials map`);
      continue;
    }

    // Apply scales to position and size
    const cx = ((xCoords[i] + xCoords[i + 1]) / 2) * xScale;
    const cy = ((yCoords[j] + yCoords[j + 1]) / 2) * yScale;
    const cz = ((zCoords[k] + zCoords[k + 1]) / 2) * zScale;
    const sx = (xCoords[i + 1] - xCoords[i]) * xScale;
    const sy = (yCoords[j + 1] - yCoords[j]) * yScale;
    const sz = (zCoords[k + 1] - zCoords[k]) * zScale;

    // Create individual mesh for each voxel (simpler, but slower for many voxels)
    const material = new THREE.MeshBasicMaterial({
      color: new THREE.Color(state.color[0], state.color[1], state.color[2])
    });
    const voxel = new THREE.Mesh(geometry, material);
    voxel.position.set(cx, cy, cz);
    voxel.scale.set(sx, sy, sz);
    
    group.add(voxel);
    
    // Debug first voxel
    if (idx === 0) {
      console.log('First voxel mesh:', {
        color: material.color.getHexString(),
        position: [cx.toFixed(2), cy.toFixed(2), cz.toFixed(2)],
        scale: [sx.toFixed(3), sy.toFixed(3), sz.toFixed(3)]
      });
    }
  }

  // Return a fake InstancedMesh-like object for compatibility
  const mesh = group as unknown as THREE.InstancedMesh;
  mesh.count = count;

  return { mesh, count };
}

export function computeBounds(data: VoxelData): THREE.Box3 {
  return new THREE.Box3(
    new THREE.Vector3(data.xCoords[0], data.yCoords[0], data.zCoords[0]),
    new THREE.Vector3(
      data.xCoords[data.xCoords.length - 1],
      data.yCoords[data.yCoords.length - 1],
      data.zCoords[data.zCoords.length - 1],
    ),
  );
}

/**
 * Compute tight bounds around only the filled voxels (ignoring empty space)
 * @param xScale - Scale factor for X axis
 * @param yScale - Scale factor for Y axis
 * @param zScale - Scale factor for Z axis
 */
export function computeFilledBounds(
  data: VoxelData, 
  xScale = 1, 
  yScale = 1, 
  zScale = 20
): THREE.Box3 {
  const [nx, ny, nz] = data.shape;
  const { xCoords, yCoords, zCoords, voxelMap } = data;
  
  let minX = Infinity, minY = Infinity, minZ = Infinity;
  let maxX = -Infinity, maxY = -Infinity, maxZ = -Infinity;
  let hasVoxels = false;
  
  for (let k = 0; k < nz; k++) {
    for (let j = 0; j < ny; j++) {
      for (let i = 0; i < nx; i++) {
        const mid = voxelMap[i + j * nx + k * nx * ny];
        if (mid !== 0) {
          hasVoxels = true;
          const x0 = xCoords[i] * xScale, x1 = xCoords[i + 1] * xScale;
          const y0 = yCoords[j] * yScale, y1 = yCoords[j + 1] * yScale;
          const z0 = zCoords[k] * zScale, z1 = zCoords[k + 1] * zScale;
          
          minX = Math.min(minX, x0);
          minY = Math.min(minY, y0);
          minZ = Math.min(minZ, z0);
          maxX = Math.max(maxX, x1);
          maxY = Math.max(maxY, y1);
          maxZ = Math.max(maxZ, z1);
        }
      }
    }
  }
  
  if (!hasVoxels) {
    return new THREE.Box3(
      new THREE.Vector3(xCoords[0], yCoords[0], zCoords[0]),
      new THREE.Vector3(xCoords[xCoords.length - 1], yCoords[yCoords.length - 1], zCoords[zCoords.length - 1])
    );
  }
  
  return new THREE.Box3(
    new THREE.Vector3(minX, minY, minZ),
    new THREE.Vector3(maxX, maxY, maxZ)
  );
}

/**
 * Compute bounds ignoring the largest block (by XY area) - typically the substrate
 * This is useful for focusing on the circuit structure rather than the large substrate
 * @param xScale - Scale factor for X axis
 * @param yScale - Scale factor for Y axis
 * @param zScale - Scale factor for Z axis
 * @returns Box3 around the remaining voxels, or null if only one material
 */
export function computeBoundsExcludingLargest(
  data: VoxelData, 
  xScale = 1, 
  yScale = 1, 
  zScale = 20
): THREE.Box3 | null {
  const [nx, ny, nz] = data.shape;
  const { xCoords, yCoords, zCoords, voxelMap, materialMap } = data;
  
  // Calculate XY area for each material (using original unscaled coordinates)
  const materialAreas = new Map<number, number>();
  
  for (let k = 0; k < nz; k++) {
    for (let j = 0; j < ny; j++) {
      for (let i = 0; i < nx; i++) {
        const mid = voxelMap[i + j * nx + k * nx * ny];
        if (mid !== 0) {
          const sx = xCoords[i + 1] - xCoords[i];
          const sy = yCoords[j + 1] - yCoords[j];
          const area = sx * sy;
          materialAreas.set(mid, (materialAreas.get(mid) || 0) + area);
        }
      }
    }
  }
  
  if (materialAreas.size <= 1) {
    return null; // Only one material, can't exclude
  }
  
  // Find material with largest XY area
  let largestMaterial = 0;
  let maxArea = 0;
  for (const [mid, area] of materialAreas) {
    if (area > maxArea) {
      maxArea = area;
      largestMaterial = mid;
    }
  }
  
  console.log(`Excluding material ${largestMaterial} (area: ${maxArea.toFixed(2)} μm², name: ${materialMap.get(largestMaterial) || 'unknown'})`);
  
  // Compute bounds excluding the largest material (with scale applied)
  let minX = Infinity, minY = Infinity, minZ = Infinity;
  let maxX = -Infinity, maxY = -Infinity, maxZ = -Infinity;
  let hasRemainingVoxels = false;
  
  for (let k = 0; k < nz; k++) {
    for (let j = 0; j < ny; j++) {
      for (let i = 0; i < nx; i++) {
        const mid = voxelMap[i + j * nx + k * nx * ny];
        // Skip air (0) and the largest material
        if (mid !== 0 && mid !== largestMaterial) {
          hasRemainingVoxels = true;
          const x0 = xCoords[i] * xScale, x1 = xCoords[i + 1] * xScale;
          const y0 = yCoords[j] * yScale, y1 = yCoords[j + 1] * yScale;
          const z0 = zCoords[k] * zScale, z1 = zCoords[k + 1] * zScale;
          
          minX = Math.min(minX, x0);
          minY = Math.min(minY, y0);
          minZ = Math.min(minZ, z0);
          maxX = Math.max(maxX, x1);
          maxY = Math.max(maxY, y1);
          maxZ = Math.max(maxZ, z1);
        }
      }
    }
  }
  
  if (!hasRemainingVoxels) {
    return null; // All voxels were in the largest material
  }
  
  return new THREE.Box3(
    new THREE.Vector3(minX, minY, minZ),
    new THREE.Vector3(maxX, maxY, maxZ)
  );
}
