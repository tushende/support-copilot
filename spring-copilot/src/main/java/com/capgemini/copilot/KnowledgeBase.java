package com.capgemini.copilot;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.stream.Stream;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.ai.document.Document;
import org.springframework.ai.embedding.EmbeddingModel;
import org.springframework.ai.vectorstore.SimpleVectorStore;
import org.springframework.ai.vectorstore.VectorStore;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.ApplicationArguments;
import org.springframework.boot.ApplicationRunner;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/**
 * Lab 5: the vector store. At start-up it reads ../data/kb (the same 12 documents as Day 5),
 * cuts them into chunks, and stores them in Spring AI's in-memory SimpleVectorStore.
 * Spring AI calls Gemini embeddings for every chunk when we add them.
 */
@Configuration
public class KnowledgeBase {

    private static final Logger log = LoggerFactory.getLogger(KnowledgeBase.class);
    private static final Map<String, String> KNOWN = Map.of("refund_policy", "billing", "shipping", "shipping",
            "password_reset", "account", "data_privacy", "account", "sla", "support", "escalation", "support");

    @Bean
    public VectorStore vectorStore(EmbeddingModel embeddingModel) {
        return SimpleVectorStore.builder(embeddingModel).build();   // in memory: rebuilt at every start
    }

    @Bean
    public ApplicationRunner loadDocuments(VectorStore store, @Value("${copilot.kb-dir}") String kbDir) {
        return (ApplicationArguments args) -> {
            List<Document> docs = new ArrayList<>();
            Path dir = Path.of(kbDir).toAbsolutePath().normalize();
            try (Stream<Path> files = Files.list(dir)) {
                for (Path f : files.filter(p -> p.toString().endsWith(".md")).sorted().toList()) {
                    String text = Files.readString(f);
                    String name = f.getFileName().toString();
                    String stem = name.replace(".md", "");
                    Matcher m = Pattern.compile("(?im)^Category:\\s*(\\S+)").matcher(text);
                    String category = m.find() ? m.group(1).toLowerCase() : KNOWN.getOrDefault(stem, "general");
                    List<String> chunks = Chunker.chunk(text, 600, 100);
                    for (int i = 0; i < chunks.size(); i++) {
                        docs.add(new Document(chunks.get(i), Map.of("source", name, "category", category, "chunk", i)));
                    }
                }
            } catch (IOException e) {
                throw new IllegalStateException("Cannot read documents in " + dir + " - run from the spring-copilot folder", e);
            }
            store.add(docs);   // Spring AI embeds every chunk with Gemini here
            log.info("Knowledge base ready: {} chunks from {}", docs.size(), dir);
        };
    }
}
