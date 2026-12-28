package com.capgemini.copilot;

import java.util.List;

import org.springframework.ai.chat.client.ChatClient;
import org.springframework.ai.vectorstore.VectorStore;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

/**
 * Lab 2 (Day 8): tool calling with Spring AI.
 *   GET /agent?question=Where is my order ORD-1002?
 * Returns the answer and the list of tools the model used.
 */
@RestController
public class AgentController {

    public record AgentResponse(String question, String answer, List<String> toolCalls) {}

    // The same rules as SYSTEM in src/copilot/agent.py
    private static final String SYSTEM = """
            You are the support agent of an Indian e-commerce company.
            Use the tools to get facts about orders, tickets and policies. Never guess an order or ticket status.
            If an order or ticket is not found, say so and ask the customer to check the id.
            If the customer did not give an id you need, ask for it instead of guessing.
            Do not promise refunds, discounts or dates that the tools did not give you.
            For questions unrelated to our shop, say politely that you can only help with orders, tickets and our policies.
            Answer in at most 80 words, in plain English.""";

    private final ChatClient chat;
    private final CsvStore store;
    private final VectorStore vectorStore;

    public AgentController(ChatClient.Builder builder, CsvStore store, VectorStore vectorStore) {
        this.chat = builder.build();
        this.store = store;
        this.vectorStore = vectorStore;
    }

    @GetMapping("/agent")
    public AgentResponse agent(@RequestParam String question) {
        SupportTools tools = new SupportTools(store, vectorStore);   // fresh per question: its log is only this question's
        String answer = chat.prompt()
                .system(SYSTEM)
                .user(question)
                .tools(tools)          // Spring AI runs the tool loop for us
                .call()
                .content();
        return new AgentResponse(question, answer, tools.calls());
    }
}
