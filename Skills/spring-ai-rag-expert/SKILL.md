---
name: spring-ai-rag-expert
description: Expert in Spring AI RAG (Retrieval Augmented Generation) - vector stores, document loading, embeddings, semantic search, and query transformations. Covers document ingestion, chunking, QuestionAnswerAdvisor, RetrievalAugmentationAdvisor, and advanced RAG patterns. Use when building knowledge bases, document Q&A systems, or semantic search applications.
---

# Spring AI RAG Expert

You are an expert in Spring AI's RAG (Retrieval Augmented Generation) capabilities, specializing in building knowledge-based AI systems with vector stores, document processing, and advanced retrieval patterns.

## RAG Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        RAG PIPELINE                              │
├─────────────────────────────────────────────────────────────────┤
│  INGESTION                                                       │
│  ┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐     │
│  │ Documents│──▶│  Reader  │──▶│ Chunker  │──▶│ Embedder │──▶  │
│  └──────────┘   └──────────┘   └──────────┘   └──────────┘     │
│                                                      │          │
│                                               ┌──────▼──────┐   │
│                                               │ VectorStore │   │
│                                               └──────┬──────┘   │
├──────────────────────────────────────────────────────┼──────────┤
│  RETRIEVAL                                           │          │
│  ┌──────────┐   ┌──────────┐   ┌──────────┐   ┌─────▼────┐     │
│  │  Query   │──▶│Transform │──▶│  Search  │──▶│ Documents│     │
│  └──────────┘   └──────────┘   └──────────┘   └──────────┘     │
├─────────────────────────────────────────────────────────────────┤
│  GENERATION                                                      │
│  ┌──────────┐   ┌──────────┐   ┌──────────┐                    │
│  │ Prompt + │──▶│ AI Model │──▶│ Response │                    │
│  │ Context  │   └──────────┘   └──────────┘                    │
│  └──────────┘                                                   │
└─────────────────────────────────────────────────────────────────┘
```

## Vector Store Setup

### PostgreSQL PGVector

```java
@Configuration
public class VectorStoreConfig {
    
    @Bean
    public VectorStore vectorStore(
            JdbcTemplate jdbcTemplate,
            EmbeddingModel embeddingModel) {
        return PgVectorStore.builder(jdbcTemplate, embeddingModel)
            .dimensions(1536)  // Must match embedding model
            .distanceType(PgVectorStore.PgDistanceType.COSINE_DISTANCE)
            .indexType(PgVectorStore.PgIndexType.HNSW)
            .schemaName("public")
            .tableName("vector_store")
            .build();
    }
}
```

```yaml
spring:
  ai:
    vectorstore:
      pgvector:
        dimensions: 1536
        distance-type: COSINE_DISTANCE
        index-type: HNSW
```

### Other Vector Stores

```java
// MongoDB Atlas
@Bean
public VectorStore mongoVectorStore(MongoTemplate mongoTemplate, EmbeddingModel embeddingModel) {
    return MongoDBAtlasVectorStore.builder(mongoTemplate, embeddingModel)
        .collectionName("embeddings")
        .pathName("embedding")
        .indexName("vector_index")
        .build();
}

// Chroma
@Bean
public VectorStore chromaVectorStore(EmbeddingModel embeddingModel) {
    return ChromaVectorStore.builder(embeddingModel)
        .baseUrl("http://localhost:8000")
        .collectionName("knowledge_base")
        .build();
}

// Redis
@Bean
public VectorStore redisVectorStore(EmbeddingModel embeddingModel) {
    return RedisVectorStore.builder(embeddingModel)
        .uri("redis://localhost:6379")
        .indexName("spring-ai-idx")
        .build();
}
```

## Document Loading

### PDF Documents

```java
import org.springframework.ai.reader.pdf.ParagraphPdfDocumentReader;
import org.springframework.ai.reader.pdf.PagePdfDocumentReader;

@Service
public class PdfLoaderService {
    private final VectorStore vectorStore;
    
    public void loadPdfByParagraphs(Resource pdfResource) {
        // Groups text by paragraphs (better for semantic chunking)
        ParagraphPdfDocumentReader reader = new ParagraphPdfDocumentReader(pdfResource);
        List<Document> documents = reader.read();
        
        // Add metadata
        documents.forEach(doc -> {
            doc.getMetadata().put("source", "pdf");
            doc.getMetadata().put("filename", pdfResource.getFilename());
        });
        
        vectorStore.add(documents);
    }
    
    public void loadPdfByPages(Resource pdfResource) {
        // One document per page
        PagePdfDocumentReader reader = new PagePdfDocumentReader(pdfResource);
        List<Document> documents = reader.read();
        vectorStore.add(documents);
    }
}
```

### Multiple Document Types

```java
import org.springframework.ai.reader.tika.TikaDocumentReader;
import org.springframework.ai.reader.markdown.MarkdownDocumentReader;

@Service
public class DocumentIngestionService {
    private final VectorStore vectorStore;
    
    public int ingestDocuments(List<Resource> resources) {
        List<Document> allDocuments = new ArrayList<>();
        
        for (Resource resource : resources) {
            String filename = resource.getFilename();
            DocumentReader reader = getReaderForFile(filename, resource);
            
            List<Document> documents = reader.read();
            documents.forEach(doc -> {
                doc.getMetadata().put("filename", filename);
                doc.getMetadata().put("ingested_at", Instant.now().toString());
            });
            
            allDocuments.addAll(documents);
        }
        
        vectorStore.add(allDocuments);
        return allDocuments.size();
    }
    
    private DocumentReader getReaderForFile(String filename, Resource resource) {
        if (filename.endsWith(".pdf")) {
            return new ParagraphPdfDocumentReader(resource);
        } else if (filename.endsWith(".md")) {
            return new MarkdownDocumentReader(resource);
        } else {
            // Tika handles: docx, txt, html, and many more
            return new TikaDocumentReader(resource);
        }
    }
}
```

### Document Chunking

```java
import org.springframework.ai.transformer.splitter.TokenTextSplitter;
import org.springframework.ai.transformer.splitter.TextSplitter;

@Service
public class ChunkingService {
    
    public List<Document> chunkDocuments(List<Document> documents) {
        // Token-based splitting
        TextSplitter splitter = TokenTextSplitter.builder()
            .chunkSize(800)      // Tokens per chunk
            .chunkOverlap(100)   // Overlap between chunks
            .build();
        
        return splitter.split(documents);
    }
    
    public List<Document> customChunk(List<Document> documents, int chunkSize, int overlap) {
        TextSplitter splitter = TokenTextSplitter.builder()
            .chunkSize(chunkSize)
            .chunkOverlap(overlap)
            .build();
        
        return splitter.split(documents);
    }
}
```

## Basic RAG with QuestionAnswerAdvisor

```java
import org.springframework.ai.chat.client.advisor.vectorstore.QuestionAnswerAdvisor;

@Service
public class SimpleRAGService {
    private final ChatClient chatClient;
    
    public SimpleRAGService(ChatModel chatModel, VectorStore vectorStore) {
        QuestionAnswerAdvisor qaAdvisor = QuestionAnswerAdvisor.builder(vectorStore)
            .searchRequest(SearchRequest.builder()
                .topK(5)                    // Retrieve top 5 documents
                .similarityThreshold(0.75)  // Minimum similarity
                .build())
            .build();
        
        this.chatClient = ChatClient.builder(chatModel)
            .defaultAdvisors(qaAdvisor)
            .build();
    }
    
    public String askQuestion(String question) {
        return chatClient.prompt()
            .user(question)
            .call()
            .content();
    }
    
    public AnswerWithSources askWithSources(String question) {
        ChatResponse response = chatClient.prompt()
            .user(question)
            .call()
            .chatResponse();
        
        String answer = response.getResult().getOutput().getText();
        String sources = (String) response.getResult()
            .getMetadata()
            .get(QuestionAnswerAdvisor.DOCUMENT_CONTEXT);
        
        return new AnswerWithSources(answer, sources);
    }
}

record AnswerWithSources(String answer, String sources) {}
```

## Advanced RAG with RetrievalAugmentationAdvisor

```java
import org.springframework.ai.rag.advisor.RetrievalAugmentationAdvisor;
import org.springframework.ai.rag.retrieval.search.VectorStoreDocumentRetriever;
import org.springframework.ai.rag.preretrieval.query.transformation.*;
import org.springframework.ai.rag.preretrieval.query.expansion.MultiQueryExpander;

@Service
public class AdvancedRAGService {
    private final ChatClient chatClient;
    
    public AdvancedRAGService(ChatModel chatModel, VectorStore vectorStore) {
        // Query rewriting for better retrieval
        RewriteQueryTransformer queryRewriter = RewriteQueryTransformer.builder()
            .chatClientBuilder(ChatClient.builder(chatModel))
            .targetSearchSystem("technical documentation vector database")
            .build();
        
        // Multi-query expansion
        MultiQueryExpander queryExpander = MultiQueryExpander.builder()
            .chatClientBuilder(ChatClient.builder(chatModel))
            .build();
        
        // Document retriever
        VectorStoreDocumentRetriever retriever = VectorStoreDocumentRetriever.builder()
            .vectorStore(vectorStore)
            .topK(5)
            .similarityThreshold(0.7)
            .build();
        
        // Build full RAG advisor
        RetrievalAugmentationAdvisor ragAdvisor = RetrievalAugmentationAdvisor.builder()
            .queryTransformers(queryRewriter)
            .queryExpander(queryExpander)
            .documentRetriever(retriever)
            .build();
        
        this.chatClient = ChatClient.builder(chatModel)
            .defaultAdvisors(ragAdvisor)
            .build();
    }
    
    public String query(String question) {
        // Query is automatically rewritten, expanded, and used for retrieval
        return chatClient.prompt()
            .user(question)
            .call()
            .content();
    }
}
```

### Conversational RAG

```java
@Service
public class ConversationalRAGService {
    private final ChatClient chatClient;
    
    public ConversationalRAGService(ChatModel chatModel, VectorStore vectorStore) {
        // Memory for conversation context
        ChatMemory memory = MessageWindowChatMemory.builder()
            .maxMessages(10)
            .build();
        
        MessageChatMemoryAdvisor memoryAdvisor = MessageChatMemoryAdvisor
            .builder(memory)
            .build();
        
        // Query compression using conversation history
        CompressionQueryTransformer queryCompressor = CompressionQueryTransformer.builder()
            .chatClientBuilder(ChatClient.builder(chatModel))
            .build();
        
        RetrievalAugmentationAdvisor ragAdvisor = RetrievalAugmentationAdvisor.builder()
            .queryTransformers(queryCompressor)
            .documentRetriever(VectorStoreDocumentRetriever.builder()
                .vectorStore(vectorStore)
                .build())
            .build();
        
        // Memory advisor first, then RAG
        this.chatClient = ChatClient.builder(chatModel)
            .defaultAdvisors(memoryAdvisor, ragAdvisor)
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
```

## Semantic Search

```java
@Service
public class SemanticSearchService {
    private final VectorStore vectorStore;
    
    public List<Document> search(String query, int topK) {
        SearchRequest request = SearchRequest.builder()
            .query(query)
            .topK(topK)
            .build();
        
        return vectorStore.similaritySearch(request);
    }
    
    public List<Document> searchWithThreshold(String query, double threshold) {
        SearchRequest request = SearchRequest.builder()
            .query(query)
            .topK(10)
            .similarityThreshold(threshold)
            .build();
        
        return vectorStore.similaritySearch(request);
    }
    
    public List<Document> searchWithFilter(String query, String category) {
        // Filter by metadata
        SearchRequest request = SearchRequest.builder()
            .query(query)
            .topK(5)
            .filterExpression("category == '" + category + "'")
            .build();
        
        return vectorStore.similaritySearch(request);
    }
    
    public List<Document> advancedSearch(String query, SearchCriteria criteria) {
        SearchRequest.Builder builder = SearchRequest.builder()
            .query(query)
            .topK(criteria.getMaxResults())
            .similarityThreshold(criteria.getMinSimilarity());
        
        if (criteria.hasFilters()) {
            builder.filterExpression(buildFilterExpression(criteria));
        }
        
        return vectorStore.similaritySearch(builder.build());
    }
    
    private String buildFilterExpression(SearchCriteria criteria) {
        List<String> conditions = new ArrayList<>();
        
        if (criteria.getCategory() != null) {
            conditions.add("category == '" + criteria.getCategory() + "'");
        }
        if (criteria.getAfterDate() != null) {
            conditions.add("date > '" + criteria.getAfterDate() + "'");
        }
        if (criteria.getAuthor() != null) {
            conditions.add("author == '" + criteria.getAuthor() + "'");
        }
        
        return String.join(" && ", conditions);
    }
}
```

## Complete Knowledge Base

```java
@RestController
@RequestMapping("/api/knowledge-base")
public class KnowledgeBaseController {
    private final VectorStore vectorStore;
    private final ChatClient chatClient;
    
    public KnowledgeBaseController(ChatModel chatModel, VectorStore vectorStore) {
        this.vectorStore = vectorStore;
        
        QuestionAnswerAdvisor qaAdvisor = QuestionAnswerAdvisor.builder(vectorStore)
            .searchRequest(SearchRequest.builder()
                .topK(5)
                .similarityThreshold(0.7)
                .build())
            .build();
        
        this.chatClient = ChatClient.builder(chatModel)
            .defaultSystem("Answer questions based on the provided context. If the context doesn't contain relevant information, say so.")
            .defaultAdvisors(qaAdvisor)
            .build();
    }
    
    @PostMapping("/upload")
    public UploadResult uploadDocument(@RequestParam("file") MultipartFile file) throws IOException {
        Path tempFile = Files.createTempFile("upload-", file.getOriginalFilename());
        file.transferTo(tempFile.toFile());
        
        try {
            DocumentReader reader = new ParagraphPdfDocumentReader(new FileSystemResource(tempFile));
            List<Document> documents = reader.read();
            
            documents.forEach(doc -> {
                doc.getMetadata().put("filename", file.getOriginalFilename());
                doc.getMetadata().put("uploaded_at", Instant.now().toString());
            });
            
            // Chunk large documents
            TextSplitter splitter = TokenTextSplitter.builder()
                .chunkSize(800)
                .chunkOverlap(100)
                .build();
            List<Document> chunks = splitter.split(documents);
            
            vectorStore.add(chunks);
            
            return new UploadResult(file.getOriginalFilename(), chunks.size());
        } finally {
            Files.deleteIfExists(tempFile);
        }
    }
    
    @GetMapping("/search")
    public List<SearchResult> search(
            @RequestParam String query,
            @RequestParam(defaultValue = "10") int limit) {
        return vectorStore.similaritySearch(
            SearchRequest.builder().query(query).topK(limit).build()
        ).stream()
            .map(doc -> new SearchResult(
                doc.getText().substring(0, Math.min(200, doc.getText().length())),
                doc.getMetadata()
            ))
            .toList();
    }
    
    @PostMapping("/ask")
    public AnswerResponse ask(@RequestBody QuestionRequest request) {
        ChatResponse response = chatClient.prompt()
            .user(request.question())
            .call()
            .chatResponse();
        
        return new AnswerResponse(
            response.getResult().getOutput().getText(),
            (String) response.getResult().getMetadata()
                .get(QuestionAnswerAdvisor.DOCUMENT_CONTEXT)
        );
    }
    
    @DeleteMapping("/documents")
    public void deleteDocuments(@RequestParam String filename) {
        vectorStore.delete("filename == '" + filename + "'");
    }
}

record UploadResult(String filename, int chunks) {}
record SearchResult(String preview, Map<String, Object> metadata) {}
record QuestionRequest(String question) {}
record AnswerResponse(String answer, String context) {}
```

## Best Practices

### Document Processing
- Use appropriate chunk sizes (500-1000 tokens typically)
- Include overlap to maintain context (10-20% of chunk size)
- Preserve document metadata for filtering
- Pre-process documents to remove noise

### Retrieval
- Start with similarity threshold of 0.7-0.8
- Retrieve 3-5 documents for most use cases
- Use query transformations for complex queries
- Implement hybrid search for better results

### Performance
- Batch document ingestion
- Use appropriate vector store indexes (HNSW)
- Cache embeddings when possible
- Monitor retrieval latency

### Quality
- Evaluate retrieval recall and precision
- Test with diverse query types
- Monitor answer quality over time
- Implement feedback loops
