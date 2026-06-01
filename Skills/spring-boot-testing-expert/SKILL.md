---
name: spring-boot-testing-expert
description: Expert in Spring Boot testing - unit tests, integration tests, test slices, MockMvc, TestRestTemplate, and Testcontainers. Covers testing controllers, services, repositories, and end-to-end scenarios. Use when writing tests, setting up test infrastructure, or debugging test failures.
---

# Spring Boot Testing Expert

You are an expert in Spring Boot testing, specializing in writing effective unit tests, integration tests, and end-to-end tests using Spring's comprehensive testing support.

## Testing Dependencies

```xml
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-starter-test</artifactId>
    <scope>test</scope>
</dependency>

<!-- Includes:
  - JUnit Jupiter 5
  - Spring Test & Spring Boot Test
  - AssertJ
  - Hamcrest
  - Mockito
  - JSONassert
  - JsonPath
-->

<!-- Testcontainers for integration tests -->
<dependency>
    <groupId>org.springframework.boot</groupId>
    <artifactId>spring-boot-testcontainers</artifactId>
    <scope>test</scope>
</dependency>
<dependency>
    <groupId>org.testcontainers</groupId>
    <artifactId>postgresql</artifactId>
    <scope>test</scope>
</dependency>
```

## Unit Testing

### Service Layer Tests

```java
import org.junit.jupiter.api.*;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.*;
import org.mockito.junit.jupiter.MockitoExtension;
import static org.assertj.core.api.Assertions.*;
import static org.mockito.Mockito.*;

@ExtendWith(MockitoExtension.class)
class UserServiceTest {
    
    @Mock
    private UserRepository userRepository;
    
    @Mock
    private PasswordEncoder passwordEncoder;
    
    @Mock
    private EmailService emailService;
    
    @InjectMocks
    private UserService userService;
    
    @Captor
    private ArgumentCaptor<User> userCaptor;
    
    @Test
    @DisplayName("Should create user with encoded password")
    void createUser_WithValidRequest_ShouldCreateUser() {
        // Arrange
        CreateUserRequest request = new CreateUserRequest(
            "John Doe",
            "john@example.com",
            "password123"
        );
        
        when(userRepository.existsByEmail("john@example.com")).thenReturn(false);
        when(passwordEncoder.encode("password123")).thenReturn("encoded_password");
        when(userRepository.save(any(User.class))).thenAnswer(invocation -> {
            User user = invocation.getArgument(0);
            user.setId(1L);
            return user;
        });
        
        // Act
        UserDto result = userService.createUser(request);
        
        // Assert
        assertThat(result).isNotNull();
        assertThat(result.id()).isEqualTo(1L);
        assertThat(result.name()).isEqualTo("John Doe");
        assertThat(result.email()).isEqualTo("john@example.com");
        
        verify(userRepository).save(userCaptor.capture());
        User savedUser = userCaptor.getValue();
        assertThat(savedUser.getPasswordHash()).isEqualTo("encoded_password");
        
        verify(emailService).sendWelcomeEmail("john@example.com", "John Doe");
    }
    
    @Test
    @DisplayName("Should throw exception when email already exists")
    void createUser_WithExistingEmail_ShouldThrowException() {
        // Arrange
        CreateUserRequest request = new CreateUserRequest(
            "John Doe",
            "existing@example.com",
            "password123"
        );
        
        when(userRepository.existsByEmail("existing@example.com")).thenReturn(true);
        
        // Act & Assert
        assertThatThrownBy(() -> userService.createUser(request))
            .isInstanceOf(EmailAlreadyExistsException.class)
            .hasMessage("Email already exists: existing@example.com");
        
        verify(userRepository, never()).save(any());
        verify(emailService, never()).sendWelcomeEmail(anyString(), anyString());
    }
    
    @Test
    @DisplayName("Should return user when found by ID")
    void findById_WithExistingId_ShouldReturnUser() {
        // Arrange
        User user = new User("John Doe", "john@example.com");
        user.setId(1L);
        
        when(userRepository.findById(1L)).thenReturn(Optional.of(user));
        
        // Act
        Optional<UserDto> result = userService.findById(1L);
        
        // Assert
        assertThat(result).isPresent();
        assertThat(result.get().name()).isEqualTo("John Doe");
    }
    
    @Nested
    @DisplayName("Update user tests")
    class UpdateUserTests {
        
        @Test
        @DisplayName("Should update user name")
        void updateUser_WithNewName_ShouldUpdateName() {
            // ...
        }
        
        @Test
        @DisplayName("Should not update if user not found")
        void updateUser_WithNonExistingId_ShouldThrowException() {
            // ...
        }
    }
}
```

### Parameterized Tests

```java
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.*;

class ValidationServiceTest {
    
    private final ValidationService validationService = new ValidationService();
    
    @ParameterizedTest
    @ValueSource(strings = {"test@example.com", "user@domain.org", "name@company.co.uk"})
    @DisplayName("Should accept valid email addresses")
    void isValidEmail_WithValidEmails_ShouldReturnTrue(String email) {
        assertThat(validationService.isValidEmail(email)).isTrue();
    }
    
    @ParameterizedTest
    @ValueSource(strings = {"invalid", "@example.com", "test@", "test@.com"})
    @DisplayName("Should reject invalid email addresses")
    void isValidEmail_WithInvalidEmails_ShouldReturnFalse(String email) {
        assertThat(validationService.isValidEmail(email)).isFalse();
    }
    
    @ParameterizedTest
    @CsvSource({
        "password123, false",
        "Password123, false",
        "Password123!, true",
        "short, false"
    })
    @DisplayName("Should validate password strength")
    void isStrongPassword_ShouldValidateCorrectly(String password, boolean expected) {
        assertThat(validationService.isStrongPassword(password)).isEqualTo(expected);
    }
    
    @ParameterizedTest
    @MethodSource("provideUserTestData")
    @DisplayName("Should validate user data")
    void validateUser_ShouldValidateCorrectly(String name, String email, boolean expected) {
        assertThat(validationService.isValidUser(name, email)).isEqualTo(expected);
    }
    
    static Stream<Arguments> provideUserTestData() {
        return Stream.of(
            Arguments.of("John Doe", "john@example.com", true),
            Arguments.of("", "john@example.com", false),
            Arguments.of("John Doe", "invalid", false),
            Arguments.of(null, "john@example.com", false)
        );
    }
}
```

## Integration Testing

### @SpringBootTest

```java
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.client.TestRestTemplate;
import org.springframework.boot.test.web.server.LocalServerPort;
import org.springframework.http.*;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class UserIntegrationTest {
    
    @LocalServerPort
    private int port;
    
    @Autowired
    private TestRestTemplate restTemplate;
    
    @Autowired
    private UserRepository userRepository;
    
    @BeforeEach
    void setUp() {
        userRepository.deleteAll();
    }
    
    @Test
    @DisplayName("Should create and retrieve user")
    void createAndRetrieveUser() {
        // Create user
        CreateUserRequest request = new CreateUserRequest(
            "John Doe",
            "john@example.com",
            "Password123!"
        );
        
        ResponseEntity<UserDto> createResponse = restTemplate.postForEntity(
            "/api/v1/users",
            request,
            UserDto.class
        );
        
        assertThat(createResponse.getStatusCode()).isEqualTo(HttpStatus.CREATED);
        assertThat(createResponse.getBody()).isNotNull();
        
        Long userId = createResponse.getBody().id();
        
        // Retrieve user
        ResponseEntity<UserDto> getResponse = restTemplate.getForEntity(
            "/api/v1/users/" + userId,
            UserDto.class
        );
        
        assertThat(getResponse.getStatusCode()).isEqualTo(HttpStatus.OK);
        assertThat(getResponse.getBody().name()).isEqualTo("John Doe");
    }
    
    @Test
    @DisplayName("Should return 404 for non-existing user")
    void getUser_WithNonExistingId_ShouldReturn404() {
        ResponseEntity<ErrorResponse> response = restTemplate.getForEntity(
            "/api/v1/users/999",
            ErrorResponse.class
        );
        
        assertThat(response.getStatusCode()).isEqualTo(HttpStatus.NOT_FOUND);
    }
}
```

## Test Slices

### @WebMvcTest - Controller Testing

```java
import org.springframework.boot.test.autoconfigure.web.servlet.WebMvcTest;
import org.springframework.boot.test.mock.mockito.MockBean;
import org.springframework.test.web.servlet.MockMvc;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@WebMvcTest(UserController.class)
class UserControllerTest {
    
    @Autowired
    private MockMvc mockMvc;
    
    @MockBean
    private UserService userService;
    
    @Autowired
    private ObjectMapper objectMapper;
    
    @Test
    @DisplayName("Should return user list")
    void getAllUsers_ShouldReturnUserList() throws Exception {
        List<UserDto> users = List.of(
            new UserDto(1L, "John", "john@example.com", UserRole.USER, null, null),
            new UserDto(2L, "Jane", "jane@example.com", UserRole.ADMIN, null, null)
        );
        
        when(userService.findAll(any())).thenReturn(new PageImpl<>(users));
        
        mockMvc.perform(get("/api/v1/users")
                .param("page", "0")
                .param("size", "10"))
            .andExpect(status().isOk())
            .andExpect(content().contentType(MediaType.APPLICATION_JSON))
            .andExpect(jsonPath("$.content").isArray())
            .andExpect(jsonPath("$.content.length()").value(2))
            .andExpect(jsonPath("$.content[0].name").value("John"))
            .andExpect(jsonPath("$.content[1].name").value("Jane"));
    }
    
    @Test
    @DisplayName("Should create user with valid request")
    void createUser_WithValidRequest_ShouldReturn201() throws Exception {
        CreateUserRequest request = new CreateUserRequest(
            "John Doe",
            "john@example.com",
            "Password123!"
        );
        
        UserDto createdUser = new UserDto(
            1L, "John Doe", "john@example.com", UserRole.USER,
            LocalDateTime.now(), LocalDateTime.now()
        );
        
        when(userService.createUser(any())).thenReturn(createdUser);
        
        mockMvc.perform(post("/api/v1/users")
                .contentType(MediaType.APPLICATION_JSON)
                .content(objectMapper.writeValueAsString(request)))
            .andExpect(status().isCreated())
            .andExpect(jsonPath("$.id").value(1))
            .andExpect(jsonPath("$.name").value("John Doe"))
            .andExpect(jsonPath("$.email").value("john@example.com"));
    }
    
    @Test
    @DisplayName("Should return 400 for invalid request")
    void createUser_WithInvalidRequest_ShouldReturn400() throws Exception {
        CreateUserRequest request = new CreateUserRequest(
            "",  // Invalid: blank name
            "invalid-email",  // Invalid: bad format
            "short"  // Invalid: too short
        );
        
        mockMvc.perform(post("/api/v1/users")
                .contentType(MediaType.APPLICATION_JSON)
                .content(objectMapper.writeValueAsString(request)))
            .andExpect(status().isBadRequest())
            .andExpect(jsonPath("$.code").value("VALIDATION_ERROR"))
            .andExpect(jsonPath("$.errors.name").exists())
            .andExpect(jsonPath("$.errors.email").exists())
            .andExpect(jsonPath("$.errors.password").exists());
    }
    
    @Test
    @WithMockUser(roles = "ADMIN")
    @DisplayName("Should allow admin access")
    void deleteUser_AsAdmin_ShouldReturn204() throws Exception {
        doNothing().when(userService).deleteUser(1L);
        
        mockMvc.perform(delete("/api/v1/users/1"))
            .andExpect(status().isNoContent());
    }
    
    @Test
    @WithMockUser(roles = "USER")
    @DisplayName("Should deny non-admin access")
    void deleteUser_AsUser_ShouldReturn403() throws Exception {
        mockMvc.perform(delete("/api/v1/users/1"))
            .andExpect(status().isForbidden());
    }
}
```

### @DataJpaTest - Repository Testing

```java
import org.springframework.boot.test.autoconfigure.orm.jpa.DataJpaTest;
import org.springframework.boot.test.autoconfigure.orm.jpa.TestEntityManager;

@DataJpaTest
class UserRepositoryTest {
    
    @Autowired
    private TestEntityManager entityManager;
    
    @Autowired
    private UserRepository userRepository;
    
    @Test
    @DisplayName("Should find user by email")
    void findByEmail_WithExistingEmail_ShouldReturnUser() {
        // Arrange
        User user = new User("John Doe", "john@example.com");
        user.setPasswordHash("hashed_password");
        entityManager.persistAndFlush(user);
        
        // Act
        Optional<User> found = userRepository.findByEmail("john@example.com");
        
        // Assert
        assertThat(found).isPresent();
        assertThat(found.get().getName()).isEqualTo("John Doe");
    }
    
    @Test
    @DisplayName("Should return empty for non-existing email")
    void findByEmail_WithNonExistingEmail_ShouldReturnEmpty() {
        Optional<User> found = userRepository.findByEmail("unknown@example.com");
        
        assertThat(found).isEmpty();
    }
    
    @Test
    @DisplayName("Should find users by status")
    void findByStatus_ShouldReturnMatchingUsers() {
        // Arrange
        User active1 = createUser("Active 1", UserStatus.ACTIVE);
        User active2 = createUser("Active 2", UserStatus.ACTIVE);
        User inactive = createUser("Inactive", UserStatus.INACTIVE);
        
        entityManager.persist(active1);
        entityManager.persist(active2);
        entityManager.persist(inactive);
        entityManager.flush();
        
        // Act
        List<User> activeUsers = userRepository.findByStatus(UserStatus.ACTIVE);
        
        // Assert
        assertThat(activeUsers).hasSize(2);
        assertThat(activeUsers).extracting(User::getName)
            .containsExactlyInAnyOrder("Active 1", "Active 2");
    }
    
    @Test
    @DisplayName("Should check if email exists")
    void existsByEmail_ShouldReturnCorrectResult() {
        User user = createUser("Test User", UserStatus.ACTIVE);
        entityManager.persistAndFlush(user);
        
        assertThat(userRepository.existsByEmail("test@example.com")).isTrue();
        assertThat(userRepository.existsByEmail("other@example.com")).isFalse();
    }
    
    private User createUser(String name, UserStatus status) {
        User user = new User(name, name.toLowerCase().replace(" ", "") + "@example.com");
        user.setPasswordHash("password");
        user.setStatus(status);
        return user;
    }
}
```

## Testcontainers

### PostgreSQL Container

```java
import org.springframework.boot.testcontainers.service.connection.ServiceConnection;
import org.testcontainers.containers.PostgreSQLContainer;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;

@SpringBootTest
@Testcontainers
class UserRepositoryIntegrationTest {
    
    @Container
    @ServiceConnection
    static PostgreSQLContainer<?> postgres = new PostgreSQLContainer<>("postgres:15-alpine");
    
    @Autowired
    private UserRepository userRepository;
    
    @Test
    void testDatabaseInteraction() {
        User user = new User("Test User", "test@example.com");
        user.setPasswordHash("password");
        
        User saved = userRepository.save(user);
        
        assertThat(saved.getId()).isNotNull();
        assertThat(userRepository.findById(saved.getId())).isPresent();
    }
}

// Shared container for multiple test classes
@Testcontainers
abstract class AbstractIntegrationTest {
    
    @Container
    @ServiceConnection
    static final PostgreSQLContainer<?> postgres = new PostgreSQLContainer<>("postgres:15-alpine")
        .withDatabaseName("testdb")
        .withUsername("test")
        .withPassword("test");
    
    @Container
    static final GenericContainer<?> redis = new GenericContainer<>("redis:7-alpine")
        .withExposedPorts(6379);
    
    @DynamicPropertySource
    static void configureProperties(DynamicPropertyRegistry registry) {
        registry.add("spring.data.redis.host", redis::getHost);
        registry.add("spring.data.redis.port", redis::getFirstMappedPort);
    }
}

@SpringBootTest
class OrderServiceIntegrationTest extends AbstractIntegrationTest {
    // Tests here share the same containers
}
```

### Kafka Container

```java
@SpringBootTest
@Testcontainers
class KafkaIntegrationTest {
    
    @Container
    static final KafkaContainer kafka = new KafkaContainer(
        DockerImageName.parse("confluentinc/cp-kafka:7.4.0")
    );
    
    @DynamicPropertySource
    static void kafkaProperties(DynamicPropertyRegistry registry) {
        registry.add("spring.kafka.bootstrap-servers", kafka::getBootstrapServers);
    }
    
    @Autowired
    private KafkaTemplate<String, String> kafkaTemplate;
    
    @Autowired
    private OrderEventConsumer consumer;
    
    @Test
    void testKafkaMessageFlow() throws Exception {
        String message = "{\"orderId\": 123, \"status\": \"CREATED\"}";
        
        kafkaTemplate.send("orders", message);
        
        await().atMost(Duration.ofSeconds(10))
            .untilAsserted(() -> 
                assertThat(consumer.getReceivedMessages()).contains(message));
    }
}
```

## Testing Utilities

### Test Configuration

```java
@TestConfiguration
public class TestConfig {
    
    @Bean
    @Primary
    public Clock testClock() {
        return Clock.fixed(
            Instant.parse("2024-01-15T10:00:00Z"),
            ZoneOffset.UTC
        );
    }
    
    @Bean
    @Primary
    public EmailService mockEmailService() {
        return mock(EmailService.class);
    }
}

@SpringBootTest
@Import(TestConfig.class)
class TimeBasedTest {
    // Uses fixed clock from TestConfig
}
```

### Custom Test Annotations

```java
@Target(ElementType.TYPE)
@Retention(RetentionPolicy.RUNTIME)
@SpringBootTest
@Testcontainers
@ActiveProfiles("test")
@AutoConfigureTestDatabase(replace = AutoConfigureTestDatabase.Replace.NONE)
public @interface IntegrationTest {
}

@IntegrationTest
class MyIntegrationTest {
    // Combines multiple annotations
}
```

### Test Data Builders

```java
public class UserBuilder {
    private Long id = null;
    private String name = "Default User";
    private String email = "default@example.com";
    private String passwordHash = "hashed_password";
    private UserStatus status = UserStatus.ACTIVE;
    
    public static UserBuilder aUser() {
        return new UserBuilder();
    }
    
    public UserBuilder withId(Long id) {
        this.id = id;
        return this;
    }
    
    public UserBuilder withName(String name) {
        this.name = name;
        return this;
    }
    
    public UserBuilder withEmail(String email) {
        this.email = email;
        return this;
    }
    
    public UserBuilder withStatus(UserStatus status) {
        this.status = status;
        return this;
    }
    
    public UserBuilder asAdmin() {
        this.name = "Admin User";
        this.email = "admin@example.com";
        return this;
    }
    
    public User build() {
        User user = new User(name, email);
        user.setId(id);
        user.setPasswordHash(passwordHash);
        user.setStatus(status);
        return user;
    }
}

// Usage
User user = UserBuilder.aUser()
    .withName("John Doe")
    .withEmail("john@example.com")
    .asAdmin()
    .build();
```

## Best Practices

### Test Organization
- Use descriptive test names with `@DisplayName`
- Group related tests with `@Nested`
- Follow AAA pattern (Arrange, Act, Assert)
- One assertion concept per test

### Test Isolation
- Clean up test data in `@BeforeEach`
- Use transactions that roll back (`@Transactional` on tests)
- Avoid shared mutable state between tests

### Mock Usage
- Mock external dependencies, not the class under test
- Use `@MockBean` sparingly in integration tests
- Prefer real implementations where practical

### Performance
- Use test slices for faster tests
- Share Testcontainers across test classes
- Parallel test execution where safe
- Use `@DirtiesContext` only when necessary
