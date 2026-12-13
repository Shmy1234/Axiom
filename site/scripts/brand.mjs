import sharp from "sharp";
for (const size of [16, 32, 180, 192, 512])
  await sharp("public/brand/mark.svg")
    .resize(size)
    .png()
    .toFile("public/brand/" + size + ".png");
const svg =
  '<svg width="1200" height="630" xmlns="http://www.w3.org/2000/svg"><rect width="1200" height="630" fill="#242a36"/><path stroke="#ffe0a9" stroke-width="4" fill="none" d="M730 490 896 130 1090 490 806 326H1008Z"/><text x="80" y="315" font-size="160" fill="#fff1d4">Axiom</text><text x="90" y="400" font-size="34" fill="#ffe0a9">When should a model stay silent?</text></svg>';
await sharp(Buffer.from(svg)).png().toFile("public/brand/preview.png");
