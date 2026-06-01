# Smart Recipe Box - TypeScript Interfaces

## Core Interfaces

```typescript
// src/app/models/recipe.interface.ts

export interface Recipe {
  id: string;
  title: string;
  description: string;
  imageUrl: string;
  prepTime: number;      // in minutes
  cookTime: number;      // in minutes
  servings: number;
  difficulty: 'easy' | 'medium' | 'hard';
  isVegetarian: boolean;
  isVegan: boolean;
  isFavorite: boolean;
  ingredients: Ingredient[];
  instructions: string[];
  tags: string[];
  createdAt: Date;
  updatedAt: Date;
}

export interface Ingredient {
  id: string;
  name: string;
  amount: number;
  unit: string;
  isOptional: boolean;
}

export interface RecipeFilter {
  searchTerm: string;
  isVegetarian?: boolean;
  isVegan?: boolean;
  difficulty?: 'easy' | 'medium' | 'hard';
  maxPrepTime?: number;
  tags?: string[];
}

export interface RecipeFormData {
  title: string;
  description: string;
  imageUrl: string;
  prepTime: number;
  cookTime: number;
  servings: number;
  difficulty: 'easy' | 'medium' | 'hard';
  isVegetarian: boolean;
  isVegan: boolean;
  ingredients: IngredientFormData[];
  instructions: string[];
  tags: string[];
}

export interface IngredientFormData {
  name: string;
  amount: number;
  unit: string;
  isOptional: boolean;
}
```

## Mock Data

```typescript
// src/app/data/mock-recipes.ts

import { Recipe } from '../models/recipe.interface';

export const MOCK_RECIPES: Recipe[] = [
  {
    id: '1',
    title: 'Classic Margherita Pizza',
    description: 'A simple and delicious Italian pizza with fresh tomatoes, mozzarella, and basil.',
    imageUrl: 'https://example.com/pizza.jpg',
    prepTime: 20,
    cookTime: 15,
    servings: 4,
    difficulty: 'medium',
    isVegetarian: true,
    isVegan: false,
    isFavorite: true,
    ingredients: [
      { id: '1', name: 'Pizza dough', amount: 500, unit: 'g', isOptional: false },
      { id: '2', name: 'Tomato sauce', amount: 200, unit: 'ml', isOptional: false },
      { id: '3', name: 'Fresh mozzarella', amount: 250, unit: 'g', isOptional: false },
      { id: '4', name: 'Fresh basil', amount: 10, unit: 'leaves', isOptional: false },
      { id: '5', name: 'Olive oil', amount: 2, unit: 'tbsp', isOptional: false }
    ],
    instructions: [
      'Preheat oven to 250°C (480°F).',
      'Roll out the pizza dough on a floured surface.',
      'Spread tomato sauce evenly, leaving a border.',
      'Add torn mozzarella pieces.',
      'Bake for 12-15 minutes until crust is golden.',
      'Top with fresh basil and drizzle with olive oil.'
    ],
    tags: ['italian', 'pizza', 'dinner'],
    createdAt: new Date('2024-01-15'),
    updatedAt: new Date('2024-01-15')
  },
  {
    id: '2',
    title: 'Vegetable Stir Fry',
    description: 'Quick and healthy vegetable stir fry with a savory sauce.',
    imageUrl: 'https://example.com/stirfry.jpg',
    prepTime: 15,
    cookTime: 10,
    servings: 2,
    difficulty: 'easy',
    isVegetarian: true,
    isVegan: true,
    isFavorite: false,
    ingredients: [
      { id: '1', name: 'Broccoli', amount: 200, unit: 'g', isOptional: false },
      { id: '2', name: 'Bell peppers', amount: 2, unit: 'pcs', isOptional: false },
      { id: '3', name: 'Carrots', amount: 2, unit: 'pcs', isOptional: false },
      { id: '4', name: 'Soy sauce', amount: 3, unit: 'tbsp', isOptional: false },
      { id: '5', name: 'Sesame oil', amount: 1, unit: 'tbsp', isOptional: false },
      { id: '6', name: 'Garlic', amount: 3, unit: 'cloves', isOptional: false }
    ],
    instructions: [
      'Cut all vegetables into bite-sized pieces.',
      'Heat sesame oil in a wok over high heat.',
      'Add garlic and stir for 30 seconds.',
      'Add vegetables and stir fry for 5-7 minutes.',
      'Add soy sauce and toss to coat.',
      'Serve immediately over rice.'
    ],
    tags: ['asian', 'healthy', 'quick', 'vegan'],
    createdAt: new Date('2024-02-01'),
    updatedAt: new Date('2024-02-01')
  },
  {
    id: '3',
    title: 'Chocolate Lava Cake',
    description: 'Decadent individual chocolate cakes with a molten center.',
    imageUrl: 'https://example.com/lavacake.jpg',
    prepTime: 15,
    cookTime: 12,
    servings: 4,
    difficulty: 'hard',
    isVegetarian: true,
    isVegan: false,
    isFavorite: true,
    ingredients: [
      { id: '1', name: 'Dark chocolate', amount: 200, unit: 'g', isOptional: false },
      { id: '2', name: 'Butter', amount: 100, unit: 'g', isOptional: false },
      { id: '3', name: 'Eggs', amount: 4, unit: 'pcs', isOptional: false },
      { id: '4', name: 'Sugar', amount: 100, unit: 'g', isOptional: false },
      { id: '5', name: 'Flour', amount: 50, unit: 'g', isOptional: false },
      { id: '6', name: 'Vanilla ice cream', amount: 4, unit: 'scoops', isOptional: true }
    ],
    instructions: [
      'Preheat oven to 200°C (400°F).',
      'Melt chocolate and butter together.',
      'Whisk eggs and sugar until pale and fluffy.',
      'Fold in chocolate mixture and flour.',
      'Pour into greased ramekins.',
      'Bake for exactly 12 minutes.',
      'Invert onto plates and serve with ice cream.'
    ],
    tags: ['dessert', 'chocolate', 'special-occasion'],
    createdAt: new Date('2024-02-14'),
    updatedAt: new Date('2024-02-14')
  }
];
```

## Utility Types

```typescript
// src/app/types/utility.types.ts

export type RecipeId = string;

export type SortDirection = 'asc' | 'desc';

export type SortField = 'title' | 'prepTime' | 'cookTime' | 'difficulty' | 'createdAt';

export interface SortConfig {
  field: SortField;
  direction: SortDirection;
}

export interface PaginationConfig {
  page: number;
  pageSize: number;
  total: number;
}

export interface ApiResponse<T> {
  data: T;
  success: boolean;
  message?: string;
  errors?: string[];
}
```
