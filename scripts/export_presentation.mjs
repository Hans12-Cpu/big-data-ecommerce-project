import { createRequire } from "node:module";
import path from "node:path";
import { pathToFileURL } from "node:url";

const requireFromRuntime = createRequire("C:/Users/LENOVO/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/package.json");
const artifactToolPath = requireFromRuntime.resolve("@oai/artifact-tool");
const { Presentation, PresentationFile } = await import(pathToFileURL(artifactToolPath).href);

const root = "C:/Users/LENOVO/Documents/New project/big_data_ecommerce_project";
const slideDir = path.join(root, "reports", "presentation_slides");
const out = path.join(root, "reports", "Big_Data_Ecommerce_Project_Presentation.pptx");

const presentation = Presentation.create({ slideSize: { width: 1280, height: 720 } });
const fs = await import("node:fs/promises");
const slideFiles = (await fs.readdir(slideDir))
  .filter((name) => /^slide-\d+\.png$/i.test(name))
  .sort();

for (let index = 0; index < slideFiles.length; index += 1) {
  const slide = presentation.slides.add();
  const imagePath = path.join(slideDir, slideFiles[index]).replaceAll("\\", "/");
  slide.images.add({
    path: imagePath,
    position: { x: 0, y: 0, w: 1280, h: 720 },
    alt: `Big data project presentation slide ${index + 1}`,
  });
}

const pptx = await PresentationFile.exportPptx(presentation);
await pptx.save(out);
console.log(`PPTX created: ${out}`);
console.log(`Slides exported: ${slideFiles.length}`);
