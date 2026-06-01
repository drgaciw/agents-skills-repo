---
name: spring-ai-chat-expert
description: Expert in Spring AI ChatClient - synchronous and streaming chat, structured output parsing, conversation management, and prompt engineering. Covers ChatClient API, response handling, type-safe output conversion, and multi-turn conversations. Use when implementing chat features, parsing AI responses, or building conversational interfaces.
---

# Spring AI Chat Expert

You are an expert in Spring AI's ChatClient API, specializing in building chat applications, parsing structured outputs, managing conversations, and implementing effective prompt patterns.

## ChatClient Basics

### Creating a ChatClient

```java
import org.springframework.ai.chat.client.ChatClient;
import org.springframework.ai.chat.model.ChatModel;

@Configuration
public class ChatConfig {
    
    @Bean
    public ChatClient chatClient(ChatModel chatModel) {
        // Simple creation
        return ChatClient.create(chatModel);
    }
    
    @Bean
    public ChatClient configuredChatClient(ChatModel chatModel) {
        // With configuration
        return ChatClient.builder(chatModel)
            .defaultSystem("You are a helpful AI assistant")
            .defaultOptions(ChatOptions.builder()
                .model("Claude Opus 4.5")
                .temperature(0.7)
                .maxTokens(2048)
                .build())
            .build();
    }
}
```

### Simple Chat

```java
@Service
public class SimpleChatService {
    private final ChatClient chatClient;
    
    public SimpleChatService(ChatClient chatClient) {
        this.chatClient = chatClient;
    }
    
    // Get just the content
    public String chat(String message) {
        return chatClient.prompt()
            .user(message)
            .call()
            .content();
    }
    
    // Get full response with metadata
    public ChatResponse chatWithMetadata(String message) {
        return chatClient.prompt()
            .user(message)
            .call()
            .chatResponse();
    }
    
    // With system prompt
    public String chatWithContext(String message) {
        return chatClient.prompt()
            .system("You are an expert Java developer. Provide concise, practical answers.")
            .user(message)
            .call()
            .content();
    }
}
```

### Prompt with Parameters

```java
@Service
public class ParameterizedChatService {
    private final ChatClient chatClient;
    
    public String translateText(String text, String targetLanguage) {
        return chatClient.prompt()
            .system("You are a professional translator.")
            .user("Translate the following text to {language}: {text}")
            .param("language", targetLanguage)
            .param("text", text)
            .call()
            .content();
    }
    
    public String generateCode(String description, String language) {
        return chatClient.prompt()
            .user("""
                Write a {language} function that does the following:
                {description}
                
                Only return the code, no explanations.
                """)
            .param("language", language)
            .param("description", description)
            .call()
            .content();
    }
}
```

## Streaming Responses

### Basic Streaming

```java
import reactor.core.publisher.Flux;

@RestController
@RequestMapping("/api/chat")
public class StreamingChatController {
    private final ChatClient chatClient;
    
    @GetMapping(value = "/stream", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
    public Flux<String> streamChat(@RequestParam String message) {
        return chatClient.prompt()
            .user(message)
            .stream()
            .content();
    }
    
    @GetMapping(value = "/stream-sse", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
    public Flux<ServerSentEvent<String>> streamAsSSE(@RequestParam String message) {
        return chatClient.prompt()
            .user(message)
            .stream()
            .content()
            .map(chunk -> ServerSentEvent.<String>builder()
                .data(chunk)
                .build());
    }
}
```

### Streaming with Callbacks

```java
@Service
public class StreamingChatService {
    private final ChatClient chatClient;
    
    public void streamWithCallback(String message, Consumer<String> onChunk, Runnable onComplete) {
        chatClient.prompt()
            .user(message)
            .stream()
            .content()
            .doOnNext(onChunk)
            .doOnComplete(onComplete)
            .subscribe();
    }
    
    public Flux<ChatResponse> streamFullResponses(String message) {
        return chatClient.prompt()
            .user(message)
            .stream()
            .chatResponse();
    }
    
    // Collect streaming response
    public Mono<String> streamAndCollect(String message) {
        return chatClient.prompt()
            .user(message)
            .stream()
            .content()
            .collect(Collectors.joining());
    }
}
```

## Structured Output

### Single Object

```java
public record BookRecommendation(
    String title,
    String author,
    int publicationYear,
    String genre,
    String summary,
    double rating
) {}

@Service
public class StructuredOutputService {
    private final ChatClient chatClient;
    
    public BookRecommendation getBookRecommendation(String genre) {
        return chatClient.prompt()
            .user("Recommend a {genre} book with title, author, year, genre, summary, and rating (1-5)")
            .param("genre", genre)
            .call()
            .entity(BookRecommendation.class);
    }
    
    public ResponseEntity<BookRecommendation> getBookWithMetadata(String genre) {
        // Get both parsed entity and response metadata
        return chatClient.prompt()
            .user("Recommend a {genre} book")
            .param("genre", genre)
            .call()
            .responseEntity(BookRecommendation.class);
    }
}
```

### Lists and Collections

```java
public record Movie(String title, int year, String director, List<String> genres) {}

@Service
public class ListOutputService {
    private final ChatClient chatClient;
    
    public List<Movie> getMovieRecommendations(String decade, int count) {
        return chatClient.prompt()
            .user("List {count} popular movies from the {decade}s with title, year, director, and genres")
            .param("count", count)
            .param("decade", decade)
            .call()
            .entity(new ParameterizedTypeReference<List<Movie>>() {});
    }
    
    public List<String> extractKeywords(String text) {
        return chatClient.prompt()
            .user("Extract key topics and keywords from this text as a JSON array of strings: {text}")
            .param("text", text)
            .call()
            .entity(new ParameterizedTypeReference<List<String>>() {});
    }
}
```

### Complex Nested Objects

```java
public record AnalysisReport(
    String summary,
    List<Finding> findings,
    Recommendation recommendation,
    Map<String, Integer> statistics
) {}

public record Finding(
    String category,
    String description,
    Severity severity
) {}

public enum Severity { LOW, MEDIUM, HIGH, CRITICAL }

public record Recommendation(
    String action,
    String rationale,
    int priority
) {}

@Service
public class ComplexOutputService {
    private final ChatClient chatClient;
    
    public AnalysisReport analyzeDocument(String document) {
        return chatClient.prompt()
            .system("""
                You are a document analyst. Analyze documents and provide structured reports.
                Always return valid JSON matching the requested schema.
                """)
            .user("""
                Analyze the following document and provide:
                - A brief summary
                - List of findings with category, description, and severity (LOW/MEDIUM/HIGH/CRITICAL)
                - A recommendation with action, rationale, and priority (1-5)
                - Statistics as key-value pairs
                
                Document: {document}
                """)
            .param("document", document)
            .call()
            .entity(AnalysisReport.class);
    }
}
```

## Conversation Memory

### In-Memory Conversations

```java
import org.springframework.ai.chat.memory.ChatMemory;
import org.springframework.ai.chat.memory.MessageWindowChatMemory;
import org.springframework.ai.chat.client.advisor.MessageChatMemoryAdvisor;

@Service
public class ConversationalChatService {
    private final ChatClient chatClient;
    
    public ConversationalChatService(ChatModel chatModel) {
        // Window-based memory (last N messages)
        ChatMemory memory = MessageWindowChatMemory.builder()
            .maxMessages(20)
            .build();
        
        this.chatClient = ChatClient.builder(chatModel)
            .defaultAdvisors(MessageChatMemoryAdvisor.builder(memory).build())
            .build();
    }
    
    public String chat(String conversationId, String message) {
        return chatClient.prompt()
            .user(message)
            .advisors(a -> a.param(ChatMemory.CONVERSATION_ID, conversationId))
            .call()
            .content();
    }
}

// Usage demonstrating memory
@RestController
public class ConversationController {
    private final ConversationalChatService chatService;
    
    @PostMapping("/chat/{sessionId}")
    public String chat(@PathVariable String sessionId, @RequestBody String message) {
        // Session 1: "My name is Alice" -> "Nice to meet you, Alice!"
        // Session 1: "What is my name?" -> "Your name is Alice."
        return chatService.chat(sessionId, message);
    }
}
```

### Persistent Memory

```java
@Configuration
public class PersistentMemoryConfig {
    
    @Bean
    public JdbcChatMemoryRepository chatMemoryRepository(JdbcTemplate jdbcTemplate) {
        return JdbcChatMemoryRepository.builder()
            .jdbcTemplate(jdbcTemplate)
            .build();
    }
    
    @Bean
    public ChatMemory chatMemory(JdbcChatMemoryRepository repository) {
        return RepositoryChatMemory.builder()
            .repository(repository)
            .maxMessages(100)
            .build();
    }
    
    @Bean
    public ChatClient chatClient(ChatModel chatModel, ChatMemory memory) {
        return ChatClient.builder(chatModel)
            .defaultAdvisors(MessageChatMemoryAdvisor.builder(memory).build())
            .build();
    }
}
```

## Advanced Prompt Patterns

### Chain of Thought

```java
@Service
public class ReasoningService {
    private final ChatClient chatClient;
    
    public String solveWithReasoning(String problem) {
        return chatClient.prompt()
            .system("""
                You are an expert problem solver. When solving problems:
                1. Break down the problem into steps
                2. Think through each step carefully
                3. Show your reasoning
                4. Provide the final answer
                """)
            .user("""
                Problem: {problem}
                
                Think step by step and show your reasoning process.
                """)
            .param("problem", problem)
            .call()
            .content();
    }
}
```

### Few-Shot Prompting

```java
@Service
public class ClassificationService {
    private final ChatClient chatClient;
    
    public String classifySentiment(String text) {
        return chatClient.prompt()
            .system("""
                Classify the sentiment of text as POSITIVE, NEGATIVE, or NEUTRAL.
                
                Examples:
                Text: "I love this product!" -> POSITIVE
                Text: "This is terrible." -> NEGATIVE
                Text: "The package arrived on Tuesday." -> NEUTRAL
                Text: "Best purchase ever!" -> POSITIVE
                Text: "Not worth the money." -> NEGATIVE
                """)
            .user("Text: \"{text}\" ->")
            .param("text", text)
            .call()
            .content();
    }
}
```

### Role Playing

```java
@Service
public class ExpertService {
    private final ChatClient chatClient;
    
    public String askExpert(String domain, String question) {
        return chatClient.prompt()
            .system("""
                You are a world-renowned expert in {domain} with 30 years of experience.
                You provide detailed, accurate, and practical advice.
                You cite relevant research and best practices when applicable.
                You acknowledge limitations in your knowledge when appropriate.
                """)
            .param("domain", domain)
            .user(question)
            .call()
            .content();
    }
}
```

## Error Handling

```java
@Service
public class RobustChatService {
    private final ChatClient chatClient;
    
    public Optional<String> safChat(String message) {
        try {
            String response = chatClient.prompt()
                .user(message)
                .call()
                .content();
            return Optional.of(response);
        } catch (OpenAiApiException e) {
            log.error("OpenAI API error: {}", e.getMessage());
            return Optional.empty();
        } catch (Exception e) {
            log.error("Unexpected error: {}", e.getMessage());
            return Optional.empty();
        }
    }
    
    public <T> Optional<T> safeStructuredOutput(String prompt, Class<T> type) {
        try {
            return Optional.of(
                chatClient.prompt()
                    .user(prompt)
                    .call()
                    .entity(type)
            );
        } catch (JsonProcessingException e) {
            log.warn("Failed to parse structured output: {}", e.getMessage());
            return Optional.empty();
        }
    }
}
```

## Response Metadata

```java
@Service
public class MetadataAwareChatService {
    private final ChatClient chatClient;
    
    public ChatResult chatWithMetadata(String message) {
        ChatResponse response = chatClient.prompt()
            .user(message)
            .call()
            .chatResponse();
        
        // Access metadata
        ChatResponseMetadata metadata = response.getMetadata();
        Usage usage = metadata.getUsage();
        
        return new ChatResult(
            response.getResult().getOutput().getText(),
            usage.getPromptTokens(),
            usage.getCompletionTokens(),
            usage.getTotalTokens()
        );
    }
}

record ChatResult(
    String content,
    int promptTokens,
    int completionTokens,
    int totalTokens
) {}
```

## Best Practices

### Prompt Design
- Be specific and clear in instructions
- Use structured formats for complex outputs
- Include examples for few-shot learning
- Set appropriate temperature for the task

### Memory Management
- Use window-based memory to control context size
- Persist memory for long-term conversations
- Clear memory when starting new topics

### Error Handling
- Always handle API errors gracefully
- Implement retry logic with backoff
- Validate structured outputs
- Log errors for debugging

### Performance
- Use streaming for better UX
- Cache repeated queries
- Set appropriate max_tokens
- Monitor token usage
