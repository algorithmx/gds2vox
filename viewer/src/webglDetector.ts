/**
 * WebGL Detection and Compatibility Module
 * 
 * Detects WebGL support, software rendering, and provides
 * recommendations for challenging environments (WSL, headless, etc.)
 */

export interface WebGLInfo {
  available: boolean;
  version: 1 | 2 | null;
  software: boolean;
  renderer: string | null;
  vendor: string | null;
  error?: string;
  isWsl: boolean;
  recommendations: string[];
}

/**
 * Detect WebGL support and collect diagnostic information
 */
export function detectWebGL(): WebGLInfo {
  const canvas = document.createElement('canvas');
  const info: WebGLInfo = {
    available: false,
    version: null,
    software: false,
    renderer: null,
    vendor: null,
    isWsl: detectWSL(),
    recommendations: []
  };

  // Try WebGL2 first
  let gl: WebGLRenderingContext | WebGL2RenderingContext | null = null;
  
  try {
    gl = canvas.getContext('webgl2', {
      failIfMajorPerformanceCaveat: false,
      powerPreference: 'low-power'
    }) as WebGL2RenderingContext | null;
    if (gl) info.version = 2;
  } catch (e) {
    // WebGL2 failed
  }

  // Fallback to WebGL1
  if (!gl) {
    try {
      gl = canvas.getContext('webgl', {
        failIfMajorPerformanceCaveat: false,
        powerPreference: 'low-power'
      }) as WebGLRenderingContext | null;
      
      if (!gl) {
        gl = canvas.getContext('experimental-webgl', {
          failIfMajorPerformanceCaveat: false
        }) as WebGLRenderingContext | null;
      }
      
      if (gl) info.version = 1;
    } catch (e) {
      // WebGL failed entirely
    }
  }

  if (!gl) {
    info.error = 'WebGL context creation failed';
    info.recommendations = getRecommendations(info);
    return info;
  }

  info.available = true;

  // Get renderer info
  const debugInfo = gl.getExtension('WEBGL_debug_renderer_info');
  if (debugInfo) {
    info.vendor = gl.getParameter(debugInfo.UNMASKED_VENDOR_WEBGL);
    info.renderer = gl.getParameter(debugInfo.UNMASKED_RENDERER_WEBGL);
    
    // Detect software rendering
    const rendererLower = info.renderer?.toLowerCase() || '';
    const vendorLower = info.vendor?.toLowerCase() || '';
    
    info.software = 
      rendererLower.includes('swiftshader') ||
      rendererLower.includes('llvmpipe') ||
      rendererLower.includes('softpipe') ||
      rendererLower.includes('microsoft basic render') ||
      rendererLower.includes('gdi generic') ||
      rendererLower.includes('software');
  } else {
    // No debug info - likely software or restricted environment
    info.software = true;
  }

  // Test actual rendering capability
  if (!testRendering(gl)) {
    info.error = 'WebGL context created but rendering test failed';
    info.available = false;
  }

  info.recommendations = getRecommendations(info);
  return info;
}

/**
 * Detect if running in WSL environment
 */
function detectWSL(): boolean {
  const userAgent = navigator.userAgent.toLowerCase();
  const platform = navigator.platform.toLowerCase();
  
  // Check for WSL indicators in user agent or platform
  return (
    userAgent.includes('linux') && 
    (platform.includes('win') || document.location.hostname.includes('wsl'))
  ) || 
  (typeof navigator !== 'undefined' && 
   // eslint-disable-next-line @typescript-eslint/no-explicit-any
   (navigator as any).userAgentData?.platform === 'Windows');
}

/**
 * Test if WebGL can actually render
 */
function testRendering(gl: WebGLRenderingContext | WebGL2RenderingContext): boolean {
  try {
    // Clear to black and read pixel
    gl.clearColor(0, 0, 0, 1);
    gl.clear(gl.COLOR_BUFFER_BIT);
    
    const pixels = new Uint8Array(4);
    gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, pixels);
    
    // Check for errors
    const error = gl.getError();
    return error === gl.NO_ERROR;
  } catch (e) {
    return false;
  }
}

/**
 * Get recommendations based on environment
 */
function getRecommendations(info: WebGLInfo): string[] {
  const recs: string[] = [];

  if (!info.available) {
    recs.push('WebGL is not available. Try these Chrome flags:');
    
    if (info.isWsl) {
      recs.push('--use-gl=swiftshader (enable software rendering)');
      recs.push('--enable-unsafe-swiftshader (Chrome 135+ required)');
      recs.push('--ignore-gpu-blocklist (if GPU shows SOFTWARE ONLY)');
    }
    
    recs.push('--no-sandbox (disable sandbox for restricted environments)');
    recs.push('--disable-gpu-compositing (disable only GPU compositing)');
  } else if (info.software) {
    recs.push('Running in software rendering mode. Performance will be reduced.');
    recs.push('For better performance, enable hardware acceleration in Chrome.');
    
    if (info.isWsl) {
      recs.push('WSL2 GPU passthrough: https://docs.microsoft.com/en-us/windows/wsl/tutorials/gui-apps');
    }
  }

  return recs;
}

/**
 * Get optimal renderer configuration based on WebGL info
 */
export function getRendererConfig(info: WebGLInfo): {
  antialias: boolean;
  powerPreference: 'high-performance' | 'low-power' | 'default';
  failIfMajorPerformanceCaveat: boolean;
  preserveDrawingBuffer: boolean;
  pixelRatio: number;
} {
  if (!info.available) {
    throw new Error('WebGL not available');
  }

  // Software rendering: minimize quality for performance
  if (info.software) {
    return {
      antialias: false,
      powerPreference: 'low-power',
      failIfMajorPerformanceCaveat: false,
      preserveDrawingBuffer: false,
      pixelRatio: 1  // Don't upscale on high-DPI displays
    };
  }

  // Hardware rendering: use good quality
  return {
    antialias: true,
    powerPreference: 'high-performance',
    failIfMajorPerformanceCaveat: false,
    preserveDrawingBuffer: false,
    pixelRatio: Math.min(window.devicePixelRatio, 2)
  };
}

/**
 * Format WebGL info for display
 */
export function formatWebGLInfo(info: WebGLInfo): string {
  const lines: string[] = [];
  
  if (!info.available) {
    lines.push('❌ WebGL Not Available');
    if (info.error) lines.push(`Error: ${info.error}`);
  } else {
    lines.push(`✅ WebGL ${info.version} Available`);
    lines.push(`Renderer: ${info.renderer || 'Unknown'}`);
    lines.push(`Vendor: ${info.vendor || 'Unknown'}`);
    lines.push(`Mode: ${info.software ? 'Software (SwiftShader)' : 'Hardware'}`);
    if (info.isWsl) lines.push('Environment: WSL detected');
  }
  
  if (info.recommendations.length > 0) {
    lines.push('');
    lines.push('Recommendations:');
    info.recommendations.forEach(r => lines.push(`• ${r}`));
  }
  
  return lines.join('\n');
}
