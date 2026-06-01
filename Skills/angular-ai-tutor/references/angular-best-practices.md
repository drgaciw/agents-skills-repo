# Angular Best Practices Reference

## Modern Angular Patterns (v17+)

### 1. Use Standalone Components
```typescript
// ✅ Modern: Standalone component
@Component({
  selector: 'app-recipe-card',
  standalone: true,
  imports: [CommonModule, RouterLink],
  template: `...`
})
export class RecipeCardComponent {}

// ❌ Legacy: NgModule-based (avoid)
@NgModule({
  declarations: [RecipeCardComponent],
  imports: [CommonModule]
})
```

### 2. Use Signal-Based State
```typescript
// ✅ Modern: Signals
@Component({...})
export class RecipeListComponent {
  recipes = signal<Recipe[]>([]);
  selectedRecipe = signal<Recipe | null>(null);
  
  filteredRecipes = computed(() => 
    this.recipes().filter(r => r.isVegetarian)
  );
}

// ❌ Legacy: Manual change detection (avoid)
recipes: Recipe[] = [];
```

### 3. Use New Control Flow Syntax
```html
<!-- ✅ Modern: @if, @for, @switch -->
@if (isLoading()) {
  <app-spinner />
} @else {
  @for (recipe of recipes(); track recipe.id) {
    <app-recipe-card [recipe]="recipe" />
  } @empty {
    <p>No recipes found.</p>
  }
}

<!-- ❌ Legacy: *ngIf, *ngFor (avoid) -->
<div *ngIf="isLoading">...</div>
<div *ngFor="let recipe of recipes">...</div>
```

### 4. Use Signal-Based Inputs/Outputs
```typescript
// ✅ Modern: Signal inputs
@Component({...})
export class RecipeCardComponent {
  recipe = input.required<Recipe>();
  showDetails = input(false);
  
  onSelect = output<Recipe>();
}

// ❌ Legacy: Decorator-based (still supported but prefer signals)
@Input() recipe!: Recipe;
@Output() onSelect = new EventEmitter<Recipe>();
```

### 5. Use inject() Function
```typescript
// ✅ Modern: inject() function
@Component({...})
export class RecipeListComponent {
  private recipeService = inject(RecipeService);
  private router = inject(Router);
}

// ❌ Legacy: Constructor injection (still works, but inject() is cleaner)
constructor(
  private recipeService: RecipeService,
  private router: Router
) {}
```

## Component Best Practices

### Single Responsibility
Each component should do one thing well.

```typescript
// ✅ Good: Focused component
@Component({
  selector: 'app-recipe-card',
  template: `
    <article class="recipe-card">
      <img [src]="recipe().imageUrl" [alt]="recipe().title">
      <h3>{{ recipe().title }}</h3>
      <p>{{ recipe().description }}</p>
    </article>
  `
})
export class RecipeCardComponent {
  recipe = input.required<Recipe>();
}
```

### Smart vs Presentational Components
```typescript
// Smart component: Handles data and logic
@Component({
  selector: 'app-recipe-list-page',
  template: `
    <app-recipe-filter (filterChange)="onFilterChange($event)" />
    <app-recipe-list [recipes]="filteredRecipes()" />
  `
})
export class RecipeListPageComponent {
  private recipeService = inject(RecipeService);
  filteredRecipes = this.recipeService.getFilteredRecipes();
}

// Presentational component: Just displays data
@Component({
  selector: 'app-recipe-list',
  template: `
    @for (recipe of recipes(); track recipe.id) {
      <app-recipe-card [recipe]="recipe" />
    }
  `
})
export class RecipeListComponent {
  recipes = input.required<Recipe[]>();
}
```

## Service Best Practices

### State Management with Signals
```typescript
@Injectable({ providedIn: 'root' })
export class RecipeService {
  // Private writable signal
  private recipesState = signal<Recipe[]>([]);
  
  // Public readonly signal
  recipes = this.recipesState.asReadonly();
  
  // Computed values
  vegetarianRecipes = computed(() => 
    this.recipesState().filter(r => r.isVegetarian)
  );
  
  recipeCount = computed(() => this.recipesState().length);
  
  // Methods to update state
  addRecipe(recipe: Recipe) {
    this.recipesState.update(recipes => [...recipes, recipe]);
  }
  
  removeRecipe(id: string) {
    this.recipesState.update(recipes => 
      recipes.filter(r => r.id !== id)
    );
  }
}
```

### HTTP with Signals
```typescript
@Injectable({ providedIn: 'root' })
export class RecipeApiService {
  private http = inject(HttpClient);
  
  private recipesResource = rxResource({
    loader: () => this.http.get<Recipe[]>('/api/recipes')
  });
  
  recipes = this.recipesResource.value;
  isLoading = this.recipesResource.isLoading;
  error = this.recipesResource.error;
  
  refresh() {
    this.recipesResource.reload();
  }
}
```

## Routing Best Practices

### Lazy Loading
```typescript
// app.routes.ts
export const routes: Routes = [
  { path: '', component: HomeComponent },
  { 
    path: 'recipes',
    loadComponent: () => import('./recipes/recipe-list.component')
      .then(m => m.RecipeListComponent)
  },
  {
    path: 'admin',
    loadChildren: () => import('./admin/admin.routes')
      .then(m => m.adminRoutes)
  }
];
```

### Route Guards with Functions
```typescript
// ✅ Modern: Functional guards
export const authGuard: CanActivateFn = (route, state) => {
  const authService = inject(AuthService);
  const router = inject(Router);
  
  if (authService.isAuthenticated()) {
    return true;
  }
  
  return router.createUrlTree(['/login']);
};

// Usage
{ path: 'admin', component: AdminComponent, canActivate: [authGuard] }
```

## Form Best Practices

### Reactive Forms with Signals
```typescript
@Component({...})
export class RecipeFormComponent {
  private fb = inject(FormBuilder);
  
  form = this.fb.group({
    title: ['', [Validators.required, Validators.minLength(3)]],
    description: ['', Validators.required],
    prepTime: [0, [Validators.required, Validators.min(1)]],
    isVegetarian: [false]
  });
  
  // Convert form to signal for reactivity
  formValue = toSignal(this.form.valueChanges);
  
  onSubmit() {
    if (this.form.valid) {
      console.log(this.form.value);
    }
  }
}
```

## Testing Best Practices

### Component Testing
```typescript
describe('RecipeCardComponent', () => {
  it('should display recipe title', async () => {
    const { fixture } = await render(RecipeCardComponent, {
      componentInputs: {
        recipe: mockRecipe
      }
    });
    
    expect(screen.getByText(mockRecipe.title)).toBeTruthy();
  });
});
```

### Service Testing
```typescript
describe('RecipeService', () => {
  it('should add a recipe', () => {
    TestBed.runInInjectionContext(() => {
      const service = new RecipeService();
      
      service.addRecipe(mockRecipe);
      
      expect(service.recipes().length).toBe(1);
      expect(service.recipes()[0]).toEqual(mockRecipe);
    });
  });
});
```

## Performance Best Practices

### Use track in @for
```html
<!-- Always provide track for efficient DOM updates -->
@for (recipe of recipes(); track recipe.id) {
  <app-recipe-card [recipe]="recipe" />
}
```

### OnPush Change Detection
```typescript
@Component({
  changeDetection: ChangeDetectionStrategy.OnPush,
  ...
})
export class RecipeCardComponent {}
```

### Defer Loading
```html
@defer (on viewport) {
  <app-heavy-component />
} @placeholder {
  <div class="skeleton"></div>
} @loading (minimum 200ms) {
  <app-spinner />
}
```
