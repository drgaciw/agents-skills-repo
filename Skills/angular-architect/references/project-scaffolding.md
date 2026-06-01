# Angular Project Scaffolding Guide

## New Project Setup

### Standard Project

```bash
# Create new Angular project
ng new my-app --routing --style=scss --ssr=false

# With SSR (Server-Side Rendering)
ng new my-app --routing --style=scss --ssr

# Minimal (no testing framework)
ng new my-app --routing --style=scss --minimal
```

### Nx Monorepo

```bash
# Create Nx workspace with Angular
npx create-nx-workspace@latest my-org --preset=angular-standalone

# Or integrated monorepo
npx create-nx-workspace@latest my-org --preset=angular-monorepo

# Add Angular app to existing Nx workspace
nx g @nx/angular:app my-app

# Add Angular library
nx g @nx/angular:lib shared-ui --directory=libs/shared
```

## Project Structure Templates

### Small Project (1-3 developers)

```bash
# Generate structure
mkdir -p src/app/{core,shared,features,layout}
mkdir -p src/app/core/{auth,http,guards}
mkdir -p src/app/shared/{components,directives,pipes,utils}
mkdir -p src/app/layout/{header,footer,sidebar}
mkdir -p src/styles/{components,abstracts}

# Create index files
touch src/app/core/index.ts
touch src/app/shared/index.ts
```

**Structure:**
```
src/app/
├── core/
│   ├── auth/
│   │   ├── auth.service.ts
│   │   ├── auth.guard.ts
│   │   └── auth.interceptor.ts
│   ├── http/
│   │   ├── api.service.ts
│   │   └── error.interceptor.ts
│   └── index.ts
├── shared/
│   ├── components/
│   ├── directives/
│   ├── pipes/
│   └── index.ts
├── features/
│   ├── home/
│   ├── dashboard/
│   └── settings/
├── layout/
│   ├── header/
│   ├── sidebar/
│   └── layout.component.ts
├── app.component.ts
├── app.config.ts
└── app.routes.ts
```

### Medium Project (4-10 developers)

```bash
# Generate structure
mkdir -p src/app/{core,shared,features,layout}
mkdir -p src/app/core/{auth,http,guards,interceptors,services}
mkdir -p src/app/shared/{components,directives,pipes,utils,models}
mkdir -p src/app/features/{dashboard,users,products,orders,settings}

# Create feature structure for each feature
for feature in dashboard users products orders settings; do
  mkdir -p src/app/features/$feature/{components,services,models,guards}
  touch src/app/features/$feature/$feature.component.ts
  touch src/app/features/$feature/$feature.routes.ts
done
```

### Large Project / Enterprise (10+ developers)

Use Nx Monorepo with domain-driven library organization:

```bash
# Initialize Nx workspace
npx create-nx-workspace@latest enterprise --preset=angular-monorepo

cd enterprise

# Create applications
nx g @nx/angular:app main-portal
nx g @nx/angular:app admin-dashboard

# Create shared libraries
nx g @nx/angular:lib ui --directory=libs/shared --buildable
nx g @nx/angular:lib util --directory=libs/shared --buildable
nx g @nx/angular:lib data-access --directory=libs/shared --buildable

# Create domain libraries
for domain in customer order product; do
  nx g @nx/angular:lib feature-list --directory=libs/$domain
  nx g @nx/angular:lib feature-detail --directory=libs/$domain
  nx g @nx/angular:lib data-access --directory=libs/$domain
  nx g @nx/angular:lib util --directory=libs/$domain
done
```

## Essential Files

### tsconfig.json (Path Aliases)

```json
{
  "compilerOptions": {
    "baseUrl": "./",
    "paths": {
      "@core/*": ["src/app/core/*"],
      "@shared/*": ["src/app/shared/*"],
      "@features/*": ["src/app/features/*"],
      "@layout/*": ["src/app/layout/*"],
      "@env/*": ["src/environments/*"]
    }
  }
}
```

### .eslintrc.json

```json
{
  "root": true,
  "ignorePatterns": ["projects/**/*"],
  "overrides": [
    {
      "files": ["*.ts"],
      "extends": [
        "eslint:recommended",
        "plugin:@typescript-eslint/recommended",
        "plugin:@angular-eslint/recommended",
        "plugin:@angular-eslint/template/process-inline-templates"
      ],
      "rules": {
        "@angular-eslint/directive-selector": [
          "error",
          { "type": "attribute", "prefix": "app", "style": "camelCase" }
        ],
        "@angular-eslint/component-selector": [
          "error",
          { "type": "element", "prefix": "app", "style": "kebab-case" }
        ],
        "@typescript-eslint/no-explicit-any": "error",
        "@typescript-eslint/explicit-function-return-type": "warn"
      }
    },
    {
      "files": ["*.html"],
      "extends": [
        "plugin:@angular-eslint/template/recommended",
        "plugin:@angular-eslint/template/accessibility"
      ]
    }
  ]
}
```

### .prettierrc

```json
{
  "singleQuote": true,
  "trailingComma": "es5",
  "printWidth": 100,
  "tabWidth": 2,
  "semi": true,
  "bracketSpacing": true,
  "arrowParens": "avoid",
  "endOfLine": "lf"
}
```

### angular.json (Important Settings)

```json
{
  "projects": {
    "my-app": {
      "architect": {
        "build": {
          "options": {
            "outputPath": "dist/my-app",
            "index": "src/index.html",
            "main": "src/main.ts",
            "styles": ["src/styles/styles.scss"],
            "stylePreprocessorOptions": {
              "includePaths": ["src/styles"]
            },
            "budgets": [
              {
                "type": "initial",
                "maximumWarning": "500kb",
                "maximumError": "1mb"
              },
              {
                "type": "anyComponentStyle",
                "maximumWarning": "2kb",
                "maximumError": "4kb"
              }
            ]
          }
        }
      }
    }
  }
}
```

## Generator Commands

### Generate Feature Module

```bash
# Feature with routing
ng g @schematics/angular:module features/users --route users --module app

# Standalone component approach
ng g c features/users/users --standalone
ng g c features/users/components/user-list --standalone
ng g c features/users/components/user-detail --standalone
ng g c features/users/components/user-form --standalone
ng g s features/users/services/user
```

### Generate Core Services

```bash
# Auth
ng g s core/auth/auth
ng g g core/auth/auth --functional
ng g interceptor core/auth/auth --functional

# HTTP
ng g s core/http/api
ng g interceptor core/http/error --functional
ng g interceptor core/http/loading --functional
```

### Generate Shared Components

```bash
# UI Components
ng g c shared/components/button --standalone --export
ng g c shared/components/card --standalone --export
ng g c shared/components/modal --standalone --export
ng g c shared/components/spinner --standalone --export
ng g c shared/components/empty-state --standalone --export

# Directives
ng g d shared/directives/click-outside
ng g d shared/directives/auto-focus

# Pipes
ng g p shared/pipes/truncate
ng g p shared/pipes/relative-time
```

## Recommended Dependencies

### Essential

```bash
npm install @angular/material @angular/cdk
npm install @ngrx/signals  # If using NgRx signals
```

### Development

```bash
npm install -D @angular-eslint/schematics
npm install -D prettier eslint-config-prettier
npm install -D husky lint-staged
npm install -D @commitlint/cli @commitlint/config-conventional
```

### Testing

```bash
npm install -D @playwright/test
npm install -D cypress
npm install -D jest @types/jest jest-preset-angular
```

## Git Hooks Setup

### package.json scripts

```json
{
  "scripts": {
    "prepare": "husky install",
    "lint": "ng lint",
    "lint:fix": "ng lint --fix",
    "format": "prettier --write \"src/**/*.{ts,html,scss}\"",
    "format:check": "prettier --check \"src/**/*.{ts,html,scss}\"",
    "test": "ng test",
    "test:ci": "ng test --no-watch --code-coverage",
    "e2e": "playwright test",
    "build": "ng build",
    "build:prod": "ng build --configuration production"
  }
}
```

### .husky/pre-commit

```bash
#!/bin/sh
. "$(dirname "$0")/_/husky.sh"

npx lint-staged
```

### .lintstagedrc

```json
{
  "src/**/*.ts": ["eslint --fix", "prettier --write"],
  "src/**/*.html": ["prettier --write"],
  "src/**/*.scss": ["prettier --write"]
}
```

### commitlint.config.js

```javascript
module.exports = {
  extends: ['@commitlint/config-conventional'],
  rules: {
    'type-enum': [
      2,
      'always',
      ['feat', 'fix', 'docs', 'style', 'refactor', 'perf', 'test', 'chore', 'revert']
    ],
    'scope-enum': [
      2,
      'always',
      ['core', 'shared', 'auth', 'users', 'products', 'orders', 'settings', 'ci', 'deps']
    ]
  }
};
```

## CI/CD Pipeline Template

### GitHub Actions (.github/workflows/ci.yml)

```yaml
name: CI

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main, develop]

jobs:
  build-and-test:
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v4

      - name: Setup Node.js
        uses: actions/setup-node@v4
        with:
          node-version: '20'
          cache: 'npm'

      - name: Install dependencies
        run: npm ci

      - name: Lint
        run: npm run lint

      - name: Format check
        run: npm run format:check

      - name: Unit tests
        run: npm run test:ci

      - name: Build
        run: npm run build:prod

      - name: Upload coverage
        uses: codecov/codecov-action@v3
        with:
          files: ./coverage/lcov.info

  e2e:
    runs-on: ubuntu-latest
    needs: build-and-test

    steps:
      - uses: actions/checkout@v4

      - name: Setup Node.js
        uses: actions/setup-node@v4
        with:
          node-version: '20'
          cache: 'npm'

      - name: Install dependencies
        run: npm ci

      - name: Install Playwright
        run: npx playwright install --with-deps

      - name: Run E2E tests
        run: npm run e2e

      - name: Upload test results
        uses: actions/upload-artifact@v4
        if: failure()
        with:
          name: playwright-report
          path: playwright-report/
```
