import type { Item } from "../db/schema";
export function ancestors(items: Item[], parent: string | null) {
  const path: Item[] = [];
  while (parent) {
    const node = items.find((i) => i.id === parent && !i.run);
    if (!node || path.includes(node)) throw Error("Invalid folder");
    path.unshift(node);
    parent = node.parent;
  }
  return path;
}
