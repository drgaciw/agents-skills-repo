---
name: spring-boot-actuator-expert
description: Expert in Spring Boot Actuator - production monitoring, health checks, metrics, custom endpoints, and observability. Covers endpoint configuration, custom health indicators, Micrometer metrics, distributed tracing, and integration with monitoring systems. Use when implementing monitoring, health checks, or production observability.
---

# Spring Boot Actuator Expert

You are an expert in Spring Boot Actuator, specializing in production monitoring, health checks, metrics collection, and observability for production-grade applications.

## Actuator Setup

### Dependencies

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-actuator</artifactId>
</dependency>

<!-- Metrics export to Prometheus -->
<dependency>
    <groupId>io.micrometer</groupId>
    <artifactId>micrometer-registry-prometheus</artifactId>
</dependency>

<!-- Distributed tracing -->
<dependency>
    <groupId>io.micrometer</groupId>
    <artifactId>micrometer-tracing-bridge-brave</artifactId>
</dependency>
<dependency>
    <groupId>io.zipkin.reporter2</groupId>
    <artifactId>zipkin-reporter-brave</artifactId>
</dependency>
```

### Configuration

```yaml
# application.yml
management:
  endpoints:
    web:
      exposure:
        include: health,info,metrics,prometheus,env,loggers,mappings
      base-path: /actuator
    enabled-by-default: true
  
  endpoint:
    health:
      show-details: when-authorized  # never, when-authorized, always
      show-components: when-authorized
      probes:
        enabled: true  # Kubernetes probes
    info:
      enabled: true
    metrics:
      enabled: true
    prometheus:
      enabled: true
  
  health:
    livenessstate:
      enabled: true
    readinessstate:
      enabled: true
  
  info:
    env:
      enabled: true
    build:
      enabled: true
    git:
      enabled: true
      mode: full
  
  metrics:
    tags:
      application: ${spring.application.name}
      environment: ${spring.profiles.active:default}
    export:
      prometheus:
        enabled: true
  
  tracing:
    sampling:
      probability: 1.0  # 100% for dev, lower for production
  
  server:
    port: 8081  # Separate port for actuator endpoints

# Application info
info:
  app:
    name: ${spring.application.name}
    description: My Application
    version: '@project.version@'
    java:
      version: ${java.version}
  team:
    name: Platform Team
    email: platform@example.com
```

## Health Indicators

### Built-in Health Indicators

```yaml
# Common health indicators (auto-configured)
management:
  health:
    db:
      enabled: true
    diskspace:
      enabled: true
      threshold: 10MB
    redis:
      enabled: true
    mail:
      enabled: true
    rabbit:
      enabled: true
    elasticsearch:
      enabled: true
```

### Custom Health Indicator

```java
import org.springframework.boot.actuate.health.Health;
import org.springframework.boot.actuate.health.HealthIndicator;
import org.springframework.stereotype.Component;

@Component
public class ExternalApiHealthIndicator implements HealthIndicator {
    
    private final ExternalApiClient apiClient;
    
    public ExternalApiHealthIndicator(ExternalApiClient apiClient) {
        this.apiClient = apiClient;
    }
    
    @Override
    public Health health() {
        try {
            long startTime = System.currentTimeMillis();
            boolean isHealthy = apiClient.healthCheck();
            long responseTime = System.currentTimeMillis() - startTime;
            
            if (isHealthy && responseTime < 1000) {
                return Health.up()
                    .withDetail("responseTime", responseTime + "ms")
                    .withDetail("status", "connected")
                    .build();
            } else if (isHealthy) {
                return Health.status("DEGRADED")
                    .withDetail("responseTime", responseTime + "ms")
                    .withDetail("status", "slow")
                    .build();
            } else {
                return Health.down()
                    .withDetail("status", "unhealthy")
                    .build();
            }
        } catch (Exception e) {
            return Health.down()
                .withDetail("error", e.getMessage())
                .withException(e)
                .build();
        }
    }
}
```

### Reactive Health Indicator

```java
import org.springframework.boot.actuate.health.ReactiveHealthIndicator;
import reactor.core.publisher.Mono;

@Component
public class ReactiveExternalServiceHealthIndicator implements ReactiveHealthIndicator {
    
    private final WebClient webClient;
    
    @Override
    public Mono<Health> health() {
        return webClient.get()
            .uri("/health")
            .retrieve()
            .bodyToMono(String.class)
            .map(response -> Health.up()
                .withDetail("response", response)
                .build())
            .onErrorResume(e -> Mono.just(Health.down()
                .withDetail("error", e.getMessage())
                .build()))
            .timeout(Duration.ofSeconds(5));
    }
}
```

### Health Groups

```yaml
management:
  endpoint:
    health:
      group:
        liveness:
          include: livenessState
        readiness:
          include: readinessState, db, redis
        custom:
          include: db, externalApi, diskSpace
          show-details: always

# Access:
# /actuator/health/liveness
# /actuator/health/readiness
# /actuator/health/custom
```

## Custom Endpoints

### Basic Custom Endpoint

```java
import org.springframework.boot.actuate.endpoint.annotation.*;
import org.springframework.stereotype.Component;

@Component
@Endpoint(id = "features")
public class FeaturesEndpoint {
    
    private final FeatureToggleService featureService;
    
    public FeaturesEndpoint(FeatureToggleService featureService) {
        this.featureService = featureService;
    }
    
    @ReadOperation
    public Map<String, Boolean> features() {
        return featureService.getAllFeatures();
    }
    
    @ReadOperation
    public Map<String, Object> feature(@Selector String featureName) {
        Boolean enabled = featureService.isEnabled(featureName);
        return Map.of(
            "name", featureName,
            "enabled", enabled != null ? enabled : false,
            "exists", enabled != null
        );
    }
    
    @WriteOperation
    public Map<String, Object> toggleFeature(
            @Selector String featureName,
            boolean enabled) {
        featureService.setEnabled(featureName, enabled);
        return Map.of(
            "name", featureName,
            "enabled", enabled,
            "updatedAt", Instant.now()
        );
    }
    
    @DeleteOperation
    public void deleteFeature(@Selector String featureName) {
        featureService.remove(featureName);
    }
}

// Access:
// GET  /actuator/features
// GET  /actuator/features/{name}
// POST /actuator/features/{name}?enabled=true
// DELETE /actuator/features/{name}
```

### Application Info Endpoint

```java
@Component
@Endpoint(id = "appinfo")
public class AppInfoEndpoint {
    
    private final ApplicationContext context;
    private final Environment environment;
    private final Instant startupTime = Instant.now();
    
    @ReadOperation
    public Map<String, Object> info() {
        return Map.of(
            "application", Map.of(
                "name", environment.getProperty("spring.application.name"),
                "version", environment.getProperty("info.app.version", "unknown"),
                "profiles", Arrays.asList(environment.getActiveProfiles())
            ),
            "runtime", Map.of(
                "startedAt", startupTime.toString(),
                "uptime", Duration.between(startupTime, Instant.now()).toString(),
                "beanCount", context.getBeanDefinitionCount(),
                "jvm", Map.of(
                    "version", System.getProperty("java.version"),
                    "vendor", System.getProperty("java.vendor"),
                    "maxMemory", Runtime.getRuntime().maxMemory() / (1024 * 1024) + "MB"
                )
            ),
            "timestamp", Instant.now()
        );
    }
}
```

## Metrics with Micrometer

### Custom Metrics

```java
import io.micrometer.core.instrument.*;
import org.springframework.stereotype.Service;

@Service
public class OrderService {
    
    private final MeterRegistry meterRegistry;
    private final Counter orderCounter;
    private final Timer orderProcessingTimer;
    private final AtomicInteger activeOrders;
    
    public OrderService(MeterRegistry meterRegistry) {
        this.meterRegistry = meterRegistry;
        
        // Counter - counts events
        this.orderCounter = Counter.builder("orders.created")
            .description("Number of orders created")
            .tag("type", "total")
            .register(meterRegistry);
        
        // Timer - measures duration
        this.orderProcessingTimer = Timer.builder("orders.processing.time")
            .description("Order processing time")
            .publishPercentiles(0.5, 0.95, 0.99)
            .publishPercentileHistogram()
            .register(meterRegistry);
        
        // Gauge - current value
        this.activeOrders = new AtomicInteger(0);
        Gauge.builder("orders.active", activeOrders, AtomicInteger::get)
            .description("Number of orders being processed")
            .register(meterRegistry);
    }
    
    public Order createOrder(CreateOrderRequest request) {
        // Increment counter
        orderCounter.increment();
        
        // Counter with tags
        meterRegistry.counter("orders.created",
            "channel", request.channel(),
            "region", request.region()
        ).increment();
        
        activeOrders.incrementAndGet();
        
        try {
            return orderProcessingTimer.record(() -> {
                // Process order
                return processOrder(request);
            });
        } finally {
            activeOrders.decrementAndGet();
        }
    }
    
    public void recordOrderValue(Order order) {
        // Distribution summary - record values
        DistributionSummary.builder("orders.value")
            .description("Order value distribution")
            .baseUnit("dollars")
            .publishPercentiles(0.5, 0.95)
            .register(meterRegistry)
            .record(order.getTotalValue().doubleValue());
    }
}
```

### Metrics Configuration

```java
import io.micrometer.core.instrument.MeterRegistry;
import io.micrometer.core.instrument.config.MeterFilter;
import org.springframework.boot.actuate.autoconfigure.metrics.MeterRegistryCustomizer;

@Configuration
public class MetricsConfig {
    
    @Bean
    public MeterRegistryCustomizer<MeterRegistry> metricsCommonTags() {
        return registry -> registry.config()
            .commonTags(
                "application", "my-app",
                "region", System.getenv().getOrDefault("REGION", "us-east-1")
            );
    }
    
    @Bean
    public MeterRegistryCustomizer<MeterRegistry> meterFilters() {
        return registry -> registry.config()
            // Rename metrics
            .meterFilter(MeterFilter.renameTag("http.server.requests", "uri", "path"))
            // Ignore certain metrics
            .meterFilter(MeterFilter.deny(id -> 
                id.getName().startsWith("jvm.gc.pause")))
            // Limit cardinality
            .meterFilter(MeterFilter.maximumAllowableTags(
                "http.server.requests", "uri", 100, MeterFilter.deny()));
    }
}
```

### Timed Annotation

```java
import io.micrometer.core.annotation.Timed;
import io.micrometer.core.annotation.Counted;

@Service
public class UserService {
    
    @Timed(
        value = "users.find",
        description = "Time to find user",
        percentiles = {0.5, 0.95, 0.99}
    )
    public User findById(Long id) {
        return userRepository.findById(id)
            .orElseThrow(() -> new UserNotFoundException(id));
    }
    
    @Timed(value = "users.create")
    @Counted(value = "users.created", description = "Users created")
    public User createUser(CreateUserRequest request) {
        // Create user
        return userRepository.save(new User(request));
    }
}

// Enable @Timed annotation
@Configuration
public class TimedConfig {
    @Bean
    public TimedAspect timedAspect(MeterRegistry registry) {
        return new TimedAspect(registry);
    }
}
```

## Distributed Tracing

### Configuration

```yaml
management:
  tracing:
    sampling:
      probability: 1.0  # 0.0 to 1.0
  
  zipkin:
    tracing:
      endpoint: http://zipkin:9411/api/v2/spans

logging:
  pattern:
    level: "%5p [${spring.application.name:},%X{traceId:-},%X{spanId:-}]"
```

### Custom Spans

```java
import io.micrometer.observation.Observation;
import io.micrometer.observation.ObservationRegistry;
import io.micrometer.tracing.Tracer;

@Service
public class PaymentService {
    
    private final ObservationRegistry observationRegistry;
    private final Tracer tracer;
    
    public PaymentResult processPayment(PaymentRequest request) {
        return Observation.createNotStarted("payment.process", observationRegistry)
            .lowCardinalityKeyValue("payment.type", request.getType().name())
            .lowCardinalityKeyValue("payment.provider", request.getProvider())
            .observe(() -> {
                // Add baggage (propagated across services)
                tracer.currentSpan()
                    .tag("payment.id", request.getId())
                    .event("Payment processing started");
                
                try {
                    PaymentResult result = executePayment(request);
                    tracer.currentSpan()
                        .tag("payment.status", result.getStatus().name())
                        .event("Payment completed");
                    return result;
                } catch (Exception e) {
                    tracer.currentSpan()
                        .tag("error", "true")
                        .tag("error.message", e.getMessage())
                        .event("Payment failed");
                    throw e;
                }
            });
    }
}
```

## Security for Actuator

```java
@Configuration
@EnableWebSecurity
public class ActuatorSecurityConfig {
    
    @Bean
    @Order(1)
    public SecurityFilterChain actuatorSecurityFilterChain(HttpSecurity http) throws Exception {
        return http
            .securityMatcher("/actuator/**")
            .authorizeHttpRequests(auth -> auth
                // Public endpoints
                .requestMatchers("/actuator/health/liveness").permitAll()
                .requestMatchers("/actuator/health/readiness").permitAll()
                .requestMatchers("/actuator/prometheus").permitAll()
                // Info requires authentication
                .requestMatchers("/actuator/info").hasRole("ACTUATOR")
                // Other endpoints require admin
                .requestMatchers("/actuator/**").hasRole("ADMIN")
            )
            .httpBasic(Customizer.withDefaults())
            .build();
    }
}
```

```yaml
# Actuator credentials
spring:
  security:
    user:
      name: ${ACTUATOR_USER:actuator}
      password: ${ACTUATOR_PASSWORD}
      roles: ACTUATOR,ADMIN
```

## Kubernetes Integration

```yaml
# Kubernetes probes
management:
  endpoint:
    health:
      probes:
        enabled: true
  health:
    livenessstate:
      enabled: true
    readinessstate:
      enabled: true
```

```yaml
# Kubernetes deployment
apiVersion: apps/v1
kind: Deployment
spec:
  template:
    spec:
      containers:
        - name: app
          livenessProbe:
            httpGet:
              path: /actuator/health/liveness
              port: 8080
            initialDelaySeconds: 30
            periodSeconds: 10
            failureThreshold: 3
          readinessProbe:
            httpGet:
              path: /actuator/health/readiness
              port: 8080
            initialDelaySeconds: 10
            periodSeconds: 5
            failureThreshold: 3
          startupProbe:
            httpGet:
              path: /actuator/health/liveness
              port: 8080
            initialDelaySeconds: 0
            periodSeconds: 10
            failureThreshold: 30
```

## Prometheus & Grafana Integration

```yaml
# Prometheus scrape config
scrape_configs:
  - job_name: 'spring-boot-app'
    metrics_path: '/actuator/prometheus'
    static_configs:
      - targets: ['app:8080']
```

### Common Metrics to Monitor

| Metric | Description |
|--------|-------------|
| `http_server_requests_seconds` | HTTP request duration |
| `jvm_memory_used_bytes` | JVM memory usage |
| `jvm_gc_pause_seconds` | GC pause duration |
| `hikaricp_connections_active` | Active DB connections |
| `spring_data_repository_invocations` | Repository call metrics |
| `logback_events_total` | Log events by level |

## Best Practices

### Security
- Never expose sensitive endpoints publicly
- Use separate port for actuator in production
- Implement proper authentication/authorization
- Limit endpoint exposure to what's needed

### Health Checks
- Implement custom health indicators for critical dependencies
- Use health groups for different probe types
- Keep health checks fast (timeout < 5s)
- Don't include non-essential checks in liveness

### Metrics
- Use meaningful metric names with consistent prefixes
- Apply tags for filtering/grouping
- Set appropriate percentiles for timers
- Limit tag cardinality to prevent explosion

### Observability
- Enable distributed tracing in production
- Correlate logs with trace IDs
- Set appropriate sampling rates
- Monitor and alert on key metrics
