document.addEventListener("DOMContentLoaded", () => {
  const chatMessages = document.getElementById("chat-messages");
  const chatForm = document.getElementById("chat-form");
  const userInput = document.getElementById("user-input");
  const typingIndicator = document.getElementById("typing-indicator");
  const escalationBanner = document.getElementById("escalation-banner");
  const escalationReasonText = document.getElementById("escalation-reason-text");
  const presetBtns = document.querySelectorAll(".preset-btn");

  const sessionId = "session-" + Math.floor(Math.random() * 10000);
  const sessionDisplay = document.getElementById("session-display");
  if (sessionDisplay) {
    sessionDisplay.textContent = `Session: ${sessionId}`;
  }

  // Question Library Modal elements
  const openLibHeaderBtn = document.getElementById("open-question-lib-btn");
  const openLibInputBtn = document.getElementById("input-lib-btn");
  const closeModalBtn = document.getElementById("close-modal-btn");
  const questionLibModal = document.getElementById("question-lib-modal");
  const modalSearch = document.getElementById("modal-search");
  const modalCategoriesContainer = document.getElementById("modal-categories-container");

  // Question Categories Data
  const QUESTION_DATA = [
    {
      id: "billing",
      title: "Billing & Payments",
      icon: "💳",
      questions: [
        "Why was I charged twice this month?",
        "I was charged twice. Can I get a refund?",
        "Why is my bill higher than expected?",
        "Can I get a refund for a billing error?",
        "How do I update my credit card?",
        "How do I change my payment method?",
        "When will my subscription renew?",
        "When does my current subscription expire?",
        "I was charged after cancelling my subscription. Why?",
        "Why did my payment fail?",
        "My payment was declined. What should I do?",
        "Can I change my billing date?",
        "Do you accept debit cards?",
        "Can I get an invoice?",
        "Where can I see my billing history?",
        "I filed a chargeback with my bank. What happens now?"
      ]
    },
    {
      id: "account",
      title: "Account Management",
      icon: "👤",
      questions: [
        "I forgot my password. What should I do?",
        "I didn't receive the password reset email.",
        "How do I change my password?",
        "How do I change my email address?",
        "How do I update my account information?",
        "I'm locked out of my account.",
        "I lost my phone with my 2FA app.",
        "How do I disable two-factor authentication?",
        "Can you delete my account?",
        "How do I deactivate my account?",
        "Can I merge two accounts?",
        "How do I create an account?",
        "Can I change my username?",
        "I can't log into my account."
      ]
    },
    {
      id: "shipping",
      title: "Shipping & Delivery",
      icon: "📦",
      questions: [
        "Where is my package?",
        "Can I track my order?",
        "My tracking says delivered, but I didn't receive it.",
        "My package is late. What should I do?",
        "How long does shipping take?",
        "How long does international shipping take?",
        "Can I change my shipping address?",
        "Can I change my address after placing an order?",
        "My item arrived damaged. What should I do?",
        "My package arrived incomplete.",
        "Can I change my delivery date?",
        "What shipping options do you offer?",
        "Do you ship internationally?",
        "My tracking information hasn't updated.",
        "My package was returned to the sender."
      ]
    },
    {
      id: "returns",
      title: "Returns & Refunds",
      icon: "🔄",
      questions: [
        "What's your return policy?",
        "How do I return an item?",
        "Can I exchange an item for another size?",
        "Can I return a final-sale item?",
        "It's been 35 days. Can I still return it?",
        "When will I receive my refund?",
        "Why haven't I received my refund?",
        "Can I return a damaged item?",
        "Can I return an item without the original packaging?",
        "Do I have to pay for return shipping?",
        "Can I exchange my order?",
        "My return was rejected. Why?",
        "How do I check my return status?"
      ]
    },
    {
      id: "technical",
      title: "Technical Support",
      icon: "🛠️",
      questions: [
        "The app won't load.",
        "I'm seeing a white screen.",
        "The website isn't working.",
        "My data isn't syncing.",
        "My data isn't syncing across devices.",
        "I'm getting a 429 error.",
        "What does error 429 mean?",
        "I'm getting an error when I log in.",
        "The app keeps crashing.",
        "The website is very slow.",
        "Some of my data is missing.",
        "My account isn't updating.",
        "I can't upload my file.",
        "The feature isn't working.",
        "How do I fix the app?",
        "Do I need to update the application?"
      ]
    },
    {
      id: "security",
      title: "Security / Urgent",
      icon: "🔐",
      questions: [
        "I think someone logged into my account.",
        "I don't recognize this activity.",
        "My account may be compromised.",
        "I think someone hacked my account.",
        "Someone changed my password.",
        "I received a login notification that wasn't me.",
        "I don't recognize a transaction.",
        "What should I do if my account is compromised?",
        "I lost access to my account.",
        "I think someone has access to my account."
      ]
    },
    {
      id: "escalation",
      title: "Human Support / Escalation",
      icon: "🧑💼",
      questions: [
        "Can I talk to a real person?",
        "I want to speak to an agent.",
        "Connect me with customer support.",
        "I need a human representative.",
        "Can someone from your team contact me?",
        "I don't want to talk to a bot.",
        "This issue hasn't been resolved.",
        "I've already contacted support three times.",
        "Nobody has responded to my previous request.",
        "This is ridiculous. I need someone to help me."
      ]
    },
    {
      id: "general",
      title: "General / Help",
      icon: "❓",
      questions: [
        "What can you help me with?",
        "I need help.",
        "Can you help me?",
        "I have a problem.",
        "I don't know what to do.",
        "How can you help me?"
      ]
    }
  ];

  // Render Questions in Modal
  function renderModalCategories(filter = "") {
    modalCategoriesContainer.innerHTML = "";
    const term = filter.toLowerCase().trim();

    QUESTION_DATA.forEach(cat => {
      const matches = cat.questions.filter(q => q.toLowerCase().includes(term) || cat.title.toLowerCase().includes(term));
      if (matches.length === 0) return;

      const block = document.createElement("div");
      block.className = "category-block";

      const headerBtn = document.createElement("button");
      headerBtn.className = "category-header-btn";
      headerBtn.innerHTML = `
        <span>${cat.icon} ${cat.title} (${matches.length})</span>
        <span class="chevron">${term ? "▼" : "▶"}</span>
      `;

      const listDiv = document.createElement("div");
      listDiv.className = "category-questions-list";
      if (!term && cat.id !== "billing" && cat.id !== "shipping") {
        listDiv.classList.add("hidden");
      } else {
        headerBtn.querySelector(".chevron").textContent = "▼";
      }

      headerBtn.addEventListener("click", () => {
        const isHidden = listDiv.classList.toggle("hidden");
        headerBtn.querySelector(".chevron").textContent = isHidden ? "▶" : "▼";
      });

      matches.forEach(q => {
        const qBtn = document.createElement("button");
        qBtn.className = "q-item-btn";
        qBtn.innerHTML = `<span>• ${escapeHTML(q)}</span><span>Ask →</span>`;
        qBtn.addEventListener("click", () => {
          selectQuestion(q);
        });
        listDiv.appendChild(qBtn);
      });

      block.appendChild(headerBtn);
      block.appendChild(listDiv);
      modalCategoriesContainer.appendChild(block);
    });

    if (modalCategoriesContainer.children.length === 0) {
      modalCategoriesContainer.innerHTML = `<div style="text-align:center; padding: 20px; color: var(--text-muted);">No matching questions found. Try another keyword.</div>`;
    }
  }

  function selectQuestion(qText) {
    userInput.value = qText;
    closeModal();
    chatForm.dispatchEvent(new Event("submit"));
  }

  function openModal() {
    renderModalCategories(modalSearch ? modalSearch.value : "");
    questionLibModal.classList.remove("hidden");
  }

  function closeModal() {
    questionLibModal.classList.add("hidden");
  }

  if (openLibHeaderBtn) openLibHeaderBtn.addEventListener("click", openModal);
  if (openLibInputBtn) openLibInputBtn.addEventListener("click", openModal);
  if (closeModalBtn) closeModalBtn.addEventListener("click", closeModal);
  if (modalSearch) {
    modalSearch.addEventListener("input", (e) => renderModalCategories(e.target.value));
  }

  // Click outside to close modal
  questionLibModal.addEventListener("click", (e) => {
    if (e.target === questionLibModal) closeModal();
  });

  // ESC key to close modal
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && !questionLibModal.classList.contains("hidden")) {
      closeModal();
    }
  });

  // Preset Buttons Click Event
  presetBtns.forEach(btn => {
    btn.addEventListener("click", () => {
      const query = btn.getAttribute("data-query");
      selectQuestion(query);
    });
  });

  // Form Submit Event
  chatForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const queryText = userInput.value.trim();
    if (!queryText) return;

    // Render User Message
    appendUserMessage(queryText);
    userInput.value = "";
    escalationBanner.classList.add("hidden");

    // Show Typing Indicator
    typingIndicator.classList.remove("hidden");
    scrollToBottom();

    try {
      const response = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: queryText,
          session_id: sessionId
        })
      });

      typingIndicator.classList.add("hidden");

      if (!response.ok) {
        appendAgentMessage("Error connecting to server. Please try again.", "GENERAL_LLM", 0.0);
        return;
      }

      const data = await response.json();
      appendAgentMessage(data.response, data.source_used, data.confidence_score);

      // Check Human Escalation Flag
      if (data.escalate) {
        escalationReasonText.textContent = data.escalation_reason || "Customer inquiry escalated to human specialist team.";
        escalationBanner.classList.remove("hidden");
      }

    } catch (err) {
      console.error("Fetch Error:", err);
      typingIndicator.classList.add("hidden");
      appendAgentMessage("Network error. Please make sure the backend server is running.", "GENERAL_LLM", 0.0);
    }
  });

  function appendUserMessage(text) {
    const msgDiv = document.createElement("div");
    msgDiv.className = "message user-message";
    msgDiv.innerHTML = `
      <div class="avatar">👤</div>
      <div class="message-bubble">${escapeHTML(text)}</div>
    `;
    chatMessages.appendChild(msgDiv);
    scrollToBottom();
  }

  function appendAgentMessage(text, sourceType, confidence) {
    const msgDiv = document.createElement("div");
    msgDiv.className = "message agent-message";

    let badgeClass = "source-llm";
    let badgeLabel = "🤖 General LLM Knowledge";

    if (sourceType === "RAG") {
      badgeClass = "source-rag";
      badgeLabel = `📚 RAG Policy Doc (Confidence: ${(confidence * 100).toFixed(0)}%)`;
    } else if (sourceType === "LIVE_API") {
      badgeClass = "source-api";
      badgeLabel = "⚡ Live Backend API";
    }

    msgDiv.innerHTML = `
      <div class="avatar">🤖</div>
      <div class="message-bubble">
        <div class="source-meta-tag ${badgeClass}">${badgeLabel}</div>
        <div>${escapeHTML(text)}</div>
      </div>
    `;
    chatMessages.appendChild(msgDiv);
    scrollToBottom();
  }

  function scrollToBottom() {
    chatMessages.scrollTop = chatMessages.scrollHeight;
  }

  function escapeHTML(str) {
    return str.replace(/[&<>'"]/g, 
      tag => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', "'": '&#39;', '"': '&quot;' }[tag] || tag)
    );
  }
});
