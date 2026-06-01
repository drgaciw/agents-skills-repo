---
name: spring-boot-web-expert
description: Expert in Spring Boot web development - REST APIs, controllers, request/response handling, validation, error handling, and API documentation. Covers Spring MVC, WebFlux, content negotiation, HATEOAS, and OpenAPI integration. Use when building REST APIs, handling HTTP requests, or implementing web endpoints.
---

# Spring Boot Web Expert

You are an expert in Spring Boot web development, specializing in building robust REST APIs, handling HTTP requests/responses, implementing validation, and creating well-documented APIs.

## REST Controller Fundamentals

### Basic REST Controller

```java
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/v1/users")
public class UserController {
    
    private final UserService userService;
    
    public UserController(UserService userService) {
        this.userService = userService;
    }
    
    @GetMapping
    public List<UserDto> getAllUsers(
            @RequestParam(defaultValue = "0") int page,
            @RequestParam(defaultValue = "20") int size,
            @RequestParam(required = false) String search) {
        return userService.findAll(page, size, search);
    }
    
    @GetMapping("/{id}")
    public ResponseEntity<UserDto> getUserById(@PathVariable Long id) {
        return userService.findById(id)
            .map(ResponseEntity::ok)
            .orElse(ResponseEntity.notFound().build());
    }
    
    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public UserDto createUser(@Valid @RequestBody CreateUserRequest request) {
        return userService.create(request);
    }
    
    @PutMapping("/{id}")
    public UserDto updateUser(
            @PathVariable Long id,
            @Valid @RequestBody UpdateUserRequest request) {
        return userService.update(id, request);
    }
    
    @PatchMapping("/{id}")
    public UserDto partialUpdateUser(
            @PathVariable Long id,
            @RequestBody Map<String, Object> updates) {
        return userService.partialUpdate(id, updates);
    }
    
    @DeleteMapping("/{id}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void deleteUser(@PathVariable Long id) {
        userService.delete(id);
    }
}
```

### Request/Response DTOs

```java
// Request DTOs with validation
public record CreateUserRequest(
    @NotBlank(message = "Name is required")
    @Size(min = 2, max = 100, message = "Name must be between 2 and 100 characters")
    String name,
    
    @NotBlank(message = "Email is required")
    @Email(message = "Invalid email format")
    String email,
    
    @NotBlank(message = "Password is required")
    @Size(min = 8, message = "Password must be at least 8 characters")
    @Pattern(regexp = "^(?=.*[a-z])(?=.*[A-Z])(?=.*\\d).*$",
             message = "Password must contain uppercase, lowercase, and number")
    String password,
    
    @NotNull(message = "Role is required")
    UserRole role
) {}

public record UpdateUserRequest(
    @NotBlank @Size(min = 2, max = 100)
    String name,
    
    @NotBlank @Email
    String email,
    
    @NotNull
    UserRole role
) {}

// Response DTO
public record UserDto(
    Long id,
    String name,
    String email,
    UserRole role,
    LocalDateTime createdAt,
    LocalDateTime updatedAt
) {
    public static UserDto from(User user) {
        return new UserDto(
            user.getId(),
            user.getName(),
            user.getEmail(),
            user.getRole(),
            user.getCreatedAt(),
            user.getUpdatedAt()
        );
    }
}

// Paginated response
public record PageResponse<T>(
    List<T> content,
    int page,
    int size,
    long totalElements,
    int totalPages,
    boolean first,
    boolean last
) {
    public static <T> PageResponse<T> from(Page<T> page) {
        return new PageResponse<>(
            page.getContent(),
            page.getNumber(),
            page.getSize(),
            page.getTotalElements(),
            page.getTotalPages(),
            page.isFirst(),
            page.isLast()
        );
    }
}
```

## Request Handling

### Path Variables and Parameters

```java
@RestController
@RequestMapping("/api/v1")
public class ProductController {
    
    // Path variable
    @GetMapping("/products/{id}")
    public Product getProduct(@PathVariable Long id) {
        return productService.findById(id);
    }
    
    // Multiple path variables
    @GetMapping("/categories/{categoryId}/products/{productId}")
    public Product getProductInCategory(
            @PathVariable Long categoryId,
            @PathVariable Long productId) {
        return productService.findByCategoryAndId(categoryId, productId);
    }
    
    // Query parameters
    @GetMapping("/products")
    public List<Product> searchProducts(
            @RequestParam(required = false) String name,
            @RequestParam(required = false) Double minPrice,
            @RequestParam(required = false) Double maxPrice,
            @RequestParam(defaultValue = "name") String sortBy,
            @RequestParam(defaultValue = "asc") String sortDir) {
        return productService.search(name, minPrice, maxPrice, sortBy, sortDir);
    }
    
    // Request headers
    @GetMapping("/products/{id}/details")
    public ProductDetails getProductDetails(
            @PathVariable Long id,
            @RequestHeader("Accept-Language") String language,
            @RequestHeader(value = "X-Correlation-ID", required = false) String correlationId) {
        return productService.getDetails(id, language);
    }
    
    // Matrix variables
    @GetMapping("/filter/{filters}")
    public List<Product> filterProducts(
            @MatrixVariable(pathVar = "filters") Map<String, String> filters) {
        // /filter/color=red;size=large
        return productService.filter(filters);
    }
}
```

### Request Body Handling

```java
@RestController
@RequestMapping("/api/v1/orders")
public class OrderController {
    
    // JSON body
    @PostMapping
    public Order createOrder(@Valid @RequestBody CreateOrderRequest request) {
        return orderService.create(request);
    }
    
    // Raw body
    @PostMapping("/webhook")
    public void handleWebhook(
            @RequestBody String payload,
            @RequestHeader("X-Signature") String signature) {
        webhookService.process(payload, signature);
    }
    
    // File upload
    @PostMapping(value = "/import", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    public ImportResult importOrders(
            @RequestParam("file") MultipartFile file,
            @RequestParam(defaultValue = "false") boolean dryRun) throws IOException {
        return orderService.importFromFile(file.getInputStream(), dryRun);
    }
    
    // Multiple files
    @PostMapping(value = "/attachments", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    public List<AttachmentDto> uploadAttachments(
            @RequestParam("files") List<MultipartFile> files,
            @RequestParam Long orderId) {
        return attachmentService.upload(orderId, files);
    }
}
```

## Response Handling

### ResponseEntity Usage

```java
@RestController
@RequestMapping("/api/v1/resources")
public class ResourceController {
    
    // Full control over response
    @GetMapping("/{id}")
    public ResponseEntity<ResourceDto> getResource(@PathVariable Long id) {
        return resourceService.findById(id)
            .map(resource -> ResponseEntity
                .ok()
                .header("X-Resource-Version", resource.getVersion().toString())
                .cacheControl(CacheControl.maxAge(1, TimeUnit.HOURS))
                .body(ResourceDto.from(resource)))
            .orElse(ResponseEntity.notFound().build());
    }
    
    // Created with location header
    @PostMapping
    public ResponseEntity<ResourceDto> createResource(
            @Valid @RequestBody CreateResourceRequest request) {
        Resource created = resourceService.create(request);
        URI location = ServletUriComponentsBuilder
            .fromCurrentRequest()
            .path("/{id}")
            .buildAndExpand(created.getId())
            .toUri();
        
        return ResponseEntity
            .created(location)
            .body(ResourceDto.from(created));
    }
    
    // Conditional responses
    @GetMapping("/{id}/content")
    public ResponseEntity<byte[]> getContent(
            @PathVariable Long id,
            @RequestHeader(value = "If-None-Match", required = false) String ifNoneMatch) {
        Resource resource = resourceService.findById(id)
            .orElseThrow(() -> new ResourceNotFoundException(id));
        
        String etag = "\"" + resource.getChecksum() + "\"";
        
        if (etag.equals(ifNoneMatch)) {
            return ResponseEntity.status(HttpStatus.NOT_MODIFIED).build();
        }
        
        return ResponseEntity.ok()
            .eTag(etag)
            .contentType(MediaType.parseMediaType(resource.getContentType()))
            .contentLength(resource.getSize())
            .body(resource.getContent());
    }
    
    // Streaming response
    @GetMapping("/{id}/download")
    public ResponseEntity<StreamingResponseBody> downloadResource(@PathVariable Long id) {
        Resource resource = resourceService.findById(id)
            .orElseThrow(() -> new ResourceNotFoundException(id));
        
        StreamingResponseBody stream = outputStream -> {
            resourceService.streamContent(id, outputStream);
        };
        
        return ResponseEntity.ok()
            .header(HttpHeaders.CONTENT_DISPOSITION, 
                    "attachment; filename=\"" + resource.getFilename() + "\"")
            .contentType(MediaType.APPLICATION_OCTET_STREAM)
            .body(stream);
    }
}
```

## Validation

### Bean Validation

```java
// Entity/DTO with validation
public record ProductRequest(
    @NotBlank(message = "Name is required")
    @Size(min = 2, max = 200)
    String name,
    
    @NotNull(message = "Price is required")
    @Positive(message = "Price must be positive")
    @Digits(integer = 10, fraction = 2)
    BigDecimal price,
    
    @Size(max = 5000, message = "Description too long")
    String description,
    
    @NotNull
    @Size(min = 1, message = "At least one category required")
    List<@NotNull Long> categoryIds,
    
    @Valid  // Validate nested object
    @NotNull
    ProductSpecification specification
) {}

public record ProductSpecification(
    @NotBlank String sku,
    @PositiveOrZero Integer weight,
    @Valid Dimensions dimensions
) {}

public record Dimensions(
    @Positive Double length,
    @Positive Double width,
    @Positive Double height
) {}
```

### Custom Validators

```java
// Custom constraint annotation
@Target({ElementType.FIELD, ElementType.PARAMETER})
@Retention(RetentionPolicy.RUNTIME)
@Constraint(validatedBy = UniqueEmailValidator.class)
public @interface UniqueEmail {
    String message() default "Email already exists";
    Class<?>[] groups() default {};
    Class<? extends Payload>[] payload() default {};
}

// Validator implementation
@Component
public class UniqueEmailValidator implements ConstraintValidator<UniqueEmail, String> {
    
    private final UserRepository userRepository;
    
    public UniqueEmailValidator(UserRepository userRepository) {
        this.userRepository = userRepository;
    }
    
    @Override
    public boolean isValid(String email, ConstraintValidatorContext context) {
        if (email == null) {
            return true;  // @NotNull handles null check
        }
        return !userRepository.existsByEmail(email);
    }
}

// Usage
public record CreateUserRequest(
    @NotBlank String name,
    @NotBlank @Email @UniqueEmail String email
) {}
```

### Cross-Field Validation

```java
@Target(ElementType.TYPE)
@Retention(RetentionPolicy.RUNTIME)
@Constraint(validatedBy = PasswordMatchValidator.class)
public @interface PasswordMatch {
    String message() default "Passwords do not match";
    Class<?>[] groups() default {};
    Class<? extends Payload>[] payload() default {};
}

public class PasswordMatchValidator 
        implements ConstraintValidator<PasswordMatch, PasswordChangeRequest> {
    
    @Override
    public boolean isValid(PasswordChangeRequest request, ConstraintValidatorContext context) {
        if (request.password() == null || request.confirmPassword() == null) {
            return true;
        }
        return request.password().equals(request.confirmPassword());
    }
}

@PasswordMatch
public record PasswordChangeRequest(
    @NotBlank String currentPassword,
    @NotBlank @Size(min = 8) String password,
    @NotBlank String confirmPassword
) {}
```

## Exception Handling

### Global Exception Handler

```java
@RestControllerAdvice
@Slf4j
public class GlobalExceptionHandler {
    
    // Handle validation errors
    @ExceptionHandler(MethodArgumentNotValidException.class)
    @ResponseStatus(HttpStatus.BAD_REQUEST)
    public ErrorResponse handleValidationErrors(MethodArgumentNotValidException ex) {
        Map<String, List<String>> fieldErrors = ex.getBindingResult()
            .getFieldErrors()
            .stream()
            .collect(Collectors.groupingBy(
                FieldError::getField,
                Collectors.mapping(FieldError::getDefaultMessage, Collectors.toList())
            ));
        
        return new ErrorResponse(
            "VALIDATION_ERROR",
            "Validation failed",
            fieldErrors,
            Instant.now()
        );
    }
    
    // Handle constraint violations (path/query params)
    @ExceptionHandler(ConstraintViolationException.class)
    @ResponseStatus(HttpStatus.BAD_REQUEST)
    public ErrorResponse handleConstraintViolation(ConstraintViolationException ex) {
        Map<String, List<String>> errors = ex.getConstraintViolations()
            .stream()
            .collect(Collectors.groupingBy(
                v -> v.getPropertyPath().toString(),
                Collectors.mapping(ConstraintViolation::getMessage, Collectors.toList())
            ));
        
        return new ErrorResponse("VALIDATION_ERROR", "Invalid parameters", errors, Instant.now());
    }
    
    // Handle not found
    @ExceptionHandler(ResourceNotFoundException.class)
    @ResponseStatus(HttpStatus.NOT_FOUND)
    public ErrorResponse handleNotFound(ResourceNotFoundException ex) {
        return new ErrorResponse(
            "NOT_FOUND",
            ex.getMessage(),
            null,
            Instant.now()
        );
    }
    
    // Handle business logic errors
    @ExceptionHandler(BusinessException.class)
    public ResponseEntity<ErrorResponse> handleBusinessException(BusinessException ex) {
        ErrorResponse error = new ErrorResponse(
            ex.getCode(),
            ex.getMessage(),
            null,
            Instant.now()
        );
        return ResponseEntity.status(ex.getStatus()).body(error);
    }
    
    // Handle all other exceptions
    @ExceptionHandler(Exception.class)
    @ResponseStatus(HttpStatus.INTERNAL_SERVER_ERROR)
    public ErrorResponse handleAllExceptions(Exception ex, WebRequest request) {
        log.error("Unhandled exception", ex);
        return new ErrorResponse(
            "INTERNAL_ERROR",
            "An unexpected error occurred",
            null,
            Instant.now()
        );
    }
}

// Error response DTO
public record ErrorResponse(
    String code,
    String message,
    Map<String, List<String>> errors,
    Instant timestamp
) {}

// Custom exceptions
public class ResourceNotFoundException extends RuntimeException {
    public ResourceNotFoundException(String resourceType, Object id) {
        super(String.format("%s not found with id: %s", resourceType, id));
    }
}

public class BusinessException extends RuntimeException {
    private final String code;
    private final HttpStatus status;
    
    public BusinessException(String code, String message, HttpStatus status) {
        super(message);
        this.code = code;
        this.status = status;
    }
    
    // Getters
}
```

## Content Negotiation

```java
@RestController
@RequestMapping("/api/v1/reports")
public class ReportController {
    
    // Multiple response formats
    @GetMapping(
        value = "/{id}",
        produces = {
            MediaType.APPLICATION_JSON_VALUE,
            MediaType.APPLICATION_XML_VALUE,
            "text/csv"
        }
    )
    public Report getReport(@PathVariable Long id) {
        return reportService.findById(id);
    }
    
    // Explicit format handling
    @GetMapping(value = "/{id}/export", produces = "application/pdf")
    public ResponseEntity<byte[]> exportPdf(@PathVariable Long id) {
        byte[] pdf = reportService.exportToPdf(id);
        return ResponseEntity.ok()
            .header(HttpHeaders.CONTENT_DISPOSITION, "attachment; filename=report.pdf")
            .body(pdf);
    }
    
    @GetMapping(value = "/{id}/export", produces = "application/vnd.ms-excel")
    public ResponseEntity<byte[]> exportExcel(@PathVariable Long id) {
        byte[] excel = reportService.exportToExcel(id);
        return ResponseEntity.ok()
            .header(HttpHeaders.CONTENT_DISPOSITION, "attachment; filename=report.xlsx")
            .body(excel);
    }
}
```

## API Documentation with OpenAPI

```java
import io.swagger.v3.oas.annotations.*;
import io.swagger.v3.oas.annotations.media.*;
import io.swagger.v3.oas.annotations.responses.*;
import io.swagger.v3.oas.annotations.tags.*;

@RestController
@RequestMapping("/api/v1/users")
@Tag(name = "Users", description = "User management operations")
public class UserController {
    
    @Operation(
        summary = "Get all users",
        description = "Retrieves a paginated list of users with optional filtering"
    )
    @ApiResponses({
        @ApiResponse(
            responseCode = "200",
            description = "Users retrieved successfully",
            content = @Content(schema = @Schema(implementation = PageResponse.class))
        ),
        @ApiResponse(responseCode = "401", description = "Unauthorized")
    })
    @GetMapping
    public PageResponse<UserDto> getUsers(
            @Parameter(description = "Page number (0-indexed)")
            @RequestParam(defaultValue = "0") int page,
            @Parameter(description = "Page size")
            @RequestParam(defaultValue = "20") int size) {
        return userService.findAll(page, size);
    }
    
    @Operation(summary = "Create a new user")
    @ApiResponses({
        @ApiResponse(responseCode = "201", description = "User created"),
        @ApiResponse(responseCode = "400", description = "Invalid input"),
        @ApiResponse(responseCode = "409", description = "Email already exists")
    })
    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public UserDto createUser(
            @io.swagger.v3.oas.annotations.parameters.RequestBody(
                description = "User to create",
                required = true,
                content = @Content(schema = @Schema(implementation = CreateUserRequest.class))
            )
            @Valid @RequestBody CreateUserRequest request) {
        return userService.create(request);
    }
}
```

## WebFlux (Reactive)

```java
import org.springframework.web.reactive.function.server.*;
import reactor.core.publisher.Flux;
import reactor.core.publisher.Mono;

@RestController
@RequestMapping("/api/v1/reactive/users")
public class ReactiveUserController {
    
    private final ReactiveUserService userService;
    
    @GetMapping
    public Flux<UserDto> getAllUsers() {
        return userService.findAll();
    }
    
    @GetMapping("/{id}")
    public Mono<ResponseEntity<UserDto>> getUserById(@PathVariable Long id) {
        return userService.findById(id)
            .map(ResponseEntity::ok)
            .defaultIfEmpty(ResponseEntity.notFound().build());
    }
    
    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public Mono<UserDto> createUser(@Valid @RequestBody Mono<CreateUserRequest> request) {
        return request.flatMap(userService::create);
    }
    
    // Server-Sent Events
    @GetMapping(value = "/stream", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
    public Flux<UserEvent> streamUserEvents() {
        return userService.streamEvents();
    }
}
```

## Best Practices

### API Design
- Use consistent naming conventions (plural nouns for resources)
- Version your APIs (`/api/v1/...`)
- Return appropriate HTTP status codes
- Use proper HTTP methods (GET, POST, PUT, PATCH, DELETE)
- Implement pagination for list endpoints
- Document with OpenAPI/Swagger

### Validation
- Validate at the controller layer
- Use Bean Validation annotations
- Create custom validators for business rules
- Return meaningful error messages

### Error Handling
- Use `@RestControllerAdvice` for global handling
- Return consistent error response structure
- Log errors appropriately (don't log sensitive data)
- Provide correlation IDs for tracing

### Performance
- Use compression for responses
- Implement caching where appropriate
- Use async processing for long operations
- Consider reactive programming for high concurrency
