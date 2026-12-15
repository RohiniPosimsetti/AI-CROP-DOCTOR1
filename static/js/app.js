(() => {
  const translations = {
    en: {
      growerSupport: "GROWER SUPPORT",
      chatTitle: "Ask the AI Doctor",
      chatSubtitle: "Agriculture information, with care and context.",
      cropAssistant: "Crop assistant",
      chatConnected: "Groq API configured",
      chatNeedsKey: "Add GROQ_API_KEY to .env",
      clearChat: "Clear chat",
      chatWelcomeTitle: "How can I help with your crops?",
      chatWelcomeText: "Ask about symptoms, prevention, irrigation, soil, or responsible fertilizer use.",
      askQuestion: "Ask a question",
      chatPlaceholder: "Ask about your crop...",
      sendMessage: "Send message",
      chatDisclaimer: "General guidance only. Do not use chat advice as a confirmed diagnosis or pesticide label instruction.",
      goodQuestions: "Topics you can ask about",
      promptExamples: "Share useful context, such as your crop, growth stage and region.",
      promptOne: "Plant disease symptoms and prevention",
      promptTwo: "General irrigation and soil care",
      promptThree: "Responsible fertilizer use",
      expertNote: "AI suggestions support—not replace—local agricultural expertise. Never use an AI response as pesticide dosage instructions.",
      chatSending: "Preparing a response…",
      chatSendError: "Could not send the message. Please try again.",
      chatClearError: "Could not clear chat history. Please try again.",
      chatEmptyError: "The assistant returned an empty response. Please try again.",
      confirmClearChat: "Clear this conversation history?",
      apiInvalidRequest: "Send a valid chat request.",
      apiEmptyMessage: "Enter a question before sending.",
      apiMessageTooLong: "Keep messages under 1,500 characters.",
      apiUnsupportedLanguage: "Choose English or Telugu.",
      apiNotConfigured: "GROQ_API_KEY was not loaded. Verify it in the project-root .env file, then restart Flask.",
      apiAuthenticationError: "Groq rejected the configured API key. Check GROQ_API_KEY in the root .env file and restart Flask.",
      apiProviderError: "The agriculture assistant could not respond right now. Please try again.",
      apiRateLimited: "The agriculture assistant is busy. Please wait a moment and try again.",
      apiResponseError: "The assistant returned no usable text. Please try again.",
      questionLanguage: "Question language",
      answerLanguage: "Answer language",
      microphone: "Microphone",
      speakQuestion: "Speak your question",
      listenAnswer: "Listen to answer",
      currentConditions: "CURRENT CONDITIONS",
      observedAt: "Observed",
      temperature: "Temperature",
      humidity: "Humidity",
      windSpeed: "Wind speed",
      conditions: "Conditions",
      rainfall: "Current precipitation",
      notAvailable: "Not available",
      cropCareGuidance: "General crop-care guidance",
      weatherSource: "Source",
      weatherLookupIssue: "WEATHER LOOKUP ISSUE",
      weatherSourceNote: "Weather data is retrieved when you search a location",
      weatherLive: "Current conditions from Open-Meteo",
      dashboardWeatherHint: "Look up current conditions for a town or city.",
      dashboardWeatherPrompt: "Enter a location to retrieve current weather.",
      openWeatherPage: "Open weather details",
      account: "ACCOUNT", login: "Sign in", register: "Create account",
      farmerAccount: "Farmer account", guestWorkspace: "Guest workspace",
      logout: "Sign out", farmerRegistration: "FARMER REGISTRATION",
      registerHeading: "Create your farmer account",
      registerSubtitle: "Keep your crop checks and reports private to your account.",
      farmerLogin: "FARMER LOGIN", loginHeading: "Welcome back",
      loginSubtitle: "Sign in to view your private crop detection history and reports.",
      fullName: "Full name", email: "Email address", mobileNumber: "Mobile number",
      password: "Password", confirmPassword: "Confirm password",
      passwordHint: "Use at least 8 characters.", createAccount: "Create account",
      alreadyRegistered: "Already registered?", loginHere: "Sign in",
      needAccount: "Need an account?", registerHere: "Register here",
      savedAnalyses: "Saved image analyses", modelHealthy: "Model classified as healthy",
      modelDiseased: "Non-healthy model classifications", browseFiles: "Browse files",
      privacyNote: "Your image and result are saved to your private account after analysis.",
      analyzeLeaf: "Analyze leaf", uncertain: "Uncertain", view: "View",
      uncertainResult: "UNCERTAIN RESULT", noDiseaseLabel: "No disease label returned",
      lowConfidence: "The model confidence was", belowThreshold: "below the confidence threshold.",
      expertCheck: "Retake a clear image or ask a local agricultural expert.",
      tryAnother: "Try another image", modelClassification: "MODEL CLASSIFICATION",
      modelConfidence: "Model confidence", confidenceDisclaimer: "Softmax confidence is not a calibrated probability. Confirm important diagnoses with a local agricultural expert.",
      fieldGuidance: "FIELD GUIDANCE", symptomsHeading: "Symptoms to look for",
      possibleCauses: "Possible causes", prevention: "Prevention",
      treatment: "Treatment recommendations",
      guidanceDisclaimer: "This is general educational information, not a confirmed diagnosis or a substitute for local agricultural advice.",
      downloadReport: "Download PDF report", voiceExplanation: "VOICE EXPLANATION",
      listenResult: "Listen to this result", listenEnglish: "Listen in English",
      listenTelugu: "Listen in Telugu", play: "Play", pause: "Pause",
      resume: "Resume", stop: "Stop",
      speechUnsupported: "Spoken playback is not supported in this browser.",
      englishVoiceMissing: "No English speech voice is available on this device.",
      teluguVoiceMissing: "No Telugu (te-IN) voice is available on this device.",
      teluguTranslationFailed: "Could not translate this explanation to Telugu. Check the translation service and try again.",
      speechFailed: "Speech playback failed. Check your device's speech settings.",
      speechReady: "Explanation is ready.", speechPaused: "Speech paused.",
      speechResumed: "Speech resumed.", speechStopped: "Speech stopped.",
      translateBusy: "Preparing Telugu explanation…",
      uploadTooLarge: "Image exceeds the 10 MB limit.",
      unsupportedImage: "Choose a JPG, JPEG, PNG, or WebP image.",
      chooseImage: "Choose a leaf image before analyzing.",
      modelUnavailableError: "The trained crop model is unavailable. No prediction was saved.",
      imageInvalidError: "The uploaded file is not a valid, readable leaf image.",
      fileTooLargeError: "Upload is too large. Maximum image size is 10 MB.",
      predictionFailedError: "The image could not be analyzed. Please try again.",
      runtimeUnavailableError: "Disease prediction is unavailable because the model runtime is not installed.",
      signInRequired: "Sign in before analyzing a leaf.",
      analyzeBusy: "Analyzing…", previewAlt: "Selected crop leaf preview",
      removeImage: "Remove image",       connectionError: "Could not reach the prediction service. Check the connection and try again.",
      brandTagline: "PLANT HEALTH, SIMPLIFIED", mainNavigation: "Main navigation",
      accountNavigation: "Account navigation", openNavigation: "Open navigation",
      selectLanguage: "Select language", scanSummary: "Crop scan summary",
      modelUnavailableInstructions: "The trained model could not be loaded. Check the Flask startup log and confirm the model and class metadata are available. No prediction will be fabricated.",
      viewResultsPage: "View prediction results →", modelReady: "AI disease model ready",
      modelUnavailableShort: "AI disease model unavailable",
      weatherOverview: "Weather overview", recentActivities: "Recent activities",
      quickDiseaseDetection: "Quick disease detection",
      aiAgricultureAssistant: "AI agriculture assistant",
      report: "REPORT", download: "Download PDF"
    },
    te: {
      workspace: "పని ప్రదేశం", dashboard: "డాష్‌బోర్డ్", detection: "వ్యాధి గుర్తింపు",
      results: "అంచనా ఫలితాలు", aiDoctor: "AI డాక్టర్", weather: "వాతావరణం",
      history: "అంచనా చరిత్ర", tipText: "సహజ కాంతిలో స్పష్టమైన ఫోటో మొక్కలను పరిశీలించడంలో సహాయపడుతుంది.",
      growerWorkspace: "రైతు పని ప్రదేశం", home: "హోమ్", appReady: "యాప్ సిద్ధంగా ఉంది",
      language: "భాష", footerNote: "ప్రతి ఆకుతో ఆరోగ్యకరమైన సాగుకు తోడ్పాటు.",
      overview: "మీ పంటల సమీక్ష", welcomeBack: "మీ డాష్‌బోర్డ్‌కు స్వాగతం",
      dashboardSubtitle: "మీ మొక్కల ఆరోగ్య పని ప్రదేశం సిద్ధంగా ఉంది.", newScan: "కొత్త పంట స్కాన్",
      allTime: "మొత్తం", totalScans: "మొత్తం పంట స్కాన్లు", healthyCrops: "ఆరోగ్యకరమైన పంటలు",
      diseaseDetections: "వ్యాధి గుర్తింపులు", noScanData: "ఇంకా స్కాన్ రికార్డులు లేవు",
      noPredictionData: "ధృవీకరించిన అంచనాలు ఇంకా లేవు", recentPredictions: "ఇటీవలి అంచనాలు",
      latestPlantChecks: "మీ తాజా మొక్కల ఆరోగ్య తనిఖీలు", viewHistory: "చరిత్ర చూడండి",
      noPredictions: "ఇంకా అంచనాలు లేవు", firstScanHint: "పూర్తయిన మొక్కల తనిఖీలు ఇక్కడ కనిపిస్తాయి.",
      startFirstScan: "మొదటి స్కాన్ ప్రారంభించండి", quickActions: "త్వరిత చర్యలు",
      getStarted: "ప్రారంభించడానికి ఎంచుకోండి", uploadCropImage: "పంట చిత్రాన్ని అప్‌లోడ్ చేయండి",
      checkLeafHealth: "ఆకు ఆరోగ్యాన్ని తనిఖీ చేయండి", chatAiDoctor: "AI డాక్టర్‌తో చాట్ చేయండి",
      askCropQuestion: "వ్యవసాయ ప్రశ్న అడగండి", checkWeather: "వాతావరణాన్ని చూడండి",
      weatherPlanning: "వాతావరణ ఆధారిత పంట ప్రణాళిక", plantHealthCheck: "మొక్కల ఆరోగ్య తనిఖీ",
      detectTitle: "పంట ఆకును తనిఖీ చేయండి", detectSubtitle: "వ్యాధి తనిఖీ కోసం స్పష్టమైన చిత్రాన్ని జోడించండి.",
      modelUnavailable: "వ్యాధి విశ్లేషణ ఇంకా ప్రారంభించబడలేదు", selectedImage: "ఎంచుకున్న చిత్రం:",
      noPredictionMade: "అంచనా వేయలేదు; చిత్రం నిల్వ చేయబడలేదు.",
      viewResultsPage: "అంచనా ఫలితాలను తెరవండి", uploadLeaf: "ఆకు చిత్రాన్ని అప్‌లోడ్ చేయండి",
      imageHelp: "ఆకుపై దృష్టి ఉన్న, మంచి కాంతి ఫోటోను ఉపయోగించండి.", step: "దశ",
      dropImage: "చిత్రాన్ని ఇక్కడ వదలండి లేదా ఫైల్‌ను ఎంచుకోండి", fileTypes: "JPG, PNG లేదా WebP · గరిష్ఠం 10 MB",
      privacyNote: "ఈ సెటప్ దశలో మీ చిత్రం నిల్వ చేయబడదు.", prepareCheck: "తనిఖీకి సిద్ధం చేయండి",
      photoTips: "ఫోటో సూచనలు", betterImage: "మంచి చిత్రం మెరుగైన తనిఖీకి సహాయపడుతుంది",
      tipOneTitle: "ఒక ఆకును ఎంచుకోండి", tipOneText: "ప్రభావిత ఆకును మధ్యలో ఉంచండి.",
      tipTwoTitle: "సహజ కాంతిని ఉపయోగించండి", tipTwoText: "తీవ్రమైన నీడలు, ఫిల్టర్లను నివారించండి.",
      tipThreeTitle: "స్పష్టంగా ఫోకస్ చేయండి", tipThreeText: "మచ్చలు, అంచులు కనిపించేలా ఉంచండి.",
      modelNotConfigured: "AI వ్యాధి నమూనా కాన్ఫిగర్ కాలేదు", resultsTitle: "అంచనా ఫలితాలు",
      resultsSubtitle: "మీ విశ్లేషణ మరియు తదుపరి సూచనలు ఇక్కడ కనిపిస్తాయి.",
      noAnalysis: "చూపించడానికి విశ్లేషణ లేదు",
      resultsEmptyTitle: "విశ్లేషణ అందుబాటులోకి వచ్చిన తర్వాత అంచనా ఇక్కడ కనిపిస్తుంది.",
      resultsEmptyText: "పంట వ్యాధి నమూనా ఇంకా కనెక్ట్ కాలేదు. వ్యాధి లేదా చికిత్స ఫలితం రూపొందించబడలేదు.",
      goToDetection: "వ్యాధి గుర్తింపుకు వెళ్లండి", growerSupport: "రైతు సహాయం",
      chatTitle: "AI డాక్టర్‌ను అడగండి",
      chatSubtitle: "వ్యవసాయ సమాచారం, శ్రద్ధ మరియు సందర్భంతో.",
      cropAssistant: "పంట సహాయకుడు", notConnected: "కనెక్ట్ కాలేదు", setupStage: "సెటప్ దశ",
      chatWelcome: "నమస్కారం! వ్యవసాయ సహాయకుడు ఇంకా కనెక్ట్ కాలేదు. ఫారమ్‌ను ఉపయోగించవచ్చు, కానీ ఈ సెటప్ AI సమాధానాలను రూపొందించదు.",
      now: "ఇప్పుడు", askQuestion: "ప్రశ్న అడగండి", chatPlaceholder: "మీ పంట గురించి అడగండి...",
      sendMessage: "సందేశం పంపండి",
      goodQuestions: "మంచి ప్రశ్నలు",
      promptOne: "పంట వ్యాధుల లక్షణాలు మరియు నివారణ",
      promptTwo: "సాధారణ నీటిపారుదల మరియు మట్టి సంరక్షణ",
      promptThree: "ఎరువుల బాధ్యతాయుత వినియోగం",
      expertNote: "AI సూచనలు స్థానిక వ్యవసాయ నైపుణ్యానికి మద్దతు ఇవ్వాలి, దాని స్థానంలో ఉండకూడదు.",
      chatConnected: "Groq API కాన్ఫిగర్ చేయబడింది", chatNeedsKey: ".env ఫైల్‌లో GROQ_API_KEY జోడించండి",
      clearChat: "చాట్ తొలగించండి", chatWelcomeTitle: "మీ పంటలకు ఎలా సహాయం చేయగలను?",
      chatWelcomeText: "లక్షణాలు, నివారణ, నీటిపారుదల, మట్టి లేదా ఎరువుల బాధ్యతాయుత వినియోగం గురించి అడగండి.",
      chatDisclaimer: "ఇది సాధారణ మార్గదర్శకం మాత్రమే. నిర్ధారిత వ్యాధి నిర్ధారణగా లేదా పురుగుమందుల మోతాదు సూచనగా ఉపయోగించవద్దు.",
      promptExamples: "పంట, పెరుగుదల దశ, ప్రాంతం వంటి వివరాలు పంచుకోండి.",
      chatSending: "సమాధానం సిద్ధం చేస్తోంది…",
      chatSendError: "సందేశం పంపలేకపోయాం. మళ్లీ ప్రయత్నించండి.",
      chatClearError: "చాట్ చరిత్రను తొలగించలేకపోయాం. మళ్లీ ప్రయత్నించండి.",
      chatEmptyError: "ఖాళీ సమాధానం వచ్చింది. మళ్లీ ప్రయత్నించండి.",
      confirmClearChat: "ఈ సంభాషణ చరిత్రను తొలగించాలా?",
      apiInvalidRequest: "చెల్లుబాటు అయ్యే చాట్ అభ్యర్థన పంపండి.",
      apiEmptyMessage: "పంపే ముందు ప్రశ్నను నమోదు చేయండి.",
      apiMessageTooLong: "సందేశాన్ని 1,500 అక్షరాల్లోపు ఉంచండి.",
      apiUnsupportedLanguage: "ఇంగ్లీష్ లేదా తెలుగును ఎంచుకోండి.",
      apiNotConfigured: "GROQ_API_KEY లోడ్ కాలేదు. ప్రాజెక్ట్ root .env ఫైల్‌లో తనిఖీ చేసి Flask ను మళ్లీ ప్రారంభించండి.",
      apiAuthenticationError: "Groq API కీని తిరస్కరించింది. root .env లో GROQ_API_KEY సరిచూసి Flask ను మళ్లీ ప్రారంభించండి.",
      apiProviderError: "వ్యవసాయ సహాయకుడు ప్రస్తుతం సమాధానం ఇవ్వలేకపోయింది. మళ్లీ ప్రయత్నించండి.",
      apiRateLimited: "వ్యవసాయ సహాయకుడు ప్రస్తుతం బిజీగా ఉంది. కొద్దిసేపు వేచి మళ్లీ ప్రయత్నించండి.",
      apiResponseError: "సహాయకుడి నుంచి ఉపయోగించగల సమాధానం రాలేదు. మళ్లీ ప్రయత్నించండి.",
      questionLanguage: "ప్రశ్న భాష",
      answerLanguage: "సమాధాన భాష",
      microphone: "మైక్రోఫోన్",
      speakQuestion: "మీ ప్రశ్నను మాట్లాడండి",
      listenAnswer: "సమాధానాన్ని వినండి",
      localConditions: "స్థానిక పరిస్థితులు", weatherTitle: "మీ ప్రాంత వాతావరణం",
      weatherSubtitle: "వాతావరణ సేవ కనెక్ట్ అయినప్పుడు ప్రాంతాన్ని వెతకండి.",
      locationLabel: "పట్టణం లేదా నగరం", cityPlaceholder: "ఉదా. విజయవాడ",
      weatherUnavailable: "వాతావరణ సేవ కనెక్ట్ కాలేదు", weatherFor: "వాతావరణం:",
      noWeatherData: "వాతావరణ సేవ కాన్ఫిగర్ కాలేదు. ప్రత్యక్ష పరిస్థితులు లేదా అంచనా అందుబాటులో లేవు.",
      weatherReady: "ప్రాంత శోధన", weatherEmptyTitle: "మీ స్థానిక వాతావరణం ఇక్కడ ప్రారంభమవుతుంది.",
      weatherEmptyText: "పైన ప్రాంతాన్ని నమోదు చేయండి. సేవ కనెక్ట్ అయిన తర్వాత వివరాలు కనిపిస్తాయి.",
      weatherMatters: "వాతావరణం ఎందుకు ముఖ్యం", weatherMattersText: "స్థానిక పరిస్థితులు నీటిపారుదల, పొలం ప్రణాళికకు సహాయపడతాయి. ముఖ్యమైన నిర్ణయాలకు నమ్మకమైన స్థానిక అంచనాలను నిర్ధారించుకోండి.",
      noLiveConnection: "ప్రత్యక్ష వాతావరణ కనెక్షన్ లేదు", yourRecords: "మీ రికార్డులు",
      currentConditions: "ప్రస్తుత వాతావరణ పరిస్థితులు",
      observedAt: "సమయం",
      temperature: "ఉష్ణోగ్రత",
      humidity: "తేమ",
      windSpeed: "గాలి వేగం",
      conditions: "వాతావరణ పరిస్థితి",
      rainfall: "ప్రస్తుత వర్షపాతం",
      notAvailable: "అందుబాటులో లేదు",
      cropCareGuidance: "సాధారణ పంట సంరక్షణ సూచనలు",
      weatherSource: "మూలం",
      weatherLookupIssue: "వాతావరణ సమాచారం సమస్య",
      weatherSourceNote: "ప్రాంతం వెతికినప్పుడు వాతావరణ సమాచారం వస్తుంది",
      weatherLive: "Open-Meteo ప్రస్తుత పరిస్థితులు",
      dashboardWeatherHint: "పట్టణం లేదా నగరం ప్రస్తుత పరిస్థితులను చూడండి.",
      dashboardWeatherPrompt: "ప్రస్తుత వాతావరణం పొందడానికి ప్రాంతాన్ని నమోదు చేయండి.",
      openWeatherPage: "వాతావరణ వివరాలు తెరవండి",
      account: "ఖాతా", login: "లాగిన్", register: "ఖాతా సృష్టించండి",
      farmerAccount: "రైతు ఖాతా", guestWorkspace: "అతిథి పని ప్రదేశం",
      logout: "లాగ్ అవుట్", farmerRegistration: "రైతు నమోదు",
      registerHeading: "మీ రైతు ఖాతాను సృష్టించండి",
      registerSubtitle: "మీ పంట తనిఖీలు, నివేదికలు మీ ఖాతాలోనే భద్రంగా ఉంటాయి.",
      farmerLogin: "రైతు లాగిన్", loginHeading: "తిరిగి స్వాగతం",
      loginSubtitle: "మీ ప్రైవేట్ పంట తనిఖీ చరిత్ర, నివేదికల కోసం లాగిన్ చేయండి.",
      fullName: "పూర్తి పేరు", email: "ఇమెయిల్ చిరునామా",
      mobileNumber: "మొబైల్ నంబర్", password: "పాస్‌వర్డ్",
      confirmPassword: "పాస్‌వర్డ్‌ను నిర్ధారించండి",
      passwordHint: "కనీసం 8 అక్షరాలు ఉపయోగించండి.",
      createAccount: "ఖాతా సృష్టించండి", alreadyRegistered: "ఇప్పటికే ఖాతా ఉందా?",
      loginHere: "లాగిన్ చేయండి", needAccount: "ఖాతా లేదా?",
      registerHere: "ఇక్కడ నమోదు చేయండి",
      savedAnalyses: "నిల్వ చేసిన చిత్ర విశ్లేషణలు",
      modelHealthy: "మోడల్ ఆరోగ్యంగా వర్గీకరించింది",
      modelDiseased: "ఆరోగ్యంగా లేని మోడల్ వర్గీకరణలు",
      browseFiles: "ఫైళ్లను ఎంచుకోండి",
      privacyNote: "విశ్లేషణ తర్వాత చిత్రం, ఫలితం మీ ప్రైవేట్ ఖాతాలో నిల్వ చేయబడతాయి.",
      analyzeLeaf: "ఆకును విశ్లేషించండి", uncertain: "నిర్ధారణ లేదు",
      view: "చూడండి", uncertainResult: "అనిశ్చిత ఫలితం",
      noDiseaseLabel: "వ్యాధి పేరు ఇవ్వబడలేదు",
      lowConfidence: "మోడల్ నమ్మక స్థాయి", belowThreshold: "అవసరమైన పరిమితికంటే తక్కువ.",
      expertCheck: "స్పష్టమైన చిత్రం మళ్లీ తీసుకోండి లేదా వ్యవసాయ నిపుణుడిని సంప్రదించండి.",
      tryAnother: "మరో చిత్రాన్ని ప్రయత్నించండి",
      modelClassification: "మోడల్ వర్గీకరణ", modelConfidence: "మోడల్ నమ్మక స్థాయి",
      confidenceDisclaimer: "సాఫ్ట్‌మాక్స్ నమ్మకం ఖచ్చితమైన సంభావ్యత కాదు. ముఖ్యమైన నిర్ధారణలను స్థానిక వ్యవసాయ నిపుణుడితో ధృవీకరించండి.",
      fieldGuidance: "పంట మార్గదర్శకం", symptomsHeading: "గమనించాల్సిన లక్షణాలు",
      possibleCauses: "సంభావ్య కారణాలు", prevention: "నివారణ",
      treatment: "చికిత్స సూచనలు",
      guidanceDisclaimer: "ఇది సాధారణ విద్యా సమాచారం మాత్రమే; నిర్ధారిత వ్యాధి నిర్ధారణ లేదా స్థానిక వ్యవసాయ సలహాకు ప్రత్యామ్నాయం కాదు.",
      downloadReport: "PDF నివేదికను డౌన్‌లోడ్ చేయండి",
      voiceExplanation: "వాయిస్ వివరణ", listenResult: "ఈ ఫలితాన్ని వినండి",
      listenEnglish: "ఇంగ్లీష్‌లో వినండి", listenTelugu: "తెలుగులో వినండి",
      play: "వినిపించు", pause: "విరామం", resume: "కొనసాగించు", stop: "ఆపు",
      speechUnsupported: "ఈ బ్రౌజర్‌లో మాట వినిపించే సదుపాయం లేదు.",
      englishVoiceMissing: "ఈ పరికరంలో ఇంగ్లీష్ స్వరం అందుబాటులో లేదు.",
      teluguVoiceMissing: "ఈ పరికరంలో తెలుగు (te-IN) స్వరం అందుబాటులో లేదు.",
      teluguTranslationFailed: "తెలుగు వివరణను అనువదించలేకపోయాం. అనువాద సేవను తనిఖీ చేసి మళ్లీ ప్రయత్నించండి.",
      speechFailed: "మాట వినిపించడంలో సమస్య. పరికరంలోని మాట సెట్టింగ్‌లను తనిఖీ చేయండి.",
      speechReady: "వివరణ సిద్ధంగా ఉంది.", speechPaused: "మాట నిలిపివేయబడింది.",
      speechResumed: "మాట కొనసాగుతోంది.", speechStopped: "మాట ఆపబడింది.",
      translateBusy: "తెలుగు వివరణ సిద్ధం చేస్తోంది…",
      uploadTooLarge: "చిత్రం 10 MB పరిమితిని మించింది.",
      unsupportedImage: "JPG, JPEG, PNG లేదా WebP చిత్రాన్ని ఎంచుకోండి.",
      chooseImage: "విశ్లేషణకు ముందు ఆకు చిత్రాన్ని ఎంచుకోండి.",
      modelUnavailableError: "శిక్షణ పొందిన పంట నమూనా అందుబాటులో లేదు. అంచనా నిల్వ చేయలేదు.",
      imageInvalidError: "అప్‌లోడ్ చేసిన చిత్రం చెల్లుబాటు అయ్యే ఆకు చిత్రం కాదు.",
      fileTooLargeError: "అప్‌లోడ్ 10 MB పరిమితిని మించింది.",
      predictionFailedError: "చిత్రాన్ని విశ్లేషించలేకపోయాం. మళ్లీ ప్రయత్నించండి.",
      runtimeUnavailableError: "మోడల్ runtime ఇన్‌స్టాల్ చేయనందున వ్యాధి అంచనా అందుబాటులో లేదు.",
      signInRequired: "ఆకును విశ్లేషించడానికి ముందుగా లాగిన్ చేయండి.",
      analyzeBusy: "విశ్లేషిస్తోంది…", previewAlt: "ఎంచుకున్న పంట ఆకు చిత్రం",
      removeImage: "చిత్రాన్ని తొలగించండి",
      connectionError: "అంచనా సేవను చేరుకోలేకపోయాం. కనెక్షన్‌ను తనిఖీ చేసి మళ్లీ ప్రయత్నించండి.",
      brandTagline: "మొక్కల ఆరోగ్యం, సులభంగా", mainNavigation: "ప్రధాన నావిగేషన్",
      accountNavigation: "ఖాతా నావిగేషన్", openNavigation: "నావిగేషన్ తెరవండి",
      selectLanguage: "భాషను ఎంచుకోండి", scanSummary: "పంట స్కాన్ సారాంశం",
      modelUnavailableInstructions: "శిక్షణ పొందిన నమూనాను లోడ్ చేయలేకపోయాం. Flask ప్రారంభ లాగ్‌ను తనిఖీ చేసి నమూనా, తరగతి వివరాలు అందుబాటులో ఉన్నాయో చూడండి. కల్పిత అంచనా ఇవ్వబడదు.",
      viewResultsPage: "అంచనా ఫలితాలను చూడండి →", modelReady: "AI వ్యాధి నమూనా సిద్ధంగా ఉంది",
      modelUnavailableShort: "AI వ్యాధి నమూనా అందుబాటులో లేదు",
      weatherOverview: "వాతావరణ సమీక్ష", recentActivities: "ఇటీవలి కార్యకలాపాలు",
      quickDiseaseDetection: "త్వరిత వ్యాధి గుర్తింపు",
      aiAgricultureAssistant: "AI వ్యవసాయ సహాయకుడు",
      report: "నివేదిక", download: "PDF డౌన్‌లోడ్",
      historyTitle: "అంచనా చరిత్ర",
      historySubtitle: "మీ ఖాతాలో నిల్వ చేసిన పంట తనిఖీలను సమీక్షించండి.",
      allPredictions: "అన్ని అంచనాలు",
      historyNotConnected: "పూర్తయిన విశ్లేషణలు ఈ పని ప్రదేశంలో స్థానికంగా నిల్వ చేయబడతాయి.",
      filters: "ఫిల్టర్లు", cropImage: "పంట / చిత్రం", prediction: "అంచనా", date: "తేదీ",
      status: "స్థితి", confidence: "నమ్మకం", historyEmpty: "ఇంకా అంచనాలు నిల్వ చేయలేదు",
      historyEmptyText: "నిజమైన అంచనాలు నిల్వ చేసినప్పుడు, అవి ఇక్కడ కనిపిస్తాయి.",
      landingEyebrow: "తెలివైన మొక్కల సంరక్షణ ఇక్కడ ప్రారంభం",
      landingTitle: "ఆరోగ్యకరమైన పంట", landingTitleAccent: "ఒక ఆకుతో ప్రారంభం.",
      landingDescription: "పంట ఆరోగ్యాన్ని తనిఖీ చేయడానికి, మొక్కల సంరక్షణ మార్గదర్శకాలను తెలుసుకోవడానికి, సాగు ప్రయాణాన్ని నిర్వహించడానికి ఒక సులభమైన స్థలం.",
      openDashboard: "డాష్‌బోర్డ్ తెరవండి", tryDetection: "వ్యాధి గుర్తింపును ప్రయత్నించండి",
      honestNotice: "స్పష్టమైన స్థితి సూచనలు. కల్పిత అంచనాలు లేవు.",
      plantInsight: "మొక్కల సమాచారం", whenReady: "AI కనెక్ట్ అయినప్పుడు",
      careFirst: "సంరక్షణ ముఖ్యం", clearPractical: "స్పష్టమైన, ఉపయోగకరమైన, పారదర్శకమైన",
      featureScanTitle: "పంట ఆరోగ్య తనిఖీలు",
      featureScanText: "ఆకు చిత్ర విశ్లేషణకు సిద్ధం చేయడానికి ప్రత్యేక స్థలం.",
      featureGuidanceTitle: "రైతు మార్గదర్శకం",
      featureGuidanceText: "వ్యవసాయ ప్రశ్నల కోసం భవిష్యత్తు AI సహాయకుడు.",
      featureHistoryTitle: "మీ పంట గమనికలు",
      featureHistoryText: "పూర్తయిన పంట తనిఖీలను మీ పని ప్రదేశంలో సమీక్షించండి.",
      setupStatusAllReady: "వ్యాధి నమూనా, AI చాట్ సిద్ధంగా ఉన్నాయి. వాతావరణం Open-Meteo ప్రత్యక్ష డేటాను ఉపయోగిస్తుంది.",
      setupStatusModelReady: "వ్యాధి నమూనా సిద్ధంగా ఉంది. AI చాట్‌కు కాన్ఫిగరేషన్ అవసరం. వాతావరణం Open-Meteo ప్రత్యక్ష డేటాను ఉపయోగిస్తుంది.",
      setupStatusChatReady: "వ్యాధి నమూనా అందుబాటులో లేదు. AI చాట్ సిద్ధంగా ఉంది. వాతావరణం Open-Meteo ప్రత్యక్ష డేటాను ఉపయోగిస్తుంది.",
      setupStatusUnavailable: "వ్యాధి నమూనా అందుబాటులో లేదు. AI చాట్‌కు కాన్ఫిగరేషన్ అవసరం. వాతావరణం Open-Meteo ప్రత్యక్ష డేటాను ఉపయోగిస్తుంది."
    }
  };

  const languageSelect = document.querySelector("#language-select");
  const languageForm = document.querySelector("#language-form");
  const languageStorageKey = "crop-doctor-language";

  function applyLanguage(language) {
    const dictionary = translations[language] || {};
    document.documentElement.dataset.language = language;
    document.documentElement.lang = language;
    document.querySelectorAll("[data-i18n]").forEach((element) => {
      if (!element.dataset.originalText) {
        element.dataset.originalText = element.textContent || translations.en[element.dataset.i18n] || "";
      }
      const translation = dictionary[element.dataset.i18n];
      element.textContent = translation || element.dataset.originalText;
    });
    document.querySelectorAll("[data-i18n-placeholder]").forEach((element) => {
      if (!("originalPlaceholder" in element.dataset)) {
        element.dataset.originalPlaceholder = element.placeholder;
      }
      const translation = dictionary[element.dataset.i18nPlaceholder];
      element.placeholder = translation || element.dataset.originalPlaceholder;
    });
    document.querySelectorAll("[data-i18n-aria-label]").forEach((element) => {
      if (!("originalAriaLabel" in element.dataset)) {
        element.dataset.originalAriaLabel = element.getAttribute("aria-label") || "";
      }
      const translation = dictionary[element.dataset.i18nAriaLabel];
      element.setAttribute("aria-label", translation || element.dataset.originalAriaLabel);
    });
  }

  const localized = (key, fallback) =>
    translations[languageSelect?.value === "te" ? "te" : "en"]?.[key] || fallback;

  if (languageSelect) {
    applyLanguage(languageSelect.value);
    languageSelect.addEventListener("change", () => {
      localStorage.setItem(languageStorageKey, languageSelect.value);
      applyLanguage(languageSelect.value);
      document.dispatchEvent(new CustomEvent("cropdoctor:language-changed", {
        detail: { language: languageSelect.value }
      }));
      if (languageForm) languageForm.submit();
    });
  }

  const sidebar = document.querySelector("#sidebar");
  const menuToggle = document.querySelector(".menu-toggle");
  if (sidebar && menuToggle) {
    menuToggle.addEventListener("click", () => {
      const isOpen = sidebar.classList.toggle("open");
      menuToggle.setAttribute("aria-expanded", String(isOpen));
    });
    document.addEventListener("click", (event) => {
      if (!sidebar.contains(event.target) && !menuToggle.contains(event.target)) {
        sidebar.classList.remove("open");
        menuToggle.setAttribute("aria-expanded", "false");
      }
    });
  }

  const imageInput = document.querySelector("#leaf-image");
  const filePreview = document.querySelector("#file-preview");
  const dropZone = document.querySelector("#drop-zone");
  const uploadForm = document.querySelector("#upload-form");
  if (imageInput && filePreview && dropZone && uploadForm) {
    const browseButton = document.querySelector("#browse-files");
    const analyzeButton = document.querySelector("#analyze-leaf");
    const uploadError = document.querySelector("#upload-error");
    const maxBytes = 10 * 1024 * 1024;
    let previewUrl = null;
    analyzeButton.disabled = true;

    const showError = (message) => {
      uploadError.textContent = message;
      uploadError.hidden = !message;
    };

    const clearPreview = () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl);
      previewUrl = null;
      filePreview.replaceChildren();
      filePreview.hidden = true;
      analyzeButton.disabled = true;
    };

    const showFile = (file) => {
      showError("");
      clearPreview();
      if (!file) return;
      const hasSupportedExtension = /\.(jpe?g|png|webp)$/i.test(file.name);
      const allowedTypes = ["image/jpeg", "image/png", "image/webp"];
      if (file.size > maxBytes) {
        imageInput.value = "";
        showError(localized("uploadTooLarge", "Image exceeds the 10 MB limit."));
        return;
      }
      if (!hasSupportedExtension || (file.type && !allowedTypes.includes(file.type))) {
        imageInput.value = "";
        showError(localized("unsupportedImage", "Choose a JPG, JPEG, PNG, or WebP image."));
        return;
      }

      previewUrl = URL.createObjectURL(file);
      const previewImage = document.createElement("img");
      previewImage.className = "file-preview-image";
      previewImage.src = previewUrl;
      previewImage.alt = localized("previewAlt", "Selected crop leaf preview");
      const details = document.createElement("span");
      details.className = "file-preview-details";
      const filename = document.createElement("strong");
      filename.textContent = file.name;
      const filesize = document.createElement("small");
      filesize.textContent = `${(file.size / (1024 * 1024)).toFixed(2)} MB`;
      details.append(filename, filesize);
      const removeButton = document.createElement("button");
      removeButton.className = "remove-image-button";
      removeButton.type = "button";
      removeButton.textContent = localized("removeImage", "Remove image");
      removeButton.addEventListener("click", (event) => {
        event.stopPropagation();
        imageInput.value = "";
        clearPreview();
        showError("");
      });
      filePreview.append(previewImage, details, removeButton);
      filePreview.hidden = false;
      analyzeButton.disabled = false;
    };

    browseButton.addEventListener("click", () => imageInput.click());
    dropZone.addEventListener("click", (event) => {
      if (!event.target.closest("button")) imageInput.click();
    });
    imageInput.addEventListener("change", () => showFile(imageInput.files[0]));
    ["dragenter", "dragover"].forEach((eventName) => {
      dropZone.addEventListener(eventName, (event) => {
        event.preventDefault();
        dropZone.classList.add("drag-over");
      });
    });
    ["dragleave", "drop"].forEach((eventName) => {
      dropZone.addEventListener(eventName, (event) => {
        event.preventDefault();
        dropZone.classList.remove("drag-over");
      });
    });
    dropZone.addEventListener("drop", (event) => {
      const [file] = event.dataTransfer.files;
      if (file) {
        imageInput.value = "";
        const transfer = new DataTransfer();
        transfer.items.add(file);
        imageInput.files = transfer.files;
        showFile(file);
      }
    });

    uploadForm.addEventListener("submit", async (event) => {
      event.preventDefault();
      const [file] = imageInput.files;
      if (!file || analyzeButton.disabled) {
        showError(localized("chooseImage", "Choose a leaf image before analyzing."));
        return;
      }
      showError("");
      analyzeButton.disabled = true;
      analyzeButton.setAttribute("aria-busy", "true");
      analyzeButton.firstElementChild.textContent = localized("analyzeBusy", "Analyzing…");
      try {
        const response = await fetch(uploadForm.dataset.apiUrl, {
          method: "POST",
          headers: {
            Accept: "application/json",
            "X-CSRFToken": document.querySelector('meta[name="csrf-token"]')?.content || ""
          },
          body: new FormData(uploadForm)
        });
        const data = await response.json();
        if (!response.ok) {
          const errorKeys = {
            model_unavailable: "modelUnavailableError",
            invalid_image: "imageInvalidError",
            file_too_large: "fileTooLargeError",
            prediction_failed: "predictionFailedError",
            model_runtime_unavailable: "runtimeUnavailableError",
            login_required: "signInRequired"
          };
          const message = localized(errorKeys[data.code], data.error || localized(
            "predictionFailedError",
            "The image could not be analyzed. Please try again."
          ));
          throw new Error(message);
        }
        if (typeof data.result_url !== "string") {
          throw new Error("The prediction service returned an invalid result.");
        }
        window.location.assign(data.result_url);
      } catch (error) {
        showError(error instanceof Error
          ? error.message
          : localized(
            "connectionError",
            "Could not reach the prediction service. Check the connection and try again."
          ));
      } finally {
        analyzeButton.removeAttribute("aria-busy");
        analyzeButton.firstElementChild.textContent = localized("analyzeLeaf", "Analyze leaf");
        analyzeButton.disabled = !imageInput.files.length;
      }
    });
  }

  const chatPanel = document.querySelector("#chat-panel");
  if (chatPanel) {
    const form = document.querySelector("#chat-form");
    const input = document.querySelector("#question");
    const messages = document.querySelector("#chat-messages");
    const clearButton = document.querySelector("#clear-chat");
    const sendButton = document.querySelector("#send-question");
    const errorBox = document.querySelector("#chat-error");
    const chatLanguage = () => languageSelect?.value === "te" ? "te" : "en";
    const localized = (key, fallback) => translations[chatLanguage()]?.[key] || fallback;
    let chatHistory = [];

    const apiErrorMessage = (data) => {
      const errorKeys = {
        invalid_request: "apiInvalidRequest",
        empty_message: "apiEmptyMessage",
        message_too_long: "apiMessageTooLong",
        unsupported_language: "apiUnsupportedLanguage",
        chatbot_not_configured: "apiNotConfigured",
        chatbot_auth_error: "apiAuthenticationError",
        chatbot_rate_limited: "apiRateLimited",
        chatbot_provider_error: "apiProviderError",
        chatbot_response_error: "apiResponseError"
      };
      return localized(errorKeys[data.code], data.error || localized("chatSendError", "Could not send message."));
    };

    const formatTime = (value) => {
      if (!value) return "";
      const date = new Date(value);
      if (Number.isNaN(date.getTime())) return "";
      return new Intl.DateTimeFormat(chatLanguage() === "te" ? "te-IN" : "en", {
        hour: "numeric",
        minute: "2-digit"
      }).format(date);
    };

    const renderHistory = (history) => {
      messages.replaceChildren();
      if (!history.length) {
        const empty = document.createElement("div");
        empty.className = "chat-empty";
        const icon = document.createElement("span");
        icon.className = "chat-empty-icon";
        icon.textContent = "✳";
        const title = document.createElement("strong");
        title.textContent = localized("chatWelcomeTitle", "How can I help with your crops?");
        const description = document.createElement("p");
        description.textContent = localized(
          "chatWelcomeText",
          "Ask about symptoms, prevention, irrigation, soil, or responsible fertilizer use."
        );
        empty.append(icon, title, description);
        messages.append(empty);
        return;
      }

      history.forEach((item) => {
        if (!["user", "model"].includes(item.role) || typeof item.content !== "string") return;
        const message = document.createElement("div");
        message.className = `message ${item.role === "user" ? "user-message" : "assistant-message"}`;
        if (item.role === "model") {
          const avatar = document.createElement("span");
          avatar.className = "message-avatar";
          avatar.textContent = "✳";
          message.append(avatar);
        }
        const body = document.createElement("div");
        const content = document.createElement("p");
        content.className = "message-content";
        content.textContent = item.content;
        body.append(content);
        if (item.role === "model") {
          const tools = document.createElement("div");
          tools.className = "message-tools";
          const speakButton = document.createElement("button");
          speakButton.type = "button";
          speakButton.className = "speech-button";
          speakButton.textContent = "🔊";
          speakButton.setAttribute(
            "aria-label",
            item.language === "te" ? "సమాధానాన్ని వినండి" : "Listen to answer"
          );
          speakButton.title = speakButton.getAttribute("aria-label");
          speakButton.dataset.speechText = item.content;
          speakButton.dataset.speechLanguage = item.language === "te" ? "te" : "en";
          tools.append(speakButton);
          body.append(tools);
        }
        const timeLabel = formatTime(item.created_at);
        if (timeLabel) {
          const time = document.createElement("time");
          time.dateTime = item.created_at;
          time.textContent = timeLabel;
          body.append(time);
        }
        message.append(body);
        messages.append(message);
      });
      messages.scrollTop = messages.scrollHeight;
    };

    chatPanel.addEventListener("cropdoctor:chat-history", (event) => {
      if (!Array.isArray(event.detail?.messages)) return;
      chatHistory = event.detail.messages;
      renderHistory(chatHistory);
    });

    const showError = (message) => {
      errorBox.textContent = message;
      errorBox.hidden = !message;
    };

    const loadHistory = async () => {
      const response = await fetch(chatPanel.dataset.historyUrl, {
        headers: { Accept: "application/json" }
      });
      if (!response.ok) throw new Error("Could not load chat history.");
      const data = await response.json();
      chatHistory = Array.isArray(data.messages) ? data.messages : [];
      renderHistory(chatHistory);
    };

    sendButton.disabled = true;
    clearButton.disabled = true;
    input.disabled = true;
    loadHistory()
      .catch(() => {
        showError(localized("chatSendError", "Could not load chat history. Refresh the page to retry."));
      })
      .finally(() => {
        sendButton.disabled = false;
        clearButton.disabled = false;
        input.disabled = false;
      });

    if (chatPanel.dataset.voiceEnabled !== "true") form.addEventListener("submit", async (event) => {
      event.preventDefault();
      const message = input.value.trim();
      if (!message || sendButton.disabled) return;
      showError("");
      sendButton.disabled = true;
      input.disabled = true;
      const typing = document.createElement("div");
      typing.className = "typing-message";
      typing.textContent = localized("chatSending", "Preparing a response…");
      if (!chatHistory.length) messages.replaceChildren();
      messages.append(typing);
      messages.scrollTop = messages.scrollHeight;

      try {
        const response = await fetch(chatPanel.dataset.chatUrl, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Accept: "application/json",
            "X-CSRFToken": document.querySelector('meta[name="csrf-token"]')?.content || ""
          },
          body: JSON.stringify({ message, language: chatLanguage() })
        });
        const data = await response.json();
        if (!response.ok) throw new Error(apiErrorMessage(data));
        if (!Array.isArray(data.messages) || typeof data.reply !== "string" || !data.reply.trim()) {
          throw new Error(localized("chatEmptyError", "The assistant returned an empty response."));
        }
        input.value = "";
        chatHistory = data.messages;
        renderHistory(chatHistory);
      } catch (error) {
        chatHistory = Array.isArray(chatHistory) ? chatHistory : [];
        renderHistory(chatHistory);
        showError(error instanceof Error ? error.message : localized("chatSendError", "Could not send message."));
      } finally {
        sendButton.disabled = false;
        input.disabled = false;
        input.focus();
      }
    });

    clearButton.addEventListener("click", async () => {
      if (clearButton.disabled) return;
      if (!window.confirm(localized("confirmClearChat", "Clear this conversation history?"))) return;
      showError("");
      clearButton.disabled = true;
      try {
        const response = await fetch(chatPanel.dataset.clearUrl, {
          method: "POST",
          headers: {
            Accept: "application/json",
            "X-CSRFToken": document.querySelector('meta[name="csrf-token"]')?.content || ""
          }
        });
        const data = await response.json();
        if (!response.ok || !Array.isArray(data.messages)) {
          throw new Error(apiErrorMessage(data));
        }
        chatHistory = data.messages;
        renderHistory(chatHistory);
      } catch (error) {
        showError(error instanceof Error ? error.message : localized("chatClearError", "Could not clear chat."));
      } finally {
        clearButton.disabled = false;
      }
    });
  }
})();
