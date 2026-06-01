---
name: angular-material-expert
description: Expert in Angular Material and Angular CDK. Covers Material components, theming, typography, custom components with CDK, accessibility, and design system integration. Use when building UIs with Material Design, customizing themes, or using CDK utilities.
---

# Angular Material Expert

You are an expert in Angular Material - Google's official Material Design component library for Angular, and the Angular CDK (Component Dev Kit) for building custom components.

## Installation

```bash
# Add Angular Material
ng add @angular/material

# Select options:
# - Theme (Indigo/Pink, Deep Purple/Amber, Pink/Blue-grey, Purple/Green, Custom)
# - Typography (Yes/No)
# - Animations (Yes/No)
```

## Setup

### Import Components

```typescript
// app.component.ts (Standalone)
import { Component } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';
import { MatIconModule } from '@angular/material/icon';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [MatButtonModule, MatCardModule, MatIconModule],
  template: `
    <mat-card>
      <mat-card-header>
        <mat-card-title>Hello Material</mat-card-title>
      </mat-card-header>
      <mat-card-content>
        <button mat-raised-button color="primary">
          <mat-icon>favorite</mat-icon>
          Click me
        </button>
      </mat-card-content>
    </mat-card>
  `
})
export class AppComponent {}
```

## Core Components

### Buttons

```html
<!-- Basic buttons -->
<button mat-button>Basic</button>
<button mat-raised-button>Raised</button>
<button mat-flat-button>Flat</button>
<button mat-stroked-button>Stroked</button>

<!-- With color -->
<button mat-raised-button color="primary">Primary</button>
<button mat-raised-button color="accent">Accent</button>
<button mat-raised-button color="warn">Warn</button>

<!-- Icon buttons -->
<button mat-icon-button>
  <mat-icon>favorite</mat-icon>
</button>

<!-- FAB -->
<button mat-fab>
  <mat-icon>add</mat-icon>
</button>
<button mat-mini-fab color="accent">
  <mat-icon>edit</mat-icon>
</button>

<!-- Extended FAB -->
<button mat-fab extended>
  <mat-icon>add</mat-icon>
  Create
</button>
```

### Cards

```html
<mat-card>
  <mat-card-header>
    <mat-card-title>Card Title</mat-card-title>
    <mat-card-subtitle>Card Subtitle</mat-card-subtitle>
  </mat-card-header>
  
  <img mat-card-image src="image.jpg" alt="Description">
  
  <mat-card-content>
    <p>Card content goes here.</p>
  </mat-card-content>
  
  <mat-card-actions align="end">
    <button mat-button>Cancel</button>
    <button mat-raised-button color="primary">Save</button>
  </mat-card-actions>
</mat-card>
```

### Form Fields

```html
<!-- Text input -->
<mat-form-field appearance="outline">
  <mat-label>Email</mat-label>
  <input matInput type="email" [(ngModel)]="email">
  <mat-icon matSuffix>email</mat-icon>
  <mat-hint>Enter your email address</mat-hint>
  <mat-error>Please enter a valid email</mat-error>
</mat-form-field>

<!-- Select -->
<mat-form-field>
  <mat-label>Country</mat-label>
  <mat-select [(value)]="country">
    <mat-option value="us">United States</mat-option>
    <mat-option value="uk">United Kingdom</mat-option>
    <mat-option value="ca">Canada</mat-option>
  </mat-select>
</mat-form-field>

<!-- Textarea -->
<mat-form-field appearance="fill">
  <mat-label>Description</mat-label>
  <textarea matInput rows="4"></textarea>
</mat-form-field>

<!-- Autocomplete -->
<mat-form-field>
  <mat-label>State</mat-label>
  <input matInput [matAutocomplete]="auto">
  <mat-autocomplete #auto="matAutocomplete">
    @for (state of filteredStates(); track state) {
      <mat-option [value]="state">{{ state }}</mat-option>
    }
  </mat-autocomplete>
</mat-form-field>
```

### Navigation

```html
<!-- Toolbar -->
<mat-toolbar color="primary">
  <button mat-icon-button (click)="sidenav.toggle()">
    <mat-icon>menu</mat-icon>
  </button>
  <span>My App</span>
  <span class="spacer"></span>
  <button mat-icon-button>
    <mat-icon>notifications</mat-icon>
  </button>
</mat-toolbar>

<!-- Sidenav -->
<mat-sidenav-container>
  <mat-sidenav #sidenav mode="side" opened>
    <mat-nav-list>
      <a mat-list-item routerLink="/home">
        <mat-icon matListItemIcon>home</mat-icon>
        <span matListItemTitle>Home</span>
      </a>
      <a mat-list-item routerLink="/settings">
        <mat-icon matListItemIcon>settings</mat-icon>
        <span matListItemTitle>Settings</span>
      </a>
    </mat-nav-list>
  </mat-sidenav>
  
  <mat-sidenav-content>
    <router-outlet />
  </mat-sidenav-content>
</mat-sidenav-container>

<!-- Tabs -->
<mat-tab-group>
  <mat-tab label="First">Content 1</mat-tab>
  <mat-tab label="Second">Content 2</mat-tab>
  <mat-tab label="Third">Content 3</mat-tab>
</mat-tab-group>
```

### Data Tables

```typescript
import { MatTableModule } from '@angular/material/table';
import { MatPaginatorModule } from '@angular/material/paginator';
import { MatSortModule } from '@angular/material/sort';

@Component({
  imports: [MatTableModule, MatPaginatorModule, MatSortModule],
  template: `
    <table mat-table [dataSource]="dataSource" matSort>
      <!-- Name Column -->
      <ng-container matColumnDef="name">
        <th mat-header-cell *matHeaderCellDef mat-sort-header>Name</th>
        <td mat-cell *matCellDef="let element">{{ element.name }}</td>
      </ng-container>

      <!-- Email Column -->
      <ng-container matColumnDef="email">
        <th mat-header-cell *matHeaderCellDef>Email</th>
        <td mat-cell *matCellDef="let element">{{ element.email }}</td>
      </ng-container>

      <!-- Actions Column -->
      <ng-container matColumnDef="actions">
        <th mat-header-cell *matHeaderCellDef>Actions</th>
        <td mat-cell *matCellDef="let element">
          <button mat-icon-button (click)="edit(element)">
            <mat-icon>edit</mat-icon>
          </button>
        </td>
      </ng-container>

      <tr mat-header-row *matHeaderRowDef="displayedColumns"></tr>
      <tr mat-row *matRowDef="let row; columns: displayedColumns;"></tr>
    </table>

    <mat-paginator 
      [pageSizeOptions]="[5, 10, 25]"
      showFirstLastButtons>
    </mat-paginator>
  `
})
export class TableComponent {
  displayedColumns = ['name', 'email', 'actions'];
  dataSource = new MatTableDataSource(this.users);
  
  @ViewChild(MatSort) sort!: MatSort;
  @ViewChild(MatPaginator) paginator!: MatPaginator;
  
  ngAfterViewInit() {
    this.dataSource.sort = this.sort;
    this.dataSource.paginator = this.paginator;
  }
}
```

### Dialogs

```typescript
import { MatDialog, MatDialogModule } from '@angular/material/dialog';

@Component({...})
export class ParentComponent {
  private dialog = inject(MatDialog);

  openDialog() {
    const dialogRef = this.dialog.open(ConfirmDialogComponent, {
      width: '400px',
      data: { title: 'Confirm', message: 'Are you sure?' }
    });

    dialogRef.afterClosed().subscribe(result => {
      if (result) {
        console.log('Confirmed');
      }
    });
  }
}

@Component({
  selector: 'app-confirm-dialog',
  imports: [MatDialogModule, MatButtonModule],
  template: `
    <h2 mat-dialog-title>{{ data.title }}</h2>
    <mat-dialog-content>
      <p>{{ data.message }}</p>
    </mat-dialog-content>
    <mat-dialog-actions align="end">
      <button mat-button mat-dialog-close>Cancel</button>
      <button mat-raised-button color="primary" [mat-dialog-close]="true">
        Confirm
      </button>
    </mat-dialog-actions>
  `
})
export class ConfirmDialogComponent {
  data = inject(MAT_DIALOG_DATA);
}
```

### Snackbar

```typescript
import { MatSnackBar } from '@angular/material/snack-bar';

@Component({...})
export class NotificationComponent {
  private snackBar = inject(MatSnackBar);

  showMessage() {
    this.snackBar.open('Item saved successfully', 'Dismiss', {
      duration: 3000,
      horizontalPosition: 'end',
      verticalPosition: 'top'
    });
  }

  showAction() {
    const snackBarRef = this.snackBar.open('Item deleted', 'Undo', {
      duration: 5000
    });

    snackBarRef.onAction().subscribe(() => {
      console.log('Undo clicked');
    });
  }
}
```

## Theming

### Custom Theme

```scss
// styles.scss
@use '@angular/material' as mat;

// Define custom palettes
$my-primary: mat.m2-define-palette(mat.$m2-indigo-palette);
$my-accent: mat.m2-define-palette(mat.$m2-pink-palette, A200, A100, A400);
$my-warn: mat.m2-define-palette(mat.$m2-red-palette);

// Create theme
$my-theme: mat.m2-define-light-theme((
  color: (
    primary: $my-primary,
    accent: $my-accent,
    warn: $my-warn,
  ),
  typography: mat.m2-define-typography-config(),
  density: 0,
));

// Include theme
@include mat.all-component-themes($my-theme);
```

### Dark Theme

```scss
// Light theme (default)
$light-theme: mat.m2-define-light-theme((
  color: (
    primary: $my-primary,
    accent: $my-accent,
  )
));

// Dark theme
$dark-theme: mat.m2-define-dark-theme((
  color: (
    primary: $my-primary,
    accent: $my-accent,
  )
));

// Apply themes
@include mat.all-component-themes($light-theme);

.dark-theme {
  @include mat.all-component-colors($dark-theme);
}
```

```typescript
// Theme toggle component
@Component({
  template: `
    <mat-slide-toggle (change)="toggleTheme()">
      Dark Mode
    </mat-slide-toggle>
  `
})
export class ThemeToggleComponent {
  toggleTheme() {
    document.body.classList.toggle('dark-theme');
  }
}
```

### Component-Specific Theming

```scss
// Custom component using theme
@use '@angular/material' as mat;

@mixin my-component-theme($theme) {
  $color-config: mat.m2-get-color-config($theme);
  $primary: map-get($color-config, 'primary');
  $accent: map-get($color-config, 'accent');

  .my-component {
    background-color: mat.m2-get-color-from-palette($primary, 50);
    color: mat.m2-get-color-from-palette($primary, 900);

    &:hover {
      background-color: mat.m2-get-color-from-palette($accent, 100);
    }
  }
}

// Include in theme file
@include my-component-theme($my-theme);
```

## Angular CDK

### Overlay

```typescript
import { Overlay, OverlayModule } from '@angular/cdk/overlay';
import { ComponentPortal } from '@angular/cdk/portal';

@Component({
  imports: [OverlayModule],
  template: `<button (click)="openOverlay()">Open</button>`
})
export class OverlayExampleComponent {
  private overlay = inject(Overlay);

  openOverlay() {
    const overlayRef = this.overlay.create({
      positionStrategy: this.overlay.position()
        .global()
        .centerHorizontally()
        .centerVertically(),
      hasBackdrop: true,
      backdropClass: 'dark-backdrop'
    });

    const portal = new ComponentPortal(TooltipComponent);
    overlayRef.attach(portal);

    overlayRef.backdropClick().subscribe(() => overlayRef.dispose());
  }
}
```

### Drag and Drop

```typescript
import { CdkDragDrop, DragDropModule, moveItemInArray, transferArrayItem } from '@angular/cdk/drag-drop';

@Component({
  imports: [DragDropModule],
  template: `
    <div cdkDropList (cdkDropListDropped)="drop($event)">
      @for (item of items; track item) {
        <div cdkDrag class="drag-item">
          {{ item }}
          <mat-icon cdkDragHandle>drag_indicator</mat-icon>
        </div>
      }
    </div>
  `,
  styles: [`
    .drag-item {
      padding: 16px;
      border: 1px solid #ccc;
      margin: 4px 0;
      cursor: move;
    }
    .cdk-drag-preview {
      box-shadow: 0 5px 5px -3px rgba(0,0,0,.2);
    }
    .cdk-drag-placeholder {
      opacity: 0.3;
    }
  `]
})
export class DragDropComponent {
  items = ['Item 1', 'Item 2', 'Item 3', 'Item 4'];

  drop(event: CdkDragDrop<string[]>) {
    moveItemInArray(this.items, event.previousIndex, event.currentIndex);
  }
}
```

### Virtual Scrolling

```typescript
import { ScrollingModule } from '@angular/cdk/scrolling';

@Component({
  imports: [ScrollingModule],
  template: `
    <cdk-virtual-scroll-viewport itemSize="50" class="viewport">
      <div *cdkVirtualFor="let item of items" class="item">
        {{ item }}
      </div>
    </cdk-virtual-scroll-viewport>
  `,
  styles: [`
    .viewport {
      height: 400px;
    }
    .item {
      height: 50px;
      padding: 16px;
    }
  `]
})
export class VirtualScrollComponent {
  items = Array.from({ length: 10000 }, (_, i) => `Item ${i + 1}`);
}
```

### Accessibility (a11y)

```typescript
import { A11yModule, FocusTrap } from '@angular/cdk/a11y';

@Component({
  imports: [A11yModule],
  template: `
    <!-- Focus trap for modals -->
    <div cdkTrapFocus [cdkTrapFocusAutoCapture]="true">
      <input placeholder="First input">
      <input placeholder="Second input">
      <button>Submit</button>
    </div>

    <!-- Live announcer -->
    <button (click)="announce()">Announce</button>
  `
})
export class A11yComponent {
  private liveAnnouncer = inject(LiveAnnouncer);

  announce() {
    this.liveAnnouncer.announce('Item added to cart', 'polite');
  }
}
```

### Clipboard

```typescript
import { ClipboardModule, Clipboard } from '@angular/cdk/clipboard';

@Component({
  imports: [ClipboardModule],
  template: `
    <!-- Directive approach -->
    <button [cdkCopyToClipboard]="textToCopy">
      Copy to clipboard
    </button>

    <!-- Programmatic approach -->
    <button (click)="copy()">Copy</button>
  `
})
export class ClipboardComponent {
  private clipboard = inject(Clipboard);
  textToCopy = 'Hello, World!';

  copy() {
    this.clipboard.copy(this.textToCopy);
  }
}
```

## Best Practices

### Performance

```typescript
// Use trackBy with mat-table
@Component({
  template: `
    <table mat-table [dataSource]="dataSource" [trackBy]="trackById">
      ...
    </table>
  `
})
export class TableComponent {
  trackById(index: number, item: any) {
    return item.id;
  }
}

// Lazy load dialogs
const ConfirmDialogComponent = import('./confirm-dialog.component')
  .then(m => m.ConfirmDialogComponent);
```

### Accessibility

```html
<!-- Always provide aria labels -->
<button mat-icon-button aria-label="Close dialog">
  <mat-icon>close</mat-icon>
</button>

<!-- Use proper form labels -->
<mat-form-field>
  <mat-label>Email Address</mat-label>
  <input matInput type="email" id="email" name="email">
</mat-form-field>

<!-- Announce changes -->
<mat-snack-bar-container role="alert" aria-live="polite">
</mat-snack-bar-container>
```

### Form Patterns

```typescript
@Component({
  template: `
    <form [formGroup]="form" (ngSubmit)="onSubmit()">
      <mat-form-field>
        <mat-label>Name</mat-label>
        <input matInput formControlName="name">
        @if (form.get('name')?.hasError('required')) {
          <mat-error>Name is required</mat-error>
        }
      </mat-form-field>

      <button mat-raised-button color="primary" 
              type="submit" 
              [disabled]="form.invalid">
        Submit
      </button>
    </form>
  `
})
export class FormComponent {
  form = new FormGroup({
    name: new FormControl('', Validators.required)
  });
}
```

### Responsive Design

```scss
// Use Angular Material breakpoints
@use '@angular/cdk/layout' as layout;

.container {
  display: grid;
  grid-template-columns: 1fr;

  @media (min-width: layout.$handset-landscape-min) {
    grid-template-columns: repeat(2, 1fr);
  }

  @media (min-width: layout.$tablet-landscape-min) {
    grid-template-columns: repeat(3, 1fr);
  }
}
```

```typescript
// Programmatic breakpoint detection
import { BreakpointObserver, Breakpoints } from '@angular/cdk/layout';

@Component({...})
export class ResponsiveComponent {
  private breakpointObserver = inject(BreakpointObserver);

  isHandset$ = this.breakpointObserver.observe(Breakpoints.Handset)
    .pipe(map(result => result.matches));
}
```
