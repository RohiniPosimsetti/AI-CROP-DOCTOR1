(() => {
  const dashboard = document.querySelector("#dashboard-weather");
  const weatherForm = document.querySelector("#weather-search-form");
  if (!dashboard && !weatherForm) return;

  const isDashboard = Boolean(dashboard);
  const form = isDashboard ? document.querySelector("#dashboard-weather-form") : weatherForm;
  const input = isDashboard
    ? document.querySelector("#dashboard-city")
    : document.querySelector("#city");
  const result = isDashboard
    ? document.querySelector("#dashboard-weather-result")
    : document.querySelector("#weather-page-result");
  const language = document.documentElement.lang === "te" ? "te" : "en";
  const copy = {
    en: {
      loading: "Loading current conditions…",
      notFound: "No matching location was found. Check the spelling and try again.",
      unavailable: "The weather service is temporarily unavailable. Please try again.",
      invalidData: "Current weather data is unavailable for this location.",
      failed: "Could not load weather information. Please try again.",
      temperature: "Temperature",
      humidity: "Humidity",
      windSpeed: "Wind speed",
      condition: "Conditions",
      precipitation: "Current precipitation",
      notAvailable: "Not available",
      guidance: "General crop-care guidance",
      source: "Source",
      observed: "Observed",
      currentConditions: "CURRENT CONDITIONS",
      weatherFor: "Weather for",
      details: "Open weather details"
    },
    te: {
      loading: "ప్రస్తుత వాతావరణ వివరాలు తెస్తున్నాం…",
      notFound: "ఈ ప్రాంతం కనబడలేదు. పేరు సరిచూసి మళ్లీ ప్రయత్నించండి.",
      unavailable: "వాతావరణ సేవ తాత్కాలికంగా అందుబాటులో లేదు. మళ్లీ ప్రయత్నించండి.",
      invalidData: "ఈ ప్రాంతానికి ప్రస్తుత వాతావరణ వివరాలు అందుబాటులో లేవు.",
      failed: "వాతావరణ వివరాలు పొందలేకపోయాం. మళ్లీ ప్రయత్నించండి.",
      temperature: "ఉష్ణోగ్రత",
      humidity: "తేమ",
      windSpeed: "గాలి వేగం",
      condition: "వాతావరణ పరిస్థితి",
      precipitation: "ప్రస్తుత వర్షపాతం",
      notAvailable: "అందుబాటులో లేదు",
      guidance: "సాధారణ పంట సంరక్షణ సూచనలు",
      source: "మూలం",
      observed: "సమయం",
      currentConditions: "ప్రస్తుత వాతావరణ పరిస్థితులు",
      weatherFor: "వాతావరణం",
      details: "వాతావరణ వివరాలు తెరవండి"
    }
  }[language];

  const element = (tagName, className, value) => {
    const node = document.createElement(tagName);
    if (className) node.className = className;
    if (value !== undefined) node.textContent = value;
    return node;
  };

  const renderWeather = (data) => {
    result.replaceChildren();
    const locationName = [
      data.location.name,
      data.location.admin1,
      data.location.country
    ].filter(Boolean).join(", ");
    const icon = element(
      "span",
      isDashboard ? "weather-inline-icon" : "weather-sun",
      data.condition_icon || "☁️"
    );
    icon.setAttribute("aria-hidden", "true");
    const heading = element(
      isDashboard ? "h3" : "h2",
      isDashboard ? "dashboard-weather-location" : "",
      locationName
    );
    if (isDashboard) heading.prepend(icon);
    const observed = element(
      "p",
      "weather-observed",
      `${copy.observed}: ${data.observed_at}${data.location.timezone ? ` (${data.location.timezone})` : ""}`
    );
    const metrics = element(
      "div",
      isDashboard ? "dashboard-weather-metrics" : "weather-metrics"
    );
    const values = [
      [copy.temperature, `${data.temperature.value} ${data.temperature.unit}`],
      [copy.humidity, `${data.humidity.value} ${data.humidity.unit}`],
      [
        copy.windSpeed,
        data.wind_speed
          ? `${data.wind_speed.value} ${data.wind_speed.unit}`
          : copy.notAvailable
      ],
      [copy.condition, data.condition],
      [
        copy.precipitation,
        data.precipitation
          ? `${data.precipitation.amount} ${data.precipitation.unit}`
          : copy.notAvailable
      ]
    ];
    values.forEach(([label, value]) => {
      const metric = element(
        "div",
        isDashboard ? "dashboard-weather-metric" : ""
      );
      metric.append(element("span", "", label), element("strong", "", value));
      metrics.append(metric);
    });
    if (isDashboard) {
      const guidanceTitle = element("h4", "", copy.guidance);
      const guidance = element("ul", "weather-guidance-list");
      data.guidance.forEach((tip) => guidance.append(element("li", "", tip)));
      const source = element("p", "weather-source", `${copy.source}: ${data.source}`);
      const detailLink = element("a", "text-link", `${copy.details} →`);
      detailLink.href = `${dashboard.dataset.weatherPageUrl}?city=${encodeURIComponent(input.value.trim())}`;
      result.append(heading, observed, metrics, guidanceTitle, guidance, source, detailLink);
      return;
    }

    const current = element("section", "weather-current");
    const title = element("div", "");
    title.append(
      element("p", "eyebrow", copy.currentConditions),
      heading,
      observed
    );
    const currentHeading = element("div", "weather-current-heading");
    currentHeading.append(icon, title);
    const guidance = element("div", "weather-guidance");
    guidance.append(element("h3", "", copy.guidance));
    const guidanceList = element("ul", "");
    data.guidance.forEach((tip) => guidanceList.append(element("li", "", tip)));
    guidance.append(guidanceList);
    const source = element("p", "weather-source", `${copy.source}: `);
    const sourceLink = element("a", "", data.source);
    sourceLink.href = data.source_url;
    sourceLink.target = "_blank";
    sourceLink.rel = "noopener noreferrer";
    source.append(sourceLink);
    current.append(currentHeading, metrics, guidance, source);
    result.append(current);
  };

  const showError = (error) => {
    const message = {
      location_not_found: copy.notFound,
      weather_provider_error: copy.unavailable,
      weather_data_error: copy.invalidData,
      empty_location: copy.failed,
      location_too_long: copy.failed
    }[error.code] || copy.failed;
    if (isDashboard) {
      result.replaceChildren(element("p", "weather-error-message", message));
      return;
    }
    const errorState = element("div", "weather-empty weather-error-state");
    errorState.setAttribute("role", "alert");
    errorState.append(
      element("span", "weather-sun", "!"),
      element("p", "eyebrow", "WEATHER LOOKUP ISSUE"),
      element("h2", "", `${copy.weatherFor} ${input.value.trim()}`),
      element("p", "", message)
    );
    result.replaceChildren(errorState);
  };

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const location = input.value.trim();
    if (!location) return;
    const button = form.querySelector("button");
    button.disabled = true;
    result.setAttribute("aria-busy", "true");
    result.replaceChildren(element("p", "weather-placeholder", copy.loading));
    try {
      const response = await fetch(
        `${isDashboard ? dashboard.dataset.weatherUrl : form.dataset.weatherUrl}?location=${encodeURIComponent(location)}`,
        { headers: { Accept: "application/json" } }
      );
      const data = await response.json();
      if (!response.ok) {
        showError(data);
        return;
      }
      renderWeather(data);
    } catch {
      result.replaceChildren(element("p", "weather-error-message", copy.failed));
    } finally {
      result.removeAttribute("aria-busy");
      button.disabled = false;
    }
  });
})();
