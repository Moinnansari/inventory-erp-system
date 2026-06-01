"use client";

import * as React from "react";
import { useRouter } from "next/navigation";
import {
  type ColumnDef,
  type SortingState,
  flexRender,
  getCoreRowModel,
  getFilteredRowModel,
  getPaginationRowModel,
  getSortedRowModel,
  useReactTable,
} from "@tanstack/react-table";
import { ArrowDown, ArrowUp, ChevronsUpDown } from "lucide-react";

import type { Product } from "@/types/product";
import { Checkbox } from "@/components/ui/checkbox";
import { cn } from "@/lib/utils";

function SortIcon({ state }: { state: false | "asc" | "desc" }) {
  if (state === "asc") return <ArrowUp className="h-3.5 w-3.5" />;
  if (state === "desc") return <ArrowDown className="h-3.5 w-3.5" />;
  return <ChevronsUpDown className="h-3.5 w-3.5 opacity-60" />;
}

function formatDate(iso: string | null) {
  if (!iso) return "—";
  return new Date(iso).toLocaleDateString(undefined, {
    year: "numeric",
    month: "short",
    day: "numeric",
  });
}

const columns: ColumnDef<Product>[] = [
  {
    id: "select",
    header: ({ table }) => (
      <Checkbox
        checked={table.getIsAllPageRowsSelected()}
        onCheckedChange={(v) => table.toggleAllPageRowsSelected(!!v)}
        aria-label="Select all rows"
      />
    ),
    cell: ({ row }) => (
      <Checkbox
        checked={row.getIsSelected()}
        onCheckedChange={(v) => row.toggleSelected(!!v)}
        onClick={(e) => e.stopPropagation()}
        aria-label="Select row"
      />
    ),
    enableSorting: false,
    enableResizing: false,
    size: 36,
  },
  {
    accessorKey: "name",
    header: "Product Name",
    cell: ({ row }) => (
      <div className="min-w-[240px]">
        <div className="font-medium">{row.original.name}</div>
        {row.original.normalizedName ? (
          <div className="text-xs text-[hsl(var(--muted-foreground))]">
            {row.original.normalizedName}
          </div>
        ) : null}
      </div>
    ),
    size: 320,
  },
  { accessorKey: "hsnCode", header: "HSN", size: 120 },
  {
    accessorKey: "latestPriceUsd",
    header: "Latest Price",
    cell: ({ getValue }) => (
      <div className="font-medium tabular-nums">${getValue<number>().toFixed(2)}</div>
    ),
    size: 120,
  },
  {
    accessorKey: "latestInvoiceDate",
    header: "Latest Invoice",
    cell: ({ row }) => (
      <div className="text-xs tabular-nums">
        {formatDate(row.original.latestInvoiceDate)}
      </div>
    ),
    size: 140,
  },
  {
    accessorKey: "supplierName",
    header: "Supplier",
    cell: ({ row }) => (
      <div className="max-w-[180px] truncate text-sm">
        {row.original.supplierName ?? "—"}
      </div>
    ),
    size: 180,
  },
];

export function ProductsTable({
  data,
  onRowClick,
}: {
  data: Product[];
  onRowClick?: (product: Product) => void;
}) {
  const router = useRouter();
  const [sorting, setSorting] = React.useState<SortingState>([]);
  const [rowSelection, setRowSelection] = React.useState({});

  const table = useReactTable({
    data,
    columns,
    state: { sorting, rowSelection },
    enableRowSelection: true,
    columnResizeMode: "onChange",
    onSortingChange: setSorting,
    onRowSelectionChange: setRowSelection,
    getCoreRowModel: getCoreRowModel(),
    getSortedRowModel: getSortedRowModel(),
    getFilteredRowModel: getFilteredRowModel(),
    getPaginationRowModel: getPaginationRowModel(),
    initialState: { pagination: { pageSize: 10 } },
  });

  return (
    <div className="glass overflow-hidden rounded-[var(--radius)]">
      <div className="overflow-auto">
        <table className="w-full border-collapse text-sm">
          <thead className="sticky top-0 z-10 bg-[hsl(var(--glass-bg))] backdrop-blur">
            {table.getHeaderGroups().map((hg) => (
              <tr key={hg.id} className="border-b border-[hsl(var(--border))]">
                {hg.headers.map((header) => {
                  const canSort = header.column.getCanSort();
                  const sortState = header.column.getIsSorted();
                  return (
                    <th
                      key={header.id}
                      style={{ width: header.getSize() }}
                      className={cn(
                        "relative h-11 select-none whitespace-nowrap px-3 text-left align-middle font-medium text-[hsl(var(--muted-foreground))]",
                        canSort && "cursor-pointer",
                      )}
                      onClick={canSort ? header.column.getToggleSortingHandler() : undefined}
                    >
                      <div className="flex items-center gap-2">
                        {header.isPlaceholder
                          ? null
                          : flexRender(header.column.columnDef.header, header.getContext())}
                        {canSort ? <SortIcon state={sortState as "asc" | "desc" | false} /> : null}
                      </div>
                      {header.column.getCanResize() ? (
                        <div
                          onMouseDown={header.getResizeHandler()}
                          onTouchStart={header.getResizeHandler()}
                          className={cn(
                            "absolute right-0 top-0 h-full w-1 cursor-col-resize touch-none select-none",
                            header.column.getIsResizing()
                              ? "bg-[hsl(var(--primary)/0.5)]"
                              : "hover:bg-[hsl(var(--primary)/0.25)]",
                          )}
                        />
                      ) : null}
                    </th>
                  );
                })}
              </tr>
            ))}
          </thead>
          <tbody>
            {table.getRowModel().rows.map((row) => (
              <tr
                key={row.id}
                data-state={row.getIsSelected() ? "selected" : undefined}
                className="cursor-pointer border-b border-[hsl(var(--border))] transition-colors hover:bg-[hsl(var(--accent))]"
                onClick={() => {
                  if (onRowClick) onRowClick(row.original);
                  else router.push(`/products/${row.original.id}`);
                }}
              >
                {row.getVisibleCells().map((cell) => (
                  <td key={cell.id} className="p-3 align-middle">
                    {flexRender(cell.column.columnDef.cell, cell.getContext())}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="flex items-center justify-between gap-2 border-t border-[hsl(var(--border))] px-3 py-2 text-sm">
        <div className="text-xs text-[hsl(var(--muted-foreground))]">
          {table.getFilteredRowModel().rows.length} products
        </div>
        <div className="flex items-center gap-2">
          <button
            type="button"
            className="rounded-md border border-[hsl(var(--border))] px-3 py-1 hover:bg-[hsl(var(--accent))] disabled:opacity-50"
            onClick={() => table.previousPage()}
            disabled={!table.getCanPreviousPage()}
          >
            Prev
          </button>
          <span className="text-xs text-[hsl(var(--muted-foreground))] tabular-nums">
            Page {table.getState().pagination.pageIndex + 1} of {table.getPageCount()}
          </span>
          <button
            type="button"
            className="rounded-md border border-[hsl(var(--border))] px-3 py-1 hover:bg-[hsl(var(--accent))] disabled:opacity-50"
            onClick={() => table.nextPage()}
            disabled={!table.getCanNextPage()}
          >
            Next
          </button>
        </div>
      </div>
    </div>
  );
}
