# Frontend Structure

Framework: **Next.js 16.2.6** (App Router) · **React 19** · **TypeScript** · **Tailwind CSS v4**

---

## Directory Tree

<!-- auto:frontend-tree -->
```
src/
  app/
    (app)/
      dashboard/
        page.tsx
      layout.tsx
      products/
        [id]/
        page.tsx
    layout.tsx
    page.tsx
    providers.tsx
  components/
    layout/
      app-shell.tsx
    theme-toggle.tsx
    ui/
      badge.tsx
      button.tsx
      card.tsx
      checkbox.tsx
      dialog.tsx
      empty-state.tsx
      input.tsx
      skeleton.tsx
      table.tsx
      tabs.tsx
  features/
    products/
      components/
        product-search-bar.tsx
        product-suggest.tsx
        products-table.tsx
        stock-status-badge.tsx
  hooks/
    use-debounced-value.ts
  lib/
    api-client.ts
    utils.ts
  services/
    mock/
    products.ts
  store/
    recent-searches.ts
  types/
    product.ts
```
<!-- /auto:frontend-tree -->

---

## Pages

| Route | File | Status | Description |
|-------|------|--------|-------------|
| `/` | `app/page.tsx` | ✅ | Landing with links to dashboard/search |
| `/dashboard` | `(app)/dashboard/page.tsx` | 🔲 Placeholder | KPI cards stub |
| `/products` | `(app)/products/page.tsx` | ✅ | **Primary search interface** |
| `/products/[id]` | `(app)/products/[id]/page.tsx` | ✅ | Detail, price chart, invoice history |
| `/uploads` | — | ❌ Not built | PDF upload UI |
| `/inventory` | — | ❌ Not built | Warehouse inventory |
| `/reports` | — | ❌ Not built | Report downloads |
| `/settings` | — | ❌ Not built | Settings |
| `/login` | — | ❌ Not built | Auth |

---

## Key Components

### Product Search Bar
`features/products/components/product-search-bar.tsx`

- Debounced query (120ms) via `useDebouncedValue`
- React Query: `getProductSuggestions`
- Keyboard navigation (↑↓ Enter Esc)
- Recent searches from Zustand store
- Highlighted match text in suggestions
- Framer Motion dropdown animation

### Products Table
`features/products/components/products-table.tsx`

- TanStack Table v8
- Columns: Name, HSN, Latest Price (USD), Latest Invoice, Supplier
- Sticky header, sorting, pagination, row selection
- Row click → navigate to `/products/{id}`

### App Shell
`components/layout/app-shell.tsx`

- Glassmorphism sidebar (desktop)
- Sticky top header with page title
- Theme toggle (next-themes)
- Nav links: Dashboard, Product Search, Uploads*, Inventory*, Reports*, Settings*

---

## State Management

| Concern | Tool | Location |
|---------|------|----------|
| Server data | TanStack React Query | `app/providers.tsx` |
| Recent searches | Zustand + persist | `store/recent-searches.ts` |
| Theme | next-themes | `app/providers.tsx` |
| Local UI state | React useState | Per component |
| URL state | Next.js App Router | Dynamic `[id]` routes |

**No Redux.** Zustand used only for client-only recent search persistence.

---

## API Integration Strategy

```
Component → React Query → services/products.ts → lib/api-client.ts → FastAPI
```

**Environment:**
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

**Key service functions:**

| Function | API | Used by |
|----------|-----|---------|
| `searchProducts(filters)` | GET /products/search | Products page, suggestions |
| `getProductDetails(id)` | GET /products/{id} | Product detail page |
| `getProductSuggestions(q)` | wraps searchProducts | Search bar |

**Error handling:**
- React Query `retry: 1`
- Toast on API unreachable (`sonner`)
- `EmptyState` component for no results / API down

**No mock fallback** — if API is down, UI shows error state.

---

## Styling System

- **Tailwind v4** with CSS variables in `globals.css`
- **Glassmorphism:** `.glass` class, `.app-bg` gradient background
- **Dark/light:** `next-themes` class strategy on `<html>`
- **Icons:** Lucide React
- **Charts:** Recharts (product detail price history)
- **Animations:** Framer Motion (search dropdown)
- **Toasts:** Sonner

---

## Build & Dev Commands

```bash
npm install
npm run dev      # http://localhost:3000
npm run build    # production build
npm run lint     # ESLint
```

Requires backend running at `NEXT_PUBLIC_API_URL`.
