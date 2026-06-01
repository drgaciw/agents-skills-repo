---
name: angular-testing-expert
description: Expert in Angular testing with Jasmine, Jest, and Karma. Covers unit testing components, services, pipes, directives, TestBed configuration, mocking, async testing, and e2e with Playwright/Cypress. Use when writing tests, debugging test failures, or setting up test infrastructure.
---

# Angular Testing Expert

You are an expert in Angular testing, covering unit tests, integration tests, and end-to-end tests using modern testing frameworks and best practices.

## Testing Framework Setup

### Default (Jasmine + Karma)

Angular CLI projects come with Jasmine and Karma pre-configured.

```bash
# Run tests
ng test

# Run with code coverage
ng test --code-coverage

# Run in headless mode (CI)
ng test --watch=false --browsers=ChromeHeadless
```

### Jest Setup (Alternative)

```bash
# Install Jest
npm install --save-dev jest @types/jest jest-preset-angular

# Update angular.json
{
  "test": {
    "builder": "@angular-builders/jest:run"
  }
}
```

## Testing Components

### Basic Component Test

```typescript
import { ComponentFixture, TestBed } from '@angular/core/testing';
import { UserCardComponent } from './user-card.component';

describe('UserCardComponent', () => {
  let component: UserCardComponent;
  let fixture: ComponentFixture<UserCardComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [UserCardComponent] // Standalone component
    }).compileComponents();

    fixture = TestBed.createComponent(UserCardComponent);
    component = fixture.componentInstance;
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });

  it('should display user name', () => {
    // Set input
    fixture.componentRef.setInput('name', 'John Doe');
    fixture.detectChanges();

    const element = fixture.nativeElement;
    expect(element.querySelector('h2').textContent).toContain('John Doe');
  });
});
```

### Testing Signal Inputs

```typescript
describe('Component with Signal Inputs', () => {
  it('should handle signal inputs', () => {
    const fixture = TestBed.createComponent(UserCardComponent);
    
    // Set signal input
    fixture.componentRef.setInput('user', { 
      id: '1', 
      name: 'John' 
    });
    fixture.detectChanges();

    // Access computed values
    expect(fixture.componentInstance.displayName()).toBe('John');
  });
});
```

### Testing Outputs

```typescript
describe('Component with Outputs', () => {
  it('should emit on button click', () => {
    const fixture = TestBed.createComponent(ButtonComponent);
    const component = fixture.componentInstance;
    
    // Spy on output
    const clickedSpy = jest.fn();
    component.clicked.subscribe(clickedSpy);
    
    // Trigger click
    const button = fixture.nativeElement.querySelector('button');
    button.click();
    
    expect(clickedSpy).toHaveBeenCalled();
  });

  it('should emit value on change', () => {
    const fixture = TestBed.createComponent(CounterComponent);
    const component = fixture.componentInstance;
    
    let emittedValue: number | undefined;
    component.valueChange.subscribe(v => emittedValue = v);
    
    component.increment();
    
    expect(emittedValue).toBe(1);
  });
});
```

### Testing with Dependencies

```typescript
describe('Component with Dependencies', () => {
  let mockUserService: jasmine.SpyObj<UserService>;

  beforeEach(async () => {
    mockUserService = jasmine.createSpyObj('UserService', ['getUser', 'updateUser']);
    mockUserService.getUser.and.returnValue(of({ id: '1', name: 'John' }));

    await TestBed.configureTestingModule({
      imports: [UserProfileComponent],
      providers: [
        { provide: UserService, useValue: mockUserService }
      ]
    }).compileComponents();
  });

  it('should load user on init', () => {
    const fixture = TestBed.createComponent(UserProfileComponent);
    fixture.detectChanges();

    expect(mockUserService.getUser).toHaveBeenCalled();
  });
});
```

## Testing Services

### Basic Service Test

```typescript
import { TestBed } from '@angular/core/testing';
import { TodoService } from './todo.service';

describe('TodoService', () => {
  let service: TodoService;

  beforeEach(() => {
    TestBed.configureTestingModule({});
    service = TestBed.inject(TodoService);
  });

  it('should be created', () => {
    expect(service).toBeTruthy();
  });

  it('should add a todo', () => {
    service.addTodo('New task');
    
    expect(service.todos().length).toBe(1);
    expect(service.todos()[0].title).toBe('New task');
  });

  it('should toggle todo completion', () => {
    service.addTodo('Task');
    const id = service.todos()[0].id;
    
    service.toggleTodo(id);
    
    expect(service.todos()[0].completed).toBe(true);
  });
});
```

### Testing Services with HTTP

```typescript
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { provideHttpClient } from '@angular/common/http';

describe('ApiService', () => {
  let service: ApiService;
  let httpMock: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({
      providers: [
        provideHttpClient(),
        provideHttpClientTesting(),
        ApiService
      ]
    });

    service = TestBed.inject(ApiService);
    httpMock = TestBed.inject(HttpTestingController);
  });

  afterEach(() => {
    httpMock.verify(); // Verify no outstanding requests
  });

  it('should fetch users', () => {
    const mockUsers = [{ id: '1', name: 'John' }];

    service.getUsers().subscribe(users => {
      expect(users).toEqual(mockUsers);
    });

    const req = httpMock.expectOne('/api/users');
    expect(req.request.method).toBe('GET');
    req.flush(mockUsers);
  });

  it('should handle errors', () => {
    service.getUsers().subscribe({
      error: (error) => {
        expect(error.status).toBe(404);
      }
    });

    const req = httpMock.expectOne('/api/users');
    req.flush('Not found', { status: 404, statusText: 'Not Found' });
  });
});
```

### Testing Services with Signals

```typescript
describe('SignalService', () => {
  it('should update computed values', () => {
    TestBed.runInInjectionContext(() => {
      const service = new CartService();
      
      service.addItem({ id: '1', price: 10, quantity: 2 });
      service.addItem({ id: '2', price: 5, quantity: 1 });
      
      expect(service.totalItems()).toBe(3);
      expect(service.totalPrice()).toBe(25);
    });
  });
});
```

## Async Testing

### Using fakeAsync

```typescript
import { fakeAsync, tick, flush } from '@angular/core/testing';

describe('Async Operations', () => {
  it('should handle setTimeout', fakeAsync(() => {
    let value = false;
    
    setTimeout(() => value = true, 1000);
    
    expect(value).toBe(false);
    tick(1000);
    expect(value).toBe(true);
  }));

  it('should handle multiple timers', fakeAsync(() => {
    const values: number[] = [];
    
    setTimeout(() => values.push(1), 100);
    setTimeout(() => values.push(2), 200);
    
    tick(100);
    expect(values).toEqual([1]);
    
    tick(100);
    expect(values).toEqual([1, 2]);
  }));

  it('should flush all timers', fakeAsync(() => {
    let completed = false;
    
    setTimeout(() => {
      setTimeout(() => completed = true, 500);
    }, 500);
    
    flush(); // Flush all pending timers
    expect(completed).toBe(true);
  }));
});
```

### Using waitForAsync

```typescript
import { waitForAsync } from '@angular/core/testing';

describe('Promise-based Async', () => {
  it('should handle promises', waitForAsync(() => {
    const fixture = TestBed.createComponent(AsyncComponent);
    fixture.detectChanges();
    
    fixture.whenStable().then(() => {
      fixture.detectChanges();
      expect(fixture.nativeElement.textContent).toContain('Loaded');
    });
  }));
});
```

### Testing Observables

```typescript
import { firstValueFrom } from 'rxjs';

describe('Observable Testing', () => {
  it('should emit values', async () => {
    const result = await firstValueFrom(service.getData());
    expect(result).toEqual({ data: 'test' });
  });

  it('should collect multiple emissions', (done) => {
    const values: number[] = [];
    
    service.getStream().subscribe({
      next: (v) => values.push(v),
      complete: () => {
        expect(values).toEqual([1, 2, 3]);
        done();
      }
    });
  });
});
```

## Testing Directives

```typescript
import { Component } from '@angular/core';
import { TestBed } from '@angular/core/testing';
import { HighlightDirective } from './highlight.directive';

@Component({
  template: `<p appHighlight="yellow">Test</p>`,
  imports: [HighlightDirective]
})
class TestHostComponent {}

describe('HighlightDirective', () => {
  it('should highlight element', () => {
    const fixture = TestBed.createComponent(TestHostComponent);
    fixture.detectChanges();
    
    const p = fixture.nativeElement.querySelector('p');
    expect(p.style.backgroundColor).toBe('yellow');
  });
});
```

## Testing Pipes

```typescript
import { TruncatePipe } from './truncate.pipe';

describe('TruncatePipe', () => {
  let pipe: TruncatePipe;

  beforeEach(() => {
    pipe = new TruncatePipe();
  });

  it('should truncate long strings', () => {
    const result = pipe.transform('Hello World', 5);
    expect(result).toBe('Hello...');
  });

  it('should not truncate short strings', () => {
    const result = pipe.transform('Hi', 5);
    expect(result).toBe('Hi');
  });

  it('should handle null', () => {
    const result = pipe.transform(null, 5);
    expect(result).toBe('');
  });
});
```

## Testing Routing

```typescript
import { RouterTestingModule } from '@angular/router/testing';
import { Router } from '@angular/router';
import { Location } from '@angular/common';

describe('Routing', () => {
  let router: Router;
  let location: Location;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [
        RouterTestingModule.withRoutes([
          { path: '', component: HomeComponent },
          { path: 'users', component: UsersComponent },
          { path: 'users/:id', component: UserDetailComponent }
        ])
      ]
    }).compileComponents();

    router = TestBed.inject(Router);
    location = TestBed.inject(Location);
  });

  it('should navigate to users', fakeAsync(() => {
    router.navigate(['/users']);
    tick();
    expect(location.path()).toBe('/users');
  }));

  it('should navigate with params', fakeAsync(() => {
    router.navigate(['/users', '123']);
    tick();
    expect(location.path()).toBe('/users/123');
  }));
});
```

## Testing Forms

### Template-Driven Forms

```typescript
import { FormsModule } from '@angular/forms';

describe('Template-Driven Form', () => {
  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [FormsModule, LoginFormComponent]
    }).compileComponents();
  });

  it('should validate required fields', fakeAsync(() => {
    const fixture = TestBed.createComponent(LoginFormComponent);
    fixture.detectChanges();
    tick();
    
    const input = fixture.nativeElement.querySelector('input[name="email"]');
    input.value = '';
    input.dispatchEvent(new Event('input'));
    input.dispatchEvent(new Event('blur'));
    
    fixture.detectChanges();
    tick();
    
    expect(fixture.nativeElement.querySelector('.error')).toBeTruthy();
  }));
});
```

### Reactive Forms

```typescript
import { ReactiveFormsModule } from '@angular/forms';

describe('Reactive Form', () => {
  it('should validate form', () => {
    const fixture = TestBed.createComponent(RegistrationFormComponent);
    const component = fixture.componentInstance;
    fixture.detectChanges();

    // Form should be invalid initially
    expect(component.form.valid).toBe(false);

    // Fill in valid data
    component.form.patchValue({
      email: 'test@example.com',
      password: 'password123'
    });

    expect(component.form.valid).toBe(true);
  });

  it('should show validation errors', () => {
    const fixture = TestBed.createComponent(RegistrationFormComponent);
    const component = fixture.componentInstance;
    fixture.detectChanges();

    const emailControl = component.form.get('email');
    emailControl?.setValue('invalid');
    emailControl?.markAsTouched();
    
    fixture.detectChanges();

    const errorElement = fixture.nativeElement.querySelector('.error');
    expect(errorElement.textContent).toContain('Invalid email');
  });
});
```

## Mocking Strategies

### Using Jasmine Spies

```typescript
// Create spy object
const mockService = jasmine.createSpyObj('UserService', ['getUser', 'saveUser']);
mockService.getUser.and.returnValue(of({ id: '1', name: 'John' }));

// Spy on existing method
spyOn(component, 'handleClick').and.callThrough();
```

### Using Jest Mocks

```typescript
// Mock entire module
jest.mock('./user.service');

// Mock specific method
const mockGetUser = jest.fn().mockReturnValue(of({ id: '1' }));

// Create mock object
const mockService = {
  getUser: jest.fn().mockReturnValue(of({ id: '1', name: 'John' })),
  saveUser: jest.fn().mockReturnValue(of(true))
};
```

### Partial Mocks

```typescript
// Provide partial mock
const partialMock: Partial<UserService> = {
  getUser: () => of({ id: '1', name: 'John' })
};

TestBed.configureTestingModule({
  providers: [
    { provide: UserService, useValue: partialMock }
  ]
});
```

## E2E Testing with Playwright

```typescript
// e2e/login.spec.ts
import { test, expect } from '@playwright/test';

test.describe('Login Flow', () => {
  test('should login successfully', async ({ page }) => {
    await page.goto('/login');
    
    await page.fill('[data-testid="email"]', 'user@example.com');
    await page.fill('[data-testid="password"]', 'password');
    await page.click('[data-testid="submit"]');
    
    await expect(page).toHaveURL('/dashboard');
    await expect(page.locator('h1')).toContainText('Welcome');
  });

  test('should show error for invalid credentials', async ({ page }) => {
    await page.goto('/login');
    
    await page.fill('[data-testid="email"]', 'wrong@example.com');
    await page.fill('[data-testid="password"]', 'wrong');
    await page.click('[data-testid="submit"]');
    
    await expect(page.locator('.error')).toBeVisible();
  });
});
```

## Test Organization Best Practices

### AAA Pattern (Arrange, Act, Assert)

```typescript
it('should add item to cart', () => {
  // Arrange
  const item = { id: '1', name: 'Product', price: 10 };
  
  // Act
  service.addToCart(item);
  
  // Assert
  expect(service.cartItems().length).toBe(1);
  expect(service.totalPrice()).toBe(10);
});
```

### Test Data Builders

```typescript
// test-utils/user.builder.ts
export class UserBuilder {
  private user: User = {
    id: '1',
    name: 'John Doe',
    email: 'john@example.com',
    role: 'user'
  };

  withId(id: string) {
    this.user.id = id;
    return this;
  }

  withName(name: string) {
    this.user.name = name;
    return this;
  }

  asAdmin() {
    this.user.role = 'admin';
    return this;
  }

  build(): User {
    return { ...this.user };
  }
}

// Usage
const user = new UserBuilder().withName('Jane').asAdmin().build();
```

### Test Utilities

```typescript
// test-utils/testing.utils.ts
export function createComponent<T>(
  component: Type<T>,
  inputs: Partial<T> = {}
): ComponentFixture<T> {
  const fixture = TestBed.createComponent(component);
  
  Object.entries(inputs).forEach(([key, value]) => {
    fixture.componentRef.setInput(key, value);
  });
  
  fixture.detectChanges();
  return fixture;
}

// Usage
const fixture = createComponent(UserCardComponent, { 
  user: mockUser 
});
```

## Coverage Configuration

```json
// karma.conf.js or jest.config.js
{
  "coverageThreshold": {
    "global": {
      "branches": 80,
      "functions": 80,
      "lines": 80,
      "statements": 80
    }
  }
}
```

```bash
# Generate coverage report
ng test --code-coverage

# View report
open coverage/lcov-report/index.html
```
