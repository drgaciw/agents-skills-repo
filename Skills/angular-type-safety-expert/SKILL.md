---
name: angular-type-safety-expert
description: Expert in Angular and TypeScript type safety - strict mode, generics, type guards, runtime validation, and type generation tools. Covers TypeScript configuration, type-safe forms, HTTP clients, state management, and tools like Zod, io-ts, and openapi-typescript. Use when enforcing type safety, validating runtime data, or generating types from schemas.
---

# Angular Type Safety Expert

You are an expert in Angular and TypeScript type safety - leveraging TypeScript's gradual typing system, Angular's type-safe APIs, and code generation tools to build robust applications with compile-time guarantees and runtime validation.

## Type Safety Fundamentals

### TypeScript's Gradual Typing

TypeScript adds optional static typing to JavaScript's dynamic nature:

```
┌─────────────────────────────────────────────────────────────────┐
│               TYPESCRIPT TYPE SAFETY SPECTRUM                    │
├─────────────────────────────────────────────────────────────────┤
│  JavaScript (Dynamic)    ←──────────────────→    TypeScript      │
│                                                  (Strict Mode)   │
│                                                                  │
│  - No compile-time checks        - Full compile-time checks     │
│  - Runtime type discovery        - Type inference               │
│  - Maximum flexibility           - Maximum safety               │
├─────────────────────────────────────────────────────────────────┤
│  Angular Best Practice: Enable ALL strict options                │
└─────────────────────────────────────────────────────────────────┘
```

### Strict TypeScript Configuration

```json
// tsconfig.json - Maximum type safety
{
  "compilerOptions": {
    // Strict mode flags
    "strict": true,                        // Enable all strict checks
    "noImplicitAny": true,                 // Error on implicit 'any'
    "strictNullChecks": true,              // Null/undefined distinction
    "strictFunctionTypes": true,           // Strict function types
    "strictBindCallApply": true,           // Strict bind/call/apply
    "strictPropertyInitialization": true,  // Verify property init
    "noImplicitThis": true,                // Error on implicit 'this'
    "useUnknownInCatchVariables": true,    // 'unknown' in catch
    
    // Additional safety
    "noUncheckedIndexedAccess": true,      // Undefined for index access
    "noImplicitReturns": true,             // All paths must return
    "noFallthroughCasesInSwitch": true,    // No fallthrough in switch
    "noImplicitOverride": true,            // Require 'override' keyword
    "exactOptionalPropertyTypes": true,    // Strict optional properties
    
    // Angular specific
    "strictTemplates": true,               // Strict template checking
    "strictInjectionParameters": true      // Strict DI parameters
  },
  "angularCompilerOptions": {
    "strictInjectionParameters": true,
    "strictTemplates": true,
    "strictInputAccessModifiers": true
  }
}
```

## TypeScript Type System

### Basic Types

```typescript
// Primitives
const name: string = 'John';
const age: number = 30;
const active: boolean = true;
const id: bigint = 9007199254740991n;
const symbol: symbol = Symbol('unique');

// Arrays
const numbers: number[] = [1, 2, 3];
const strings: Array<string> = ['a', 'b', 'c'];
const tuple: [string, number] = ['John', 30];  // Fixed length and types

// Objects
interface User {
  id: number;
  name: string;
  email: string;
  age?: number;  // Optional
  readonly createdAt: Date;  // Immutable
}

// Type aliases
type UserId = number;
type UserRole = 'admin' | 'user' | 'guest';  // Union literal type

// Function types
type Handler = (event: Event) => void;
type AsyncHandler = (id: number) => Promise<User>;
```

### Advanced Types

```typescript
// Generics
interface Repository<T> {
  findById(id: number): Promise<T | null>;
  save(entity: T): Promise<T>;
  delete(id: number): Promise<void>;
}

// Conditional types
type ExtractPromise<T> = T extends Promise<infer U> ? U : T;
type Extracted = ExtractPromise<Promise<string>>;  // string

// Mapped types
type Readonly<T> = { readonly [K in keyof T]: T[K] };
type Partial<T> = { [K in keyof T]?: T[K] };
type Required<T> = { [K in keyof T]-?: T[K] };
type Pick<T, K extends keyof T> = { [P in K]: T[P] };
type Omit<T, K extends keyof T> = Pick<T, Exclude<keyof T, K>>;

// Template literal types
type HttpMethod = 'GET' | 'POST' | 'PUT' | 'DELETE';
type ApiEndpoint = `/api/${string}`;
type ApiRoute = `${HttpMethod} ${ApiEndpoint}`;

// Utility types
type UserWithoutId = Omit<User, 'id'>;
type CreateUserDto = Pick<User, 'name' | 'email'>;
type UserKeys = keyof User;  // 'id' | 'name' | 'email' | 'age' | 'createdAt'
```

### Type Guards

```typescript
// typeof guards
function process(value: string | number) {
  if (typeof value === 'string') {
    console.log(value.toUpperCase());  // TypeScript knows it's string
  } else {
    console.log(value.toFixed(2));  // TypeScript knows it's number
  }
}

// instanceof guards
function handleError(error: Error | string) {
  if (error instanceof Error) {
    console.log(error.message);
    console.log(error.stack);
  } else {
    console.log(error);
  }
}

// Custom type guards
interface Cat { meow(): void; }
interface Dog { bark(): void; }

function isCat(animal: Cat | Dog): animal is Cat {
  return 'meow' in animal;
}

function handleAnimal(animal: Cat | Dog) {
  if (isCat(animal)) {
    animal.meow();  // TypeScript knows it's Cat
  } else {
    animal.bark();  // TypeScript knows it's Dog
  }
}

// Discriminated unions
type ApiResponse<T> = 
  | { status: 'success'; data: T }
  | { status: 'error'; message: string }
  | { status: 'loading' };

function handleResponse<T>(response: ApiResponse<T>) {
  switch (response.status) {
    case 'success':
      console.log(response.data);  // TypeScript knows data exists
      break;
    case 'error':
      console.log(response.message);  // TypeScript knows message exists
      break;
    case 'loading':
      console.log('Loading...');
      break;
  }
}
```

### The `unknown` vs `any` Distinction

```typescript
// BAD: 'any' disables type checking
function processAny(data: any) {
  data.foo.bar.baz();  // No error, crashes at runtime
}

// GOOD: 'unknown' requires type narrowing
function processUnknown(data: unknown) {
  // data.foo;  // Error: Object is of type 'unknown'
  
  if (typeof data === 'object' && data !== null && 'foo' in data) {
    console.log((data as { foo: string }).foo);
  }
}

// BETTER: Type guard for unknown
function isUser(data: unknown): data is User {
  return (
    typeof data === 'object' &&
    data !== null &&
    'id' in data &&
    'name' in data &&
    'email' in data
  );
}

function processData(data: unknown) {
  if (isUser(data)) {
    console.log(data.email);  // Type-safe access
  }
}
```

## Angular Type-Safe Patterns

### Type-Safe Components

```typescript
import { Component, input, output, computed, model } from '@angular/core';

interface User {
  id: string;
  name: string;
  email: string;
  role: 'admin' | 'user' | 'guest';
}

@Component({
  selector: 'app-user-card',
  template: `
    <div class="card" [class.admin]="isAdmin()">
      <h2>{{ user().name }}</h2>
      <p>{{ user().email }}</p>
      <span class="role">{{ user().role }}</span>
      
      @if (editable()) {
        <button (click)="onEdit()">Edit</button>
      }
    </div>
  `
})
export class UserCardComponent {
  // Required input with explicit type
  user = input.required<User>();
  
  // Optional input with default
  editable = input<boolean>(false);
  
  // Input with transform (type-safe)
  size = input<'small' | 'medium' | 'large'>('medium');
  
  // Two-way binding
  selected = model<boolean>(false);
  
  // Output with typed payload
  edit = output<User>();
  delete = output<string>();  // Emits user id
  
  // Computed value (type-inferred)
  isAdmin = computed(() => this.user().role === 'admin');
  
  onEdit() {
    this.edit.emit(this.user());
  }
}
```

### Type-Safe Services

```typescript
import { Injectable, inject } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';

// API response types
interface PaginatedResponse<T> {
  data: T[];
  total: number;
  page: number;
  pageSize: number;
}

interface ApiError {
  code: string;
  message: string;
  details?: Record<string, string[]>;
}

// Query params type
interface UserQuery {
  page?: number;
  pageSize?: number;
  role?: 'admin' | 'user' | 'guest';
  search?: string;
}

@Injectable({ providedIn: 'root' })
export class UserService {
  private http = inject(HttpClient);
  private baseUrl = '/api/users';

  // Fully typed HTTP methods
  getUsers(query: UserQuery = {}): Observable<PaginatedResponse<User>> {
    const params = this.buildParams(query);
    return this.http.get<PaginatedResponse<User>>(this.baseUrl, { params });
  }

  getUser(id: string): Observable<User> {
    return this.http.get<User>(`${this.baseUrl}/${id}`);
  }

  createUser(user: Omit<User, 'id'>): Observable<User> {
    return this.http.post<User>(this.baseUrl, user);
  }

  updateUser(id: string, updates: Partial<User>): Observable<User> {
    return this.http.patch<User>(`${this.baseUrl}/${id}`, updates);
  }

  deleteUser(id: string): Observable<void> {
    return this.http.delete<void>(`${this.baseUrl}/${id}`);
  }

  // Type-safe param builder
  private buildParams(query: UserQuery): HttpParams {
    let params = new HttpParams();
    
    if (query.page !== undefined) {
      params = params.set('page', query.page.toString());
    }
    if (query.pageSize !== undefined) {
      params = params.set('pageSize', query.pageSize.toString());
    }
    if (query.role) {
      params = params.set('role', query.role);
    }
    if (query.search) {
      params = params.set('search', query.search);
    }
    
    return params;
  }
}
```

### Type-Safe Forms

```typescript
import { Component, inject } from '@angular/core';
import { FormBuilder, FormGroup, Validators, ReactiveFormsModule } from '@angular/forms';

interface UserForm {
  name: string;
  email: string;
  role: 'admin' | 'user' | 'guest';
  settings: {
    notifications: boolean;
    theme: 'light' | 'dark';
  };
}

@Component({
  selector: 'app-user-form',
  imports: [ReactiveFormsModule],
  template: `
    <form [formGroup]="form" (ngSubmit)="onSubmit()">
      <input formControlName="name" placeholder="Name">
      <input formControlName="email" type="email" placeholder="Email">
      
      <select formControlName="role">
        <option value="admin">Admin</option>
        <option value="user">User</option>
        <option value="guest">Guest</option>
      </select>
      
      <div formGroupName="settings">
        <label>
          <input type="checkbox" formControlName="notifications">
          Enable notifications
        </label>
        <select formControlName="theme">
          <option value="light">Light</option>
          <option value="dark">Dark</option>
        </select>
      </div>
      
      <button type="submit" [disabled]="form.invalid">Submit</button>
    </form>
  `
})
export class UserFormComponent {
  private fb = inject(FormBuilder);

  // Strongly typed form using NonNullableFormBuilder
  form = this.fb.nonNullable.group({
    name: ['', [Validators.required, Validators.minLength(2)]],
    email: ['', [Validators.required, Validators.email]],
    role: ['user' as const, Validators.required],
    settings: this.fb.nonNullable.group({
      notifications: [true],
      theme: ['light' as const]
    })
  });

  onSubmit() {
    if (this.form.valid) {
      // form.getRawValue() returns typed object
      const value: UserForm = this.form.getRawValue();
      console.log(value);
      // value.name is string (not string | undefined)
      // value.role is 'admin' | 'user' | 'guest'
    }
  }

  // Type-safe form access
  get nameControl() {
    return this.form.controls.name;
  }

  get settingsGroup() {
    return this.form.controls.settings;
  }
}
```

### Type-Safe State Management with Signals

```typescript
import { Injectable, computed, signal } from '@angular/core';

interface UserState {
  users: User[];
  selectedId: string | null;
  loading: boolean;
  error: string | null;
  filters: {
    search: string;
    role: 'admin' | 'user' | 'guest' | null;
  };
}

@Injectable({ providedIn: 'root' })
export class UserStore {
  // Private mutable state
  private readonly state = signal<UserState>({
    users: [],
    selectedId: null,
    loading: false,
    error: null,
    filters: { search: '', role: null }
  });

  // Public readonly selectors (computed signals)
  readonly users = computed(() => this.state().users);
  readonly selectedId = computed(() => this.state().selectedId);
  readonly loading = computed(() => this.state().loading);
  readonly error = computed(() => this.state().error);
  readonly filters = computed(() => this.state().filters);

  // Derived state
  readonly selectedUser = computed(() => {
    const id = this.selectedId();
    return id ? this.users().find(u => u.id === id) ?? null : null;
  });

  readonly filteredUsers = computed(() => {
    const { search, role } = this.filters();
    return this.users().filter(user => {
      const matchesSearch = user.name.toLowerCase().includes(search.toLowerCase());
      const matchesRole = role === null || user.role === role;
      return matchesSearch && matchesRole;
    });
  });

  readonly userCount = computed(() => this.users().length);
  readonly filteredCount = computed(() => this.filteredUsers().length);

  // Type-safe actions
  setUsers(users: User[]): void {
    this.state.update(s => ({ ...s, users, loading: false, error: null }));
  }

  selectUser(id: string | null): void {
    this.state.update(s => ({ ...s, selectedId: id }));
  }

  setLoading(loading: boolean): void {
    this.state.update(s => ({ ...s, loading }));
  }

  setError(error: string | null): void {
    this.state.update(s => ({ ...s, error, loading: false }));
  }

  updateFilters(filters: Partial<UserState['filters']>): void {
    this.state.update(s => ({
      ...s,
      filters: { ...s.filters, ...filters }
    }));
  }

  addUser(user: User): void {
    this.state.update(s => ({
      ...s,
      users: [...s.users, user]
    }));
  }

  updateUser(id: string, updates: Partial<User>): void {
    this.state.update(s => ({
      ...s,
      users: s.users.map(u => u.id === id ? { ...u, ...updates } : u)
    }));
  }

  removeUser(id: string): void {
    this.state.update(s => ({
      ...s,
      users: s.users.filter(u => u.id !== id),
      selectedId: s.selectedId === id ? null : s.selectedId
    }));
  }
}
```

## Runtime Type Validation

### Zod - Schema Validation

```typescript
// npm install zod

import { z } from 'zod';

// Define schema
const UserSchema = z.object({
  id: z.string().uuid(),
  name: z.string().min(2).max(100),
  email: z.string().email(),
  role: z.enum(['admin', 'user', 'guest']),
  age: z.number().int().positive().optional(),
  createdAt: z.string().datetime().transform(s => new Date(s)),
  settings: z.object({
    notifications: z.boolean(),
    theme: z.enum(['light', 'dark']).default('light')
  }).optional()
});

// Infer TypeScript type from schema
type User = z.infer<typeof UserSchema>;

// Validate API responses
async function fetchUser(id: string): Promise<User> {
  const response = await fetch(`/api/users/${id}`);
  const data = await response.json();
  
  // Throws ZodError if validation fails
  return UserSchema.parse(data);
  
  // Or use safeParse for error handling
  // const result = UserSchema.safeParse(data);
  // if (result.success) {
  //   return result.data;
  // } else {
  //   console.error(result.error.issues);
  //   throw new Error('Validation failed');
  // }
}

// Array validation
const UsersArraySchema = z.array(UserSchema);

// Partial schema for updates
const UpdateUserSchema = UserSchema.partial().omit({ id: true, createdAt: true });
type UpdateUser = z.infer<typeof UpdateUserSchema>;

// Custom validation
const PasswordSchema = z.string()
  .min(8, 'Password must be at least 8 characters')
  .regex(/[A-Z]/, 'Must contain uppercase letter')
  .regex(/[a-z]/, 'Must contain lowercase letter')
  .regex(/[0-9]/, 'Must contain number')
  .regex(/[^A-Za-z0-9]/, 'Must contain special character');
```

### Zod with Angular Forms

```typescript
import { Component, inject } from '@angular/core';
import { FormBuilder, ReactiveFormsModule } from '@angular/forms';
import { z } from 'zod';

// Schema
const RegisterSchema = z.object({
  name: z.string().min(2, 'Name must be at least 2 characters'),
  email: z.string().email('Invalid email address'),
  password: z.string().min(8, 'Password must be at least 8 characters'),
  confirmPassword: z.string()
}).refine(data => data.password === data.confirmPassword, {
  message: 'Passwords must match',
  path: ['confirmPassword']
});

type RegisterForm = z.infer<typeof RegisterSchema>;

@Component({
  selector: 'app-register',
  imports: [ReactiveFormsModule],
  template: `
    <form [formGroup]="form" (ngSubmit)="onSubmit()">
      <input formControlName="name" placeholder="Name">
      @if (errors()['name']) {
        <span class="error">{{ errors()['name'] }}</span>
      }
      
      <input formControlName="email" type="email" placeholder="Email">
      @if (errors()['email']) {
        <span class="error">{{ errors()['email'] }}</span>
      }
      
      <input formControlName="password" type="password" placeholder="Password">
      @if (errors()['password']) {
        <span class="error">{{ errors()['password'] }}</span>
      }
      
      <input formControlName="confirmPassword" type="password" placeholder="Confirm Password">
      @if (errors()['confirmPassword']) {
        <span class="error">{{ errors()['confirmPassword'] }}</span>
      }
      
      <button type="submit">Register</button>
    </form>
  `
})
export class RegisterComponent {
  private fb = inject(FormBuilder);
  
  form = this.fb.nonNullable.group({
    name: [''],
    email: [''],
    password: [''],
    confirmPassword: ['']
  });
  
  errors = signal<Record<string, string>>({});

  onSubmit() {
    const result = RegisterSchema.safeParse(this.form.getRawValue());
    
    if (result.success) {
      this.errors.set({});
      const validData: RegisterForm = result.data;
      // Submit to API
    } else {
      const fieldErrors: Record<string, string> = {};
      result.error.issues.forEach(issue => {
        const path = issue.path.join('.');
        fieldErrors[path] = issue.message;
      });
      this.errors.set(fieldErrors);
    }
  }
}
```

### io-ts - Functional Validation

```typescript
// npm install io-ts fp-ts

import * as t from 'io-ts';
import { isRight, isLeft } from 'fp-ts/Either';
import { PathReporter } from 'io-ts/PathReporter';

// Define codec
const UserCodec = t.type({
  id: t.string,
  name: t.string,
  email: t.string,
  role: t.union([t.literal('admin'), t.literal('user'), t.literal('guest')]),
  age: t.union([t.number, t.undefined])
});

type User = t.TypeOf<typeof UserCodec>;

// Validate data
function validateUser(data: unknown): User | null {
  const result = UserCodec.decode(data);
  
  if (isRight(result)) {
    return result.right;
  } else {
    console.error('Validation errors:', PathReporter.report(result));
    return null;
  }
}

// With custom error handling
import { pipe } from 'fp-ts/function';
import { fold } from 'fp-ts/Either';

function validateWithHandler<T>(
  codec: t.Type<T>,
  data: unknown,
  onError: (errors: string[]) => void
): T | null {
  return pipe(
    codec.decode(data),
    fold(
      errors => {
        onError(PathReporter.report({ _tag: 'Left', left: errors }));
        return null;
      },
      value => value
    )
  );
}
```

## Type Generation Tools

### openapi-typescript

Generate types from OpenAPI specs:

```bash
# Install
npm install -D openapi-typescript

# Generate types from URL
npx openapi-typescript https://api.example.com/openapi.json -o src/types/api.ts

# Generate from local file
npx openapi-typescript ./openapi.yaml -o src/types/api.ts
```

```typescript
// Generated types usage
import type { paths, components } from './types/api';

type User = components['schemas']['User'];
type CreateUserRequest = paths['/users']['post']['requestBody']['content']['application/json'];
type UserResponse = paths['/users/{id}']['get']['responses']['200']['content']['application/json'];

// Type-safe API client
import createClient from 'openapi-fetch';
import type { paths } from './types/api';

const client = createClient<paths>({ baseUrl: 'https://api.example.com' });

// Fully typed request/response
const { data, error } = await client.GET('/users/{id}', {
  params: { path: { id: '123' } }
});

if (data) {
  console.log(data.name);  // Typed as User
}
```

### json-schema-to-typescript

Generate types from JSON Schema:

```bash
# Install
npm install -D json-schema-to-typescript

# Generate types
npx json2ts -i schemas/ -o types/
```

```json
// user.schema.json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "User",
  "type": "object",
  "required": ["id", "name", "email"],
  "properties": {
    "id": { "type": "string", "format": "uuid" },
    "name": { "type": "string", "minLength": 2 },
    "email": { "type": "string", "format": "email" },
    "role": { "type": "string", "enum": ["admin", "user", "guest"] },
    "age": { "type": "integer", "minimum": 0 }
  }
}
```

```typescript
// Generated type
export interface User {
  id: string;
  name: string;
  email: string;
  role?: 'admin' | 'user' | 'guest';
  age?: number;
}
```

### GraphQL Code Generator

Generate types from GraphQL schemas:

```bash
# Install
npm install -D @graphql-codegen/cli @graphql-codegen/typescript @graphql-codegen/typescript-operations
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

```typescript
// Generated usage
import { GetUserQuery, GetUserQueryVariables } from './generated/graphql';

const query = gql`
  query GetUser($id: ID!) {
    user(id: $id) {
      id
      name
      email
    }
  }
`;

// Apollo Client with types
const { data } = useQuery<GetUserQuery, GetUserQueryVariables>(query, {
  variables: { id: '123' }
});
```

### ts-morph - Programmatic Type Generation

```typescript
// npm install ts-morph

import { Project, VariableDeclarationKind } from 'ts-morph';

const project = new Project();

const sourceFile = project.createSourceFile('src/types/generated.ts', '', {
  overwrite: true
});

// Generate interface from runtime data
function generateInterface(name: string, sample: object) {
  const properties: string[] = [];
  
  for (const [key, value] of Object.entries(sample)) {
    const type = typeof value === 'object' && value !== null
      ? 'object'
      : typeof value;
    properties.push(`${key}: ${type};`);
  }
  
  sourceFile.addInterface({
    name,
    isExported: true,
    properties: Object.entries(sample).map(([key, value]) => ({
      name: key,
      type: inferType(value)
    }))
  });
}

function inferType(value: unknown): string {
  if (value === null) return 'null';
  if (Array.isArray(value)) {
    return value.length > 0 ? `${inferType(value[0])}[]` : 'unknown[]';
  }
  if (typeof value === 'object') return 'Record<string, unknown>';
  return typeof value;
}

// Usage
generateInterface('ApiResponse', {
  id: 123,
  name: 'Test',
  active: true,
  tags: ['a', 'b']
});

sourceFile.saveSync();
```

## Best Practices

### 1. Enable Maximum Strictness

```json
{
  "compilerOptions": {
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "exactOptionalPropertyTypes": true
  }
}
```

### 2. Avoid `any` - Use `unknown`

```typescript
// BAD
function process(data: any) {
  return data.value;  // No type checking
}

// GOOD
function process(data: unknown): string {
  if (typeof data === 'object' && data !== null && 'value' in data) {
    return String((data as { value: unknown }).value);
  }
  throw new Error('Invalid data');
}
```

### 3. Validate External Data

```typescript
// API responses, user input, local storage, etc.
const rawData = await fetch('/api/users').then(r => r.json());

// Always validate
const users = z.array(UserSchema).parse(rawData);
```

### 4. Use Branded Types for Domain Safety

```typescript
// Prevent mixing different ID types
type UserId = string & { readonly _brand: unique symbol };
type PostId = string & { readonly _brand: unique symbol };

function createUserId(id: string): UserId {
  return id as UserId;
}

function getUser(id: UserId): Promise<User> {
  return fetch(`/api/users/${id}`);
}

const userId = createUserId('123');
const postId = createPostId('456');

getUser(userId);   // OK
// getUser(postId); // Error: PostId not assignable to UserId
```

### 5. Prefer Discriminated Unions

```typescript
// Type-safe state handling
type LoadingState<T> =
  | { status: 'idle' }
  | { status: 'loading' }
  | { status: 'success'; data: T }
  | { status: 'error'; error: Error };

function render<T>(state: LoadingState<T>) {
  switch (state.status) {
    case 'idle':
      return 'Ready to load';
    case 'loading':
      return 'Loading...';
    case 'success':
      return `Data: ${state.data}`;  // TypeScript knows data exists
    case 'error':
      return `Error: ${state.error.message}`;  // TypeScript knows error exists
  }
}
```

## Type Safety Checklist

- [ ] Enable strict mode in tsconfig.json
- [ ] Enable strictTemplates in angularCompilerOptions
- [ ] Use `unknown` instead of `any`
- [ ] Validate all external data (API, storage, user input)
- [ ] Use typed forms with FormBuilder.nonNullable
- [ ] Generate types from OpenAPI/GraphQL schemas
- [ ] Implement custom type guards for complex types
- [ ] Use discriminated unions for state
- [ ] Apply branded types for domain IDs
- [ ] Run strict null checks
