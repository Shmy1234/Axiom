import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { expect, it } from "vitest";
import Sky from "../../src/components/scenery/Sky";

it("keeps the decorative sky below 150 elements before hydration", () => {
  const markup = renderToStaticMarkup(createElement(Sky));
  expect(markup.match(/<[a-z][^>]*>/gi)?.length).toBeLessThan(150);
  expect(markup.match(/class="twinkle"/g)).toHaveLength(15);
});
