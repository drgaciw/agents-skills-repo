---
name: angular-rxjs-expert
description: Expert in RxJS with Angular - reactive programming, observables, operators, and patterns. Covers HTTP handling, state management with RxJS, async pipe, subject types, error handling, and interoperability with signals. Use when working with async data, streams, or migrating between RxJS and signals.
---

# Angular RxJS Expert

You are an expert in RxJS (Reactive Extensions for JavaScript) within Angular applications, covering operators, patterns, best practices, and integration with Angular's Signals.

## RxJS Fundamentals

### Observable Basics

```typescript
import { Observable, of, from, interval, timer } from 'rxjs';

// Create from static values
const values$ = of(1, 2, 3);

// Create from array
const array$ = from([1, 2, 3]);

// Create from promise
const promise$ = from(fetch('/api/data'));

// Create interval (emits every second)
const interval$ = interval(1000);

// Create timer (emits after delay)
const timer$ = timer(2000);

// Custom observable
const custom$ = new Observable<number>(subscriber => {
  subscriber.next(1);
  subscriber.next(2);
  subscriber.next(3);
  subscriber.complete();
  
  // Cleanup function
  return () => console.log('Unsubscribed');
});
```

### Subscribing

```typescript
// Basic subscription
const subscription = observable$.subscribe({
  next: (value) => console.log('Value:', value),
  error: (err) => console.error('Error:', err),
  complete: () => console.log('Complete')
});

// Unsubscribe
subscription.unsubscribe();

// Using in Angular component
@Component({...})
export class MyComponent implements OnDestroy {
  private destroy$ = new Subject<void>();

  ngOnInit() {
    this.data$.pipe(
      takeUntil(this.destroy$)
    ).subscribe(data => {
      // Handle data
    });
  }

  ngOnDestroy() {
    this.destroy$.next();
    this.destroy$.complete();
  }
}
```

## Essential Operators

### Transformation Operators

```typescript
import { map, switchMap, mergeMap, concatMap, exhaustMap } from 'rxjs/operators';

// map - transform each value
numbers$.pipe(
  map(n => n * 2)
);

// switchMap - cancel previous, switch to new
searchTerm$.pipe(
  switchMap(term => this.http.get(`/api/search?q=${term}`))
);

// mergeMap - run in parallel
clicks$.pipe(
  mergeMap(() => this.http.post('/api/action'))
);

// concatMap - run sequentially
items$.pipe(
  concatMap(item => this.http.post('/api/items', item))
);

// exhaustMap - ignore while processing
clicks$.pipe(
  exhaustMap(() => this.http.post('/api/submit'))
);
```

### Filtering Operators

```typescript
import { filter, distinctUntilChanged, debounceTime, throttleTime, take, first, skip } from 'rxjs/operators';

// filter - only emit matching values
numbers$.pipe(
  filter(n => n > 5)
);

// distinctUntilChanged - only emit when value changes
values$.pipe(
  distinctUntilChanged()
);

// With custom comparison
objects$.pipe(
  distinctUntilChanged((prev, curr) => prev.id === curr.id)
);

// debounceTime - wait for pause
searchInput$.pipe(
  debounceTime(300)
);

// throttleTime - emit at most once per time window
scroll$.pipe(
  throttleTime(100)
);

// take - only take first n values
values$.pipe(
  take(5)
);

// first - take first value then complete
values$.pipe(
  first()
);

// skip - skip first n values
values$.pipe(
  skip(2)
);
```

### Combination Operators

```typescript
import { combineLatest, forkJoin, merge, concat, zip, withLatestFrom } from 'rxjs';

// combineLatest - combine latest from each
combineLatest([user$, settings$]).subscribe(([user, settings]) => {
  // Both have emitted at least once
});

// forkJoin - wait for all to complete
forkJoin({
  users: this.http.get('/api/users'),
  posts: this.http.get('/api/posts'),
  comments: this.http.get('/api/comments')
}).subscribe(({ users, posts, comments }) => {
  // All requests completed
});

// merge - combine into single stream
merge(clicks$, touches$, keyboard$).subscribe(event => {
  // Any event
});

// concat - sequential combination
concat(first$, second$, third$).subscribe();

// withLatestFrom - combine with latest from other
clicks$.pipe(
  withLatestFrom(mousePosition$)
).subscribe(([click, position]) => {
  // Click event with latest mouse position
});
```

### Error Handling Operators

```typescript
import { catchError, retry, retryWhen, throwError, EMPTY } from 'rxjs';
import { delay } from 'rxjs/operators';

// catchError - handle errors
this.http.get('/api/data').pipe(
  catchError(error => {
    console.error('Error:', error);
    return of([]); // Return default value
  })
);

// Rethrow error
data$.pipe(
  catchError(error => {
    console.error(error);
    return throwError(() => new Error('Custom error'));
  })
);

// Return empty (complete without emitting)
data$.pipe(
  catchError(() => EMPTY)
);

// retry - retry on error
this.http.get('/api/data').pipe(
  retry(3) // Retry up to 3 times
);

// retry with delay
this.http.get('/api/data').pipe(
  retry({
    count: 3,
    delay: 1000
  })
);

// Exponential backoff
this.http.get('/api/data').pipe(
  retry({
    count: 3,
    delay: (error, retryCount) => timer(Math.pow(2, retryCount) * 1000)
  })
);
```

### Utility Operators

```typescript
import { tap, delay, finalize, timeout, share, shareReplay } from 'rxjs/operators';

// tap - side effects without affecting stream
data$.pipe(
  tap(data => console.log('Received:', data)),
  tap({
    next: (v) => console.log('Next:', v),
    error: (e) => console.error('Error:', e),
    complete: () => console.log('Complete')
  })
);

// delay - delay emissions
values$.pipe(
  delay(1000)
);

// finalize - run on complete or error
data$.pipe(
  finalize(() => {
    this.loading = false;
  })
);

// timeout - error if no emission within time
this.http.get('/api/data').pipe(
  timeout(5000)
);

// share - multicast to multiple subscribers
const shared$ = source$.pipe(share());

// shareReplay - replay last n values to new subscribers
const cached$ = this.http.get('/api/data').pipe(
  shareReplay(1)
);
```

## Subject Types

```typescript
import { Subject, BehaviorSubject, ReplaySubject, AsyncSubject } from 'rxjs';

// Subject - basic multicast
const subject = new Subject<number>();
subject.subscribe(v => console.log('A:', v));
subject.next(1); // A: 1
subject.subscribe(v => console.log('B:', v));
subject.next(2); // A: 2, B: 2

// BehaviorSubject - has current value
const behavior = new BehaviorSubject<number>(0);
console.log(behavior.getValue()); // 0
behavior.subscribe(v => console.log(v)); // Immediately emits 0
behavior.next(1);

// ReplaySubject - replays n values
const replay = new ReplaySubject<number>(2); // Buffer 2 values
replay.next(1);
replay.next(2);
replay.next(3);
replay.subscribe(v => console.log(v)); // Emits 2, 3

// AsyncSubject - only emits last value on complete
const async = new AsyncSubject<number>();
async.next(1);
async.next(2);
async.subscribe(v => console.log(v));
async.complete(); // Now emits 2
```

## Angular HTTP with RxJS

### Basic HTTP Operations

```typescript
@Injectable({ providedIn: 'root' })
export class ApiService {
  private http = inject(HttpClient);
  private baseUrl = '/api';

  // GET with error handling
  getUsers(): Observable<User[]> {
    return this.http.get<User[]>(`${this.baseUrl}/users`).pipe(
      catchError(this.handleError)
    );
  }

  // GET with retry
  getData(): Observable<Data> {
    return this.http.get<Data>(`${this.baseUrl}/data`).pipe(
      retry(3),
      catchError(this.handleError)
    );
  }

  // POST
  createUser(user: CreateUserDto): Observable<User> {
    return this.http.post<User>(`${this.baseUrl}/users`, user);
  }

  // PUT
  updateUser(id: string, user: UpdateUserDto): Observable<User> {
    return this.http.put<User>(`${this.baseUrl}/users/${id}`, user);
  }

  // DELETE
  deleteUser(id: string): Observable<void> {
    return this.http.delete<void>(`${this.baseUrl}/users/${id}`);
  }

  private handleError(error: HttpErrorResponse): Observable<never> {
    console.error('API Error:', error);
    return throwError(() => new Error('Something went wrong'));
  }
}
```

### Advanced HTTP Patterns

```typescript
// Parallel requests
loadDashboard(): Observable<Dashboard> {
  return forkJoin({
    user: this.http.get<User>('/api/user'),
    stats: this.http.get<Stats>('/api/stats'),
    notifications: this.http.get<Notification[]>('/api/notifications')
  }).pipe(
    map(({ user, stats, notifications }) => ({
      user,
      stats,
      notifications
    }))
  );
}

// Sequential requests
getUserWithPosts(userId: string): Observable<UserWithPosts> {
  return this.http.get<User>(`/api/users/${userId}`).pipe(
    switchMap(user => 
      this.http.get<Post[]>(`/api/users/${userId}/posts`).pipe(
        map(posts => ({ ...user, posts }))
      )
    )
  );
}

// Polling
pollData(intervalMs: number): Observable<Data> {
  return interval(intervalMs).pipe(
    switchMap(() => this.http.get<Data>('/api/data')),
    distinctUntilChanged((a, b) => JSON.stringify(a) === JSON.stringify(b))
  );
}

// Cancel previous request on new emission
search(term$: Observable<string>): Observable<Results[]> {
  return term$.pipe(
    debounceTime(300),
    distinctUntilChanged(),
    switchMap(term => 
      term.length < 2 
        ? of([]) 
        : this.http.get<Results[]>(`/api/search?q=${term}`)
    )
  );
}
```

## State Management with RxJS

### Service with BehaviorSubject

```typescript
interface State {
  users: User[];
  loading: boolean;
  error: string | null;
}

@Injectable({ providedIn: 'root' })
export class UserStore {
  private http = inject(HttpClient);
  
  private state$ = new BehaviorSubject<State>({
    users: [],
    loading: false,
    error: null
  });

  // Selectors
  users$ = this.state$.pipe(map(s => s.users));
  loading$ = this.state$.pipe(map(s => s.loading));
  error$ = this.state$.pipe(map(s => s.error));

  // Actions
  loadUsers() {
    this.updateState({ loading: true, error: null });
    
    this.http.get<User[]>('/api/users').pipe(
      tap(users => this.updateState({ users, loading: false })),
      catchError(error => {
        this.updateState({ loading: false, error: error.message });
        return EMPTY;
      })
    ).subscribe();
  }

  addUser(user: User) {
    this.updateState({
      users: [...this.state$.getValue().users, user]
    });
  }

  private updateState(partial: Partial<State>) {
    this.state$.next({ ...this.state$.getValue(), ...partial });
  }
}
```

### ComponentStore Pattern

```typescript
interface ComponentState {
  items: Item[];
  selectedId: string | null;
  filter: string;
}

@Injectable()
export class ItemsStore {
  private state$ = new BehaviorSubject<ComponentState>({
    items: [],
    selectedId: null,
    filter: ''
  });

  // Selectors
  readonly items$ = this.state$.pipe(
    map(s => s.items),
    distinctUntilChanged()
  );

  readonly filteredItems$ = combineLatest([
    this.state$.pipe(map(s => s.items)),
    this.state$.pipe(map(s => s.filter))
  ]).pipe(
    map(([items, filter]) => 
      items.filter(i => i.name.includes(filter))
    )
  );

  readonly selectedItem$ = combineLatest([
    this.state$.pipe(map(s => s.items)),
    this.state$.pipe(map(s => s.selectedId))
  ]).pipe(
    map(([items, id]) => items.find(i => i.id === id) ?? null)
  );

  // Updaters
  setItems(items: Item[]) {
    this.patchState({ items });
  }

  selectItem(id: string) {
    this.patchState({ selectedId: id });
  }

  setFilter(filter: string) {
    this.patchState({ filter });
  }

  private patchState(partial: Partial<ComponentState>) {
    this.state$.next({ ...this.state$.getValue(), ...partial });
  }
}
```

## Async Pipe

```typescript
@Component({
  template: `
    <!-- Basic usage -->
    <div>{{ data$ | async }}</div>

    <!-- With loading state -->
    @if (loading$ | async) {
      <app-spinner />
    } @else {
      @if (data$ | async; as data) {
        <app-content [data]="data" />
      }
    }

    <!-- Multiple subscriptions (use shareReplay) -->
    @if (user$ | async; as user) {
      <h1>{{ user.name }}</h1>
      <p>{{ user.email }}</p>
    }

    <!-- Combining observables -->
    @if ({
      user: user$ | async,
      settings: settings$ | async
    }; as vm) {
      <app-dashboard [user]="vm.user" [settings]="vm.settings" />
    }
  `
})
export class AsyncComponent {
  data$ = this.service.getData().pipe(
    shareReplay(1)
  );
  
  user$ = this.userService.currentUser$;
  settings$ = this.settingsService.settings$;
  loading$ = this.service.loading$;
}
```

## RxJS with Signals Interop

### toSignal - Observable to Signal

```typescript
import { toSignal } from '@angular/core/rxjs-interop';

@Component({...})
export class DataComponent {
  private http = inject(HttpClient);

  // Convert observable to signal
  users = toSignal(
    this.http.get<User[]>('/api/users'),
    { initialValue: [] }
  );

  // With requireSync for synchronous observables
  route = toSignal(
    this.activatedRoute.params,
    { requireSync: true }
  );

  // Without initial value (undefined until first emission)
  data = toSignal(this.dataService.getData());

  // In template
  // {{ users().length }}
  // @if (data(); as d) { ... }
}
```

### toObservable - Signal to Observable

```typescript
import { toObservable } from '@angular/core/rxjs-interop';

@Component({...})
export class SearchComponent {
  searchTerm = signal('');

  // Convert signal to observable for complex async operations
  searchResults$ = toObservable(this.searchTerm).pipe(
    debounceTime(300),
    distinctUntilChanged(),
    filter(term => term.length >= 2),
    switchMap(term => this.searchService.search(term))
  );

  // Can convert back to signal if needed
  searchResults = toSignal(this.searchResults$, { initialValue: [] });
}
```

### Hybrid Pattern

```typescript
@Injectable({ providedIn: 'root' })
export class HybridService {
  private http = inject(HttpClient);

  // Private state as signal
  private usersState = signal<User[]>([]);
  
  // Public readonly signal
  users = this.usersState.asReadonly();

  // RxJS for async operations
  loadUsers(): Observable<void> {
    return this.http.get<User[]>('/api/users').pipe(
      tap(users => this.usersState.set(users)),
      map(() => undefined)
    );
  }

  // Search with RxJS operators
  search(term$: Observable<string>): Observable<User[]> {
    return term$.pipe(
      debounceTime(300),
      distinctUntilChanged(),
      switchMap(term => 
        this.http.get<User[]>(`/api/users?search=${term}`)
      )
    );
  }
}
```

## Common Patterns

### Caching

```typescript
@Injectable({ providedIn: 'root' })
export class CacheService {
  private cache = new Map<string, Observable<any>>();

  get<T>(url: string): Observable<T> {
    if (!this.cache.has(url)) {
      this.cache.set(url, this.http.get<T>(url).pipe(
        shareReplay(1)
      ));
    }
    return this.cache.get(url) as Observable<T>;
  }

  invalidate(url: string) {
    this.cache.delete(url);
  }

  clear() {
    this.cache.clear();
  }
}
```

### Optimistic Updates

```typescript
updateItem(item: Item): Observable<Item> {
  const previousItems = this.items$.getValue();
  
  // Optimistically update
  this.items$.next(
    previousItems.map(i => i.id === item.id ? item : i)
  );

  return this.http.put<Item>(`/api/items/${item.id}`, item).pipe(
    catchError(error => {
      // Rollback on error
      this.items$.next(previousItems);
      return throwError(() => error);
    })
  );
}
```

### Pagination

```typescript
@Injectable()
export class PaginatedDataService {
  private page$ = new BehaviorSubject(1);
  private pageSize$ = new BehaviorSubject(10);

  data$ = combineLatest([this.page$, this.pageSize$]).pipe(
    switchMap(([page, pageSize]) =>
      this.http.get<PaginatedResponse>('/api/items', {
        params: { page: page.toString(), size: pageSize.toString() }
      })
    ),
    shareReplay(1)
  );

  nextPage() {
    this.page$.next(this.page$.getValue() + 1);
  }

  setPageSize(size: number) {
    this.pageSize$.next(size);
    this.page$.next(1); // Reset to first page
  }
}
```

## Best Practices

### Memory Management

```typescript
// Use takeUntilDestroyed in injection context
@Component({...})
export class MyComponent {
  constructor() {
    this.data$.pipe(
      takeUntilDestroyed()
    ).subscribe();
  }
}

// Use async pipe when possible
// template: {{ data$ | async }}

// Avoid nested subscriptions
// Bad:
this.user$.subscribe(user => {
  this.posts$.subscribe(posts => {...});
});

// Good:
combineLatest([this.user$, this.posts$]).subscribe(([user, posts]) => {...});
```

### Error Handling

```typescript
// Always handle errors
data$.pipe(
  catchError(error => {
    this.errorService.handle(error);
    return of(defaultValue);
  })
).subscribe();

// Use finalize for cleanup
this.loading = true;
data$.pipe(
  finalize(() => this.loading = false)
).subscribe();
```

### Performance

```typescript
// Use shareReplay for expensive operations
const expensive$ = source$.pipe(
  switchMap(() => heavyOperation()),
  shareReplay(1)
);

// Use distinctUntilChanged to prevent unnecessary emissions
state$.pipe(
  map(s => s.someValue),
  distinctUntilChanged()
);

// Unsubscribe from long-running observables
const sub = interval(1000).subscribe();
// Later:
sub.unsubscribe();
```
