"use client";

import * as React from "react";
import { useQuery } from "@tanstack/react-query";
import { Clock, CornerDownLeft, Search, X } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";

import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";
import { getProductSuggestions } from "@/services/products";
import type { Product } from "@/types/product";
import { ProductSuggestRow } from "./product-suggest";
import { useDebouncedValue } from "@/hooks/use-debounced-value";
import { useRecentSearches } from "@/store/recent-searches";
import { Button } from "@/components/ui/button";

export function ProductSearchBar({
  value,
  onChange,
  onSelectSuggestion,
  className,
}: {
  value: string;
  onChange: (next: string) => void;
  onSelectSuggestion: (product: Product) => void;
  className?: string;
}) {
  const [open, setOpen] = React.useState(false);
  const [activeIndex, setActiveIndex] = React.useState(0);
  const debounced = useDebouncedValue(value, 120);
  const recent = useRecentSearches((s) => s.recent);
  const addRecent = useRecentSearches((s) => s.add);
  const clearRecent = useRecentSearches((s) => s.clear);

  const suggestionsQuery = useQuery({
    queryKey: ["product-suggestions", debounced],
    queryFn: () => getProductSuggestions(debounced),
    enabled: debounced.trim().length >= 2,
  });

  const suggestions = suggestionsQuery.data ?? [];
  const showRecent = value.trim().length < 2;

  React.useEffect(() => {
    setActiveIndex(0);
  }, [debounced]);

  function selectAt(idx: number) {
    const p = suggestions[idx];
    if (!p) return;
    onSelectSuggestion(p);
    setOpen(false);
  }

  return (
    <div className={cn("relative", className)}>
      <div className="glass flex items-center gap-2 rounded-[var(--radius)] px-3 py-2">
        <Search className="h-4 w-4 text-[hsl(var(--muted-foreground))]" />
        <Input
          value={value}
          onChange={(e) => {
            onChange(e.target.value);
            setOpen(true);
          }}
          onFocus={() => setOpen(true)}
          onBlur={() => {
            // Delay so click selection works
            window.setTimeout(() => setOpen(false), 120);
          }}
          placeholder="Search products by name, ID, or HSN… (e.g., Apex Motor)"
          className="h-11 border-0 bg-transparent px-0 shadow-none focus-visible:ring-0"
          onKeyDown={(e) => {
            if (!open) return;
            if (e.key === "ArrowDown") {
              e.preventDefault();
              const max = showRecent ? recent.length - 1 : suggestions.length - 1;
              setActiveIndex((i) => Math.min(i + 1, Math.max(0, max)));
            } else if (e.key === "ArrowUp") {
              e.preventDefault();
              setActiveIndex((i) => Math.max(i - 1, 0));
            } else if (e.key === "Enter") {
              if (showRecent) {
                const q = recent[activeIndex];
                if (q) {
                  e.preventDefault();
                  onChange(q);
                  addRecent(q);
                }
              } else if (suggestions.length) {
                e.preventDefault();
                selectAt(activeIndex);
              }
            } else if (e.key === "Escape") {
              setOpen(false);
            }
          }}
        />
        <div className="hidden text-xs text-[hsl(var(--muted-foreground))] sm:block">
          ⌘K
        </div>
      </div>

      <AnimatePresence>
        {open ? (
          <motion.div
            initial={{ opacity: 0, y: 6 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 6 }}
            transition={{ duration: 0.14 }}
            className="glass absolute left-0 right-0 top-[calc(100%+10px)] z-30 overflow-hidden rounded-[var(--radius)] shadow-lg"
          >
            <div className="flex items-center justify-between gap-3 border-b border-[hsl(var(--border))] px-3 py-2">
              <div className="text-xs text-[hsl(var(--muted-foreground))]">
                {showRecent
                  ? "Recent searches"
                  : suggestionsQuery.isFetching
                    ? "Searching…"
                    : suggestions.length
                      ? "Suggestions"
                      : "No matches"}
              </div>
              <div className="flex items-center gap-2 text-xs text-[hsl(var(--muted-foreground))]">
                <span className="hidden sm:inline-flex items-center gap-1">
                  <CornerDownLeft className="h-3.5 w-3.5" /> Select
                </span>
                {showRecent && recent.length ? (
                  <Button
                    type="button"
                    variant="ghost"
                    size="sm"
                    className="h-7 px-2"
                    onMouseDown={(e) => e.preventDefault()}
                    onClick={() => clearRecent()}
                  >
                    <X className="h-3.5 w-3.5" />
                    Clear
                  </Button>
                ) : null}
              </div>
            </div>
            <div className="max-h-[320px] overflow-auto p-2">
              {showRecent ? (
                recent.length ? (
                  <div className="grid gap-1">
                    {recent.map((q, idx) => (
                      <button
                        key={q}
                        type="button"
                        className={cn(
                          "flex w-full items-center justify-between rounded-lg px-3 py-2 text-left text-sm transition-colors",
                          idx === activeIndex
                            ? "bg-[hsl(var(--accent))] text-[hsl(var(--foreground))]"
                            : "hover:bg-[hsl(var(--accent))] text-[hsl(var(--muted-foreground))]",
                        )}
                        onMouseDown={(e) => e.preventDefault()}
                        onClick={() => {
                          onChange(q);
                          addRecent(q);
                        }}
                      >
                        <span className="flex items-center gap-2">
                          <Clock className="h-4 w-4" />
                          {q}
                        </span>
                        <span className="text-xs">Enter</span>
                      </button>
                    ))}
                  </div>
                ) : (
                  <div className="px-3 py-8 text-center text-sm text-[hsl(var(--muted-foreground))]">
                    Start typing to search products.
                  </div>
                )
              ) : suggestionsQuery.isFetching ? (
                <div className="grid gap-2 p-2">
                  {Array.from({ length: 5 }).map((_, i) => (
                    <div
                      key={i}
                      className="h-14 rounded-lg border border-[hsl(var(--border))] bg-[hsl(var(--muted))] animate-pulse"
                    />
                  ))}
                </div>
              ) : (
                suggestions.map((p, idx) => (
                  <ProductSuggestRow
                    key={p.id}
                    product={p}
                    query={value}
                    active={idx === activeIndex}
                    onSelect={(product) => {
                      addRecent(value);
                      onSelectSuggestion(product);
                      setOpen(false);
                    }}
                  />
                ))
              )}
            </div>
          </motion.div>
        ) : null}
      </AnimatePresence>
    </div>
  );
}

