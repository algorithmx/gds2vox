/**
 * Performance Monitor for Adaptive Quality
 * 
 * Monitors frame rate and adjusts rendering quality dynamically
 * to maintain smooth performance, especially in software rendering mode.
 */

import * as THREE from "three";

export interface PerformanceMetrics {
  fps: number;
  frameTime: number;
  averageFps: number;
  isSlow: boolean;
}

export class PerformanceMonitor {
  private frameCount = 0;
  private lastTime = performance.now();
  private fpsHistory: number[] = [];
  private readonly historySize = 30;
  private slowFrameCount = 0;
  
  // Quality levels
  private currentQuality = 1.0;
  private readonly minQuality = 0.25;
  private readonly maxQuality = 1.0;
  
  // Adaptive thresholds
  private readonly targetFps = 30;
  private readonly minAcceptableFps = 15;
  
  constructor(private onQualityChange?: (quality: number) => void) {}
  
  /**
   * Call this every frame
   */
  update(): PerformanceMetrics {
    const now = performance.now();
    const delta = now - this.lastTime;
    this.lastTime = now;
    
    // Calculate instantaneous FPS
    const fps = delta > 0 ? 1000 / delta : 60;
    this.frameCount++;
    
    // Update history
    this.fpsHistory.push(fps);
    if (this.fpsHistory.length > this.historySize) {
      this.fpsHistory.shift();
    }
    
    // Calculate average
    const averageFps = this.fpsHistory.reduce((a, b) => a + b, 0) / this.fpsHistory.length;
    
    // Detect slow performance
    const isSlow = averageFps < this.targetFps;
    
    if (isSlow) {
      this.slowFrameCount++;
    } else {
      this.slowFrameCount = Math.max(0, this.slowFrameCount - 1);
    }
    
    // Adaptive quality adjustment
    this.adjustQuality(averageFps);
    
    return {
      fps,
      frameTime: delta,
      averageFps,
      isSlow
    };
  }
  
  /**
   * Adjust rendering quality based on performance
   */
  private adjustQuality(averageFps: number): void {
    // Only adjust every 30 frames
    if (this.frameCount % 30 !== 0) return;
    
    const oldQuality = this.currentQuality;
    
    if (averageFps < this.minAcceptableFps) {
      // Performance is very poor, reduce quality
      this.currentQuality = Math.max(this.minQuality, this.currentQuality * 0.8);
    } else if (averageFps > this.targetFps + 10 && this.currentQuality < this.maxQuality) {
      // Performance is good, can increase quality slightly
      this.currentQuality = Math.min(this.maxQuality, this.currentQuality * 1.05);
    }
    
    // Notify if quality changed significantly
    if (Math.abs(this.currentQuality - oldQuality) > 0.05) {
      this.onQualityChange?.(this.currentQuality);
    }
  }
  
  /**
   * Get current quality level (0.25 - 1.0)
   */
  getQuality(): number {
    return this.currentQuality;
  }
  
  /**
   * Force set quality level
   */
  setQuality(quality: number): void {
    this.currentQuality = Math.max(this.minQuality, Math.min(this.maxQuality, quality));
    this.onQualityChange?.(this.currentQuality);
  }
  
  /**
   * Reset to maximum quality
   */
  reset(): void {
    this.currentQuality = this.maxQuality;
    this.fpsHistory = [];
    this.slowFrameCount = 0;
    this.onQualityChange?.(this.currentQuality);
  }
  
  /**
   * Check if performance is consistently poor
   */
  isPerformancePoor(): boolean {
    return this.slowFrameCount > 60; // ~1 second of poor performance
  }
}

/**
 * Optimize scene for software rendering
 */
export function optimizeForSoftwareRendering(scene: THREE.Scene): void {
  // Reduce shadow quality
  scene.traverse((obj: THREE.Object3D) => {
    if (obj instanceof THREE.Light) {
      obj.castShadow = false;
    }
    if (obj instanceof THREE.Mesh) {
      // Simplify materials
      if (obj.material) {
        const mat = obj.material as THREE.Material;
        // Disable expensive features
        if ('flatShading' in mat) {
          (mat as THREE.MeshStandardMaterial).flatShading = true;
        }
      }
    }
  });
}

/**
 * Get simplified geometry for low quality mode
 */
export function getSimplifiedGeometry(
  originalGeometry: THREE.BufferGeometry,
  quality: number
): THREE.BufferGeometry {
  if (quality >= 0.9) return originalGeometry;
  
  // For very low quality, use bounding box representation
  if (quality < 0.5) {
    originalGeometry.computeBoundingBox();
    const box = originalGeometry.boundingBox!;
    const size = new THREE.Vector3();
    box.getSize(size);
    
    // Create simple box geometry
    const geometry = new THREE.BoxGeometry(size.x, size.y, size.z);
    geometry.translate(
      (box.min.x + box.max.x) / 2,
      (box.min.y + box.max.y) / 2,
      (box.min.z + box.max.z) / 2
    );
    return geometry;
  }
  
  return originalGeometry;
}
