# AI Agriculture Chatbot

The chatbot is available at `/chatbot`. Flask sends messages to Groq using the
official Groq Python SDK. The API key remains server-side and is never sent to
the browser.

## Setup

1. Copy `.env.example` to `.env` if the root `.env` file does not exist.
2. Set `GROQ_API_KEY` in `.env` to a key from the Groq console. Keep `.env`
   private and out of version control.
3. The default model is `openai/gpt-oss-120b`, listed in Groq's
   [supported production models](https://console.groq.com/docs/models). Set
   `GROQ_MODEL` only when choosing another currently supported chat model.
4. Install project dependencies and run the Flask application as described in
   the project setup instructions.

The app loads environment variables from the root `.env` file with
`python-dotenv`. Without a configured key, the chat page remains available but
requests return HTTP 503. Groq rate limits return HTTP 429; other provider
failures or unusable responses return HTTP 502. Malformed messages and
unsupported languages return HTTP 400.

## Agriculture and languages

The assistant provides cautious general information about crop disease,
cultivation, fertilizer, irrigation, pest control, organic farming, and crop
protection. Select English or Telugu as the answer language; typed questions
can be in either language. It does not claim that chat text confirms a disease
and does not invent pesticide dosages, mixing instructions, or approvals.

## API and history

- `GET /api/chat/history` returns the current browser session's stored messages.
- `POST /api/chat` accepts JSON with `message` (up to 1,500 characters) and
  `language` (`en` or `te`). It returns the generated `reply` and updated
  `messages`.
- `POST /api/chat/clear` clears that browser session's chat history.

The server stores successful user/assistant exchanges in the configured
SQLite database, keeps history scoped to the signed Flask browser session,
and sends only the latest 12 stored messages as model context. No messages are
stored when generation fails.

## Responsible-use limits

The system prompt treats responses as general agricultural guidance, not a
confirmed diagnosis. Farmers should confirm important decisions with local
agricultural extension experts and follow local product labels and regulations.

The app does not currently have user accounts or automated chat-data retention.
Clear chat history when it is no longer needed; add account isolation and a
retention policy before serving multiple public users.
