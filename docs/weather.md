# Weather information

The `/weather` page and dashboard weather card use Open-Meteo geocoding and
current-weather APIs. Open-Meteo's public endpoints used here do not require an
API key, so no weather credential is stored in the repository or sent to the
browser. The app links to Open-Meteo as the data source.

Enter a town, city, or region. The server resolves it through Open-Meteo
geocoding, requests current temperature, relative humidity, precipitation, and
weather code and wind speed for the returned coordinates, then displays only
fields present in the provider response. Missing rainfall or wind readings are
marked unavailable; they are not replaced with guessed values. Weather icons
are selected from the provider's weather code. Weather-related crop-care notes
are general reminders derived from reported conditions, not irrigation
schedules or field-level measurements.

The dashboard and weather page submit searches asynchronously, show a loading
state, and use the `GET /api/weather?location=Vijayawada` endpoint. It returns
the resolved location, temperature, humidity, wind speed, precipitation when
available, condition and icon,
provider observation time, crop-care reminders, and data source. Unknown places
return HTTP 404. Invalid inputs return HTTP 400. Provider or incomplete-data
failures return HTTP 502, and both pages show a clear error state instead of
fabricated readings.

Provider documentation: [Open-Meteo Forecast API](https://open-meteo.com/en/docs)
and [Geocoding API](https://open-meteo.com/en/docs/geocoding-api).
