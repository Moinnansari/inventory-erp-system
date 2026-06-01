import { apiFetch } from "@/lib/api-client";
import type {
  Product,
  ProductDetails,
  ProductSearchFilters,
  StockStatus,
} from "@/types/product";

type ApiProductSearchItem = {
  id: number;
  product_name: string;
  normalized_name: string;
  hsn_code: string | null;
  latest_price: number | null;
  latest_invoice_date: string | null;
  supplier_name: string | null;
};

type ApiSearchResponse = {
  query: string;
  count: number;
  results: ApiProductSearchItem[];
};

type ApiPriceHistoryItem = {
  id: number;
  unit_price: number;
  quantity: number | null;
  created_at: string;
  invoice_id: number | null;
  invoice_number: string | null;
  invoice_filename: string | null;
  shipment_folder: string | null;
};

type ApiInventoryBalance = {
  location: string;
  quantity_available: number;
  updated_at: string;
};

type ApiProductDetail = {
  id: number;
  product_name: string;
  normalized_name: string;
  hsn_code: string | null;
  latest_price: number | null;
  latest_invoice_date: string | null;
  supplier_name: string | null;
  created_at: string;
  updated_at: string;
  price_history: ApiPriceHistoryItem[];
  inventory_balances: ApiInventoryBalance[];
};

function includesCI(a: string, b: string) {
  return a.toLowerCase().includes(b.toLowerCase());
}

function stockFromQuantity(qty: number): StockStatus {
  if (qty <= 0) return "out_of_stock";
  if (qty < 10) return "low_stock";
  return "in_stock";
}

function mapSearchItem(row: ApiProductSearchItem): Product {
  const qty = 0;
  return {
    id: String(row.id),
    name: row.product_name,
    normalizedName: row.normalized_name,
    hsnCode: row.hsn_code ?? "—",
    latestPriceUsd: row.latest_price ?? 0,
    latestInvoiceDate: row.latest_invoice_date,
    supplierName: row.supplier_name,
    quantityAvailable: qty,
    location: row.supplier_name ?? "—",
    lastUpdatedAt: row.latest_invoice_date ?? new Date().toISOString(),
    status: stockFromQuantity(qty),
  };
}

function applyClientFilters(
  rows: Product[],
  filters: ProductSearchFilters,
  raw: ApiProductSearchItem[],
): Product[] {
  return rows
    .map((p, i) => ({ p, raw: raw[i] }))
    .filter(({ p, raw }) => {
      if (filters.hsn && !includesCI(p.hsnCode, filters.hsn)) return false;
      if (filters.location) {
        const ship = raw.supplier_name ?? "";
        if (!includesCI(p.location, filters.location) && !includesCI(ship, filters.location))
          return false;
      }
      if (typeof filters.minPrice === "number" && p.latestPriceUsd < filters.minPrice)
        return false;
      if (typeof filters.maxPrice === "number" && p.latestPriceUsd > filters.maxPrice)
        return false;
      return true;
    })
    .map(({ p }) => p);
}

export async function searchProducts(
  filters: ProductSearchFilters,
): Promise<Product[]> {
  const q = filters.query.trim();
  const params = new URLSearchParams();
  if (q) params.set("q", q);
  params.set("limit", "200");

  const data = await apiFetch<ApiSearchResponse>(
    `/products/search?${params.toString()}`,
  );

  const mapped = data.results.map(mapSearchItem);
  return applyClientFilters(mapped, filters, data.results);
}

export async function getProductSuggestions(query: string): Promise<Product[]> {
  const q = query.trim();
  if (!q) return [];
  return (await searchProducts({ query: q })).slice(0, 8);
}

export function mapProductDetail(data: ApiProductDetail): ProductDetails {
  const inventoryQty = data.inventory_balances.reduce(
    (sum, b) => sum + b.quantity_available,
    0,
  );
  const latestQty = data.price_history[0]?.quantity ?? inventoryQty;

  const warehouses =
    data.inventory_balances.length > 0
      ? data.inventory_balances.map((b) => ({
          location: b.location,
          quantity: b.quantity_available,
          updatedAt: b.updated_at,
        }))
      : [];

  const invoiceSeen = new Set<number>();
  const pdfSources = data.price_history
    .filter((h) => h.invoice_id && !invoiceSeen.has(h.invoice_id))
    .map((h) => {
      invoiceSeen.add(h.invoice_id!);
      return {
        id: String(h.invoice_id),
        filename: h.invoice_filename ?? `invoice-${h.invoice_id}`,
        status: "completed" as const,
        invoiceDate: h.created_at,
        uploadedAt: h.created_at,
      };
    });

  return {
    id: String(data.id),
    name: data.product_name,
    normalizedName: data.normalized_name,
    hsnCode: data.hsn_code ?? "—",
    latestPriceUsd: data.latest_price ?? 0,
    latestInvoiceDate: data.latest_invoice_date,
    supplierName: data.supplier_name,
    quantityAvailable: latestQty,
    location: data.supplier_name ?? warehouses[0]?.location ?? "—",
    lastUpdatedAt: data.latest_invoice_date ?? data.updated_at,
    status: stockFromQuantity(latestQty),
    description: `Canonical key: ${data.normalized_name}. Prices from ingested commercial invoices.`,
    uom: "—",
    category:
      data.hsn_code?.startsWith("28") || data.hsn_code?.startsWith("29")
        ? "chemical"
        : "industrial",
    warehouses,
    pricingHistory: [...data.price_history].reverse().map((h) => ({
      date: h.created_at,
      priceUsd: h.unit_price,
      source: "invoice" as const,
      invoiceNumber: h.invoice_number,
      invoiceFilename: h.invoice_filename,
    })),
    updates: data.price_history.slice(0, 12).map((h) => ({
      id: String(h.id),
      at: h.created_at,
      type: "price_updated" as const,
      message: `Invoice ${h.invoice_number ?? h.invoice_filename ?? h.invoice_id}: $${h.unit_price}`,
    })),
    pdfSources,
  };
}

export async function getProductDetails(productId: string): Promise<ProductDetails> {
  const data = await apiFetch<ApiProductDetail>(`/products/${productId}`);
  return mapProductDetail(data);
}
