import { defineConfig } from "vite";
import { resolve } from "path";

export default defineConfig({
  root: ".",
  base: "./",
  build: {
    outDir: "dist",
  },
  resolve: {
    alias: {
      "numpy-ts": resolve(__dirname, "node_modules/numpy-ts/dist/esm/index.js"),
    },
  },
});
