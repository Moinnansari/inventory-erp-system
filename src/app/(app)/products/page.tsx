"use client";

import * as React from "react";
import { useQuery } from "@tanstack/react-query";
import { Download, SlidersHorizontal } from "lucide-react";
import { toast } from "sonner";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { EmptyState } from "@/components/ui/empty-state";
import type { Product, ProductSearchFilters } from "@/types/product";
import { searchProducts } from "@/services/products";
import { ProductSearchBar } from "@/features/products/components/product-search-bar";
import { ProductsTable } from "@/features/products/components/products-table";
import { API_BASE } from "@/lib/api-client";

function exportCsv(rows: Product[]) {
  const headers = [
    "Product Name",
    "Normalized Name",
    "HSN Code",
    "Latest Price (USD)",
    "Latest Invoice Date",
    "Supplier",
  ];
  const lines = [
    headers.join(","),
    ...rows.map((p) =>
      [
        p.name,
        p.normalizedName ?? "",
        p.hsnCode,
        p.latestPriceUsd,
        p.latestInvoiceDate ?? "",
        p.supplierName ?? "",
      ]
        .map((v) => `"${String(v).replaceAll('"', '""')}"`)
        .join(","),
    ),
  ];
  const blob = new Blob([lines.join("\n")], { type: "text/csv;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `products-${new Date().toISOString().slice(0, 10)}.csv`;
  a.click();
  URL.revokeObjectURL(url);
}

export default function ProductsPage() {
  const [filters, setFilters] = React.useState<ProductSearchFilters>({
    query: "",
    hsn: "",
    location: "",
  });

  const resultsQuery = useQuery({
    queryKey: ["products-search", filters],
    queryFn: () => searchProducts(filters),
    retry: 1,
  });

  React.useEffect(() => {
    if (resultsQuery.isError) {
      toast.error("Cannot reach inventory API", {
        description: `Ensure backend is running at ${API_BASE}`,
      });
    }
  }, [resultsQuery.isError]);

  const rows = resultsQuery.data ?? [];
  const hasQuery = filters.query.trim().length > 0;

  return (
    <div className="grid gap-4">
      <Card>
        <CardHeader className="space-y-2">
          <CardTitle>Product Search</CardTitle>
          <div className="text-sm text-[hsl(var(--muted-foreground))]">
            Live invoice-ingested catalog · {API_BASE}
          </div>
        </CardHeader>
        <CardContent className="grid gap-3">
          <ProductSearchBar
            value={filters.query}
            onChange={(query) => setFilters((p) => ({ ...p, query }))}
            onSelectSuggestion={(p) => {
              setFilters((prev) => ({ ...p, query: p.name }));
            }}
          />

          <div className="grid gap-3 md:grid-cols-4">
            <div className="glass rounded-[var(--radius)] p-3 md:col-span-3">
              <div className="flex items-center gap-2">
                <SlidersHorizontal className="h-4 w-4 text-[hsl(var(--muted-foreground))]" />
                <div className="text-sm font-medium">Filters</div>
              </div>
              <div className="mt-3 grid gap-2 sm:grid-cols-3">
                <Input
                  value={filters.hsn ?? ""}
                  onChange={(e) => setFilters((p) => ({ ...p, hsn: e.target.value }))}
                  placeholder="HSN code"
                />
                <Input
                  value={filters.location ?? ""}
                  onChange={(e) =>
                    setFilters((p) => ({ ...p, location: e.target.value }))
                  }
                  placeholder="Supplier / location"
                />
                <div className="grid grid-cols-2 gap-2">
                  <Input
                    inputMode="numeric"
                    value={filters.minPrice ?? ""}
                    onChange={(e) =>
                      setFilters((p) => ({
                        ...p,
                        minPrice: e.target.value ? Number(e.target.value) : undefined,
                      }))
                    }
                    placeholder="Min $"
                  />
                  <Input
                    inputMode="numeric"
                    value={filters.maxPrice ?? ""}
                    onChange={(e) =>
                      setFilters((p) => ({
                        ...p,
                        maxPrice: e.target.value ? Number(e.target.value) : undefined,
                      }))
                    }
                    placeholder="Max $"
                  />
                </div>
              </div>
            </div>

            <div className="glass flex flex-col justify-between rounded-[var(--radius)] p-3">
              <div>
                <div className="text-sm font-medium">Results</div>
                <div className="mt-1 text-2xl font-semibold">
                  {resultsQuery.isFetching ? "…" : rows.length}
                </div>
              </div>
              <Button
                variant="secondary"
                className="mt-3"
                onClick={() => {
                  exportCsv(rows);
                  toast.success("CSV exported");
                }}
                disabled={!rows.length}
              >
                <Download className="h-4 w-4" />
                Export CSV
              </Button>
            </div>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>Results</CardTitle>
        </CardHeader>
        <CardContent>
          {resultsQuery.isFetching ? (
            <div className="grid gap-2">
              <Skeleton className="h-10 w-full" />
              <Skeleton className="h-10 w-full" />
              <Skeleton className="h-10 w-full" />
            </div>
          ) : resultsQuery.isError ? (
            <EmptyState
              title="API unavailable"
              description="Start the FastAPI backend and run invoice ingestion, then refresh."
            />
          ) : !rows.length ? (
            <EmptyState
              title={hasQuery ? "No products found" : "Search to begin"}
              description={
                hasQuery
                  ? "Try a different term such as APEX-122 or MOTC. New invoices require POST /ingest."
                  : "Type a product name, HSN, or supplier to search the invoice database."
              }
            />
          ) : (
            <ProductsTable data={rows} />
          )}
        </CardContent>
      </Card>
    </div>
  );
}
