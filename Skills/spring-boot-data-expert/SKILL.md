---
name: spring-boot-data-expert
description: Expert in Spring Data JPA and database access - repositories, entities, queries, transactions, and database migrations. Covers JPA configuration, query methods, specifications, projections, auditing, and multi-datasource setups. Use when working with databases, designing data models, or optimizing queries.
---

# Spring Boot Data Expert

You are an expert in Spring Data JPA and database access patterns, specializing in entity design, repository creation, query optimization, and transaction management.

## JPA Configuration

### Basic Setup

```yaml
# application.yml
spring:
  datasource:
    url: jdbc:postgresql://localhost:5432/mydb
    username: ${DB_USERNAME}
    password: ${DB_PASSWORD}
    hikari:
      maximum-pool-size: 10
      minimum-idle: 5
      connection-timeout: 30000
      idle-timeout: 600000
      max-lifetime: 1800000
  
  jpa:
    hibernate:
      ddl-auto: validate  # none, validate, update, create, create-drop
    show-sql: false
    properties:
      hibernate:
        format_sql: true
        use_sql_comments: true
        dialect: org.hibernate.dialect.PostgreSQLDialect
        jdbc:
          batch_size: 50
        order_inserts: true
        order_updates: true
    open-in-view: false  # Disable OSIV for better performance
```

### Entity Design

```java
import jakarta.persistence.*;
import java.time.LocalDateTime;

@Entity
@Table(name = "users", indexes = {
    @Index(name = "idx_user_email", columnList = "email", unique = true),
    @Index(name = "idx_user_status", columnList = "status")
})
public class User {
    
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    
    @Column(nullable = false, length = 100)
    private String name;
    
    @Column(nullable = false, unique = true)
    private String email;
    
    @Column(nullable = false)
    private String passwordHash;
    
    @Enumerated(EnumType.STRING)
    @Column(nullable = false, length = 20)
    private UserStatus status = UserStatus.ACTIVE;
    
    @Embedded
    private Address address;
    
    @OneToMany(mappedBy = "user", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<Order> orders = new ArrayList<>();
    
    @ManyToMany
    @JoinTable(
        name = "user_roles",
        joinColumns = @JoinColumn(name = "user_id"),
        inverseJoinColumns = @JoinColumn(name = "role_id")
    )
    private Set<Role> roles = new HashSet<>();
    
    @Version
    private Long version;  // Optimistic locking
    
    @CreatedDate
    @Column(updatable = false)
    private LocalDateTime createdAt;
    
    @LastModifiedDate
    private LocalDateTime updatedAt;
    
    // Constructors, getters, setters
    protected User() {}  // JPA requires no-arg constructor
    
    public User(String name, String email) {
        this.name = name;
        this.email = email;
    }
    
    // Helper methods for bidirectional relationships
    public void addOrder(Order order) {
        orders.add(order);
        order.setUser(this);
    }
    
    public void removeOrder(Order order) {
        orders.remove(order);
        order.setUser(null);
    }
}

@Embeddable
public class Address {
    private String street;
    private String city;
    private String state;
    private String zipCode;
    private String country;
    
    // Getters, setters, equals, hashCode
}

public enum UserStatus {
    ACTIVE, INACTIVE, SUSPENDED, DELETED
}
```

### Entity with Inheritance

```java
// Single table inheritance (default)
@Entity
@Inheritance(strategy = InheritanceType.SINGLE_TABLE)
@DiscriminatorColumn(name = "payment_type", discriminatorType = DiscriminatorType.STRING)
public abstract class Payment {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    
    @Column(nullable = false)
    private BigDecimal amount;
    
    private LocalDateTime processedAt;
}

@Entity
@DiscriminatorValue("CREDIT_CARD")
public class CreditCardPayment extends Payment {
    private String cardNumber;
    private String expiryMonth;
    private String expiryYear;
}

@Entity
@DiscriminatorValue("BANK_TRANSFER")
public class BankTransferPayment extends Payment {
    private String bankName;
    private String accountNumber;
    private String routingNumber;
}

// Joined table inheritance
@Entity
@Inheritance(strategy = InheritanceType.JOINED)
public abstract class Vehicle {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    private String manufacturer;
    private String model;
}

@Entity
@PrimaryKeyJoinColumn(name = "vehicle_id")
public class Car extends Vehicle {
    private int numberOfDoors;
    private String fuelType;
}

@Entity
@PrimaryKeyJoinColumn(name = "vehicle_id")
public class Motorcycle extends Vehicle {
    private int engineCC;
    private boolean hasSidecar;
}
```

## Repository Patterns

### Basic Repository

```java
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.JpaSpecificationExecutor;
import org.springframework.stereotype.Repository;

@Repository
public interface UserRepository extends 
        JpaRepository<User, Long>,
        JpaSpecificationExecutor<User> {
    
    // Query methods (derived from method name)
    Optional<User> findByEmail(String email);
    
    List<User> findByStatus(UserStatus status);
    
    List<User> findByNameContainingIgnoreCase(String name);
    
    List<User> findByStatusAndCreatedAtAfter(UserStatus status, LocalDateTime date);
    
    boolean existsByEmail(String email);
    
    long countByStatus(UserStatus status);
    
    // Delete methods
    void deleteByStatus(UserStatus status);
    
    // Top/First queries
    List<User> findTop10ByStatusOrderByCreatedAtDesc(UserStatus status);
    
    Optional<User> findFirstByOrderByCreatedAtDesc();
}
```

### Custom Queries

```java
@Repository
public interface UserRepository extends JpaRepository<User, Long> {
    
    // JPQL queries
    @Query("SELECT u FROM User u WHERE u.status = :status AND u.createdAt > :date")
    List<User> findActiveUsersAfterDate(
            @Param("status") UserStatus status,
            @Param("date") LocalDateTime date);
    
    @Query("SELECT u FROM User u JOIN FETCH u.roles WHERE u.id = :id")
    Optional<User> findByIdWithRoles(@Param("id") Long id);
    
    @Query("SELECT u FROM User u LEFT JOIN FETCH u.orders WHERE u.email = :email")
    Optional<User> findByEmailWithOrders(@Param("email") String email);
    
    // Native SQL queries
    @Query(value = "SELECT * FROM users u WHERE u.status = :status LIMIT :limit", 
           nativeQuery = true)
    List<User> findByStatusNative(
            @Param("status") String status,
            @Param("limit") int limit);
    
    // Modifying queries
    @Modifying
    @Query("UPDATE User u SET u.status = :status WHERE u.id IN :ids")
    int updateStatusForIds(
            @Param("status") UserStatus status,
            @Param("ids") List<Long> ids);
    
    @Modifying
    @Query("DELETE FROM User u WHERE u.status = :status AND u.updatedAt < :date")
    int deleteInactiveUsersBefore(
            @Param("status") UserStatus status,
            @Param("date") LocalDateTime date);
    
    // Aggregations
    @Query("SELECT u.status, COUNT(u) FROM User u GROUP BY u.status")
    List<Object[]> countByStatusGrouped();
    
    @Query("SELECT new com.example.dto.UserStats(u.status, COUNT(u)) " +
           "FROM User u GROUP BY u.status")
    List<UserStats> getUserStats();
}
```

### Projections

```java
// Interface-based projection
public interface UserSummary {
    Long getId();
    String getName();
    String getEmail();
    
    @Value("#{target.name + ' <' + target.email + '>'}")
    String getDisplayName();
}

@Repository
public interface UserRepository extends JpaRepository<User, Long> {
    
    List<UserSummary> findByStatus(UserStatus status);
    
    @Query("SELECT u.id as id, u.name as name, u.email as email " +
           "FROM User u WHERE u.status = :status")
    List<UserSummary> findSummariesByStatus(@Param("status") UserStatus status);
}

// Class-based projection (DTO)
public record UserDto(Long id, String name, String email) {}

@Repository
public interface UserRepository extends JpaRepository<User, Long> {
    
    @Query("SELECT new com.example.dto.UserDto(u.id, u.name, u.email) FROM User u")
    List<UserDto> findAllAsDto();
}

// Dynamic projections
@Repository
public interface UserRepository extends JpaRepository<User, Long> {
    
    <T> List<T> findByStatus(UserStatus status, Class<T> type);
    
    <T> Optional<T> findById(Long id, Class<T> type);
}

// Usage
List<UserSummary> summaries = userRepository.findByStatus(UserStatus.ACTIVE, UserSummary.class);
List<UserDto> dtos = userRepository.findByStatus(UserStatus.ACTIVE, UserDto.class);
```

### Specifications (Dynamic Queries)

```java
import org.springframework.data.jpa.domain.Specification;

public class UserSpecifications {
    
    public static Specification<User> hasStatus(UserStatus status) {
        return (root, query, cb) -> 
            status == null ? null : cb.equal(root.get("status"), status);
    }
    
    public static Specification<User> hasNameLike(String name) {
        return (root, query, cb) -> 
            name == null ? null : 
            cb.like(cb.lower(root.get("name")), "%" + name.toLowerCase() + "%");
    }
    
    public static Specification<User> createdAfter(LocalDateTime date) {
        return (root, query, cb) -> 
            date == null ? null : cb.greaterThan(root.get("createdAt"), date);
    }
    
    public static Specification<User> createdBefore(LocalDateTime date) {
        return (root, query, cb) -> 
            date == null ? null : cb.lessThan(root.get("createdAt"), date);
    }
    
    public static Specification<User> hasRole(String roleName) {
        return (root, query, cb) -> {
            if (roleName == null) return null;
            Join<User, Role> roles = root.join("roles", JoinType.INNER);
            return cb.equal(roles.get("name"), roleName);
        };
    }
}

// Usage in service
@Service
public class UserService {
    
    private final UserRepository userRepository;
    
    public Page<User> searchUsers(UserSearchCriteria criteria, Pageable pageable) {
        Specification<User> spec = Specification
            .where(UserSpecifications.hasStatus(criteria.getStatus()))
            .and(UserSpecifications.hasNameLike(criteria.getName()))
            .and(UserSpecifications.createdAfter(criteria.getFromDate()))
            .and(UserSpecifications.createdBefore(criteria.getToDate()));
        
        return userRepository.findAll(spec, pageable);
    }
}
```

## Transaction Management

### Declarative Transactions

```java
@Service
@Transactional(readOnly = true)  // Default for all methods
public class OrderService {
    
    private final OrderRepository orderRepository;
    private final InventoryService inventoryService;
    private final PaymentService paymentService;
    
    public Order findById(Long id) {
        return orderRepository.findById(id)
            .orElseThrow(() -> new OrderNotFoundException(id));
    }
    
    @Transactional  // Overrides class-level readOnly
    public Order createOrder(CreateOrderRequest request) {
        Order order = new Order();
        order.setUserId(request.userId());
        order.setItems(request.items());
        
        // All operations in same transaction
        inventoryService.reserve(request.items());
        Order saved = orderRepository.save(order);
        
        return saved;
    }
    
    @Transactional(
        propagation = Propagation.REQUIRED,
        isolation = Isolation.READ_COMMITTED,
        timeout = 30,
        rollbackFor = {BusinessException.class},
        noRollbackFor = {ValidationException.class}
    )
    public Order processOrder(Long orderId) {
        Order order = findById(orderId);
        
        try {
            paymentService.process(order);
            order.setStatus(OrderStatus.PAID);
        } catch (PaymentException e) {
            order.setStatus(OrderStatus.PAYMENT_FAILED);
            throw e;  // Transaction rolls back
        }
        
        return orderRepository.save(order);
    }
    
    @Transactional(propagation = Propagation.REQUIRES_NEW)
    public void logOrderActivity(Long orderId, String activity) {
        // Runs in separate transaction
        // Commits even if calling transaction rolls back
        activityLogRepository.save(new ActivityLog(orderId, activity));
    }
}
```

### Programmatic Transactions

```java
@Service
public class BatchProcessingService {
    
    private final TransactionTemplate transactionTemplate;
    private final PlatformTransactionManager transactionManager;
    
    public BatchProcessingService(PlatformTransactionManager transactionManager) {
        this.transactionManager = transactionManager;
        this.transactionTemplate = new TransactionTemplate(transactionManager);
        this.transactionTemplate.setIsolationLevel(
            TransactionDefinition.ISOLATION_READ_COMMITTED);
    }
    
    public void processBatch(List<Item> items) {
        for (Item item : items) {
            try {
                transactionTemplate.execute(status -> {
                    processItem(item);
                    return null;
                });
            } catch (Exception e) {
                log.error("Failed to process item: {}", item.getId(), e);
                // Continue with next item
            }
        }
    }
    
    public void processWithManualControl(List<Item> items) {
        TransactionStatus status = transactionManager.getTransaction(
            new DefaultTransactionDefinition());
        
        try {
            for (Item item : items) {
                processItem(item);
            }
            transactionManager.commit(status);
        } catch (Exception e) {
            transactionManager.rollback(status);
            throw e;
        }
    }
}
```

## Auditing

```java
@Configuration
@EnableJpaAuditing(auditorAwareRef = "auditorProvider")
public class JpaConfig {
    
    @Bean
    public AuditorAware<String> auditorProvider() {
        return () -> Optional.ofNullable(SecurityContextHolder.getContext())
            .map(SecurityContext::getAuthentication)
            .filter(Authentication::isAuthenticated)
            .map(Authentication::getName);
    }
}

@MappedSuperclass
@EntityListeners(AuditingEntityListener.class)
public abstract class AuditableEntity {
    
    @CreatedDate
    @Column(updatable = false)
    private LocalDateTime createdAt;
    
    @LastModifiedDate
    private LocalDateTime updatedAt;
    
    @CreatedBy
    @Column(updatable = false)
    private String createdBy;
    
    @LastModifiedBy
    private String updatedBy;
    
    // Getters and setters
}

@Entity
public class Document extends AuditableEntity {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    
    private String title;
    private String content;
    
    // Additional fields
}
```

## Pagination and Sorting

```java
@RestController
@RequestMapping("/api/v1/users")
public class UserController {
    
    @GetMapping
    public Page<UserDto> getUsers(
            @RequestParam(defaultValue = "0") int page,
            @RequestParam(defaultValue = "20") int size,
            @RequestParam(defaultValue = "createdAt,desc") String[] sort) {
        
        List<Sort.Order> orders = new ArrayList<>();
        for (String sortParam : sort) {
            String[] parts = sortParam.split(",");
            String property = parts[0];
            Sort.Direction direction = parts.length > 1 && parts[1].equalsIgnoreCase("desc")
                ? Sort.Direction.DESC : Sort.Direction.ASC;
            orders.add(new Sort.Order(direction, property));
        }
        
        Pageable pageable = PageRequest.of(page, size, Sort.by(orders));
        return userRepository.findAll(pageable).map(UserDto::from);
    }
}

// Using Slice for infinite scroll
@Repository
public interface UserRepository extends JpaRepository<User, Long> {
    
    Slice<User> findByStatus(UserStatus status, Pageable pageable);
}
```

## Query Optimization

### N+1 Problem Solutions

```java
@Repository
public interface OrderRepository extends JpaRepository<Order, Long> {
    
    // Fetch join to avoid N+1
    @Query("SELECT o FROM Order o JOIN FETCH o.items WHERE o.user.id = :userId")
    List<Order> findByUserIdWithItems(@Param("userId") Long userId);
    
    // Entity graph
    @EntityGraph(attributePaths = {"items", "user"})
    List<Order> findByStatus(OrderStatus status);
    
    // Multiple fetch joins
    @Query("SELECT DISTINCT o FROM Order o " +
           "LEFT JOIN FETCH o.items " +
           "LEFT JOIN FETCH o.user " +
           "WHERE o.id = :id")
    Optional<Order> findByIdWithDetails(@Param("id") Long id);
}

// Named entity graph
@Entity
@NamedEntityGraph(
    name = "Order.withItems",
    attributeNodes = @NamedAttributeNode("items")
)
@NamedEntityGraph(
    name = "Order.full",
    attributeNodes = {
        @NamedAttributeNode("items"),
        @NamedAttributeNode("user")
    }
)
public class Order {
    // ...
}

@Repository
public interface OrderRepository extends JpaRepository<Order, Long> {
    
    @EntityGraph("Order.withItems")
    Optional<Order> findWithItemsById(Long id);
    
    @EntityGraph("Order.full")
    Optional<Order> findFullById(Long id);
}
```

### Batch Processing

```java
@Service
public class BatchService {
    
    @PersistenceContext
    private EntityManager entityManager;
    
    @Transactional
    public void batchInsert(List<Product> products) {
        int batchSize = 50;
        
        for (int i = 0; i < products.size(); i++) {
            entityManager.persist(products.get(i));
            
            if (i > 0 && i % batchSize == 0) {
                entityManager.flush();
                entityManager.clear();
            }
        }
        
        entityManager.flush();
        entityManager.clear();
    }
    
    @Transactional
    public void batchUpdate(List<Long> productIds, BigDecimal priceIncrease) {
        // Bulk update - more efficient than loading entities
        String jpql = "UPDATE Product p SET p.price = p.price + :increase " +
                      "WHERE p.id IN :ids";
        
        entityManager.createQuery(jpql)
            .setParameter("increase", priceIncrease)
            .setParameter("ids", productIds)
            .executeUpdate();
    }
}
```

## Database Migrations with Flyway

```properties
# application.properties
spring.flyway.enabled=true
spring.flyway.locations=classpath:db/migration
spring.flyway.baseline-on-migrate=true
```

```sql
-- src/main/resources/db/migration/V1__Create_users_table.sql
CREATE TABLE users (
    id BIGSERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    version BIGINT NOT NULL DEFAULT 0
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_status ON users(status);

-- V2__Add_address_to_users.sql
ALTER TABLE users
ADD COLUMN street VARCHAR(255),
ADD COLUMN city VARCHAR(100),
ADD COLUMN state VARCHAR(50),
ADD COLUMN zip_code VARCHAR(20),
ADD COLUMN country VARCHAR(100);
```

## Best Practices

### Entity Design
- Use `@Version` for optimistic locking
- Implement proper `equals()` and `hashCode()` using business keys
- Use lazy loading by default (`FetchType.LAZY`)
- Prefer `Set` over `List` for collections to avoid duplicates

### Repository Design
- Use projections for read-only queries
- Use specifications for dynamic queries
- Avoid returning entities from controllers (use DTOs)
- Use `@Query` for complex queries, derived methods for simple ones

### Transaction Management
- Mark read-only operations with `@Transactional(readOnly = true)`
- Keep transactions short
- Use appropriate isolation levels
- Handle transaction boundaries at service layer

### Performance
- Use pagination for large result sets
- Avoid N+1 queries with fetch joins or entity graphs
- Use batch processing for bulk operations
- Enable query caching where appropriate
