import { expect, it } from "vitest";
import { outcome } from "../../src/server/runs/model";
it("separates an abstention from a wrong claim", () => {
  expect(outcome({ decision: null, truth: "richards" })).toBe("Abstained");
  expect(outcome({ decision: "logistic", truth: "richards" })).toBe("Wrong");
  expect(outcome({ decision: "logistic", truth: "logistic" })).toBe(
    "Identified",
  );
});
