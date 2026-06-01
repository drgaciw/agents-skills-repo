# Angular/TypeScript Type Validation Tools Comparison

## Overview

| Tool | Approach | Bundle Size | Performance | Schema First | TS Types |
|------|----------|-------------|-------------|--------------|----------|
| Zod | Schema-based | ~12KB | Fast | Yes | Inferred |
| io-ts | Codec-based | ~8KB | Fast | Yes | Inferred |
| Yup | Schema-based | ~15KB | Moderate | Yes | Requires @types |
| Joi | Schema-based | ~30KB | Moderate | Yes | Requires @types |
| class-validator | Decorator-based | ~20KB | Fast | No | Classes |
| Valibot | Schema-based | ~1KB | Fast | Yes | Inferred |
| ArkType | Type-syntax | ~5KB | Fast | Yes | Inferred |

## Zod

### Installation

```bash
npm install zod
```

### Features

- Zero dependencies
- TypeScript-first
- Schema inference
- Composable
- Excellent error messages
- Transform/refine support

### Usage

```typescript
import { z } from 'zod';

// Basic schema
const UserSchema = z.object({
  id: z.string().uuid(),
  name: z.string().min(2).max(100),
  email: z.string().email(),
  age: z.number().int().positive().optional(),
  role: z.enum(['admin', 'user', 'guest']),
  tags: z.array(z.string()).default([]),
  metadata: z.record(z.string(), z.unknown()).optional()
});

// Type inference
type User = z.infer<typeof UserSchema>;

// Validation
const result = UserSchema.safeParse(data);
if (result.success) {
  const user: User = result.data;
} else {
  console.error(result.error.format());
}

// Transformations
const DateStringSchema = z.string()
  .datetime()
  .transform(str => new Date(str));

// Refinements
const PasswordSchema = z.string()
  .min(8)
  .refine(val => /[A-Z]/.test(val), 'Must contain uppercase')
  .refine(val => /[0-9]/.test(val), 'Must contain number');

// Unions & Discriminated Unions
const ResponseSchema = z.discriminatedUnion('status', [
  z.object({ status: z.literal('success'), data: UserSchema }),
  z.object({ status: z.literal('error'), message: z.string() })
]);

// Recursive schemas
const CategorySchema: z.ZodType<Category> = z.lazy(() =>
  z.object({
    name: z.string(),
    children: z.array(CategorySchema).optional()
  })
);

// Preprocessing
const NumberFromString = z.preprocess(
  val => typeof val === 'string' ? parseFloat(val) : val,
  z.number()
);
```

### Angular Integration

```typescript
// Form validation service
@Injectable({ providedIn: 'root' })
export class ValidationService {
  validate<T>(schema: z.ZodSchema<T>, data: unknown): ValidationResult<T> {
    const result = schema.safeParse(data);
    if (result.success) {
      return { valid: true, data: result.data };
    }
    return {
      valid: false,
      errors: result.error.issues.map(issue => ({
        path: issue.path.join('.'),
        message: issue.message
      }))
    };
  }
}

// API response validation
@Injectable({ providedIn: 'root' })
export class UserApiService {
  private http = inject(HttpClient);

  getUsers(): Observable<User[]> {
    return this.http.get('/api/users').pipe(
      map(data => z.array(UserSchema).parse(data))
    );
  }
}
```

## io-ts

### Installation

```bash
npm install io-ts fp-ts
```

### Features

- Functional programming approach
- Bidirectional codecs (encode/decode)
- Excellent TypeScript integration
- Composable with fp-ts

### Usage

```typescript
import * as t from 'io-ts';
import { isRight } from 'fp-ts/Either';
import { PathReporter } from 'io-ts/PathReporter';

// Codecs
const UserCodec = t.type({
  id: t.string,
  name: t.string,
  email: t.string,
  age: t.union([t.number, t.undefined]),
  role: t.union([t.literal('admin'), t.literal('user'), t.literal('guest')])
});

// Type inference
type User = t.TypeOf<typeof UserCodec>;

// Validation
const result = UserCodec.decode(data);
if (isRight(result)) {
  const user: User = result.right;
} else {
  const errors = PathReporter.report(result);
}

// Custom codecs
const DateFromString = new t.Type<Date, string, unknown>(
  'DateFromString',
  (u): u is Date => u instanceof Date,
  (u, c) => {
    const date = new Date(String(u));
    return isNaN(date.getTime()) ? t.failure(u, c) : t.success(date);
  },
  date => date.toISOString()
);

// Branded types
interface PositiveNumberBrand {
  readonly PositiveNumber: unique symbol;
}
const PositiveNumber = t.brand(
  t.number,
  (n): n is t.Branded<number, PositiveNumberBrand> => n > 0,
  'PositiveNumber'
);
```

## Yup

### Installation

```bash
npm install yup
```

### Features

- Familiar API (similar to Joi)
- Good async support
- Schema casting
- Conditional validation

### Usage

```typescript
import * as yup from 'yup';

// Schema definition
const userSchema = yup.object({
  id: yup.string().uuid().required(),
  name: yup.string().min(2).max(100).required(),
  email: yup.string().email().required(),
  age: yup.number().positive().integer(),
  role: yup.string().oneOf(['admin', 'user', 'guest']).required()
});

// Type inference
type User = yup.InferType<typeof userSchema>;

// Validation
try {
  const user = await userSchema.validate(data);
} catch (error) {
  if (error instanceof yup.ValidationError) {
    console.error(error.errors);
  }
}

// Conditional validation
const formSchema = yup.object({
  hasAddress: yup.boolean(),
  address: yup.string().when('hasAddress', {
    is: true,
    then: schema => schema.required(),
    otherwise: schema => schema.optional()
  })
});

// Transforms
const trimmedString = yup.string().transform(val => val?.trim());
```

## class-validator

### Installation

```bash
npm install class-validator class-transformer
```

### Features

- Decorator-based
- Works with class instances
- Good for NestJS/Angular
- Supports custom validators

### Usage

```typescript
import { 
  IsString, IsEmail, IsOptional, IsEnum, 
  Min, Max, ValidateNested, IsArray, 
  validate, ValidationError 
} from 'class-validator';
import { Type, plainToClass } from 'class-transformer';

enum UserRole {
  Admin = 'admin',
  User = 'user',
  Guest = 'guest'
}

class Address {
  @IsString()
  street: string;

  @IsString()
  city: string;
}

class User {
  @IsString()
  id: string;

  @IsString()
  @Min(2)
  @Max(100)
  name: string;

  @IsEmail()
  email: string;

  @IsOptional()
  @IsNumber()
  @Min(0)
  age?: number;

  @IsEnum(UserRole)
  role: UserRole;

  @ValidateNested()
  @Type(() => Address)
  address: Address;

  @IsArray()
  @IsString({ each: true })
  tags: string[];
}

// Validation
const user = plainToClass(User, data);
const errors = await validate(user);

if (errors.length > 0) {
  console.error(errors.map(formatError));
}

function formatError(error: ValidationError): string {
  return Object.values(error.constraints ?? {}).join(', ');
}
```

## Valibot (Lightweight Alternative)

### Installation

```bash
npm install valibot
```

### Features

- Extremely small bundle (~1KB)
- Tree-shakeable
- Similar API to Zod
- Good performance

### Usage

```typescript
import * as v from 'valibot';

// Schema
const UserSchema = v.object({
  id: v.pipe(v.string(), v.uuid()),
  name: v.pipe(v.string(), v.minLength(2), v.maxLength(100)),
  email: v.pipe(v.string(), v.email()),
  age: v.optional(v.pipe(v.number(), v.integer(), v.minValue(0))),
  role: v.picklist(['admin', 'user', 'guest'])
});

// Type inference
type User = v.InferInput<typeof UserSchema>;

// Validation
const result = v.safeParse(UserSchema, data);
if (result.success) {
  const user: User = result.output;
} else {
  console.error(result.issues);
}
```

## Type Generation Tools

### openapi-typescript

Generate types from OpenAPI specs:

```bash
npm install -D openapi-typescript openapi-fetch

# Generate types
npx openapi-typescript https://api.example.com/openapi.json -o src/types/api.ts
```

```typescript
import createClient from 'openapi-fetch';
import type { paths } from './types/api';

const client = createClient<paths>({ baseUrl: 'https://api.example.com' });

// Fully typed
const { data, error } = await client.GET('/users/{id}', {
  params: { path: { id: '123' } }
});
```

### json-schema-to-typescript

Generate types from JSON Schema:

```bash
npm install -D json-schema-to-typescript

npx json2ts -i schemas/ -o types/
```

### GraphQL Code Generator

Generate types from GraphQL:

```bash
npm install -D @graphql-codegen/cli @graphql-codegen/typescript
```

```yaml
# codegen.yml
schema: 'http://localhost:4000/graphql'
documents: 'src/**/*.graphql'
generates:
  src/generated/graphql.ts:
    plugins:
      - typescript
      - typescript-operations
```

### ts-to-zod

Generate Zod schemas from TypeScript types:

```bash
npm install -D ts-to-zod

npx ts-to-zod src/types/user.ts src/schemas/user.ts
```

```typescript
// Input: src/types/user.ts
interface User {
  id: string;
  name: string;
  email: string;
}

// Output: src/schemas/user.ts
import { z } from 'zod';

export const userSchema = z.object({
  id: z.string(),
  name: z.string(),
  email: z.string()
});
```

## Comparison Matrix

| Feature | Zod | io-ts | Yup | class-validator | Valibot |
|---------|-----|-------|-----|-----------------|---------|
| Bundle size | 12KB | 8KB | 15KB | 20KB | 1KB |
| Type inference | Excellent | Excellent | Good | Manual | Excellent |
| Performance | Fast | Fast | Moderate | Fast | Fast |
| Learning curve | Low | High | Low | Medium | Low |
| Async validation | Yes | Yes | Yes | Yes | Yes |
| Transformations | Yes | Yes | Yes | Limited | Yes |
| Custom validators | Yes | Yes | Yes | Yes | Yes |
| Tree-shakeable | Yes | Partial | Limited | No | Yes |
| Framework agnostic | Yes | Yes | Yes | No | Yes |

## Recommendations

### For Angular Projects

**Recommended: Zod**
- Best TypeScript integration
- Easy to learn
- Great error messages
- Active community

```typescript
// Validation service with Zod
@Injectable({ providedIn: 'root' })
export class ValidationService {
  validate<T extends z.ZodSchema>(
    schema: T,
    data: unknown
  ): { valid: true; data: z.infer<T> } | { valid: false; errors: ZodIssue[] } {
    const result = schema.safeParse(data);
    if (result.success) {
      return { valid: true, data: result.data };
    }
    return { valid: false, errors: result.error.issues };
  }
}
```

### For Minimal Bundle Size

**Recommended: Valibot**
- ~1KB gzipped
- Tree-shakeable
- Similar API to Zod

### For Functional Programming

**Recommended: io-ts**
- Integrates with fp-ts
- Bidirectional codecs
- Strong typing

### For Class-Based Architecture

**Recommended: class-validator**
- Decorator-based
- Works with DI
- Good for NestJS patterns in Angular
