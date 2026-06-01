"use client";

import * as React from "react";
import Image from "next/image";
import { Check, MapPin, Package, Tag } from "lucide-react";

import type { Product } from "@/types/product";
import { cn } from "@/lib/utils";

function escapeRegExp(s: string) {
  return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function Highlight({ text, query }: { text: string; query: string }) {
  const q = query.trim();
  if (!q) return <>{text}</>;
  const re = new RegExp(`(${escapeRegExp(q)})`, "ig");
  const parts = text.split(re);
  return (
    <>
      {parts.map((part, i) =>
        part.toLowerCase() === q.toLowerCase() ? (
          <mark
            key={i}
            className="rounded bg-[hsl(var(--primary)/0.18)] px-1 py-0.5 text-[hsl(var(--foreground))]"
          >
            {part}
          </mark>
        ) : (
          <span key={i}>{part}</span>
        ),
      )}
    </>
  );
}

export function ProductSuggestRow({
  product,
  active,
  onSelect,
  query,
}: {
  product: Product;
  active?: boolean;
  onSelect: (product: Product) => void;
  query: string;
}) {
  return (
    <button
      type="button"
      onClick={() => onSelect(product)}
      className={cn(
        "flex w-full items-center gap-3 rounded-lg px-3 py-2 text-left transition-colors",
        active
          ? "bg-[hsl(var(--accent))] text-[hsl(var(--foreground))]"
          : "hover:bg-[hsl(var(--accent))]",
      )}
    >
      <div className="relative h-9 w-9 shrink-0 overflow-hidden rounded-lg border border-[hsl(var(--border))] bg-[hsl(var(--muted))]">
        <Image
          src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='72' height='72'%3E%3Crect width='100%25' height='100%25' fill='%23e5e7eb'/%3E%3Cpath d='M14 46l11-12 8 8 12-14 13 18H14z' fill='%239ca3af'/%3E%3C/svg%3E"
          alt=""
          fill
          className="object-cover opacity-80"
        />
      </div>

      <div className="min-w-0 flex-1">
        <div className="flex items-center gap-2">
          <div className="truncate text-sm font-medium">
            <Highlight text={product.name} query={query} />
          </div>
          {product.status === "in_stock" ? (
            <span className="inline-flex items-center gap-1 rounded-md bg-[hsl(158_84%_44%/0.16)] px-2 py-0.5 text-[11px] font-medium text-[hsl(158_84%_38%)] dark:text-[hsl(158_84%_52%)]">
              <Check className="h-3 w-3" /> In stock
            </span>
          ) : product.status === "low_stock" ? (
            <span className="inline-flex items-center gap-1 rounded-md bg-[hsl(45_93%_47%/0.18)] px-2 py-0.5 text-[11px] font-medium text-[hsl(45_93%_35%)] dark:text-[hsl(45_93%_60%)]">
              Low stock
            </span>
          ) : (
            <span className="inline-flex items-center gap-1 rounded-md bg-[hsl(var(--destructive)/0.16)] px-2 py-0.5 text-[11px] font-medium text-[hsl(var(--destructive))]">
              Out of stock
            </span>
          )}
        </div>

        <div className="mt-1 flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-[hsl(var(--muted-foreground))]">
          <span className="inline-flex items-center gap-1">
            <Package className="h-3.5 w-3.5" />
            <Highlight text={product.id} query={query} />
          </span>
          <span className="inline-flex items-center gap-1">
            <Tag className="h-3.5 w-3.5" />
            HSN <Highlight text={product.hsnCode} query={query} />
          </span>
          <span className="inline-flex items-center gap-1">
            <MapPin className="h-3.5 w-3.5" />
            <Highlight text={product.location} query={query} />
          </span>
        </div>
      </div>

      <div className="text-right">
        <div className="text-sm font-semibold tabular-nums">
          ${product.latestPriceUsd.toFixed(2)}
        </div>
        <div className="text-xs text-[hsl(var(--muted-foreground))]">
          Qty {product.quantityAvailable}
        </div>
      </div>
    </button>
  );
}

