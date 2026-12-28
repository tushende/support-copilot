package com.capgemini.copilot;

import java.util.ArrayList;
import java.util.List;

/** The same chunking rule as src/copilot/chunking.py in Python, so both sides search the same pieces. */
public final class Chunker {

    private Chunker() {}

    public static List<String> chunk(String text, int maxChars, int overlap) {
        List<String> chunks = new ArrayList<>();
        StringBuilder cur = new StringBuilder();
        for (String raw : text.split("\\n\\s*\\n|\\n(?=#)")) {
            String p = raw.strip();
            if (p.isEmpty()) continue;
            if (p.length() > maxChars) {                         // one huge paragraph: overlapping windows
                if (!cur.isEmpty()) { chunks.add(cur.toString()); cur.setLength(0); }
                for (int i = 0; i < p.length(); i += maxChars - overlap) {
                    chunks.add(p.substring(i, Math.min(p.length(), i + maxChars)));
                }
            } else if (cur.length() + p.length() + 2 <= maxChars) { // small paragraphs are joined
                if (!cur.isEmpty()) cur.append("\n\n");
                cur.append(p);
            } else {
                chunks.add(cur.toString());
                cur.setLength(0);
                cur.append(p);
            }
        }
        if (!cur.isEmpty()) chunks.add(cur.toString());
        return chunks;
    }
}
