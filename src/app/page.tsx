import Link from "next/link";
import { ArrowRight, PackageSearch } from "lucide-react";

import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

export default function Home() {
  return (
    <div className="min-h-dvh app-bg">
      <div className="mx-auto flex min-h-dvh w-full max-w-[1100px] items-center px-4 py-10">
        <Card className="w-full">
          <CardHeader>
            <CardTitle className="text-lg">Inventory ERP Frontend</CardTitle>
            <CardDescription>
              Internal dashboard scaffold. Product search is the primary feature.
            </CardDescription>
          </CardHeader>
          <CardContent className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
            <div className="text-sm text-[hsl(var(--muted-foreground))]">
              Go to the dashboard shell or jump straight into product search.
            </div>
            <div className="flex gap-2">
              <Button asChild variant="secondary">
                <Link href="/dashboard">
                  Go to dashboard <ArrowRight className="ml-1 h-4 w-4" />
                </Link>
              </Button>
              <Button asChild>
                <Link href="/products">
                  <PackageSearch className="h-4 w-4" />
                  Product search
                </Link>
              </Button>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
