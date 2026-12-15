(() => {
  const panel = document.querySelector("#explanation-panel");
  const result = document.querySelector("#result-voice-data");
  if (!panel || !result) return;

  const status = document.querySelector("#speech-status");
  const audio = document.querySelector("#telugu-audio");
  const language = () => document.documentElement.dataset.language === "te" ? "te" : "en";
  const messages = {
    en: {
      unsupported: "Spoken playback is not supported in this browser.",
      englishMissing: "No English speech voice is available on this device.",
      translationFailed: "Could not translate this explanation to Telugu. Check the translation service and try again.",
      speechFailed: "Speech playback failed. Check your device's speech settings.",
      audioFailed: "Telugu audio playback failed. Please try again.",
      ttsNotConfigured: "Telugu audio is not configured. Set up Google Cloud Text-to-Speech credentials.",
      ttsAuthenticationError: "Google Cloud rejected the credentials or they lack Text-to-Speech access.",
      ttsRateLimited: "Google Cloud Text-to-Speech is busy. Please wait and try again.",
      ttsProviderError: "Could not generate Telugu audio. Check Google Cloud Text-to-Speech and try again.",
      loginRequired: "Sign in again before generating Telugu audio.",
      ready: "Explanation is ready.",
      audioReady: "Telugu audio is ready. Press Play if it did not start automatically.",
      paused: "Speech paused.",
      resumed: "Speech resumed.",
      stopped: "Speech stopped.",
      translating: "Translating the disease explanation to Telugu…",
      generating: "Generating Telugu audio…"
    },
    te: {
      unsupported: "ఈ బ్రౌజర్‌లో మాట వినిపించే సదుపాయం లేదు.",
      englishMissing: "ఈ పరికరంలో ఇంగ్లీష్ స్వరం అందుబాటులో లేదు.",
      translationFailed: "తెలుగు వివరణను అనువదించలేకపోయాం. అనువాద సేవను తనిఖీ చేసి మళ్లీ ప్రయత్నించండి.",
      speechFailed: "మాట వినిపించడంలో సమస్య. పరికరంలోని మాట సెట్టింగ్‌లను తనిఖీ చేయండి.",
      audioFailed: "తెలుగు ఆడియో వినిపించడంలో సమస్య. మళ్లీ ప్రయత్నించండి.",
      ttsNotConfigured: "తెలుగు ఆడియో ఏర్పాటు కాలేదు. Google Cloud Text-to-Speech ఆధారాలను అమర్చండి.",
      ttsAuthenticationError: "Google Cloud ఆధారాలు తిరస్కరించబడ్డాయి లేదా Text-to-Speech అనుమతి లేదు.",
      ttsRateLimited: "Google Cloud Text-to-Speech ప్రస్తుతం అందుబాటులో లేదు. కొద్దిసేపటి తర్వాత ప్రయత్నించండి.",
      ttsProviderError: "తెలుగు ఆడియో రూపొందించలేకపోయాం. Google Cloud Text-to-Speech సెట్టింగ్‌లను తనిఖీ చేయండి.",
      loginRequired: "తెలుగు ఆడియో రూపొందించడానికి మళ్లీ లాగిన్ చేయండి.",
      ready: "వివరణ సిద్ధంగా ఉంది.",
      audioReady: "తెలుగు ఆడియో సిద్ధంగా ఉంది. ఆటోమేటిక్‌గా ప్రారంభం కాకపోతే Play నొక్కండి.",
      paused: "మాట నిలిపివేయబడింది.",
      resumed: "మాట కొనసాగుతోంది.",
      stopped: "మాట ఆపబడింది.",
      translating: "వ్యాధి వివరణను తెలుగులోకి అనువదిస్తోంది…",
      generating: "తెలుగు ఆడియో రూపొందిస్తోంది…"
    }
  };
  const showStatus = (key) => {
    status.textContent = messages[language()][key];
  };
  const csrfToken = document.querySelector('meta[name="csrf-token"]')?.content || "";

  const translate = async (text) => {
    const response = await fetch(panel.dataset.translateUrl, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json",
        "X-CSRFToken": csrfToken
      },
      body: JSON.stringify({
        text,
        source_language: "en",
        target_language: "te"
      })
    });
    const data = await response.json();
    if (!response.ok || typeof data.translation !== "string" || !data.translation.trim()) {
      throw new Error(data.code || "translation_failed");
    }
    return data.translation.trim();
  };

  let translationRun = 0;
  const translateVisibleGuidance = async () => {
    const run = ++translationRun;
    const fields = [...document.querySelectorAll("[data-translation-field]")];
    fields.forEach((field) => {
      if (!("englishText" in field.dataset)) {
        field.dataset.englishText = field.textContent.trim();
      }
    });
    if (language() === "en") {
      fields.forEach((field) => {
        field.textContent = field.dataset.englishText;
      });
      return;
    }
    try {
      const translations = await Promise.all(
        fields.map((field) => translate(field.dataset.englishText))
      );
      if (run !== translationRun || language() !== "te") return;
      fields.forEach((field, index) => {
        field.textContent = translations[index];
      });
    } catch (error) {
      if (run === translationRun && language() === "te") {
        status.textContent = messages.te.translationFailed;
      }
    }
  };

  const englishExplanation = () => {
    const parts = [
      `The crop is ${result.dataset.crop}.`,
      `The model identified ${result.dataset.disease}.`,
      `The model confidence is ${result.dataset.confidence} percent.`
    ];
    if (result.dataset.uncertain === "true") {
      parts.push("The result is uncertain. Please take another clear photo or consult an agriculture expert.");
      return parts.join(" ");
    }
    parts.push(
      `Symptoms: ${result.dataset.symptoms}`,
      `Possible causes: ${result.dataset.causes}`,
      `Treatment recommendations: ${result.dataset.treatment}`,
      `Prevention: ${result.dataset.prevention}`,
      "This AI prediction is advisory and should be verified by an agriculture expert."
    );
    return parts.join(" ");
  };

  const availableVoices = () => new Promise((resolve) => {
    const synthesis = window.speechSynthesis;
    const voices = synthesis.getVoices();
    if (voices.length) {
      resolve(voices);
      return;
    }
    let finished = false;
    const complete = () => {
      if (finished) return;
      finished = true;
      clearTimeout(timeout);
      synthesis.removeEventListener?.("voiceschanged", complete);
      resolve(synthesis.getVoices());
    };
    const timeout = setTimeout(complete, 1200);
    synthesis.addEventListener?.("voiceschanged", complete, { once: true });
  });

  let playbackRun = 0;
  let playbackMode = null;
  let teluguAudioUrl = "";

  const releaseTeluguAudio = () => {
    audio.pause();
    audio.removeAttribute("src");
    audio.load();
    if (teluguAudioUrl) {
      URL.revokeObjectURL(teluguAudioUrl);
      teluguAudioUrl = "";
    }
  };

  const playTeluguAudio = async () => {
    try {
      await audio.play();
      showStatus("ready");
    } catch (error) {
      showStatus(error.name === "NotAllowedError" ? "audioReady" : "audioFailed");
    }
  };

  const startTeluguAudio = async () => {
    const run = ++playbackRun;
    playbackMode = "loading";
    if ("speechSynthesis" in window) window.speechSynthesis.cancel();
    releaseTeluguAudio();
    showStatus("translating");

    try {
      const teluguText = await translate(englishExplanation());
      if (run !== playbackRun) return;
      showStatus("generating");
      const response = await fetch(panel.dataset.speechUrl, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Accept: "audio/mpeg, application/json",
          "X-CSRFToken": csrfToken
        },
        body: JSON.stringify({ text: teluguText })
      });
      if (!response.ok) {
        const data = await response.json();
        const error = new Error(data.code || "tts_provider_error");
        error.code = data.code;
        throw error;
      }
      const audioBlob = await response.blob();
      if (!audioBlob.size || audioBlob.type !== "audio/mpeg") {
        throw new Error("tts_provider_error");
      }
      if (run !== playbackRun) return;

      teluguAudioUrl = URL.createObjectURL(audioBlob);
      audio.src = teluguAudioUrl;
      playbackMode = "audio";
      await playTeluguAudio();
    } catch (error) {
      if (run !== playbackRun) return;
      playbackMode = null;
      const code = error.code || error.message;
      const statusKey = {
        tts_not_configured: "ttsNotConfigured",
        tts_authentication_error: "ttsAuthenticationError",
        tts_rate_limited: "ttsRateLimited",
        login_required: "loginRequired"
      }[code] || (
        code === "translation_failed" ||
        code.startsWith("translation_") ||
        code === "empty_text" ||
        code === "text_too_long" ||
        code === "unsupported_language"
          ? "translationFailed"
          : "ttsProviderError"
      );
      showStatus(statusKey);
    }
  };

  const startEnglishSpeech = async () => {
    if (!("speechSynthesis" in window) || !("SpeechSynthesisUtterance" in window)) {
      showStatus("unsupported");
      return;
    }
    const run = ++playbackRun;
    releaseTeluguAudio();
    playbackMode = "loading";
    const voices = await availableVoices();
    if (run !== playbackRun) return;
    const voice = voices.find((item) => item.lang.toLowerCase().startsWith("en"));
    if (!voice) {
      playbackMode = null;
      showStatus("englishMissing");
      return;
    }
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(englishExplanation());
    utterance.lang = "en-IN";
    utterance.voice = voice;
    utterance.onerror = () => {
      if (run !== playbackRun) return;
      playbackMode = null;
      showStatus("speechFailed");
    };
    utterance.onend = () => {
      if (run === playbackRun) showStatus("ready");
    };
    playbackMode = "speech";
    window.speechSynthesis.speak(utterance);
    showStatus("ready");
  };

  document.querySelector("#speak-english").addEventListener("click", startEnglishSpeech);
  document.querySelector("#speak-telugu").addEventListener("click", startTeluguAudio);
  document.querySelector("#speech-play").addEventListener("click", () => {
    if (playbackMode === "audio" && audio.src) {
      playTeluguAudio();
    } else if (playbackMode === "speech" && window.speechSynthesis?.paused) {
      window.speechSynthesis.resume();
      showStatus("resumed");
    } else if (playbackMode === "speech" && window.speechSynthesis?.speaking) {
      showStatus("ready");
    } else if (language() === "te") {
      startTeluguAudio();
    } else {
      startEnglishSpeech();
    }
  });
  document.querySelector("#speech-pause").addEventListener("click", () => {
    if (playbackMode === "audio" && !audio.paused) {
      audio.pause();
      showStatus("paused");
    } else if (window.speechSynthesis?.speaking) {
      window.speechSynthesis.pause();
      showStatus("paused");
    }
  });
  document.querySelector("#speech-resume").addEventListener("click", () => {
    if (playbackMode === "audio" && audio.paused && audio.src) {
      playTeluguAudio();
    } else if (window.speechSynthesis?.paused) {
      window.speechSynthesis.resume();
      showStatus("resumed");
    }
  });
  document.querySelector("#speech-stop").addEventListener("click", () => {
    playbackRun += 1;
    if ("speechSynthesis" in window) window.speechSynthesis.cancel();
    if (playbackMode === "audio" || playbackMode === "loading") {
      audio.pause();
      if (audio.src) audio.currentTime = 0;
      playbackMode = audio.src ? "audio" : null;
    } else {
      playbackMode = null;
    }
    showStatus("stopped");
  });

  audio.addEventListener("ended", () => {
    if (playbackMode === "audio") showStatus("ready");
  });
  audio.addEventListener("error", () => {
    if (playbackMode === "audio") showStatus("audioFailed");
  });

  document.addEventListener("cropdoctor:language-changed", translateVisibleGuidance);
  if (language() === "te") translateVisibleGuidance();
})();
