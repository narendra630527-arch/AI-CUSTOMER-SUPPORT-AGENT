export interface QuestionCategory {
  id: string;
  title: string;
  icon: string;
  questions: string[];
}

export const QUESTION_LIBRARY_DATA: QuestionCategory[] = [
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

export function getRecommendedQuestions(conversationText: string): string[] {
  const text = conversationText.toLowerCase();

  if (text.includes("bill") || text.includes("charge") || text.includes("pay") || text.includes("card")) {
    return [
      "Why was I charged twice this month?",
      "Can I get a refund for a billing error?",
      "When does my subscription renew?",
      "How do I update my payment method?"
    ];
  }

  if (text.includes("ship") || text.includes("track") || text.includes("package") || text.includes("deliver")) {
    return [
      "Where is my package?",
      "Can I track my order?",
      "My package is late. What should I do?",
      "Can I change my shipping address?"
    ];
  }

  if (text.includes("password") || text.includes("login") || text.includes("2fa") || text.includes("account")) {
    return [
      "I forgot my password. What should I do?",
      "I'm locked out of my account.",
      "How do I change my email address?",
      "I lost my phone with my 2FA app."
    ];
  }

  if (text.includes("app") || text.includes("screen") || text.includes("error") || text.includes("crash") || text.includes("sync")) {
    return [
      "The app won't load.",
      "I'm seeing a white screen.",
      "What does error 429 mean?",
      "My data isn't syncing across devices."
    ];
  }

  // Default recommendations
  return [
    "What's your return policy?",
    "Where is my package?",
    "Why was I charged twice this month?",
    "I forgot my password. What should I do?"
  ];
}
