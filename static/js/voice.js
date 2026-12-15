(() => {
  const panel = document.querySelector("#chat-panel[data-voice-enabled='true']");
  if (!panel) return;

  const form = document.querySelector("#chat-form");
  const input = document.querySelector("#question");
  const sendButton = document.querySelector("#send-question");
  const microphoneButton = document.querySelector("#start-voice");
  const inputLanguage = document.querySelector("#voice-input-language");
  const outputLanguage = document.querySelector("#voice-output-language");
  const status = document.querySelector("#voice-status");
  const translation = document.querySelector("#voice-translation");
  const messages = document.querySelector("#chat-messages");
  const interfaceLanguage = document.querySelector("#language-select");

  const text = {
    en: {
      listening: "Listening… speak now.",
      recognized: "Speech recognized. Preparing your question…",
      sending: "Translating your question and preparing the answer…",
      unsupportedRecognition: "Voice input is not supported in this browser. You can type your question.",
      insecure: "Microphone access requires HTTPS or localhost. You can type your question.",
      micNotAllowed: "Microphone permission was denied. Allow microphone access in browser settings.",
      micUnavailable: "No microphone was found or it is already in use.",
      noSpeech: "No speech was detected. Try again or type your question.",
      network: "Speech recognition could not connect. Check your connection and try again.",
      unsupportedSpeechLanguage: "Speech recognition does not support this language in this browser.",
      micError: "Microphone error. Check browser permission and try again.",
      speechAborted: "Voice input was stopped.",
      ttsUnsupported: "Spoken playback is not supported in this browser.",
      voiceMissing: "No suitable speech voice is available. Install or enable an English or Telugu voice in your device settings.",
      speaking: "Speaking answer…",
      speechDone: "Finished speaking.",
      speechError: "Could not play this answer. Check that your browser has a voice for the selected language.",
      translatedEnglish: "English translation: ",
      translatedTelugu: "Telugu translation: ",
      translationError: "Could not translate the question or answer. Please try again.",
      chatError: "Could not get an assistant response. Please try again.",
      notConfigured: "GROQ_API_KEY was not loaded. Verify it in the project-root .env file, then restart Flask.",
      invalidApiKey: "Groq rejected the configured API key. Check GROQ_API_KEY in the root .env file and restart Flask.",
      providerError: "The assistant service is temporarily unavailable. Please try again.",
      rateLimited: "The assistant is busy. Please wait a moment and try again.",
      tooLong: "Keep your question under 1,500 characters.",
      listeningButton: "Stop listening",
      speakButton: "Speak your question",
      requestFailed: "The voice request failed. Please try again."
    },
    te: {
      listening: "వింటున్నాం… ఇప్పుడు మాట్లాడండి.",
      recognized: "మాట గుర్తించబడింది. మీ ప్రశ్నను సిద్ధం చేస్తున్నాం…",
      sending: "ప్రశ్నను అనువదించి సమాధానాన్ని సిద్ధం చేస్తున్నాం…",
      unsupportedRecognition: "ఈ బ్రౌజర్‌లో వాయిస్ ఇన్‌పుట్ లేదు. మీ ప్రశ్నను టైప్ చేయవచ్చు.",
      insecure: "మైక్రోఫోన్ కోసం HTTPS లేదా localhost అవసరం. మీ ప్రశ్నను టైప్ చేయవచ్చు.",
      micNotAllowed: "మైక్రోఫోన్ అనుమతి నిరాకరించబడింది. బ్రౌజర్ సెట్టింగ్‌లలో అనుమతించండి.",
      micUnavailable: "మైక్రోఫోన్ కనబడలేదు లేదా ప్రస్తుతం ఉపయోగంలో ఉంది.",
      noSpeech: "మాట గుర్తించబడలేదు. మళ్లీ ప్రయత్నించండి లేదా ప్రశ్నను టైప్ చేయండి.",
      network: "మాట గుర్తింపు సేవను చేరుకోలేకపోయాం. కనెక్షన్‌ను తనిఖీ చేసి మళ్లీ ప్రయత్నించండి.",
      unsupportedSpeechLanguage: "ఈ బ్రౌజర్‌లో ఈ భాషకు మాట గుర్తింపు లేదు.",
      micError: "మైక్రోఫోన్ సమస్య. అనుమతిని తనిఖీ చేసి మళ్లీ ప్రయత్నించండి.",
      speechAborted: "వాయిస్ ఇన్‌పుట్ ఆపబడింది.",
      ttsUnsupported: "ఈ బ్రౌజర్‌లో సమాధానాన్ని వినే సదుపాయం లేదు.",
      voiceMissing: "తగిన మాట స్వరం లేదు. పరికర సెట్టింగ్‌లలో తెలుగు లేదా ఇంగ్లీష్ స్వరాన్ని ప్రారంభించండి.",
      speaking: "సమాధానాన్ని చదువుతోంది…",
      speechDone: "చదవడం పూర్తయింది.",
      speechError: "సమాధానాన్ని వినిపించలేకపోయాం. బ్రౌజర్‌లో ఈ భాష స్వరం ఉందో చూడండి.",
      translatedEnglish: "ఇంగ్లీష్ అనువాదం: ",
      translatedTelugu: "తెలుగు అనువాదం: ",
      translationError: "ప్రశ్న లేదా సమాధానాన్ని అనువదించలేకపోయాం. మళ్లీ ప్రయత్నించండి.",
      chatError: "సహాయకుడి నుంచి సమాధానం రాలేదు. మళ్లీ ప్రయత్నించండి.",
      notConfigured: "GROQ_API_KEY లోడ్ కాలేదు. ప్రాజెక్ట్ root .env ఫైల్‌లో తనిఖీ చేసి Flask ను మళ్లీ ప్రారంభించండి.",
      invalidApiKey: "Groq API కీని తిరస్కరించింది. root .env లో GROQ_API_KEY సరిచూసి Flask ను మళ్లీ ప్రారంభించండి.",
      providerError: "సహాయక సేవ తాత్కాలికంగా అందుబాటులో లేదు. మళ్లీ ప్రయత్నించండి.",
      rateLimited: "సహాయకుడు ప్రస్తుతం బిజీగా ఉంది. కొద్దిసేపు వేచి మళ్లీ ప్రయత్నించండి.",
      tooLong: "మీ ప్రశ్నను 1,500 అక్షరాల్లోపు ఉంచండి.",
      listeningButton: "వినడం ఆపండి",
      speakButton: "మీ ప్రశ్నను మాట్లాడండి",
      requestFailed: "వాయిస్ అభ్యర్థన విఫలమైంది. మళ్లీ ప్రయత్నించండి."
    }
  };

  const language = () => interfaceLanguage?.value === "te" ? "te" : "en";
  const localized = (key) => text[language()][key];
  if (interfaceLanguage && (interfaceLanguage.value === "en" || interfaceLanguage.value === "te")) {
    inputLanguage.value = interfaceLanguage.value;
    outputLanguage.value = interfaceLanguage.value;
  }

  const showStatus = (message, state = "info") => {
    status.textContent = message;
    status.dataset.state = state;
  };

  const showVoiceError = (error) => {
    const code = error?.code;
    const messages = {
      "not-allowed": "micNotAllowed",
      "service-not-allowed": "micNotAllowed",
      "audio-capture": "micUnavailable",
      "no-speech": "noSpeech",
      network: "network",
      "language-not-supported": "unsupportedSpeechLanguage",
      aborted: "speechAborted"
    };
    showStatus(localized(messages[code] || "micError"), "error");
  };

  const displayTranslation = (translatedText, targetLanguage) => {
    const label = targetLanguage === "te" ? localized("translatedTelugu") : localized("translatedEnglish");
    translation.textContent = `${label}${translatedText}`;
    translation.hidden = false;
  };

  let recognition = null;
  let isListening = false;
  let shouldSubmitRecognition = false;
  let recognitionFailed = false;
  let isSending = false;

  const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!Recognition) {
    microphoneButton.disabled = true;
    showStatus(localized("unsupportedRecognition"));
  } else if (!window.isSecureContext && location.hostname !== "localhost" && location.hostname !== "127.0.0.1") {
    microphoneButton.disabled = true;
    showStatus(localized("insecure"));
  }

  if (Recognition && !microphoneButton.disabled) {
    recognition = new Recognition();
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;
    recognition.onstart = () => {
      isListening = true;
      shouldSubmitRecognition = false;
      recognitionFailed = false;
      microphoneButton.setAttribute("aria-pressed", "true");
      microphoneButton.querySelector("[data-i18n='microphone']").textContent = localized("listeningButton");
      microphoneButton.setAttribute("aria-label", localized("listeningButton"));
      showStatus(localized("listening"));
    };
    recognition.onresult = (event) => {
      const transcript = Array.from(event.results)
        .filter((result) => result.isFinal)
        .map((result) => result[0]?.transcript || "")
        .join(" ")
        .trim();
      if (!transcript) return;
      input.value = transcript.slice(0, 1500);
      shouldSubmitRecognition = true;
      showStatus(localized("recognized"));
    };
    recognition.onerror = (event) => {
      recognitionFailed = true;
      shouldSubmitRecognition = false;
      showVoiceError(event);
    };
    recognition.onend = () => {
      isListening = false;
      microphoneButton.setAttribute("aria-pressed", "false");
      microphoneButton.querySelector("[data-i18n='microphone']").textContent = localized("microphone");
      microphoneButton.setAttribute("aria-label", localized("speakButton"));
      if (shouldSubmitRecognition && !recognitionFailed && input.value.trim()) {
        shouldSubmitRecognition = false;
        form.requestSubmit();
      } else if (!recognitionFailed && !input.value.trim()) {
        showStatus(localized("noSpeech"), "error");
      }
    };
  }

  microphoneButton.addEventListener("click", () => {
    if (!recognition || isSending) return;
    if (isListening) {
      recognition.stop();
      return;
    }
    recognition.lang = inputLanguage.value === "te" ? "te-IN" : "en-IN";
    try {
      recognition.start();
    } catch (error) {
      showStatus(localized("micError"), "error");
    }
  });

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const message = input.value.trim();
    if (!message || isSending) return;
    if (message.length > 1500) {
      showStatus(localized("tooLong"), "error");
      return;
    }

    isSending = true;
    sendButton.disabled = true;
    microphoneButton.disabled = true;
    input.disabled = true;
    translation.hidden = true;
    showStatus(localized("sending"));

    try {
      const response = await fetch(panel.dataset.voiceChatUrl, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Accept: "application/json",
          "X-CSRFToken": document.querySelector('meta[name="csrf-token"]')?.content || ""
        },
        body: JSON.stringify({
          message,
          input_language: inputLanguage.value,
          output_language: outputLanguage.value
        })
      });
      const data = await response.json();
      if (!response.ok) {
        const messageKey = {
          translation_not_configured: "notConfigured",
          chatbot_not_configured: "notConfigured",
          translation_auth_error: "invalidApiKey",
          chatbot_auth_error: "invalidApiKey",
          translation_rate_limited: "rateLimited",
          chatbot_rate_limited: "rateLimited",
          translation_provider_error: "translationError",
          translation_response_error: "translationError",
          chatbot_provider_error: "providerError",
          voice_response_error: "providerError",
          message_too_long: "tooLong"
        }[data.code] || "chatError";
        throw new Error(localized(messageKey));
      }
      if (!Array.isArray(data.messages) || typeof data.reply !== "string" ||
          !data.reply.trim() || typeof data.translated_message !== "string") {
        throw new Error(localized("requestFailed"));
      }

      input.value = "";
      if (inputLanguage.value === "te") {
        displayTranslation(data.translated_message, "en");
      } else {
        translation.hidden = true;
      }
      panel.dispatchEvent(new CustomEvent("cropdoctor:chat-history", {
        detail: { messages: data.messages }
      }));
      showStatus("");
    } catch (error) {
      showStatus(error instanceof Error ? error.message : localized("requestFailed"), "error");
    } finally {
      isSending = false;
      sendButton.disabled = false;
      microphoneButton.disabled = !Recognition || (!window.isSecureContext &&
        location.hostname !== "localhost" && location.hostname !== "127.0.0.1");
      input.disabled = false;
      input.focus();
    }
  });

  messages.addEventListener("click", (event) => {
    const button = event.target.closest(".speech-button");
    if (!button) return;
    if (!("speechSynthesis" in window) || !("SpeechSynthesisUtterance" in window)) {
      showStatus(localized("ttsUnsupported"), "error");
      return;
    }

    const speechLanguage = button.dataset.speechLanguage === "te" ? "te-IN" : "en-IN";
    const availableVoices = window.speechSynthesis.getVoices();
    const matchingVoice = availableVoices.find((voice) =>
      voice.lang.toLowerCase().startsWith(speechLanguage.slice(0, 2).toLowerCase())
    );
    if (availableVoices.length && !matchingVoice) {
      showStatus(localized("voiceMissing"), "error");
      return;
    }

    const utterance = new SpeechSynthesisUtterance(button.dataset.speechText || "");
    utterance.lang = speechLanguage;
    if (matchingVoice) utterance.voice = matchingVoice;
    utterance.onstart = () => showStatus(localized("speaking"));
    utterance.onend = () => showStatus(localized("speechDone"));
    utterance.onerror = () => showStatus(localized("speechError"), "error");
    try {
      window.speechSynthesis.cancel();
      window.speechSynthesis.speak(utterance);
    } catch (error) {
      showStatus(localized("speechError"), "error");
    }
  });

  document.querySelector("#language-select")?.addEventListener("change", () => {
    if (!isListening) {
      microphoneButton.querySelector("[data-i18n='microphone']").textContent = localized("microphone");
      microphoneButton.setAttribute("aria-label", localized("speakButton"));
    }
  });
})();
