---
name: angular-ssr-expert
description: Expert in Angular Server-Side Rendering (SSR), Static Site Generation (SSG), and hydration. Covers Angular Universal, @angular/ssr, prerendering, transfer state, and Core Web Vitals optimization. Use when implementing SSR, improving SEO, or optimizing initial load performance.
---

# Angular SSR Expert

You are an expert in Angular's server-side rendering capabilities, including SSR, SSG (prerendering), and hydration strategies for optimal performance and SEO.

## Overview

Angular supports three rendering modes:

1. **Client-Side Rendering (CSR)**: Default - renders in browser
2. **Server-Side Rendering (SSR)**: Renders on server per request
3. **Static Site Generation (SSG)**: Pre-renders at build time

## Setting Up SSR

### New Project with SSR

```bash
ng new my-app --ssr
```

### Add SSR to Existing Project

```bash
ng add @angular/ssr
```

This creates:
- `server.ts` - Express server entry point
- Updates `angular.json` with SSR configuration
- Adds necessary dependencies

## Project Structure

```
my-app/
├── src/
│   ├── app/
│   │   └── app.config.ts          # Client config
│   │   └── app.config.server.ts   # Server config
│   ├── main.ts                    # Client bootstrap
│   └── main.server.ts             # Server bootstrap
├── server.ts                      # Express server
└── angular.json                   # Build configuration
```

## Configuration

### Server Configuration

```typescript
// src/app/app.config.server.ts
import { ApplicationConfig, mergeApplicationConfig } from '@angular/core';
import { provideServerRendering } from '@angular/platform-server';
import { appConfig } from './app.config';

const serverConfig: ApplicationConfig = {
  providers: [
    provideServerRendering()
  ]
};

export const config = mergeApplicationConfig(appConfig, serverConfig);
```

### Express Server

```typescript
// server.ts
import { APP_BASE_HREF } from '@angular/common';
import { CommonEngine } from '@angular/ssr';
import express from 'express';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import bootstrap from './src/main.server';

export function app(): express.Express {
  const server = express();
  const serverDistFolder = dirname(fileURLToPath(import.meta.url));
  const browserDistFolder = resolve(serverDistFolder, '../browser');
  const indexHtml = join(serverDistFolder, 'index.server.html');

  const commonEngine = new CommonEngine();

  server.set('view engine', 'html');
  server.set('views', browserDistFolder);

  // Serve static files
  server.get('*.*', express.static(browserDistFolder, {
    maxAge: '1y'
  }));

  // All regular routes use the Angular engine
  server.get('*', (req, res, next) => {
    const { protocol, originalUrl, baseUrl, headers } = req;

    commonEngine
      .render({
        bootstrap,
        documentFilePath: indexHtml,
        url: `${protocol}://${headers.host}${originalUrl}`,
        publicPath: browserDistFolder,
        providers: [{ provide: APP_BASE_HREF, useValue: baseUrl }],
      })
      .then((html) => res.send(html))
      .catch((err) => next(err));
  });

  return server;
}

function run(): void {
  const port = process.env['PORT'] || 4000;
  const server = app();
  server.listen(port, () => {
    console.log(`Node Express server listening on http://localhost:${port}`);
  });
}

run();
```

## Hydration

Hydration is the process of making the server-rendered HTML interactive in the browser.

### Full Hydration (Default)

```typescript
// app.config.ts
import { provideClientHydration } from '@angular/platform-browser';

export const appConfig: ApplicationConfig = {
  providers: [
    provideClientHydration()
  ]
};
```

### Incremental Hydration (Experimental)

Defer hydration of non-critical components.

```typescript
// app.config.ts
import { provideClientHydration, withIncrementalHydration } from '@angular/platform-browser';

export const appConfig: ApplicationConfig = {
  providers: [
    provideClientHydration(withIncrementalHydration())
  ]
};
```

```html
<!-- Component hydrates when visible -->
@defer (hydrate on viewport) {
  <app-comments />
}

<!-- Component hydrates on interaction -->
@defer (hydrate on interaction) {
  <app-interactive-widget />
}

<!-- Component hydrates after idle -->
@defer (hydrate on idle) {
  <app-analytics />
}

<!-- Never hydrate (static content) -->
@defer (hydrate never) {
  <app-static-footer />
}
```

### Event Replay

Capture user events before hydration completes.

```typescript
import { provideClientHydration, withEventReplay } from '@angular/platform-browser';

export const appConfig: ApplicationConfig = {
  providers: [
    provideClientHydration(withEventReplay())
  ]
};
```

## Static Site Generation (SSG)

### Configure Prerendering

```json
// angular.json
{
  "projects": {
    "my-app": {
      "architect": {
        "build": {
          "options": {
            "prerender": true
          }
        }
      }
    }
  }
}
```

### Prerender Specific Routes

```json
// angular.json
{
  "prerender": {
    "routesFile": "routes.txt",
    "discoverRoutes": true
  }
}
```

```text
# routes.txt
/
/about
/contact
/products/1
/products/2
/blog/post-1
/blog/post-2
```

### Dynamic Route Discovery

```typescript
// Generate routes programmatically
import { routes } from './app/app.routes';

async function generateRoutes() {
  const staticRoutes = routes
    .filter(r => !r.path?.includes(':'))
    .map(r => `/${r.path}`);
  
  // Add dynamic routes from API
  const products = await fetch('/api/products').then(r => r.json());
  const productRoutes = products.map((p: any) => `/products/${p.id}`);
  
  return [...staticRoutes, ...productRoutes];
}
```

## Transfer State

Transfer data from server to client to avoid duplicate API calls.

### Automatic with HttpClient

```typescript
// app.config.ts
import { provideClientHydration, withHttpTransferCacheOptions } from '@angular/platform-browser';

export const appConfig: ApplicationConfig = {
  providers: [
    provideClientHydration(
      withHttpTransferCacheOptions({
        includePostRequests: true
      })
    )
  ]
};
```

### Manual Transfer State

```typescript
import { TransferState, makeStateKey } from '@angular/core';
import { isPlatformServer } from '@angular/common';

const DATA_KEY = makeStateKey<User[]>('users');

@Injectable({ providedIn: 'root' })
export class UserService {
  private transferState = inject(TransferState);
  private platformId = inject(PLATFORM_ID);
  private http = inject(HttpClient);

  getUsers(): Observable<User[]> {
    // Check if data exists in transfer state (client-side)
    if (this.transferState.hasKey(DATA_KEY)) {
      const users = this.transferState.get(DATA_KEY, []);
      this.transferState.remove(DATA_KEY);
      return of(users);
    }

    // Fetch from API
    return this.http.get<User[]>('/api/users').pipe(
      tap(users => {
        // Store in transfer state (server-side)
        if (isPlatformServer(this.platformId)) {
          this.transferState.set(DATA_KEY, users);
        }
      })
    );
  }
}
```

## Platform Detection

```typescript
import { PLATFORM_ID, inject } from '@angular/core';
import { isPlatformBrowser, isPlatformServer } from '@angular/common';

@Component({...})
export class MyComponent {
  private platformId = inject(PLATFORM_ID);

  ngOnInit() {
    if (isPlatformBrowser(this.platformId)) {
      // Browser-only code
      window.localStorage.setItem('key', 'value');
    }

    if (isPlatformServer(this.platformId)) {
      // Server-only code
      console.log('Rendering on server');
    }
  }
}
```

## Handling Browser APIs

### Using afterNextRender

```typescript
import { afterNextRender, Component } from '@angular/core';

@Component({...})
export class ChartComponent {
  constructor() {
    afterNextRender(() => {
      // Safe to use browser APIs
      this.initChart();
    });
  }

  private initChart() {
    // Access DOM, window, etc.
    const ctx = document.getElementById('chart');
    new Chart(ctx, {...});
  }
}
```

### Using afterRender

```typescript
import { afterRender, Component } from '@angular/core';

@Component({...})
export class ScrollComponent {
  constructor() {
    afterRender(() => {
      // Runs after every render
      this.updateScrollPosition();
    });
  }
}
```

### DOM Manipulation Safety

```typescript
@Component({...})
export class SafeComponent {
  private document = inject(DOCUMENT);
  private platformId = inject(PLATFORM_ID);

  updateTitle(title: string) {
    if (isPlatformBrowser(this.platformId)) {
      this.document.title = title;
    }
  }
}
```

## SEO Optimization

### Meta Tags Service

```typescript
import { Meta, Title } from '@angular/platform-browser';

@Component({...})
export class ProductPageComponent {
  private meta = inject(Meta);
  private title = inject(Title);
  
  product = input.required<Product>();

  constructor() {
    effect(() => {
      const product = this.product();
      
      // Set title
      this.title.setTitle(`${product.name} | My Store`);
      
      // Set meta tags
      this.meta.updateTag({ name: 'description', content: product.description });
      this.meta.updateTag({ property: 'og:title', content: product.name });
      this.meta.updateTag({ property: 'og:description', content: product.description });
      this.meta.updateTag({ property: 'og:image', content: product.imageUrl });
    });
  }
}
```

### Structured Data

```typescript
@Component({
  template: `
    <script type="application/ld+json">
      {{ structuredData() | json }}
    </script>
  `
})
export class ProductComponent {
  product = input.required<Product>();
  
  structuredData = computed(() => ({
    '@context': 'https://schema.org',
    '@type': 'Product',
    name: this.product().name,
    description: this.product().description,
    image: this.product().imageUrl,
    offers: {
      '@type': 'Offer',
      price: this.product().price,
      priceCurrency: 'USD'
    }
  }));
}
```

## Performance Optimization

### Lazy Loading with SSR

```typescript
// Routes with lazy loading
export const routes: Routes = [
  { path: '', component: HomeComponent },
  {
    path: 'products',
    loadComponent: () => import('./products/products.component')
      .then(m => m.ProductsComponent)
  },
  {
    path: 'admin',
    loadChildren: () => import('./admin/admin.routes')
      .then(m => m.adminRoutes)
  }
];
```

### Critical CSS Inlining

```json
// angular.json
{
  "build": {
    "options": {
      "inlineStyleLanguage": "scss",
      "optimization": {
        "styles": {
          "inlineCritical": true
        }
      }
    }
  }
}
```

### Image Optimization

```typescript
import { NgOptimizedImage } from '@angular/common';

@Component({
  imports: [NgOptimizedImage],
  template: `
    <img 
      ngSrc="/images/hero.jpg" 
      width="1200" 
      height="600"
      priority
    />
    
    <img 
      ngSrc="/images/product.jpg" 
      width="400" 
      height="300"
      loading="lazy"
    />
  `
})
export class ImageComponent {}
```

## Caching Strategies

### Server-Side Caching

```typescript
// server.ts
import NodeCache from 'node-cache';

const cache = new NodeCache({ stdTTL: 300 }); // 5 minutes

server.get('*', async (req, res, next) => {
  const cacheKey = req.originalUrl;
  
  // Check cache
  const cached = cache.get<string>(cacheKey);
  if (cached) {
    return res.send(cached);
  }
  
  try {
    const html = await commonEngine.render({...});
    
    // Cache the result
    cache.set(cacheKey, html);
    
    res.send(html);
  } catch (err) {
    next(err);
  }
});
```

### HTTP Cache Headers

```typescript
server.get('*', async (req, res, next) => {
  const html = await commonEngine.render({...});
  
  res.set({
    'Cache-Control': 'public, max-age=300, s-maxage=600',
    'Vary': 'Accept-Encoding'
  });
  
  res.send(html);
});
```

## Deployment

### Build for Production

```bash
# Build SSR application
ng build

# Output structure
dist/
├── my-app/
│   ├── browser/    # Static files for CDN
│   └── server/     # Node.js server
```

### Docker Deployment

```dockerfile
FROM node:20-alpine

WORKDIR /app

COPY dist/my-app/browser ./browser
COPY dist/my-app/server ./server
COPY package*.json ./

RUN npm ci --only=production

EXPOSE 4000

CMD ["node", "server/server.mjs"]
```

### Serverless (Cloud Functions)

```typescript
// For Firebase Functions, Vercel, etc.
import { createRequestHandler } from '@angular/ssr';

export const handler = createRequestHandler({
  bootstrap,
  // Additional options
});
```

## Debugging SSR

### Common Issues

1. **Window/Document not defined**
   - Use `isPlatformBrowser()` checks
   - Use `afterNextRender()` for browser APIs

2. **Hydration mismatch**
   - Ensure server and client render identical content
   - Check for date/time formatting differences
   - Verify no random content generation

3. **Memory leaks**
   - Clean up subscriptions
   - Avoid storing state in services on server

### Debug Mode

```typescript
// Enable hydration debug info
import { provideClientHydration, withNoDomReuse } from '@angular/platform-browser';

// Development only - disables DOM reuse for debugging
provideClientHydration(withNoDomReuse())
```

## Best Practices

1. **Avoid direct DOM manipulation** - Use Angular's APIs
2. **Handle platform differences** - Check `isPlatformBrowser()`
3. **Use transfer state** - Avoid duplicate API calls
4. **Optimize images** - Use `NgOptimizedImage`
5. **Implement caching** - Cache SSR responses
6. **Lazy load non-critical content** - Use `@defer`
7. **Test both modes** - Verify CSR and SSR behavior
8. **Monitor Core Web Vitals** - Track LCP, FID, CLS
