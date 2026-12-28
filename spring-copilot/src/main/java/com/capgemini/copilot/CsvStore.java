package com.capgemini.copilot;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

/** Day 8: the same in-memory orders and tickets as Python, read from ../data/orders.csv and ../data/tickets.csv. */
@Component
public class CsvStore {

    private final Map<String, Map<String, String>> orders;
    private final Map<String, Map<String, String>> tickets;

    public CsvStore(@Value("${copilot.data-dir}") String dataDir) throws IOException {
        Path dir = Path.of(dataDir).toAbsolutePath().normalize();
        this.orders = load(dir.resolve("orders.csv"), "order_id");
        this.tickets = load(dir.resolve("tickets.csv"), "ticket_id");
    }

    /** Simple CSV reader: our files have a header row and no commas inside values. */
    private static Map<String, Map<String, String>> load(Path file, String key) throws IOException {
        List<String> lines = Files.readAllLines(file);
        String[] header = lines.get(0).split(",", -1);
        Map<String, Map<String, String>> rows = new HashMap<>();
        for (String line : lines.subList(1, lines.size())) {
            if (line.isBlank()) continue;
            String[] values = line.split(",", -1);
            Map<String, String> row = new LinkedHashMap<>();
            for (int i = 0; i < header.length; i++) row.put(header[i].strip(), i < values.length ? values[i].strip() : "");
            rows.put(row.get(key).toUpperCase(), row);
        }
        return rows;
    }

    public Map<String, String> order(String id) { return orders.get(id.strip().toUpperCase()); }

    public Map<String, String> ticket(String id) { return tickets.get(id.strip().toUpperCase()); }
}
