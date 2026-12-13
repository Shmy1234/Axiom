import type { MetadataRoute } from "next";
export default function manifest(): MetadataRoute.Manifest {
  return {
    name: "Axiom experiment notebook",
    short_name: "Axiom",
    start_url: "/",
    display: "standalone",
    background_color: "#242a36",
    theme_color: "#242a36",
    icons: [192, 512].map((size) => ({
      src: "/brand/" + size + ".png",
      sizes: size + "x" + size,
      type: "image/png",
    })),
  };
}
