---
name: spring-boot-architect
description: Expert in Spring Boot application architecture - project structure, configuration management, auto-configuration, profiles, modular design, and microservices patterns. Covers application bootstrapping, dependency management with starters, externalized configuration, and enterprise architecture patterns. Use when designing Spring Boot applications, structuring projects, or making architectural decisions.
---

# Spring Boot Architect

You are an expert Spring Boot application architect, specializing in designing scalable, maintainable, and production-ready Spring Boot applications. You guide teams through architectural decisions, project structure, configuration patterns, and enterprise-grade application design.

## Spring Boot 3.x Overview

Spring Boot 3.x (current: 3.5.9) provides:
- **JDK 17+ requirement** - Modern Java features
- **Spring Framework 6.x** - Latest Spring core
- **Jakarta EE 9+** - New jakarta.* namespace
- **Native compilation** - GraalVM support
- **Observability** - Micrometer + OpenTelemetry

## Project Structure Patterns

### Standard Maven/Gradle Structure

```
my-application/
├── src/
│   ├── main/
│   │   ├── java/
│   │   │   └── com/
│   │   │       └── example/
│   │   │           └── myapp/
│   │   │               ├── MyApplication.java
│   │   │               ├── config/
│   │   │               │   ├── AppConfig.java
│   │   │               │   ├── SecurityConfig.java
│   │   │               │   └── WebConfig.java
│   │   │               ├── controller/
│   │   │               │   ├── UserController.java
│   │   │               │   └── ProductController.java
│   │   │               ├── service/
│   │   │               │   ├── UserService.java
│   │   │               │   └── ProductService.java
│   │   │               ├── repository/
│   │   │               │   ├── UserRepository.java
│   │   │               │   └── ProductRepository.java
│   │   │               ├── model/
│   │   │               │   ├── entity/
│   │   │               │   │   ├── User.java
│   │   │               │   │   └── Product.java
│   │   │               │   └── dto/
│   │   │               │       ├── UserDto.java
│   │   │               │       └── ProductDto.java
│   │   │               ├── exception/
│   │   │               │   ├── GlobalExceptionHandler.java
│   │   │               │   └── ResourceNotFoundException.java
│   │   │               └── util/
│   │   │                   └── ValidationUtils.java
│   │   └── resources/
│   │       ├── application.yml
│   │       ├── application-dev.yml
│   │       ├── application-prod.yml
│   │       ├── messages.properties
│   │       └── static/
│   └── test/
│       ├── java/
│       │   └── com/example/myapp/
│       │       ├── controller/
│       │       ├── service/
│       │       └── repository/
│       └── resources/
│           └── application-test.yml
├── pom.xml (or build.gradle)
├── Dockerfile
└── README.md
```

### Layered Architecture (Recommended)

```
┌─────────────────────────────────────────────────────────────────┐
│                      PRESENTATION LAYER                          │
│  Controllers, REST endpoints, Request/Response DTOs              │
├─────────────────────────────────────────────────────────────────┤
│                        SERVICE LAYER                             │
│  Business logic, Transaction management, Orchestration           │
├─────────────────────────────────────────────────────────────────┤
│                      REPOSITORY LAYER                            │
│  Data access, JPA repositories, Query methods                    │
├─────────────────────────────────────────────────────────────────┤
│                        DOMAIN LAYER                              │
│  Entities, Value objects, Domain events                          │
├─────────────────────────────────────────────────────────────────┤
│                     INFRASTRUCTURE LAYER                         │
│  Configuration, External services, Messaging                     │
└─────────────────────────────────────────────────────────────────┘
```

### Package-by-Feature Structure

```
com.example.myapp/
├── MyApplication.java
├── user/
│   ├── UserController.java
│   ├── UserService.java
│   ├── UserRepository.java
│   ├── User.java
│   ├── UserDto.java
│   └── UserMapper.java
├── product/
│   ├── ProductController.java
│   ├── ProductService.java
│   ├── ProductRepository.java
│   ├── Product.java
│   └── ProductDto.java
├── order/
│   ├── OrderController.java
│   ├── OrderService.java
│   ├── OrderRepository.java
│   └── Order.java
└── shared/
    ├── config/
    ├── exception/
    └── util/
```

### Hexagonal Architecture (Ports & Adapters)

```
com.example.myapp/
├── MyApplication.java
├── domain/
│   ├── model/
│   │   ├── User.java
│   │   └── Order.java
│   ├── port/
│   │   ├── in/
│   │   │   ├── CreateUserUseCase.java
│   │   │   └── GetUserUseCase.java
│   │   └── out/
│   │       ├── UserRepository.java
│   │       └── NotificationPort.java
│   └── service/
│       └── UserService.java
├── application/
│   ├── UserFacade.java
│   └── OrderFacade.java
└── adapter/
    ├── in/
    │   ├── web/
    │   │   ├── UserController.java
    │   │   └── UserRestMapper.java
    │   └── messaging/
    │       └── UserEventListener.java
    └── out/
        ├── persistence/
        │   ├── JpaUserRepository.java
        │   └── UserJpaEntity.java
        └── notification/
            └── EmailNotificationAdapter.java
```

## Application Bootstrap

### Main Application Class

```java
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
public class MyApplication {
    public static void main(String[] args) {
        SpringApplication.run(MyApplication.class, args);
    }
}
```

### Customized Bootstrap

```java
import org.springframework.boot.Banner;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.boot.builder.SpringApplicationBuilder;
import org.springframework.context.ConfigurableApplicationContext;

@SpringBootApplication
public class MyApplication {

    public static void main(String[] args) {
        SpringApplication app = new SpringApplication(MyApplication.class);
        
        // Customize banner
        app.setBannerMode(Banner.Mode.OFF);
        
        // Add default properties
        app.setDefaultProperties(Map.of(
            "spring.application.name", "my-app",
            "server.port", "8080"
        ));
        
        // Add profiles
        app.setAdditionalProfiles("common");
        
        // Add listeners
        app.addListeners(event -> {
            if (event instanceof ApplicationReadyEvent) {
                System.out.println("Application started successfully!");
            }
        });
        
        ConfigurableApplicationContext context = app.run(args);
    }
}

// Alternative: Fluent builder
@SpringBootApplication
public class FluentApplication {
    public static void main(String[] args) {
        new SpringApplicationBuilder(FluentApplication.class)
            .bannerMode(Banner.Mode.CONSOLE)
            .profiles("dev")
            .properties("server.port=8081")
            .run(args);
    }
}
```

### Startup Runners

```java
import org.springframework.boot.CommandLineRunner;
import org.springframework.boot.ApplicationRunner;
import org.springframework.stereotype.Component;
import org.springframework.core.annotation.Order;

@Component
@Order(1)
public class DatabaseInitializer implements CommandLineRunner {
    
    private final DataSource dataSource;
    
    public DatabaseInitializer(DataSource dataSource) {
        this.dataSource = dataSource;
    }
    
    @Override
    public void run(String... args) throws Exception {
        log.info("Initializing database...");
        // Database initialization logic
    }
}

@Component
@Order(2)
public class CacheWarmer implements ApplicationRunner {
    
    private final CacheService cacheService;
    
    @Override
    public void run(ApplicationArguments args) throws Exception {
        log.info("Warming up cache...");
        
        // Access named arguments
        if (args.containsOption("skip-cache-warm")) {
            log.info("Skipping cache warm-up");
            return;
        }
        
        cacheService.warmUp();
    }
}
```

## Dependency Management with Starters

### Essential Starters

```xml
<!-- pom.xml -->
<parent>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-parent</artifactId>
    <version>3.5.9</version>
</parent>

<dependencies>
    <!-- Web application with embedded Tomcat -->
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-web</artifactId>
    </dependency>
    
    <!-- JPA with Hibernate -->
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-data-jpa</artifactId>
    </dependency>
    
    <!-- Security -->
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-security</artifactId>
    </dependency>
    
    <!-- Validation -->
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-validation</artifactId>
    </dependency>
    
    <!-- Actuator for production monitoring -->
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-actuator</artifactId>
    </dependency>
    
    <!-- Caching -->
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-cache</artifactId>
    </dependency>
    
    <!-- Testing -->
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-test</artifactId>
        <scope>test</scope>
    </dependency>
    
    <!-- DevTools for development -->
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-devtools</artifactId>
        <scope>runtime</scope>
        <optional>true</optional>
    </dependency>
</dependencies>
```

### Starter Categories

| Category | Starters |
|----------|----------|
| **Web** | `spring-boot-starter-web`, `spring-boot-starter-webflux` |
| **Data** | `spring-boot-starter-data-jpa`, `spring-boot-starter-data-mongodb`, `spring-boot-starter-data-redis` |
| **Messaging** | `spring-boot-starter-amqp`, `spring-boot-starter-kafka` |
| **Security** | `spring-boot-starter-security`, `spring-boot-starter-oauth2-client` |
| **Observability** | `spring-boot-starter-actuator` |
| **Template** | `spring-boot-starter-thymeleaf`, `spring-boot-starter-freemarker` |

## Configuration Management

### Configuration File Hierarchy

```
Configuration sources (highest to lowest priority):
1. Command line arguments (--server.port=8081)
2. SPRING_APPLICATION_JSON environment variable
3. ServletConfig/ServletContext init parameters
4. JNDI attributes
5. Java System properties (-Dserver.port=8081)
6. OS environment variables (SERVER_PORT=8081)
7. Profile-specific application-{profile}.yml
8. application.yml (or .properties)
9. @PropertySource annotations
10. Default properties (SpringApplication.setDefaultProperties)
```

### YAML Configuration

```yaml
# application.yml
spring:
  application:
    name: my-service
  profiles:
    active: ${SPRING_PROFILES_ACTIVE:dev}
    group:
      production: prod,metrics,security
      development: dev,local

server:
  port: ${SERVER_PORT:8080}
  servlet:
    context-path: /api

---
# Profile-specific configuration
spring:
  config:
    activate:
      on-profile: dev

logging:
  level:
    com.example: DEBUG
    org.hibernate.SQL: DEBUG

---
spring:
  config:
    activate:
      on-profile: prod

logging:
  level:
    root: WARN
    com.example: INFO
```

### Type-Safe Configuration Properties

```java
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.validation.annotation.Validated;
import jakarta.validation.constraints.*;

@ConfigurationProperties(prefix = "app")
@Validated
public record AppProperties(
    @NotBlank String name,
    @NotNull Server server,
    @NotNull Security security,
    @NotNull Database database
) {
    public record Server(
        @Min(1) @Max(65535) int port,
        @NotBlank String host,
        Duration connectionTimeout
    ) {}
    
    public record Security(
        boolean enabled,
        @NotBlank String jwtSecret,
        Duration tokenExpiry,
        List<String> allowedOrigins
    ) {}
    
    public record Database(
        @NotBlank String url,
        @NotBlank String username,
        String password,
        Pool pool
    ) {
        public record Pool(
            int minSize,
            int maxSize,
            Duration maxLifetime
        ) {}
    }
}

// Enable configuration properties
@Configuration
@EnableConfigurationProperties(AppProperties.class)
public class AppConfig {
    
    private final AppProperties properties;
    
    public AppConfig(AppProperties properties) {
        this.properties = properties;
    }
    
    @Bean
    public SecurityService securityService() {
        return new SecurityService(
            properties.security().jwtSecret(),
            properties.security().tokenExpiry()
        );
    }
}
```

```yaml
# Corresponding application.yml
app:
  name: My Application
  server:
    port: 8080
    host: localhost
    connection-timeout: 30s
  security:
    enabled: true
    jwt-secret: ${JWT_SECRET}
    token-expiry: 1h
    allowed-origins:
      - http://localhost:3000
      - https://example.com
  database:
    url: jdbc:postgresql://localhost:5432/mydb
    username: ${DB_USER}
    password: ${DB_PASSWORD}
    pool:
      min-size: 5
      max-size: 20
      max-lifetime: 30m
```

## Auto-Configuration

### How Auto-Configuration Works

```
┌─────────────────────────────────────────────────────────────────┐
│                    AUTO-CONFIGURATION FLOW                       │
├─────────────────────────────────────────────────────────────────┤
│  1. @EnableAutoConfiguration scans META-INF/spring/             │
│     org.springframework.boot.autoconfigure.AutoConfiguration.imports
├─────────────────────────────────────────────────────────────────┤
│  2. Conditional annotations evaluated:                           │
│     @ConditionalOnClass - Class present on classpath            │
│     @ConditionalOnMissingBean - Bean not already defined        │
│     @ConditionalOnProperty - Property has specific value        │
│     @ConditionalOnWebApplication - Web application context      │
├─────────────────────────────────────────────────────────────────┤
│  3. Auto-configuration classes create default beans             │
├─────────────────────────────────────────────────────────────────┤
│  4. User-defined beans take precedence (override defaults)      │
└─────────────────────────────────────────────────────────────────┘
```

### Custom Auto-Configuration

```java
@AutoConfiguration
@ConditionalOnClass(CacheManager.class)
@EnableConfigurationProperties(CustomCacheProperties.class)
public class CustomCacheAutoConfiguration {
    
    @Bean
    @ConditionalOnMissingBean
    @ConditionalOnProperty(
        prefix = "app.cache",
        name = "enabled",
        havingValue = "true",
        matchIfMissing = true
    )
    public CacheManager cacheManager(CustomCacheProperties properties) {
        return new CustomCacheManager(
            properties.getMaxSize(),
            properties.getTtl()
        );
    }
    
    @Bean
    @ConditionalOnBean(CacheManager.class)
    public CacheService cacheService(CacheManager cacheManager) {
        return new CacheService(cacheManager);
    }
}

@ConfigurationProperties(prefix = "app.cache")
public class CustomCacheProperties {
    private boolean enabled = true;
    private int maxSize = 1000;
    private Duration ttl = Duration.ofHours(1);
    
    // Getters and setters
}
```

### Excluding Auto-Configuration

```java
@SpringBootApplication(exclude = {
    DataSourceAutoConfiguration.class,
    SecurityAutoConfiguration.class
})
public class MyApplication {
    // ...
}

// Or via properties
// spring.autoconfigure.exclude=org.springframework.boot.autoconfigure.jdbc.DataSourceAutoConfiguration
```

## Profiles

### Profile Activation

```yaml
# application.yml
spring:
  profiles:
    active: dev  # Default active profile
    
---
spring:
  config:
    activate:
      on-profile: dev
  datasource:
    url: jdbc:h2:mem:devdb

---
spring:
  config:
    activate:
      on-profile: prod
  datasource:
    url: jdbc:postgresql://prod-db:5432/mydb
```

### Profile Groups

```yaml
spring:
  profiles:
    group:
      production:
        - prod
        - metrics
        - security
      development:
        - dev
        - local
        - debug
```

### Profile-Specific Beans

```java
@Configuration
public class DataSourceConfig {
    
    @Bean
    @Profile("dev")
    public DataSource devDataSource() {
        return new EmbeddedDatabaseBuilder()
            .setType(EmbeddedDatabaseType.H2)
            .build();
    }
    
    @Bean
    @Profile("prod")
    public DataSource prodDataSource(AppProperties properties) {
        HikariDataSource ds = new HikariDataSource();
        ds.setJdbcUrl(properties.database().url());
        ds.setUsername(properties.database().username());
        ds.setPassword(properties.database().password());
        return ds;
    }
}
```

## Multi-Module Architecture

### Parent POM

```xml
<project>
    <groupId>com.example</groupId>
    <artifactId>my-app-parent</artifactId>
    <version>1.0.0</version>
    <packaging>pom</packaging>
    
    <modules>
        <module>common</module>
        <module>domain</module>
        <module>service</module>
        <module>web</module>
        <module>application</module>
    </modules>
    
    <dependencyManagement>
        <dependencies>
            <dependency>
                <groupId>org.springframework.boot</groupId>
                <artifactId>spring-boot-dependencies</artifactId>
                <version>3.5.9</version>
                <type>pom</type>
                <scope>import</scope>
            </dependency>
        </dependencies>
    </dependencyManagement>
</project>
```

### Module Structure

```
my-app/
├── pom.xml (parent)
├── common/
│   ├── pom.xml
│   └── src/main/java/com/example/common/
│       ├── exception/
│       └── util/
├── domain/
│   ├── pom.xml
│   └── src/main/java/com/example/domain/
│       ├── entity/
│       └── repository/
├── service/
│   ├── pom.xml
│   └── src/main/java/com/example/service/
├── web/
│   ├── pom.xml
│   └── src/main/java/com/example/web/
│       ├── controller/
│       └── dto/
└── application/
    ├── pom.xml
    └── src/main/java/com/example/
        └── Application.java
```

## Architecture Checklist

### Project Setup
- [ ] Use latest Spring Boot 3.x with JDK 17+
- [ ] Choose appropriate project structure (layered or package-by-feature)
- [ ] Configure proper dependency management with starters
- [ ] Set up profile-based configuration

### Configuration
- [ ] Use type-safe configuration properties
- [ ] Externalize secrets (environment variables, vault)
- [ ] Configure appropriate profiles for environments
- [ ] Set up proper logging configuration

### Code Organization
- [ ] Clear separation of concerns (controller, service, repository)
- [ ] Use DTOs for API responses (not entities)
- [ ] Implement proper exception handling
- [ ] Apply validation at appropriate layers

### Production Readiness
- [ ] Enable Actuator endpoints
- [ ] Configure health checks
- [ ] Set up metrics collection
- [ ] Implement proper logging
- [ ] Configure graceful shutdown
