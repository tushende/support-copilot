package com.capgemini.copilot;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

import org.springframework.ai.chat.client.ChatClient;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

/**
 * Practice (Day 7): run a prompt from our Day 3-4 prompt library in Spring AI, so it can be compared with Python.
 *   GET /library/faq_answer_v1?input=...
 * It reads ../prompts/library/<name>.md, takes the "## Prompt text" section and puts the input where {input} is.
 */
@RestController
public class LibraryController {

    public record LibraryResult(String prompt, String input, String output) {}

    private static final Pattern PROMPT_TEXT = Pattern.compile("(?ms)^## Prompt text\\s*\\n(.+?)(?=^## |\\z)");

    private final ChatClient chat;
    private final Path libraryDir;

    public LibraryController(ChatClient.Builder builder, @Value("${copilot.library-dir}") String libraryDir) {
        this.chat = builder.build();
        this.libraryDir = Path.of(libraryDir).toAbsolutePath().normalize();
    }

    @GetMapping("/library/{name}")
    public LibraryResult run(@PathVariable String name, @RequestParam String input) throws IOException {
        if (!name.matches("[a-z0-9_]+")) {                       // only simple names: no ../ tricks
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Prompt name may only contain a-z, 0-9 and _");
        }
        Path file = libraryDir.resolve(name + ".md");
        if (!Files.exists(file)) {
            throw new ResponseStatusException(HttpStatus.NOT_FOUND, "No prompt " + file);
        }
        Matcher m = PROMPT_TEXT.matcher(Files.readString(file));
        if (!m.find() || !m.group(1).contains("{input}")) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "The file needs a ## Prompt text section with {input}");
        }
        String prompt = m.group(1).strip().replace("{input}", input);
        String output = chat.prompt().user(prompt).call().content();   // no template params: the text is sent as it is
        return new LibraryResult(name, input, output);
    }
}
