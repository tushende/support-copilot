package com.capgemini.copilot;

import java.util.Arrays;
import java.util.List;

import org.springframework.ai.document.Document;
import org.springframework.ai.embedding.EmbeddingModel;
import org.springframework.ai.vectorstore.SearchRequest;
import org.springframework.ai.vectorstore.VectorStore;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

/**
 * Lab 5: embeddings and the VectorStore.
 *   GET /embed?text=...          how many numbers, and the first five (compare with Day 5)
 *   GET /similar?query=...&k=3   top-k chunks by meaning
 */
@RestController
public class SearchController {

    public record EmbedInfo(String text, int dimensions, float[] firstFive) {}
    public record Hit(String source, Object chunk, Double score, String text) {}

    private final EmbeddingModel embeddingModel;
    private final VectorStore store;

    public SearchController(EmbeddingModel embeddingModel, VectorStore store) {
        this.embeddingModel = embeddingModel;
        this.store = store;
    }

    @GetMapping("/embed")
    public EmbedInfo embed(@RequestParam String text) {
        float[] v = embeddingModel.embed(text);
        return new EmbedInfo(text, v.length, Arrays.copyOf(v, 5));
    }

    @GetMapping("/similar")
    public List<Hit> similar(@RequestParam String query, @RequestParam(defaultValue = "3") int k) {
        return search(store, query, k);
    }

    static List<Hit> search(VectorStore store, String query, int k) {
        List<Document> docs = store.similaritySearch(SearchRequest.builder().query(query).topK(k).build());
        return docs.stream()
                .map(d -> new Hit(String.valueOf(d.getMetadata().get("source")), d.getMetadata().get("chunk"), d.getScore(), d.getText()))
                .toList();
    }
}
