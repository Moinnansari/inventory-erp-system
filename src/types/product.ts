export type StockStatus = "in_stock" | "low_stock" | "out_of_stock";

export type Product = {
  id: string;
  name: string;
  normalizedName?: string;
  hsnCode: string;
  latestPriceUsd: number;
  latestInvoiceDate: string | null;
  supplierName: string | null;
  quantityAvailable: number;
  location: string;
  lastUpdatedAt: string;
  status: StockStatus;
};

export type ProductWarehouseStock = {
  location: string;
  quantity: number;
  updatedAt: string;
};

export type ProductPricePoint = {
  date: string;
  priceUsd: number;
  source: "invoice" | "manual" | "adjustment";
  invoiceNumber?: string | null;
  invoiceFilename?: string | null;
};

export type ProductUpdateEvent = {
  id: string;
  at: string;
  type: "upload_processed" | "inventory_adjusted" | "stock_moved" | "price_updated";
  message: string;
};

export type ProductPdfSource = {
  id: string;
  filename: string;
  status: "processing" | "completed" | "failed";
  invoiceDate: string;
  uploadedAt: string;
};

export type ProductDetails = Product & {
  description: string;
  uom: string;
  category: string;
  warehouses: ProductWarehouseStock[];
  pricingHistory: ProductPricePoint[];
  updates: ProductUpdateEvent[];
  pdfSources: ProductPdfSource[];
};

export type ProductSearchFilters = {
  query: string;
  hsn?: string;
  location?: string;
  minPrice?: number;
  maxPrice?: number;
};
