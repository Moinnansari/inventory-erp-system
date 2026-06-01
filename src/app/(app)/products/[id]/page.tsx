"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import { ArrowLeft, FileText, Info } from "lucide-react";
import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { getProductDetails } from "@/services/products";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { EmptyState } from "@/components/ui/empty-state";

export default function ProductDetailPage() {
  const params = useParams();
  const id = String(params.id ?? "");

  const query = useQuery({
    queryKey: ["product-detail", id],
    queryFn: () => getProductDetails(id),
    enabled: !!id,
  });

  if (query.isLoading) {
    return (
      <div className="grid gap-4">
        <Skeleton className="h-10 w-48" />
        <Skeleton className="h-40 w-full" />
        <Skeleton className="h-64 w-full" />
      </div>
    );
  }

  if (query.isError || !query.data) {
    return (
      <EmptyState
        title="Product not found"
        description="This product may have been merged during deduplication, or the API is unavailable."
      />
    );
  }

  const p = query.data;
  const chartData = p.pricingHistory.map((h) => ({
    date: new Date(h.date).toLocaleDateString(undefined, { month: "short", day: "2-digit" }),
    price: h.priceUsd,
  }));

  return (
    <div className="grid gap-4">
      <div className="flex items-center gap-3">
        <Button asChild variant="ghost" size="sm">
          <Link href="/products">
            <ArrowLeft className="h-4 w-4" />
            Back to search
          </Link>
        </Button>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="text-lg">{p.name}</CardTitle>
          <div className="flex flex-wrap gap-2 text-sm text-[hsl(var(--muted-foreground))]">
            <span className="inline-flex items-center gap-1">
              <Info className="h-3.5 w-3.5" /> ID {p.id}
            </span>
            <Badge variant="outline">HSN {p.hsnCode}</Badge>
            {p.normalizedName ? <Badge variant="secondary">{p.normalizedName}</Badge> : null}
          </div>
        </CardHeader>
        <CardContent className="grid gap-4 sm:grid-cols-3">
          <div>
            <div className="text-xs text-[hsl(var(--muted-foreground))]">Latest price</div>
            <div className="text-2xl font-semibold tabular-nums">
              ${p.latestPriceUsd.toFixed(2)}
            </div>
          </div>
          <div>
            <div className="text-xs text-[hsl(var(--muted-foreground))]">Latest invoice</div>
            <div className="text-sm font-medium">
              {p.latestInvoiceDate
                ? new Date(p.latestInvoiceDate).toLocaleDateString()
                : "—"}
            </div>
          </div>
          <div>
            <div className="text-xs text-[hsl(var(--muted-foreground))]">Supplier</div>
            <div className="text-sm font-medium">{p.supplierName ?? "—"}</div>
          </div>
        </CardContent>
      </Card>

      <div className="grid gap-4 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Price history</CardTitle>
          </CardHeader>
          <CardContent className="h-64">
            {chartData.length ? (
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                  <XAxis dataKey="date" tick={{ fontSize: 11 }} />
                  <YAxis tick={{ fontSize: 11 }} />
                  <Tooltip formatter={(v) => [`$${Number(v).toFixed(2)}`, "Price"]} />
                  <Line
                    type="monotone"
                    dataKey="price"
                    stroke="hsl(var(--primary))"
                    strokeWidth={2}
                    dot={false}
                  />
                </LineChart>
              </ResponsiveContainer>
            ) : (
              <p className="text-sm text-[hsl(var(--muted-foreground))]">No price history yet.</p>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-base">Invoice history</CardTitle>
          </CardHeader>
          <CardContent className="max-h-64 space-y-2 overflow-auto">
            {p.pricingHistory.length ? (
              p.pricingHistory.map((h) => (
                <div
                  key={`${h.date}-${h.priceUsd}`}
                  className="flex items-center justify-between rounded-lg border border-[hsl(var(--border))] px-3 py-2 text-sm"
                >
                  <div>
                    <div className="font-medium tabular-nums">${h.priceUsd.toFixed(2)}</div>
                    <div className="text-xs text-[hsl(var(--muted-foreground))]">
                      {h.invoiceFilename ?? h.invoiceNumber ?? new Date(h.date).toLocaleString()}
                    </div>
                  </div>
                  <FileText className="h-4 w-4 text-[hsl(var(--muted-foreground))]" />
                </div>
              ))
            ) : (
              <p className="text-sm text-[hsl(var(--muted-foreground))]">No invoices linked.</p>
            )}
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <CardTitle className="text-base">Search metadata</CardTitle>
        </CardHeader>
        <CardContent className="grid gap-2 text-sm sm:grid-cols-2">
          <div>
            <span className="text-[hsl(var(--muted-foreground))]">Normalized name: </span>
            {p.normalizedName}
          </div>
          <div>
            <span className="text-[hsl(var(--muted-foreground))]">Category: </span>
            {p.category}
          </div>
          <div className="sm:col-span-2">
            <span className="text-[hsl(var(--muted-foreground))]">Description: </span>
            {p.description}
          </div>
        </CardContent>
      </Card>

      {p.warehouses.length > 0 ? (
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Inventory by location</CardTitle>
          </CardHeader>
          <CardContent className="grid gap-2">
            {p.warehouses.map((w) => (
              <div
                key={w.location}
                className="flex justify-between rounded-lg border border-[hsl(var(--border))] px-3 py-2"
              >
                <span>{w.location}</span>
                <span className="font-semibold tabular-nums">{w.quantity}</span>
              </div>
            ))}
          </CardContent>
        </Card>
      ) : null}
    </div>
  );
}
