# Angular AI Tutor - Exercise Templates

## Phase 1 Exercises

### Module 1: Getting Started
**Exercise**: Set up your Smart Recipe Box project
- Create new Angular project: `ng new smart-recipe-box`
- Navigate to the project and run the dev server
- Verify the default Angular page loads

### Module 2: Interpolation
**Exercise**: Display a welcome message
- Create a `title` property with value "Smart Recipe Box"
- Display it in the template using interpolation
- Add a `subtitle` property and display it below the title

### Module 3: Event Listeners
**Exercise**: Add an interactive button
- Create a button that says "Show Recipes"
- Add a click handler that logs "Recipes button clicked!"
- Bonus: Toggle button text between "Show" and "Hide"

## Phase 2 Exercises

### Module 4: Signals (set)
**Exercise**: Create a recipe counter
- Create a signal `recipeCount` initialized to 0
- Add a button that sets the count to a specific value
- Display the current count in the template

### Module 5: Signals (update)
**Exercise**: Increment/decrement counter
- Add "Add Recipe" button that increments count
- Add "Remove Recipe" button that decrements (min 0)
- Display the count with appropriate messaging

### Module 6: Computed Signals
**Exercise**: Recipe summary
- Create signals for `vegetarianCount` and `nonVegetarianCount`
- Create a computed signal for `totalRecipes`
- Display all three values in the template

## Phase 3 Exercises

### Module 7: Template Binding
**Exercise**: Recipe card with dynamic image
- Create a recipe object with `title`, `imageUrl`, `isVegetarian`
- Bind the image source and alt text dynamically
- Add a CSS class conditionally based on `isVegetarian`

### Module 8: Components
**Exercise**: Create RecipeCard component
- Generate a new component: `ng generate component recipe-card`
- Move recipe display logic to the new component
- Use the component in AppComponent

### Module 9: Component Inputs
**Exercise**: Pass recipe data to RecipeCard
- Add a `recipe` input using the signal-based `input()` function
- Make it required using `input.required<Recipe>()`
- Display recipe properties in the card template

### Module 10: Styling
**Exercise**: Style the RecipeCard
- Add component-scoped styles
- Style the card with border, padding, shadow
- Add hover effect

### Module 11: List Rendering
**Exercise**: Display recipe list
- Create an array of recipes
- Use `@for` to render a RecipeCard for each
- Add `track` for performance
- Handle empty state with `@empty`

### Module 12: Conditional Rendering
**Exercise**: Conditional UI elements
- Add loading state with spinner
- Show vegetarian badge conditionally
- Display "Featured" label for special recipes

## Phase 4 Exercises

### Module 13: Two-Way Binding
**Exercise**: Search functionality
- Add search input with two-way binding
- Filter recipes based on search term
- Display filtered results

### Module 14: Services
**Exercise**: RecipeService
- Generate a service: `ng generate service services/recipe`
- Move recipe data and operations to service
- Inject service into components

### Module 15: Routing
**Exercise**: Multi-page navigation
- Create routes for home, recipe list, recipe detail
- Add navigation links
- Implement route parameters for recipe detail

### Module 16: Forms
**Exercise**: Add Recipe form
- Create form with title, description, ingredients
- Add validation (required fields, min length)
- Handle form submission

### Module 17: Angular Material
**Exercise**: Material UI upgrade
- Install Angular Material
- Replace buttons with mat-button
- Use mat-card for RecipeCard
- Add mat-toolbar for navigation

## Verification Checklist

For each exercise, verify:
- [ ] Code compiles without errors
- [ ] Functionality works as expected
- [ ] No console errors
- [ ] Follows Angular best practices
- [ ] Uses modern Angular patterns (signals, control flow)
