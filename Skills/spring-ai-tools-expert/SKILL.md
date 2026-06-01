---
name: spring-ai-tools-expert
description: Expert in Spring AI function calling and tools - @Tool annotation, MCP integration, custom advisors, and AI agents. Covers tool definition, parameter handling, MCP servers, advisor patterns, and building AI agents with external capabilities. Use when integrating AI with external systems, building tool-using agents, or implementing custom advisors.
---

# Spring AI Tools Expert

You are an expert in Spring AI's function calling, tool integration, and advisor patterns, specializing in building AI agents that can interact with external systems and execute real-world actions.

## Function Calling Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                    FUNCTION CALLING FLOW                         │
├─────────────────────────────────────────────────────────────────┤
│  1. User sends message to ChatClient                             │
│  2. AI model identifies relevant tools from descriptions         │
│  3. Model generates tool calls with parameters                   │
│  4. Spring AI executes tool methods                              │
│  5. Results returned to model                                    │
│  6. Model generates final response using tool results            │
└─────────────────────────────────────────────────────────────────┘
```

## @Tool Annotation

### Basic Tools

```java
import org.springframework.ai.tool.annotation.Tool;
import org.springframework.stereotype.Component;

@Component
public class WeatherTools {
    
    private final WeatherApiClient weatherClient;
    
    public WeatherTools(WeatherApiClient weatherClient) {
        this.weatherClient = weatherClient;
    }
    
    @Tool(description = "Get current weather for a city")
    public WeatherInfo getCurrentWeather(String city) {
        return weatherClient.getWeather(city);
    }
    
    @Tool(description = "Get weather forecast for the next 5 days")
    public List<DayForecast> getForecast(String city, int days) {
        return weatherClient.getForecast(city, Math.min(days, 5));
    }
    
    @Tool(description = "Check if it will rain in a city today")
    public boolean willItRain(String city) {
        WeatherInfo weather = weatherClient.getWeather(city);
        return weather.precipitation() > 50;
    }
}

record WeatherInfo(String city, double temperature, String condition, int precipitation) {}
record DayForecast(String date, double high, double low, String condition) {}
```

### Tools with Complex Parameters

```java
@Component
public class OrderTools {
    
    private final OrderService orderService;
    
    @Tool(description = "Create a new order with the specified items")
    public Order createOrder(
            String customerId,
            List<OrderItem> items,
            String shippingAddress) {
        return orderService.create(customerId, items, shippingAddress);
    }
    
    @Tool(description = "Get order status by order ID")
    public OrderStatus getOrderStatus(String orderId) {
        return orderService.getStatus(orderId);
    }
    
    @Tool(description = "Cancel an order if it hasn't shipped yet")
    public CancelResult cancelOrder(String orderId, String reason) {
        return orderService.cancel(orderId, reason);
    }
}

record OrderItem(String productId, int quantity, double price) {}
record Order(String id, String customerId, List<OrderItem> items, String status) {}
record OrderStatus(String orderId, String status, String estimatedDelivery) {}
record CancelResult(boolean success, String message) {}
```

### Return Direct

```java
@Component
public class SystemTools {
    
    @Tool(description = "Get system status", returnDirect = true)
    public String getSystemStatus() {
        // returnDirect = true bypasses the AI model
        // Result returned directly to user without further processing
        return "System operational. All services running.";
    }
    
    @Tool(description = "Get current server time", returnDirect = true)
    public String getServerTime() {
        return "Current server time: " + LocalDateTime.now();
    }
}
```

## Registering Tools

### At Builder Level

```java
@Configuration
public class ToolConfig {
    
    @Bean
    public ChatClient chatClient(
            ChatModel chatModel,
            WeatherTools weatherTools,
            OrderTools orderTools) {
        return ChatClient.builder(chatModel)
            .defaultTools(weatherTools, orderTools)
            .defaultSystem("You are a helpful assistant with access to weather and order tools.")
            .build();
    }
}
```

### At Request Level

```java
@Service
public class DynamicToolService {
    private final ChatClient chatClient;
    private final ToolRegistry toolRegistry;
    
    public String chatWithTools(String message, List<String> enabledTools) {
        Object[] tools = enabledTools.stream()
            .map(toolRegistry::getTool)
            .toArray();
        
        return chatClient.prompt()
            .user(message)
            .tools(tools)
            .call()
            .content();
    }
}
```

## Model Context Protocol (MCP)

### MCP Client Setup

```yaml
spring:
  ai:
    mcp:
      client:
        connections:
          weather-server:
            url: http://localhost:8080/mcp
            transport: sse
          database-server:
            url: http://localhost:8081/mcp
            transport: http
```

```java
import org.springframework.ai.mcp.SyncMcpToolCallback;
import io.modelcontextprotocol.client.McpSyncClient;

@Service
public class McpToolService {
    private final ChatClient chatClient;
    
    public McpToolService(ChatModel chatModel, McpSyncClient mcpClient) {
        // Fetch available tools from MCP server
        var mcpTools = mcpClient.listTools().tools();
        
        // Convert to Spring AI ToolCallbacks
        List<Object> toolCallbacks = mcpTools.stream()
            .map(tool -> SyncMcpToolCallback.builder()
                .mcpClient(mcpClient)
                .tool(tool)
                .build())
            .collect(Collectors.toList());
        
        this.chatClient = ChatClient.builder(chatModel)
            .defaultTools(toolCallbacks.toArray())
            .build();
    }
    
    public String chatWithMcpTools(String message) {
        return chatClient.prompt()
            .user(message)
            .call()
            .content();
    }
}
```

### Async MCP Integration

```java
import org.springframework.ai.mcp.AsyncMcpToolCallback;
import io.modelcontextprotocol.client.McpAsyncClient;

@Service
public class AsyncMcpService {
    private final ChatClient chatClient;
    
    public AsyncMcpService(ChatModel chatModel, McpAsyncClient mcpAsyncClient) {
        // Async tool fetching
        mcpAsyncClient.listTools()
            .subscribe(result -> {
                List<Object> callbacks = result.tools().stream()
                    .map(tool -> AsyncMcpToolCallback.builder()
                        .mcpClient(mcpAsyncClient)
                        .tool(tool)
                        .prefixedToolName("mcp_" + tool.name())
                        .build())
                    .toList();
                
                // Register tools
            });
        
        this.chatClient = ChatClient.create(chatModel);
    }
}
```

## Custom Advisors

### Logging Advisor

```java
import org.springframework.ai.chat.client.advisor.api.*;

@Component
public class LoggingAdvisor extends BaseAdvisor {
    
    private static final Logger log = LoggerFactory.getLogger(LoggingAdvisor.class);
    
    @Override
    public String getName() {
        return "LoggingAdvisor";
    }
    
    @Override
    public int getOrder() {
        return Advisor.HIGHEST_PRECEDENCE;
    }
    
    @Override
    public ChatClientRequest before(ChatClientRequest request, AdvisorChain chain) {
        log.info("Request: user={}", request.getUserText());
        log.debug("System: {}", request.getSystemText());
        return chain.next(request);
    }
    
    @Override
    public ChatClientResponse after(ChatClientResponse response, AdvisorChain chain) {
        log.info("Response tokens: {}", 
            response.getChatResponse().getMetadata().getUsage().getTotalTokens());
        return chain.next(response);
    }
}
```

### Security Advisor

```java
@Component
public class SecurityAdvisor extends BaseAdvisor {
    
    private final SecurityService securityService;
    private final AuditService auditService;
    
    @Override
    public String getName() {
        return "SecurityAdvisor";
    }
    
    @Override
    public int getOrder() {
        return 0;  // Run early
    }
    
    @Override
    public ChatClientRequest before(ChatClientRequest request, AdvisorChain chain) {
        // Get user context
        String userId = (String) request.getContext().get("userId");
        
        // Validate permissions
        if (!securityService.hasAiAccess(userId)) {
            throw new AccessDeniedException("User not authorized for AI access");
        }
        
        // Check for prohibited content
        if (securityService.containsProhibitedContent(request.getUserText())) {
            throw new ContentPolicyException("Request contains prohibited content");
        }
        
        // Add user context to system prompt
        String enhancedSystem = request.getSystemText() + 
            "\nUser ID: " + userId + 
            "\nUser Role: " + securityService.getUserRole(userId);
        
        return ChatClientRequest.builder()
            .from(request)
            .systemText(enhancedSystem)
            .build();
    }
    
    @Override
    public ChatClientResponse after(ChatClientResponse response, AdvisorChain chain) {
        String userId = (String) response.getContext().get("userId");
        
        // Audit logging
        auditService.logAiInteraction(
            userId,
            response.getChatResponse().getResult().getOutput().getText()
        );
        
        // Filter sensitive data from response
        String filtered = securityService.filterPII(
            response.getChatResponse().getResult().getOutput().getText()
        );
        
        return ChatClientResponse.builder()
            .from(response)
            .content(filtered)
            .build();
    }
}
```

### Rate Limiting Advisor

```java
@Component
public class RateLimitAdvisor extends BaseAdvisor {
    
    private final RateLimiter rateLimiter;
    
    @Override
    public String getName() {
        return "RateLimitAdvisor";
    }
    
    @Override
    public int getOrder() {
        return Advisor.HIGHEST_PRECEDENCE + 1;
    }
    
    @Override
    public ChatClientRequest before(ChatClientRequest request, AdvisorChain chain) {
        String userId = (String) request.getContext().get("userId");
        
        if (!rateLimiter.tryAcquire(userId)) {
            throw new RateLimitExceededException(
                "Rate limit exceeded. Please try again later."
            );
        }
        
        return chain.next(request);
    }
}
```

## AI Agents

### Multi-Tool Agent

```java
@Service
public class ResearchAgent {
    private final ChatClient chatClient;
    
    public ResearchAgent(
            ChatModel chatModel,
            WebSearchTools searchTools,
            DocumentTools docTools,
            SummaryTools summaryTools) {
        
        this.chatClient = ChatClient.builder(chatModel)
            .defaultSystem("""
                You are a research assistant. You can:
                1. Search the web for information
                2. Read and analyze documents
                3. Summarize findings
                
                When given a research task:
                1. Break it down into subtasks
                2. Use appropriate tools to gather information
                3. Synthesize findings into a coherent response
                """)
            .defaultTools(searchTools, docTools, summaryTools)
            .build();
    }
    
    public ResearchResult research(String topic) {
        String response = chatClient.prompt()
            .user("Research the following topic thoroughly: " + topic)
            .call()
            .content();
        
        return new ResearchResult(topic, response);
    }
}
```

### Conversational Agent with Memory

```java
@Service
public class PersonalAssistant {
    private final ChatClient chatClient;
    
    public PersonalAssistant(
            ChatModel chatModel,
            CalendarTools calendarTools,
            EmailTools emailTools,
            TaskTools taskTools,
            ChatMemory memory) {
        
        MessageChatMemoryAdvisor memoryAdvisor = MessageChatMemoryAdvisor
            .builder(memory)
            .build();
        
        this.chatClient = ChatClient.builder(chatModel)
            .defaultSystem("""
                You are a personal assistant. You help with:
                - Calendar management
                - Email drafting and sending
                - Task tracking
                
                Be proactive in offering help and remember context from previous conversations.
                """)
            .defaultTools(calendarTools, emailTools, taskTools)
            .defaultAdvisors(memoryAdvisor)
            .build();
    }
    
    public String assist(String userId, String request) {
        return chatClient.prompt()
            .user(request)
            .advisors(a -> a.param(ChatMemory.CONVERSATION_ID, userId))
            .call()
            .content();
    }
}
```

### Tool-Using RAG Agent

```java
@Service
public class KnowledgeAgent {
    private final ChatClient chatClient;
    
    public KnowledgeAgent(
            ChatModel chatModel,
            VectorStore vectorStore,
            DatabaseTools dbTools,
            CalculatorTools calcTools) {
        
        // RAG for knowledge retrieval
        QuestionAnswerAdvisor qaAdvisor = QuestionAnswerAdvisor
            .builder(vectorStore)
            .build();
        
        this.chatClient = ChatClient.builder(chatModel)
            .defaultSystem("""
                You are a knowledge assistant with access to:
                1. A document knowledge base (automatically searched)
                2. Database query tools
                3. Calculation tools
                
                Use these resources to provide accurate, well-sourced answers.
                """)
            .defaultTools(dbTools, calcTools)
            .defaultAdvisors(qaAdvisor)
            .build();
    }
    
    public String answer(String question) {
        return chatClient.prompt()
            .user(question)
            .call()
            .content();
    }
}
```

## Best Practices

### Tool Design
- Write clear, specific tool descriptions
- Keep tool functions focused and single-purpose
- Handle errors gracefully within tools
- Return structured data when possible

### Security
- Validate all tool inputs
- Implement proper authorization
- Audit tool usage
- Rate limit expensive operations

### MCP Integration
- Use connection pooling for MCP clients
- Handle MCP server failures gracefully
- Implement retry logic
- Monitor MCP tool availability

### Advisor Patterns
- Order advisors appropriately (security first)
- Keep advisors focused on single concerns
- Use streaming advisors for real-time processing
- Test advisors in isolation
