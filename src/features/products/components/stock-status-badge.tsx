"use client";

import type { StockStatus } from "@/types/product";
import { Badge } from "@/components/ui/badge";

export function StockStatusBadge({ status }: { status: StockStatus }) {
  if (status === "in_stock") return <Badge variant="success">In Stock</Badge>;
  if (status === "low_stock") return <Badge variant="warning">Low Stock</Badge>;
  return <Badge variant="destructive">Out of Stock</Badge>;
}

