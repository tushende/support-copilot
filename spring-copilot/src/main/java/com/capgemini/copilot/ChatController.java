package com.capgemini.copilot;

import org.springframework.ai.chat.client.ChatClient;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.io.Resource;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

/**
 * Lab 4: chat endpoint and a prompt template.
 *   GET /chat?message=...                 plain chat
 *   GET /reply?message=...&tone=warm      reply written from the template prompts/reply.st
 */
@RestController
public class ChatController {

    private final ChatClient chat;

    @Value("classpath:/prompts/reply.st")
    private Resource replyTemplate;

    // Spring AI builds a ChatClient.Builder for Gemini from application.properties; we add a default system prompt.
    public ChatController(ChatClient.Builder builder) {
        this.chat = builder
                .defaultSystem("You are the helpful support assistant of an Indian e-commerce company. Answer briefly.")
                .build();
    }

    @GetMapping("/chat")
    public String chat(@RequestParam String message) {
        return chat.prompt()
                .user(message)
                .call()
                .content();
    }

    @GetMapping("/reply")
    public String reply(@RequestParam String message, @RequestParam(defaultValue = "polite and warm") String tone) {
        return chat.prompt()
                .user(u -> u.text(replyTemplate)      // the template file
                        .param("message", message)    // fills {message}
                        .param("tone", tone))         // fills {tone}
                .call()
                .content();
    }
}
