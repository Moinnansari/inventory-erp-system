"use client";

import * as React from "react";
import { cva, type VariantProps } from "class-variance-authority";

import { cn } from "@/lib/utils";

const badgeVariants = cva(
  "inline-flex items-center rounded-md border px-2.5 py-0.5 text-xs font-medium transition-colors",
  {
    variants: {
      variant: {
        default:
          "border-transparent bg-[hsl(var(--primary)/0.12)] text-[hsl(var(--primary))]",
        secondary:
          "border-transparent bg-[hsl(var(--secondary))] text-[hsl(var(--secondary-foreground))]",
        outline: "text-[hsl(var(--foreground))] border-[hsl(var(--border))]",
        success:
          "border-transparent bg-[hsl(158_84%_44%/0.16)] text-[hsl(158_84%_38%)] dark:text-[hsl(158_84%_52%)]",
        warning:
          "border-transparent bg-[hsl(45_93%_47%/0.18)] text-[hsl(45_93%_35%)] dark:text-[hsl(45_93%_60%)]",
        destructive:
          "border-transparent bg-[hsl(var(--destructive)/0.16)] text-[hsl(var(--destructive))]",
      },
    },
    defaultVariants: {
      variant: "default",
    },
  },
);

export interface BadgeProps
  extends React.HTMLAttributes<HTMLDivElement>,
    VariantProps<typeof badgeVariants> {}

export function Badge({ className, variant, ...props }: BadgeProps) {
  return (
    <div className={cn(badgeVariants({ variant }), className)} {...props} />
  );
}

