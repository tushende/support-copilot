package com.capgemini.copilot;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

import org.springframework.ai.tool.annotation.Tool;
import org.springframework.ai.tool.annotation.ToolParam;
import org.springframework.ai.vectorstore.VectorStore;

/**
 * Lab 2 (Day 8): the same three tools as src/copilot/tools.py, as @Tool methods.
 * Spring AI reads the method names, descriptions and parameters, sends them to Gemini,
 * runs the method the model asks for, and sends the result back: the loop is done for us.
 * A new SupportTools is made for every request, so 'calls' records the tools used for that one question.
 */
public class SupportTools {

    private final CsvStore store;
    private final VectorStore vectorStore;
    private final List<String> calls = new ArrayList<>();

    public SupportTools(CsvStore store, VectorStore vectorStore) {
        this.store = store;
        this.vectorStore = vectorStore;
    }

    @Tool(description = "Get the live status, item, amount, courier and expected delivery date of one customer order.")
    public Map<String, String> getOrderStatus(@ToolParam(description = "Order id, format ORD-1234") String orderId) {
        calls.add("getOrderStatus(" + orderId + ")");
        Map<String, String> row = store.order(orderId);
        return row != null ? row : Map.of("found", "false", "order_id", orderId, "message", "No order with this id.");
    }

    @Tool(description = "Get the status, priority and latest update of one support ticket.")
    public Map<String, String> getTicketStatus(@ToolParam(description = "Ticket id, format TKT-123") String ticketId) {
        calls.add("getTicketStatus(" + ticketId + ")");
        Map<String, String> row = store.ticket(ticketId);
        return row != null ? row : Map.of("found", "false", "ticket_id", ticketId, "message", "No ticket with this id.");
    }

    @Tool(description = "Search the help-centre policies (refunds, returns, delivery, payments, accounts). Use for policy questions.")
    public List<SearchController.Hit> searchHelpCentre(@ToolParam(description = "A short search query") String query) {
        calls.add("searchHelpCentre(" + query + ")");
        return SearchController.search(vectorStore, query, 2);
    }

    public List<String> calls() { return calls; }
}
