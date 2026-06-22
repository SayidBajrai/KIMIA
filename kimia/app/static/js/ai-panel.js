/**
 * KIMIA AI Panel — streaming copilot with chat history.
 */
(function () {
  "use strict";

  var messagesEl = document.getElementById("ai-messages");
  var inputEl = document.getElementById("ai-input");
  var sendBtn = document.getElementById("ai-send");
  var chatSelect = document.getElementById("ai-chat-select");
  var thinkingWrap = document.getElementById("ai-thinking-wrap");
  var thinkingEl = document.getElementById("ai-thinking");
  var contextChip = document.getElementById("ai-context-chip");
  var attachBtn = document.getElementById("ai-attach-context");
  var autoRunEl = document.getElementById("ai-auto-run");
  var newChatBtn = document.getElementById("ai-new-chat");

  if (!messagesEl || !inputEl) return;

  var activeChatId = null;
  var messages = [];
  var attachedContext = null;
  var streaming = false;

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
  }

  function simpleMarkdown(text) {
    return escapeHtml(text)
      .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
      .replace(/`([^`]+)`/g, '<code class="font-mono text-2xs px-1 rounded" style="background:var(--ide-hover)">$1</code>')
      .replace(/\n/g, "<br>");
  }

  function renderMessages() {
    messagesEl.innerHTML = "";
    if (!messages.length) {
      messagesEl.innerHTML =
        '<div class="text-xs leading-relaxed" style="color: var(--ide-muted)">' +
        "<p>Ask about proteins, molecules, or experiments. I can read your workspace context when attached.</p></div>";
      return;
    }
    messages.forEach(function (msg) {
      var wrap = document.createElement("div");
      wrap.className = "flex flex-col gap-1 " + (msg.role === "user" ? "items-end" : "items-start");
      var bubble = document.createElement("div");
      bubble.className = "ide-chat-bubble max-w-[95%] " + (msg.role === "user" ? "user" : "");
      bubble.innerHTML = simpleMarkdown(msg.content || "");
      wrap.appendChild(bubble);
      messagesEl.appendChild(wrap);
    });
    messagesEl.scrollTop = messagesEl.scrollHeight;
  }

  async function loadChats() {
    try {
      var resp = await fetch("/ai/api/chats");
      var data = await resp.json();
      if (!chatSelect) return;
      chatSelect.innerHTML = "";
      (data.chats || []).forEach(function (c) {
        var opt = document.createElement("option");
        opt.value = c.id;
        opt.textContent = c.title || "Chat";
        chatSelect.appendChild(opt);
      });
      activeChatId = data.active_id;
      if (activeChatId) {
        chatSelect.value = activeChatId;
        await loadChat(activeChatId);
      }
    } catch (e) {
      console.warn("[AI panel] chat list failed", e);
    }
  }

  async function loadChat(id) {
    try {
      var resp = await fetch("/ai/api/chats/" + id);
      var data = await resp.json();
      activeChatId = id;
      messages = (data.messages || []).filter(function (m) {
        return m.role === "user" || m.role === "assistant";
      });
      renderMessages();
    } catch (e) {
      console.warn("[AI panel] load chat failed", e);
    }
  }

  async function persistChat() {
    if (!activeChatId) return;
    try {
      await fetch("/ai/api/chats/" + activeChatId, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ messages: messages, active: true }),
      });
    } catch (e) {
      console.warn("[AI panel] persist failed", e);
    }
  }

  async function createChat() {
    var resp = await fetch("/ai/api/chats", { method: "POST", headers: { "Content-Type": "application/json" }, body: "{}" });
    var chat = await resp.json();
    activeChatId = chat.id;
    messages = [];
    renderMessages();
    await loadChats();
  }

  function setStreaming(on) {
    streaming = on;
    sendBtn.disabled = on;
  }

  async function sendMessage() {
    var text = inputEl.value.trim();
    if (!text || streaming) return;

    if (!activeChatId) await createChat();

    var userContent = text;
    if (attachedContext) {
      userContent += "\n\n[Context: " + attachedContext.title + " @ " + attachedContext.path + "]";
    }

    messages.push({ role: "user", content: text });
    renderMessages();
    inputEl.value = "";
    setStreaming(true);

    var assistantIdx = messages.length;
    messages.push({ role: "assistant", content: "" });
    renderMessages();

    var thinkingText = "";
    if (thinkingEl) thinkingEl.textContent = "";
    if (thinkingWrap) thinkingWrap.classList.add("hidden");

    try {
      var payload = {
        messages: messages.slice(0, -1).map(function (m) {
          return { role: m.role, content: m.content };
        }),
        auto_approve: autoRunEl && autoRunEl.checked,
      };

      var resp = await fetch("/ai/api/stream", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      var reader = resp.body.getReader();
      var decoder = new TextDecoder();
      var buffer = "";

      while (true) {
        var chunk = await reader.read();
        if (chunk.done) break;
        buffer += decoder.decode(chunk.value, { stream: true });
        var parts = buffer.split("\n\n");
        buffer = parts.pop() || "";
        parts.forEach(function (part) {
          if (!part.startsWith("data: ")) return;
          try {
            var ev = JSON.parse(part.slice(6));
            if (ev.type === "thinking" && ev.delta) {
              thinkingText += ev.delta;
              if (thinkingWrap) thinkingWrap.classList.remove("hidden");
              if (thinkingEl) thinkingEl.textContent = thinkingText;
            }
            if (ev.type === "content" && ev.delta) {
              messages[assistantIdx].content += ev.delta;
              renderMessages();
            }
            if (ev.type === "error") {
              messages[assistantIdx].content += "\nError: " + (ev.message || "unknown");
              renderMessages();
            }
          } catch (err) {
            /* ignore partial SSE */
          }
        });
      }
      await persistChat();
    } catch (err) {
      messages[assistantIdx].content = "Network error: " + err.message;
      renderMessages();
    } finally {
      setStreaming(false);
      inputEl.focus();
    }
  }

  if (sendBtn) sendBtn.addEventListener("click", sendMessage);
  inputEl.addEventListener("keydown", function (e) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  });

  if (chatSelect) {
    chatSelect.addEventListener("change", function () {
      loadChat(chatSelect.value);
    });
  }

  if (newChatBtn) newChatBtn.addEventListener("click", createChat);

  if (attachBtn) {
    attachBtn.addEventListener("click", function () {
      if (window.KimiaIDE) {
        attachedContext = window.KimiaIDE.getContext();
        if (contextChip) {
          contextChip.textContent = attachedContext.title + " · " + attachedContext.path;
          contextChip.classList.remove("hidden");
        }
      }
    });
  }

  document.addEventListener("DOMContentLoaded", loadChats);
})();
