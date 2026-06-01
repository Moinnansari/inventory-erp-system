"use client";

import * as React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  BarChart3,
  FileDown,
  LayoutDashboard,
  PackageSearch,
  Settings,
  UploadCloud,
  Warehouse,
} from "lucide-react";

import { cn } from "@/lib/utils";
import { ThemeToggle } from "@/components/theme-toggle";

type NavItem = {
  title: string;
  href: string;
  icon: React.ComponentType<{ className?: string }>;
};

const nav: NavItem[] = [
  { title: "Dashboard", href: "/dashboard", icon: LayoutDashboard },
  { title: "Product Search", href: "/products", icon: PackageSearch },
  { title: "PDF Uploads", href: "/uploads", icon: UploadCloud },
  { title: "Inventory", href: "/inventory", icon: Warehouse },
  { title: "Reports", href: "/reports", icon: FileDown },
  { title: "Settings", href: "/settings", icon: Settings },
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();

  return (
    <div className="min-h-dvh app-bg">
      <div className="mx-auto flex w-full max-w-[1400px] gap-4 p-3 sm:p-4">
        <aside className="glass sticky top-3 hidden h-[calc(100dvh-24px)] w-64 shrink-0 rounded-[var(--radius)] p-3 md:block">
          <div className="flex items-center gap-2 px-2 py-2">
            <div className="grid h-9 w-9 place-items-center rounded-xl bg-[hsl(var(--primary)/0.14)] text-[hsl(var(--primary))]">
              <BarChart3 className="h-5 w-5" />
            </div>
            <div className="leading-tight">
              <div className="text-sm font-semibold">Inventory ERP</div>
              <div className="text-xs text-[hsl(var(--muted-foreground))]">
                Internal dashboard
              </div>
            </div>
          </div>

          <nav className="mt-3 grid gap-1">
            {nav.map((item) => {
              const active =
                pathname === item.href || pathname.startsWith(item.href + "/");
              const Icon = item.icon;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={cn(
                    "flex items-center gap-2 rounded-lg px-3 py-2 text-sm transition-colors",
                    active
                      ? "bg-[hsl(var(--primary)/0.14)] text-[hsl(var(--foreground))]"
                      : "text-[hsl(var(--muted-foreground))] hover:bg-[hsl(var(--accent))] hover:text-[hsl(var(--foreground))]",
                  )}
                >
                  <Icon className="h-4 w-4" />
                  {item.title}
                </Link>
              );
            })}
          </nav>
        </aside>

        <div className="min-w-0 flex-1">
          <header className="glass sticky top-3 z-20 rounded-[var(--radius)] px-3 py-2 sm:px-4">
            <div className="flex items-center justify-between gap-3">
              <div className="min-w-0">
                <div className="truncate text-sm font-semibold">
                  {nav.find((n) => pathname.startsWith(n.href))?.title ??
                    "Dashboard"}
                </div>
                <div className="truncate text-xs text-[hsl(var(--muted-foreground))]">
                  Search-first inventory & product insights
                </div>
              </div>
              <div className="flex items-center gap-2">
                <ThemeToggle />
              </div>
            </div>
          </header>

          <main className="mt-4 pb-10">{children}</main>
        </div>
      </div>
    </div>
  );
}

