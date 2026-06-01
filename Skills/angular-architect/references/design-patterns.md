# Angular Design Patterns Reference

## Creational Patterns

### Factory Pattern

Use when you need to create objects dynamically based on conditions.

```typescript
// Component factory for dynamic components
@Injectable({ providedIn: 'root' })
export class WidgetFactory {
  private registry = new Map<string, Type<WidgetComponent>>();

  register(type: string, component: Type<WidgetComponent>): void {
    this.registry.set(type, component);
  }

  create(type: string): Type<WidgetComponent> | null {
    return this.registry.get(type) ?? null;
  }
}

// Usage in component
@Component({
  template: `
    <ng-container #container></ng-container>
  `
})
export class DashboardComponent {
  @ViewChild('container', { read: ViewContainerRef }) container!: ViewContainerRef;
  
  private factory = inject(WidgetFactory);
  
  addWidget(type: string): void {
    const component = this.factory.create(type);
    if (component) {
      this.container.createComponent(component);
    }
  }
}
```

### Singleton Pattern

Services with `providedIn: 'root'` are singletons by default.

```typescript
@Injectable({ providedIn: 'root' })
export class ConfigService {
  private config: AppConfig | null = null;

  async load(): Promise<AppConfig> {
    if (!this.config) {
      this.config = await firstValueFrom(
        this.http.get<AppConfig>('/api/config')
      );
    }
    return this.config;
  }
}
```

### Builder Pattern

For complex object construction.

```typescript
// Query builder
export class QueryBuilder<T> {
  private query: QueryParams = {
    filters: [],
    sorts: [],
    page: 1,
    pageSize: 20
  };

  where(field: keyof T, operator: Operator, value: unknown): this {
    this.query.filters.push({ field: String(field), operator, value });
    return this;
  }

  orderBy(field: keyof T, direction: 'asc' | 'desc' = 'asc'): this {
    this.query.sorts.push({ field: String(field), direction });
    return this;
  }

  page(page: number): this {
    this.query.page = page;
    return this;
  }

  pageSize(size: number): this {
    this.query.pageSize = size;
    return this;
  }

  build(): QueryParams {
    return { ...this.query };
  }

  toHttpParams(): HttpParams {
    let params = new HttpParams();
    // Convert to HTTP params...
    return params;
  }
}

// Usage
const query = new QueryBuilder<User>()
  .where('status', 'eq', 'active')
  .where('role', 'in', ['admin', 'manager'])
  .orderBy('createdAt', 'desc')
  .page(1)
  .pageSize(25)
  .build();
```

## Structural Patterns

### Facade Pattern

Simplify complex subsystem access.

```typescript
@Injectable({ providedIn: 'root' })
export class CheckoutFacade {
  private cartStore = inject(CartStore);
  private orderService = inject(OrderService);
  private paymentService = inject(PaymentService);
  private shippingService = inject(ShippingService);
  private notificationService = inject(NotificationService);

  // Expose relevant state
  cart = this.cartStore.items;
  total = this.cartStore.total;
  
  // Orchestrate complex operations
  async checkout(paymentMethod: PaymentMethod, shippingAddress: Address): Promise<Order> {
    // Validate cart
    if (this.cart().length === 0) {
      throw new Error('Cart is empty');
    }

    // Calculate shipping
    const shipping = await this.shippingService.calculate(
      this.cart(),
      shippingAddress
    );

    // Create order
    const order = await this.orderService.create({
      items: this.cart(),
      shipping,
      shippingAddress
    });

    // Process payment
    await this.paymentService.process(order.id, paymentMethod);

    // Clear cart
    this.cartStore.clear();

    // Notify user
    this.notificationService.success('Order placed successfully!');

    return order;
  }
}
```

### Adapter Pattern

Convert interfaces between incompatible types.

```typescript
// External API response
interface ExternalUserResponse {
  user_id: string;
  first_name: string;
  last_name: string;
  email_address: string;
  created_at: string;
}

// Internal domain model
interface User {
  id: string;
  name: string;
  email: string;
  createdAt: Date;
}

// Adapter
@Injectable({ providedIn: 'root' })
export class UserAdapter {
  fromApi(response: ExternalUserResponse): User {
    return {
      id: response.user_id,
      name: `${response.first_name} ${response.last_name}`,
      email: response.email_address,
      createdAt: new Date(response.created_at)
    };
  }

  toApi(user: Partial<User>): Partial<ExternalUserResponse> {
    const [firstName, ...lastNameParts] = (user.name ?? '').split(' ');
    return {
      first_name: firstName,
      last_name: lastNameParts.join(' '),
      email_address: user.email
    };
  }
}

// Usage in service
@Injectable({ providedIn: 'root' })
export class UserService {
  private http = inject(HttpClient);
  private adapter = inject(UserAdapter);

  getUser(id: string): Observable<User> {
    return this.http.get<ExternalUserResponse>(`/api/users/${id}`).pipe(
      map(response => this.adapter.fromApi(response))
    );
  }
}
```

### Decorator Pattern

Add behavior dynamically.

```typescript
// Logging decorator for services
export function LogMethod() {
  return function (
    target: object,
    propertyKey: string,
    descriptor: PropertyDescriptor
  ) {
    const originalMethod = descriptor.value;

    descriptor.value = function (...args: unknown[]) {
      console.log(`[${propertyKey}] Called with:`, args);
      const result = originalMethod.apply(this, args);
      
      if (result instanceof Observable) {
        return result.pipe(
          tap(res => console.log(`[${propertyKey}] Returned:`, res))
        );
      }
      
      console.log(`[${propertyKey}] Returned:`, result);
      return result;
    };

    return descriptor;
  };
}

// Usage
@Injectable({ providedIn: 'root' })
export class UserService {
  @LogMethod()
  getUser(id: string): Observable<User> {
    return this.http.get<User>(`/api/users/${id}`);
  }
}
```

### Composite Pattern

Tree structures with uniform interface.

```typescript
// Menu structure
interface MenuItem {
  id: string;
  label: string;
  icon?: string;
  route?: string;
  children?: MenuItem[];
  isVisible?: () => boolean;
}

// Menu component using composite pattern
@Component({
  selector: 'app-menu',
  template: `
    @for (item of items(); track item.id) {
      @if (isVisible(item)) {
        @if (item.children?.length) {
          <app-menu-group [item]="item">
            <app-menu [items]="item.children" />
          </app-menu-group>
        } @else {
          <app-menu-item [item]="item" />
        }
      }
    }
  `
})
export class MenuComponent {
  items = input.required<MenuItem[]>();
  
  isVisible(item: MenuItem): boolean {
    return item.isVisible?.() ?? true;
  }
}
```

## Behavioral Patterns

### Strategy Pattern

Interchangeable algorithms.

```typescript
// Validation strategy interface
interface ValidationStrategy {
  validate(value: unknown): ValidationResult;
}

// Implementations
class RequiredValidator implements ValidationStrategy {
  validate(value: unknown): ValidationResult {
    return {
      valid: value != null && value !== '',
      error: 'Field is required'
    };
  }
}

class EmailValidator implements ValidationStrategy {
  validate(value: unknown): ValidationResult {
    const pattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return {
      valid: typeof value === 'string' && pattern.test(value),
      error: 'Invalid email format'
    };
  }
}

class MinLengthValidator implements ValidationStrategy {
  constructor(private minLength: number) {}
  
  validate(value: unknown): ValidationResult {
    return {
      valid: typeof value === 'string' && value.length >= this.minLength,
      error: `Minimum length is ${this.minLength}`
    };
  }
}

// Context
class FieldValidator {
  private strategies: ValidationStrategy[] = [];

  addStrategy(strategy: ValidationStrategy): this {
    this.strategies.push(strategy);
    return this;
  }

  validate(value: unknown): ValidationResult[] {
    return this.strategies
      .map(s => s.validate(value))
      .filter(r => !r.valid);
  }
}

// Usage
const passwordValidator = new FieldValidator()
  .addStrategy(new RequiredValidator())
  .addStrategy(new MinLengthValidator(8));

const errors = passwordValidator.validate('short');
```

### Observer Pattern

RxJS Subjects and Angular Signals implement this pattern.

```typescript
// Event bus for cross-component communication
@Injectable({ providedIn: 'root' })
export class EventBus {
  private events$ = new Subject<AppEvent>();

  emit<T extends AppEvent>(event: T): void {
    this.events$.next(event);
  }

  on<T extends AppEvent>(eventType: T['type']): Observable<T> {
    return this.events$.pipe(
      filter((event): event is T => event.type === eventType)
    );
  }
}

// Event types
interface UserLoggedIn {
  type: 'USER_LOGGED_IN';
  payload: { userId: string };
}

interface CartUpdated {
  type: 'CART_UPDATED';
  payload: { itemCount: number };
}

type AppEvent = UserLoggedIn | CartUpdated;

// Publisher
this.eventBus.emit<UserLoggedIn>({
  type: 'USER_LOGGED_IN',
  payload: { userId: '123' }
});

// Subscriber
this.eventBus.on<UserLoggedIn>('USER_LOGGED_IN').subscribe(event => {
  console.log('User logged in:', event.payload.userId);
});
```

### Command Pattern

Encapsulate actions as objects.

```typescript
// Command interface
interface Command {
  execute(): void;
  undo?(): void;
}

// Concrete commands
class AddItemCommand implements Command {
  constructor(
    private store: CartStore,
    private item: CartItem
  ) {}

  execute(): void {
    this.store.addItem(this.item);
  }

  undo(): void {
    this.store.removeItem(this.item.id);
  }
}

class RemoveItemCommand implements Command {
  private removedItem?: CartItem;

  constructor(
    private store: CartStore,
    private itemId: string
  ) {}

  execute(): void {
    this.removedItem = this.store.getItem(this.itemId);
    this.store.removeItem(this.itemId);
  }

  undo(): void {
    if (this.removedItem) {
      this.store.addItem(this.removedItem);
    }
  }
}

// Command manager with undo support
@Injectable({ providedIn: 'root' })
export class CommandManager {
  private history: Command[] = [];
  private position = -1;

  execute(command: Command): void {
    // Remove any redo history
    this.history = this.history.slice(0, this.position + 1);
    
    command.execute();
    this.history.push(command);
    this.position++;
  }

  undo(): void {
    if (this.canUndo()) {
      const command = this.history[this.position];
      command.undo?.();
      this.position--;
    }
  }

  redo(): void {
    if (this.canRedo()) {
      this.position++;
      const command = this.history[this.position];
      command.execute();
    }
  }

  canUndo(): boolean {
    return this.position >= 0 && !!this.history[this.position]?.undo;
  }

  canRedo(): boolean {
    return this.position < this.history.length - 1;
  }
}
```

### State Pattern

Object behavior based on state.

```typescript
// Order state machine
interface OrderState {
  name: string;
  canCancel(): boolean;
  canShip(): boolean;
  cancel(order: Order): void;
  ship(order: Order): void;
}

class PendingState implements OrderState {
  name = 'pending';
  
  canCancel(): boolean { return true; }
  canShip(): boolean { return true; }
  
  cancel(order: Order): void {
    order.setState(new CancelledState());
  }
  
  ship(order: Order): void {
    order.setState(new ShippedState());
  }
}

class ShippedState implements OrderState {
  name = 'shipped';
  
  canCancel(): boolean { return false; }
  canShip(): boolean { return false; }
  
  cancel(): void {
    throw new Error('Cannot cancel shipped order');
  }
  
  ship(): void {
    throw new Error('Order already shipped');
  }
}

class CancelledState implements OrderState {
  name = 'cancelled';
  
  canCancel(): boolean { return false; }
  canShip(): boolean { return false; }
  
  cancel(): void {
    throw new Error('Order already cancelled');
  }
  
  ship(): void {
    throw new Error('Cannot ship cancelled order');
  }
}

// Order with state
class Order {
  private state: OrderState = new PendingState();

  setState(state: OrderState): void {
    this.state = state;
  }

  getStateName(): string {
    return this.state.name;
  }

  canCancel(): boolean {
    return this.state.canCancel();
  }

  cancel(): void {
    this.state.cancel(this);
  }

  ship(): void {
    this.state.ship(this);
  }
}
```

### Template Method Pattern

Define algorithm skeleton, let subclasses fill in details.

```typescript
// Base data table component
@Component({ template: '' })
export abstract class BaseDataTableComponent<T> {
  protected http = inject(HttpClient);
  
  data = signal<T[]>([]);
  loading = signal(false);
  error = signal<string | null>(null);

  // Template method
  async loadData(): Promise<void> {
    this.loading.set(true);
    this.error.set(null);

    try {
      const rawData = await this.fetchData();
      const processedData = this.processData(rawData);
      const sortedData = this.sortData(processedData);
      this.data.set(sortedData);
    } catch (e) {
      this.error.set(this.handleError(e));
    } finally {
      this.loading.set(false);
    }
  }

  // Abstract methods - must be implemented
  protected abstract fetchData(): Promise<T[]>;
  protected abstract getApiEndpoint(): string;

  // Hook methods - can be overridden
  protected processData(data: T[]): T[] {
    return data;
  }

  protected sortData(data: T[]): T[] {
    return data;
  }

  protected handleError(error: unknown): string {
    return 'An error occurred while loading data';
  }
}

// Concrete implementation
@Component({
  selector: 'app-user-table',
  template: `...`
})
export class UserTableComponent extends BaseDataTableComponent<User> {
  protected getApiEndpoint(): string {
    return '/api/users';
  }

  protected async fetchData(): Promise<User[]> {
    return firstValueFrom(
      this.http.get<User[]>(this.getApiEndpoint())
    );
  }

  protected sortData(users: User[]): User[] {
    return users.sort((a, b) => a.name.localeCompare(b.name));
  }
}
```

## Angular-Specific Patterns

### Smart/Presentational Components

See main SKILL.md for detailed explanation.

### Container Pattern

```typescript
// Container handles data, presentational handles display
@Component({
  selector: 'app-user-list-container',
  template: `
    <app-user-list-view
      [users]="users()"
      [loading]="loading()"
      [error]="error()"
      (selectUser)="onSelectUser($event)"
      (deleteUser)="onDeleteUser($event)"
      (retry)="loadUsers()"
    />
  `
})
export class UserListContainerComponent {
  private store = inject(UserStore);
  
  users = this.store.users;
  loading = this.store.loading;
  error = this.store.error;

  constructor() {
    this.loadUsers();
  }

  loadUsers(): void {
    this.store.loadUsers();
  }

  onSelectUser(id: string): void {
    this.router.navigate(['/users', id]);
  }

  onDeleteUser(id: string): void {
    this.store.deleteUser(id);
  }
}
```

### Resolver Pattern

Pre-fetch data before route activation.

```typescript
// Functional resolver (Angular 16+)
export const userResolver: ResolveFn<User> = (route) => {
  const userService = inject(UserService);
  const id = route.paramMap.get('id')!;
  return userService.getById(id);
};

// Routes
{
  path: 'users/:id',
  component: UserDetailComponent,
  resolve: { user: userResolver }
}

// Access in component
@Component({...})
export class UserDetailComponent {
  private route = inject(ActivatedRoute);
  
  user = toSignal(
    this.route.data.pipe(map(data => data['user'] as User))
  );
}
```

### Interceptor Chain Pattern

```typescript
// Logging interceptor
export const loggingInterceptor: HttpInterceptorFn = (req, next) => {
  console.log('Request:', req.url);
  const started = Date.now();
  
  return next(req).pipe(
    tap({
      next: () => console.log(`Response: ${req.url} - ${Date.now() - started}ms`),
      error: (err) => console.error(`Error: ${req.url}`, err)
    })
  );
};

// Auth interceptor
export const authInterceptor: HttpInterceptorFn = (req, next) => {
  const authService = inject(AuthService);
  const token = authService.getToken();
  
  if (token) {
    req = req.clone({
      setHeaders: { Authorization: `Bearer ${token}` }
    });
  }
  
  return next(req);
};

// Error interceptor
export const errorInterceptor: HttpInterceptorFn = (req, next) => {
  const errorHandler = inject(ErrorHandlerService);
  
  return next(req).pipe(
    catchError(error => {
      errorHandler.handle(error);
      return throwError(() => error);
    })
  );
};

// Register in order
provideHttpClient(
  withInterceptors([
    loggingInterceptor,
    authInterceptor,
    errorInterceptor
  ])
)
```
