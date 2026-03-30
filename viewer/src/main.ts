import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { loadNpz } from "./npzLoader";
import { buildMaterialStates } from "./materials";
import { 
  buildVoxelMesh, 
  computeFilledBounds, 
  computeBoundsExcludingLargest 
} from "./voxelMesh";
import { detectWebGL, getRendererConfig, formatWebGLInfo } from "./webglDetector";
import { PerformanceMonitor, optimizeForSoftwareRendering } from "./performanceMonitor";
import type { VoxelData } from "./types";

// Global state
let scene: THREE.Scene;
let camera: THREE.PerspectiveCamera;
let renderer: THREE.WebGLRenderer | null = null;
let controls: OrbitControls;
let voxelGroup: THREE.Group | null = null;
let currentData: VoxelData | null = null;
let currentMaterials: Map<number, { id: number; name: string; color: [number, number, number]; alpha: number; visible: boolean }> | null = null;
let perfMonitor: PerformanceMonitor;
let isSoftwareRendering = false;
// Scale factors for each axis (range [0.2, 5], default 1.0)
let xScale = 1;
let yScale = 1;
let zScale = 1;

// Log scale mapping: slider 0-100 → scale [0.2, 5]
// 0 → 0.2, 50 → 1.0, 100 → 5
const SCALE_MIN = 0.2;
const SCALE_MAX = 5.0;
const LOG_MIN = Math.log10(SCALE_MIN);  // -0.699
const LOG_MAX = Math.log10(SCALE_MAX);  // 0.699

function sliderToScale(sliderValue: number): number {
  // Map 0-100 to log scale between [SCALE_MIN, SCALE_MAX]
  const t = sliderValue / 100;
  const logScale = LOG_MIN + t * (LOG_MAX - LOG_MIN);
  return Math.pow(10, logScale);
}

// DOM elements
const dropZone = document.getElementById("drop-zone")!;
const fileInput = document.getElementById("file-input") as HTMLInputElement;
const loading = document.getElementById("loading")!;
const error = document.getElementById("error")!;
const stats = document.getElementById("stats")!;
const legend = document.getElementById("legend")!;
const resetViewBtn = document.getElementById("reset-view")!;
const scaleControls = document.getElementById("scale-controls")!;
const xscaleSlider = document.getElementById("xscale-slider") as HTMLInputElement;
const xscaleValue = document.getElementById("xscale-value")!;
const yscaleSlider = document.getElementById("yscale-slider") as HTMLInputElement;
const yscaleValue = document.getElementById("yscale-value")!;
const zscaleSlider = document.getElementById("zscale-slider") as HTMLInputElement;
const zscaleValue = document.getElementById("zscale-value")!;

// WebGL detection result
let webglInfo = detectWebGL();

/**
 * Show WebGL error with detailed troubleshooting
 */
function showWebGLError(): void {
  const isWsl = webglInfo.isWsl;
  
  dropZone.innerHTML = `
    <div class="message" style="color: #f88; max-width: 800px; padding: 20px;">
      <h1>⚠️ WebGL Not Available</h1>
      <p style="margin: 20px 0;">Your browser cannot access WebGL.</p>
      
      <div style="background: #1a1a2e; padding: 20px; border-radius: 8px; margin: 20px 0; text-align: left;">
        <h3 style="color: #88f; margin-top: 0;">Diagnostic Information</h3>
        <pre style="color: #ccc; font-size: 0.85rem; overflow-x: auto; white-space: pre-wrap; word-break: break-word;">${formatWebGLInfo(webglInfo)}</pre>
      </div>
      
      <div style="background: #2a1a1a; padding: 20px; border-radius: 8px; margin: 20px 0; text-align: left;">
        <h3 style="color: #f88; margin-top: 0;">How to Fix</h3>
        
        ${isWsl ? `
        <h4 style="color: #ff8;">For WSL Users:</h4>
        <p>Close Chrome and restart with one of these commands:</p>
        <code style="background:#111;padding:10px;border-radius:4px;display:block;margin:10px 0;white-space:pre-wrap;word-break:break-all;font-size:0.8rem;">
# Option 1: Use SwiftShader (Recommended)
google-chrome --use-gl=swiftshader http://localhost:5173

# Option 2: Chrome 135+ requires explicit opt-in
google-chrome --enable-unsafe-swiftshader http://localhost:5173

# Option 3: If GPU shows SOFTWARE ONLY
google-chrome --ignore-gpu-blocklist http://localhost:5173

# Option 4: Full fallback
google-chrome --no-sandbox --use-gl=swiftshader http://localhost:5173</code>
        ` : `
        <h4 style="color: #ff8;">For Regular Users:</h4>
        <p>Try enabling hardware acceleration:</p>
        <ol style="color: #ccc; margin: 10px 0;">
          <li>Go to <code>chrome://settings/</code></li>
          <li>Search for "hardware acceleration"</li>
          <li>Enable "Use hardware acceleration when available"</li>
          <li>Restart Chrome</li>
        </ol>
        `}
        
        <h4 style="color: #ff8; margin-top: 20px;">Alternative Browsers:</h4>
        <ul style="color: #ccc;">
          <li><b>Firefox:</b> Often works better in WSL</li>
          <li><b>Edge:</b> May have better GPU support</li>
        </ul>
      </div>
      
      <button onclick="location.reload()" style="background: #4488ff; color: white; border: none; padding: 12px 24px; border-radius: 6px; cursor: pointer; font-size: 1rem; margin-top: 20px;">
        🔄 Retry After Applying Fix
      </button>
    </div>
  `;
}

/**
 * Try multiple approaches to create WebGL renderer
 */
function createRenderer(): THREE.WebGLRenderer | null {
  // First attempt: Use detected optimal config
  try {
    const config = getRendererConfig(webglInfo);
    const renderer = new THREE.WebGLRenderer({
      antialias: config.antialias,
      powerPreference: config.powerPreference,
      failIfMajorPerformanceCaveat: config.failIfMajorPerformanceCaveat,
      preserveDrawingBuffer: config.preserveDrawingBuffer
    });
    isSoftwareRendering = webglInfo.software;
    return renderer;
  } catch (e) {
    console.warn('First renderer attempt failed:', e);
  }

  // Second attempt: Minimal config
  try {
    const renderer = new THREE.WebGLRenderer({
      antialias: false,
      powerPreference: 'low-power',
      failIfMajorPerformanceCaveat: false
    });
    isSoftwareRendering = true;
    return renderer;
  } catch (e) {
    console.warn('Second renderer attempt failed:', e);
  }

  // Third attempt: Absolute minimum
  try {
    const renderer = new THREE.WebGLRenderer();
    isSoftwareRendering = true;
    return renderer;
  } catch (e) {
    console.warn('Third renderer attempt failed:', e);
  }

  // All attempts failed
  return null;
}

/**
 * Initialize 3D scene with comprehensive error handling
 */
function initScene(): boolean {
  // Re-detect WebGL (in case user fixed it)
  webglInfo = detectWebGL();
  
  if (!webglInfo.available) {
    showWebGLError();
    return false;
  }

  const viewport = document.getElementById("viewport")!;
  
  scene = new THREE.Scene();
  scene.background = new THREE.Color(0x0a0a1a);

  camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.01, 100000);
  camera.position.set(50, 50, 50);

  // Create renderer with fallback attempts
  renderer = createRenderer();
  
  if (!renderer) {
    webglInfo.available = false;
    webglInfo.error = 'All WebGL renderer creation attempts failed';
    showWebGLError();
    return false;
  }

  // Configure renderer
  const config = getRendererConfig(webglInfo);
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.setPixelRatio(config.pixelRatio);
  
  // Disable shadows for software rendering
  if (isSoftwareRendering) {
    renderer.shadowMap.enabled = false;
  }
  
  viewport.appendChild(renderer.domElement);

  // Setup controls
  controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.1;
  
  // Reduce damping for software rendering
  if (isSoftwareRendering) {
    controls.dampingFactor = 0.05;
  }

  // Setup lights (simpler for software rendering)
  setupLights();

  // Setup performance monitor
  perfMonitor = new PerformanceMonitor((quality) => {
    console.log(`Quality adjusted to: ${(quality * 100).toFixed(0)}%`);
    if (quality < 0.5 && voxelGroup) {
      optimizeForSoftwareRendering(scene);
    }
  });

  // Resize handler
  window.addEventListener("resize", () => {
    if (!renderer) return;
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
  });

  // Animation loop with performance monitoring
  let frameCount = 0;
  function animate() {
    requestAnimationFrame(animate);
    
    if (!renderer) return;
    
    // Monitor performance every frame
    const metrics = perfMonitor.update();
    
    // Log performance issues occasionally
    if (metrics.isSlow && frameCount % 60 === 0) {
      console.warn(`Low performance detected: ${metrics.averageFps.toFixed(1)} FPS`);
    }
    
    controls.update();
    renderer.render(scene, camera);
    frameCount++;
  }
  animate();

  // Show software rendering warning
  if (isSoftwareRendering) {
    console.warn('Running in software rendering mode. Performance will be reduced.');
    showSoftwareWarning();
  }

  return true;
}

/**
 * Show software rendering warning
 */
function showSoftwareWarning(): void {
  const warning = document.createElement('div');
  warning.style.cssText = `
    position: fixed;
    bottom: 20px;
    right: 20px;
    background: rgba(255, 165, 0, 0.9);
    color: #000;
    padding: 12px 16px;
    border-radius: 8px;
    font-size: 0.85rem;
    max-width: 400px;
    z-index: 10000;
    box-shadow: 0 4px 12px rgba(0,0,0,0.3);
  `;
  warning.innerHTML = `
    <b>⚠️ Software Rendering</b><br>
    WebGL is using CPU (SwiftShader).<br>
    For better performance:${webglInfo.isWsl ? '<br>Close Chrome and run:<br><code style="background:rgba(0,0,0,0.2);padding:2px 4px;border-radius:3px;">google-chrome --use-gl=swiftshader</code>' : '<br>Enable hardware acceleration in Chrome settings.'}
    <button onclick="this.parentElement.remove()" style="margin-top:8px;background:#fff;border:none;padding:4px 12px;border-radius:4px;cursor:pointer;">Dismiss</button>
  `;
  document.body.appendChild(warning);
  
  // Auto-hide after 10 seconds
  setTimeout(() => {
    warning.style.opacity = '0';
    warning.style.transition = 'opacity 0.5s';
    setTimeout(() => warning.remove(), 500);
  }, 10000);
}

/**
 * Setup scene lights (optimized for rendering mode)
 */
function setupLights(): void {
  // Bright ambient light to ensure colors are visible
  scene.add(new THREE.AmbientLight(0xffffff, 0.8));
  
  // Multiple directional lights from different angles
  const dir1 = new THREE.DirectionalLight(0xffffff, 1.0);
  dir1.position.set(1, 1, 1);
  scene.add(dir1);
  
  const dir2 = new THREE.DirectionalLight(0xffffff, 0.6);
  dir2.position.set(-1, 0.5, -1);
  scene.add(dir2);
  
  // Only enable shadows for hardware rendering
  if (!isSoftwareRendering) {
    dir1.castShadow = true;
    dir1.shadow.mapSize.width = 1024;
    dir1.shadow.mapSize.height = 1024;
  }
  
  // Hemisphere light for fill
  scene.add(new THREE.HemisphereLight(0xffffff, 0x666666, 0.5));
}

// Handle file load
async function handleFile(file: File) {
  loading.classList.add("show");
  error.classList.remove("show");

  try {
    currentData = await loadNpz(file);
    
    // Clear previous
    if (voxelGroup) {
      scene.remove(voxelGroup);
      voxelGroup.traverse((obj) => {
        if (obj instanceof THREE.Mesh) {
          obj.geometry.dispose();
          if (Array.isArray(obj.material)) {
            obj.material.forEach((m) => m.dispose());
          } else {
            obj.material.dispose();
          }
        }
      });
    }
    voxelGroup = new THREE.Group();

    // Build materials and mesh
    currentMaterials = buildMaterialStates(currentData.materialMap);
    const { mesh, count } = buildVoxelMesh(currentData, currentMaterials, xScale, yScale, zScale);
    console.log(`Loaded ${count} voxels with scales X=${xScale} Y=${yScale} Z=${zScale}`);
    voxelGroup.add(mesh);
    scene.add(voxelGroup);

    // Optimize for software rendering if needed
    if (isSoftwareRendering) {
      optimizeForSoftwareRendering(scene);
    }

    // Add helpers
    addHelpers(currentData);

    // Frame camera
    frameCamera(currentData);

    // Update UI
    updateStats(currentData);
    updateLegend(currentMaterials);

    // Hide drop zone, show other UI
    dropZone.classList.add("hidden");
    stats.classList.add("show");
    legend.classList.add("show");
    resetViewBtn.classList.add("show");
    scaleControls.classList.add("show");

  } catch (err) {
    console.error("File load error:", err);
    let msg = err instanceof Error ? err.message : "Failed to load file";
    
    // Provide helpful message for format errors
    if (msg.includes("material_ids") || msg.includes("material_names") || 
        msg.includes("Unsupported dtype") || msg.includes("Python objects")) {
      msg = "File uses old NPZ format. Regenerate with: python -c \"from gds_voxelizer import VoxelGrid; vg=VoxelGrid.load('file.npz'); vg.save('file.npz')\"";
    }
    
    error.textContent = msg;
    error.classList.add("show");
    setTimeout(() => error.classList.remove("show"), 5000);
  } finally {
    loading.classList.remove("show");
  }
}

// Add visual helpers
function addHelpers(data: VoxelData): void {
  // Use tight bounds around filled voxels (with all scales applied)
  const bounds = computeFilledBounds(data, xScale, yScale, zScale);
  
  // Bounding box around actual filled voxels
  scene.add(new THREE.Box3Helper(bounds, 0x8888ff));

  // Grid on XY plane at the bottom of filled voxels
  const sizeXY = Math.max(bounds.max.x - bounds.min.x, bounds.max.y - bounds.min.y);
  const grid = new THREE.GridHelper(sizeXY * 1.2, 20, 0x444466, 0x333355);
  grid.rotation.x = Math.PI / 2;
  grid.position.set(
    (bounds.min.x + bounds.max.x) / 2,
    (bounds.min.y + bounds.max.y) / 2,
    bounds.min.z
  );
  scene.add(grid);
  
  // Add axes helper at the corner of the bounds
  const axesSize = sizeXY * 0.1;
  const axesHelper = new THREE.AxesHelper(axesSize);
  axesHelper.position.set(bounds.min.x, bounds.min.y, bounds.min.z);
  scene.add(axesHelper);
}

// Frame camera to fit data
function frameCamera(data: VoxelData): void {
  // Try to use bounds excluding the largest block (typically substrate)
  let bounds = computeBoundsExcludingLargest(data, xScale, yScale, zScale);
  let excludedLargest = true;
  
  // If that fails (e.g., only one material), fall back to filled bounds
  if (!bounds) {
    bounds = computeFilledBounds(data, xScale, yScale, zScale);
    excludedLargest = false;
  }
  
  const center = new THREE.Vector3();
  bounds.getCenter(center);
  const size = bounds.getSize(new THREE.Vector3());
  
  // Calculate diagonal for better framing
  const diagonal = Math.sqrt(size.x * size.x + size.y * size.y + size.z * size.z);
  
  console.log('Camera framing:', {
    excludedLargest,
    bounds: {
      min: [bounds.min.x.toFixed(2), bounds.min.y.toFixed(2), bounds.min.z.toFixed(2)],
      max: [bounds.max.x.toFixed(2), bounds.max.y.toFixed(2), bounds.max.z.toFixed(2)]
    },
    center: [center.x.toFixed(2), center.y.toFixed(2), center.z.toFixed(2)],
    size: [size.x.toFixed(2), size.y.toFixed(2), size.z.toFixed(2)],
    diagonal: diagonal.toFixed(2),
    scales: { x: xScale, y: yScale, z: zScale }
  });
  
  // FIXED: Use XY plane size for camera distance, NOT including Z scale
  // This prevents camera from moving when Z scale changes
  const xyDiagonal = Math.sqrt(size.x * size.x + size.y * size.y);
  const dist = xyDiagonal * 1.5;
  
  // Position: from top-right-front looking at center
  // Z position is based on XY distance, not Z scale
  camera.position.set(
    center.x + dist * 0.6,  // X offset
    center.y + dist * 0.6,  // Y offset  
    center.z + dist * 0.5   // Z offset (relative to center, not scaled)
  );
  
  camera.lookAt(center);
  
  // Set near/far planes based on XY size (fixed)
  camera.near = xyDiagonal * 0.01;
  camera.far = xyDiagonal * 10 + Math.abs(center.z) * 2;  // Account for Z position
  camera.updateProjectionMatrix();

  controls.target.copy(center);
  controls.update();
  
  console.log('Camera positioned at:', [
    camera.position.x.toFixed(2),
    camera.position.y.toFixed(2),
    camera.position.z.toFixed(2)
  ], 'distance:', dist.toFixed(2));
}

// Update stats display
function updateStats(data: VoxelData): void {
  const [nx, ny, nz] = data.shape;
  const total = nx * ny * nz;
  const filled = data.voxelMap.filter((v: number) => v !== 0).length;
  const pct = ((filled / total) * 100).toFixed(1);

  // Add performance info
  const perfInfo = isSoftwareRendering ? 
    '<span style="color:#fa0;">(Software Rendering)</span>' : '';

  stats.innerHTML = `
    <b>${nx}×${ny}×${nz}</b> = ${total.toLocaleString()} voxels
    · Filled: ${filled.toLocaleString()} (${pct}%)
    · X:[${data.xCoords[0].toFixed(1)}, ${data.xCoords[data.xCoords.length - 1].toFixed(1)}]
    · Y:[${data.yCoords[0].toFixed(1)}, ${data.yCoords[data.yCoords.length - 1].toFixed(1)}]
    · Z:[${data.zCoords[0].toFixed(1)}, ${data.zCoords[data.zCoords.length - 1].toFixed(1)}] μm
    ${perfInfo}
  `;
}

// Update legend
function updateLegend(materials: Map<number, { id: number; name: string; color: [number, number, number]; alpha: number; visible: boolean }>): void {
  const content = document.getElementById("legend-content")!;
  content.innerHTML = "";

  for (const [id, state] of materials) {
    const item = document.createElement("div");
    item.className = "legend-item";

    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.checked = state.visible;
    checkbox.addEventListener("change", () => {
      state.visible = checkbox.checked;
      if (currentData && currentMaterials) {
        // Rebuild mesh with new visibility
        const { mesh } = buildVoxelMesh(currentData, currentMaterials, zScale);
        if (voxelGroup) {
          voxelGroup.clear();
          voxelGroup.add(mesh);
        }
      }
    });

    const color = document.createElement("div");
    color.className = "legend-color";
    color.style.backgroundColor = `rgba(${state.color[0] * 255}, ${state.color[1] * 255}, ${state.color[2] * 255}, ${state.alpha})`;

    const name = document.createElement("span");
    name.className = "legend-name";
    name.textContent = state.name;

    item.appendChild(checkbox);
    item.appendChild(color);
    item.appendChild(name);
    content.appendChild(item);
  }
}

// Setup drag and drop - CRITICAL: prevent browser default behavior
function setupDragAndDrop(): void {
  // This function MUST prevent default on all drag events to stop browser from downloading

  const prevent = (e: Event) => {
    e.preventDefault();
    e.stopPropagation();
  };

  // Attach to drop zone specifically
  dropZone.addEventListener("dragenter", (e) => {
    prevent(e);
    dropZone.classList.add("drag-over");
  });

  dropZone.addEventListener("dragover", (e) => {
    prevent(e);
    // Required: set dropEffect to indicate we accept the drop
    const dt = (e as DragEvent).dataTransfer;
    if (dt) dt.dropEffect = "copy";
  });

  dropZone.addEventListener("dragleave", (e) => {
    prevent(e);
    dropZone.classList.remove("drag-over");
  });

  dropZone.addEventListener("drop", (e) => {
    prevent(e);
    dropZone.classList.remove("drag-over");

    const dt = (e as DragEvent).dataTransfer;
    if (!dt || !dt.files.length) return;

    const file = dt.files[0];
    if (!file.name.endsWith(".npz")) {
      error.textContent = "Please drop a .npz file";
      error.classList.add("show");
      setTimeout(() => error.classList.remove("show"), 3000);
      return;
    }

    handleFile(file);
  });

  // File input fallback
  fileInput.addEventListener("change", () => {
    const file = fileInput.files?.[0];
    if (file) handleFile(file);
  });

  // Reset view button
  resetViewBtn.addEventListener("click", () => {
    if (currentData) frameCamera(currentData);
  });

  // X scale slider (log scale)
  xscaleSlider.addEventListener("input", () => {
    const sliderVal = parseInt(xscaleSlider.value);
    xScale = sliderToScale(sliderVal);
    xscaleValue.textContent = xScale.toFixed(2) + "×";
    
    if (currentData && currentMaterials && voxelGroup) {
      voxelGroup.clear();
      const { mesh } = buildVoxelMesh(currentData, currentMaterials, xScale, yScale, zScale);
      voxelGroup.add(mesh);
      
      scene.children = scene.children.filter(c => !(c instanceof THREE.Box3Helper) && !(c instanceof THREE.GridHelper) && !(c instanceof THREE.AxesHelper));
      addHelpers(currentData);
    }
  });

  // Y scale slider (log scale)
  yscaleSlider.addEventListener("input", () => {
    const sliderVal = parseInt(yscaleSlider.value);
    yScale = sliderToScale(sliderVal);
    yscaleValue.textContent = yScale.toFixed(2) + "×";
    
    if (currentData && currentMaterials && voxelGroup) {
      voxelGroup.clear();
      const { mesh } = buildVoxelMesh(currentData, currentMaterials, xScale, yScale, zScale);
      voxelGroup.add(mesh);
      
      scene.children = scene.children.filter(c => !(c instanceof THREE.Box3Helper) && !(c instanceof THREE.GridHelper) && !(c instanceof THREE.AxesHelper));
      addHelpers(currentData);
    }
  });

  // Z scale slider (log scale)
  zscaleSlider.addEventListener("input", () => {
    const sliderVal = parseInt(zscaleSlider.value);
    zScale = sliderToScale(sliderVal);
    zscaleValue.textContent = zScale.toFixed(2) + "×";
    
    if (currentData && currentMaterials && voxelGroup) {
      voxelGroup.clear();
      const { mesh } = buildVoxelMesh(currentData, currentMaterials, xScale, yScale, zScale);
      voxelGroup.add(mesh);
      
      scene.children = scene.children.filter(c => !(c instanceof THREE.Box3Helper) && !(c instanceof THREE.GridHelper) && !(c instanceof THREE.AxesHelper));
      addHelpers(currentData);
    }
  });

  // Global safety net - prevent any drag/drop from navigating
  window.addEventListener("dragover", prevent, false);
  window.addEventListener("drop", prevent, false);
}

// Main initialization
try {
  const success = initScene();
  if (success) {
    setupDragAndDrop();
  }
} catch (err) {
  console.error("Initialization error:", err);
  const msg = err instanceof Error ? err.message : "Unknown error";
  
  webglInfo.error = msg;
  showWebGLError();
}
