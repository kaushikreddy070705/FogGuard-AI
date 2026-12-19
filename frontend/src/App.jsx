
import { useEffect, useState } from "react";
import {
  CloudFog,
  Activity,
  Wind,
  Droplets,
  Thermometer,
  Gauge,
  RefreshCw,
  AlertTriangle,
  CheckCircle2,
  Clock3,
  ArrowUpRight,
  Sun,
  Moon,
  MapPin,
  CloudDownload,
} from "lucide-react";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

import "./App.css";

const API_URL =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8001";

const THREE_HOURS_MS = 3 * 60 * 60 * 1000;

function getLocalDateTime() {
  const date = new Date();
  date.setMinutes(date.getMinutes() - date.getTimezoneOffset());
  return date.toISOString().slice(0, 16);
}

function toLocalIsoString(date) {
  const offset = -date.getTimezoneOffset();
  const sign = offset >= 0 ? "+" : "-";
  const hours = String(Math.floor(Math.abs(offset) / 60)).padStart(2, "0");
  const minutes = String(Math.abs(offset) % 60).padStart(2, "0");

  const local = new Date(
    date.getTime() - date.getTimezoneOffset() * 60000
  ).toISOString().slice(0, 19);

  return `${local}${sign}${hours}:${minutes}`;
}

function isoToLocalInput(value) {
  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    throw new Error("Weather provider returned an invalid timestamp.");
  }

  date.setMinutes(date.getMinutes() - date.getTimezoneOffset());
  return date.toISOString().slice(0, 16);
}

function createInitialForm() {
  return {
    observedAt: getLocalDateTime(),
    temperature: "",
    dewPoint: "",
    humidity: "",
    windSpeed: "",
    windDirection: "",
    previousTemperature: "",
    previousDewPoint: "",
    previousHumidity: "",
    previousWindSpeed: "",
  };
}

function MetricCard({ icon: Icon, label, value, unit }) {
  return (
    <div className="metric-card">
      <div className="metric-top">
        <span>{label}</span>
        <Icon size={19} />
      </div>
      <div className="metric-value">
        {value}
        <span>{unit}</span>
      </div>
    </div>
  );
}

function InputField({ label, name, value, onChange, min, max, step = "any" }) {
  return (
    <div className="field-group">
      <label className="field-label" htmlFor={name}>
        {label}
      </label>
      <input
        id={name}
        className="form-input"
        type="number"
        name={name}
        value={value}
        onChange={onChange}
        min={min}
        max={max}
        step={step}
        required
      />
    </div>
  );
}

function App() {
  const [theme, setTheme] = useState(() => {
    try {
      return localStorage.getItem("fogguard-theme") || "dark";
    } catch {
      return "dark";
    }
  });

  const [form, setForm] = useState(createInitialForm);

  const [location, setLocation] = useState({
    name: "Tirupati",
    latitude: "13.6288",
    longitude: "79.4192",
  });

  const [health, setHealth] = useState("checking");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [weatherLoading, setWeatherLoading] = useState(false);
  const [error, setError] = useState("");
  const [weatherMessage, setWeatherMessage] = useState("");
  const [weatherSource, setWeatherSource] = useState("");
  const [weatherTimes, setWeatherTimes] = useState(null);

  useEffect(() => {
    document.documentElement.dataset.theme = theme;

    try {
      localStorage.setItem("fogguard-theme", theme);
    } catch {
      // Theme remains available during this session.
    }
  }, [theme]);

  useEffect(() => {
    let active = true;

    async function checkHealth() {
      try {
        const response = await fetch(`${API_URL}/health`);
        if (!response.ok) throw new Error("Backend unavailable");

        const data = await response.json();

        if (active) {
          setHealth(data.model_loaded ? "online" : "model-unavailable");
        }
      } catch {
        if (active) setHealth("offline");
      }
    }

    checkHealth();

    return () => {
      active = false;
    };
  }, []);

  function updateField(event) {
    const { name, value } = event.target;

    setForm((old) => ({
      ...old,
      [name]: value,
    }));

    setResult(null);
    setError("");
  }

  function updateLocation(event) {
    const { name, value } = event.target;

    setLocation((old) => ({
      ...old,
      [name]: value,
    }));

    setWeatherMessage("");
    setError("");
  }

  function toggleTheme() {
    setTheme((old) => (old === "dark" ? "light" : "dark"));
  }

  async function fetchWeather() {
    setWeatherLoading(true);
    setWeatherMessage("");
    setWeatherSource("");
    setWeatherTimes(null);
    setError("");
    setResult(null);

    try {
      const latitude = Number(location.latitude);
      const longitude = Number(location.longitude);

      if (
        location.latitude.trim() === "" ||
        !Number.isFinite(latitude) ||
        latitude < -90 ||
        latitude > 90
      ) {
        throw new Error("Latitude must be between -90 and 90.");
      }

      if (
        location.longitude.trim() === "" ||
        !Number.isFinite(longitude) ||
        longitude < -180 ||
        longitude > 180
      ) {
        throw new Error("Longitude must be between -180 and 180.");
      }

      const params = new URLSearchParams({
        latitude: String(latitude),
        longitude: String(longitude),
      });

      const response = await fetch(
        `${API_URL}/weather/observations?${params.toString()}`
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Weather service request failed."
        );
      }

      const current = data.current_weather;
      const previous = data.previous_weather;

      if (!current || !previous) {
        throw new Error("Weather provider returned incomplete observations.");
      }

      const currentTime = new Date(current.observed_at);
      const previousTime = new Date(previous.observed_at);

      if (
        Number.isNaN(currentTime.getTime()) ||
        Number.isNaN(previousTime.getTime()) ||
        currentTime.getTime() - previousTime.getTime() !== THREE_HOURS_MS
      ) {
        throw new Error(
          "Weather observations are not exactly three hours apart."
        );
      }

      const currentWindDirection = Number(current.wind_direction_degrees);

      if (
        current.wind_direction_degrees === null ||
        current.wind_direction_degrees === undefined ||
        !Number.isFinite(currentWindDirection) ||
        currentWindDirection < 0 ||
        currentWindDirection >= 360
      ) {
        throw new Error(
          "Current wind direction is missing or invalid. Prediction requires a valid current wind direction."
        );
      }

      const requiredValues = [
        current.temperature,
        current.dew_point_temperature,
        current.relative_humidity,
        current.wind_speed,
        previous.temperature,
        previous.dew_point_temperature,
        previous.relative_humidity,
        previous.wind_speed,
      ];

      if (!requiredValues.every((value) => Number.isFinite(Number(value)))) {
        throw new Error("Weather provider returned incomplete numeric data.");
      }

      setForm((old) => ({
        ...old,
        observedAt: isoToLocalInput(current.observed_at),
        temperature: String(current.temperature),
        dewPoint: String(current.dew_point_temperature),
        humidity: String(current.relative_humidity),
        windSpeed: String(current.wind_speed),
        windDirection: String(currentWindDirection),
        previousTemperature: String(previous.temperature),
        previousDewPoint: String(previous.dew_point_temperature),
        previousHumidity: String(previous.relative_humidity),
        previousWindSpeed: String(previous.wind_speed),
      }));

      setWeatherSource(data.source || "Weather provider");

      setWeatherTimes({
        current: current.observed_at,
        previous: previous.observed_at,
      });

      setWeatherMessage(
        `Weather estimates successfully loaded for ${location.name || "selected location"}. Review the observations before prediction.`
      );
    } catch (err) {
      setWeatherMessage(err.message || "Unable to fetch weather data.");
    } finally {
      setWeatherLoading(false);
    }
  }

  async function handlePrediction(event) {
    event.preventDefault();

    setLoading(true);
    setError("");
    setResult(null);

    try {
      if (health !== "online") {
        throw new Error("Backend or prediction model is unavailable.");
      }

      const fields = [
        "temperature",
        "dewPoint",
        "humidity",
        "windSpeed",
        "windDirection",
        "previousTemperature",
        "previousDewPoint",
        "previousHumidity",
        "previousWindSpeed",
      ];

      const values = {};

      for (const field of fields) {
        if (
          form[field].trim() === "" ||
          !Number.isFinite(Number(form[field]))
        ) {
          throw new Error("Please complete all weather fields with valid numbers.");
        }

        values[field] = Number(form[field]);
      }

      if (
        values.temperature < -100 ||
        values.temperature > 70 ||
        values.previousTemperature < -100 ||
        values.previousTemperature > 70
      ) {
        throw new Error("Temperature must be between -100°C and 70°C.");
      }

      if (
        values.dewPoint < -100 ||
        values.dewPoint > 70 ||
        values.previousDewPoint < -100 ||
        values.previousDewPoint > 70
      ) {
        throw new Error("Dew point must be between -100°C and 70°C.");
      }

      if (values.dewPoint > values.temperature) {
        throw new Error("Current dew point cannot exceed temperature.");
      }

      if (values.previousDewPoint > values.previousTemperature) {
        throw new Error("Previous dew point cannot exceed temperature.");
      }

      if (
        values.humidity < 0 ||
        values.humidity > 100 ||
        values.previousHumidity < 0 ||
        values.previousHumidity > 100
      ) {
        throw new Error("Humidity must be between 0% and 100%.");
      }

      if (values.windSpeed < 0 || values.previousWindSpeed < 0) {
        throw new Error("Wind speed cannot be negative.");
      }

      if (values.windDirection < 0 || values.windDirection >= 360) {
        throw new Error("Wind direction must be from 0° to less than 360°.");
      }

      const currentDate = new Date(form.observedAt);

      if (Number.isNaN(currentDate.getTime())) {
        throw new Error("Please provide a valid observation date and time.");
      }

      const previousDate = new Date(
        currentDate.getTime() - THREE_HOURS_MS
      );

      const payload = {
        current_weather: {
          observed_at: toLocalIsoString(currentDate),
          temperature: values.temperature,
          dew_point_temperature: values.dewPoint,
          relative_humidity: values.humidity,
          wind_speed: values.windSpeed,
          wind_direction_degrees: values.windDirection,
        },
        previous_weather: {
          observed_at: toLocalIsoString(previousDate),
          temperature: values.previousTemperature,
          dew_point_temperature: values.previousDewPoint,
          relative_humidity: values.previousHumidity,
          wind_speed: values.previousWindSpeed,
        },
      };

      const response = await fetch(`${API_URL}/predict`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(payload),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Prediction request was rejected."
        );
      }

      if (
        !data.predicted_risk ||
        !data.class_probabilities ||
        !["HIGH", "MODERATE", "LOW"].every(
          (key) =>
            Number.isFinite(Number(data.class_probabilities[key]))
        )
      ) {
        throw new Error("The backend returned an unexpected prediction.");
      }

      setResult(data);
    } catch (err) {
      setError(err.message || "Unable to generate prediction.");
    } finally {
      setLoading(false);
    }
  }

  const probabilityData = result
    ? ["HIGH", "MODERATE", "LOW"].map((risk) => ({
      name: risk,
      probability: Number(
        (Number(result.class_probabilities[risk]) * 100).toFixed(2)
      ),
    }))
    : [];

  const riskClass = result?.predicted_risk?.toLowerCase();

  return (
    <div className={`app-shell theme-${theme}`}>
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-icon">
            <CloudFog size={25} />
          </div>
          <div>
            <h2>FOGGUARD</h2>
            <span>AI INTELLIGENCE</span>
          </div>
        </div>

        <div className="sidebar-section">WORKSPACE</div>

        <div className="nav-item active">
          <Gauge size={18} />
          Dashboard
        </div>

        <div className="sidebar-bottom">
          <div className="model-status">
            <span className={`status-dot ${health}`} />
            <div>
              <strong>Backend status</strong>
              <span>
                {health === "online"
                  ? "Model connected"
                  : health === "checking"
                    ? "Checking connection..."
                    : health === "model-unavailable"
                      ? "Model unavailable"
                      : "Backend offline"}
              </span>
            </div>
          </div>

          <div className="sidebar-footer">
            RANDOM FOREST V2
            <br />
            EXPERIMENTAL MODEL
          </div>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <div className="breadcrumb">
            Workspace <span>/</span> Dashboard
          </div>

          <div className="topbar-right">
            <button
              className="theme-toggle"
              onClick={toggleTheme}
              type="button"
            >
              {theme === "dark" ? <Sun size={17} /> : <Moon size={17} />}
              <span>{theme === "dark" ? "Light mode" : "Dark mode"}</span>
            </button>

            <span className="live-indicator">
              <span className={`status-dot ${health}`} />
              SYSTEM MONITOR
            </span>

            <div className="avatar">FG</div>
          </div>
        </header>

        <section className="page-heading">
          <div>
            <div className="eyebrow">WEATHER INTELLIGENCE PLATFORM</div>
            <h1>Visibility Risk Dashboard</h1>
            <p>
              Analyze atmospheric conditions and estimate visibility risk
              three hours ahead.
            </p>
          </div>

          <div className="model-badge">
            <Activity size={16} />
            Random Forest V2
          </div>
        </section>

        <section className="metrics-grid">
          <MetricCard
            icon={Thermometer}
            label="Temperature"
            value={form.temperature || "--"}
            unit="°C"
          />
          <MetricCard
            icon={Droplets}
            label="Humidity"
            value={form.humidity || "--"}
            unit="%"
          />
          <MetricCard
            icon={Wind}
            label="Wind speed"
            value={form.windSpeed || "--"}
            unit="m/s"
          />
          <MetricCard
            icon={Clock3}
            label="Forecast horizon"
            value="03"
            unit="hours"
          />
        </section>

        <div className="dashboard-grid">
          <section className="panel input-panel">
            <div className="panel-heading">
              <div>
                <div className="eyebrow">INPUT CONFIGURATION</div>
                <h2>Weather observations</h2>
              </div>
              <div className="panel-icon">
                <CloudFog size={20} />
              </div>
            </div>

            <form onSubmit={handlePrediction}>
              {/* LOCATION SECTION */}
              <div className="location-section">
                <div className="form-section-title">
                  <MapPin size={15} />
                  WEATHER LOCATION
                </div>

                <div className="location-grid">
                  <div className="field-group">
                    <label className="field-label" htmlFor="locationName">
                      Location name
                    </label>
                    <input
                      id="locationName"
                      className="form-input"
                      name="name"
                      value={location.name}
                      onChange={updateLocation}
                      placeholder="Enter location"
                    />
                  </div>

                  <div className="field-group">
                    <label className="field-label" htmlFor="latitude">
                      Latitude
                    </label>
                    <input
                      id="latitude"
                      className="form-input"
                      type="number"
                      step="any"
                      value={location.latitude}
                      onChange={updateLocation}
                      name="latitude"
                      min="-90"
                      max="90"
                      required
                    />
                  </div>

                  <div className="field-group">
                    <label className="field-label" htmlFor="longitude">
                      Longitude
                    </label>
                    <input
                      id="longitude"
                      className="form-input"
                      type="number"
                      step="any"
                      value={location.longitude}
                      onChange={updateLocation}
                      name="longitude"
                      min="-180"
                      max="180"
                      required
                    />
                  </div>
                </div>

                <button
                  type="button"
                  className="fetch-weather-button"
                  onClick={fetchWeather}
                  disabled={weatherLoading}
                >
                  {weatherLoading ? (
                    <>
                      <RefreshCw size={17} className="spin" />
                      FETCHING WEATHER...
                    </>
                  ) : (
                    <>
                      <CloudDownload size={17} />
                      FETCH LIVE WEATHER DATA
                    </>
                  )}
                </button>

                {weatherMessage && (
                  <div
                    className={`weather-message ${weatherSource ? "success-message" : "error-message"
                      }`}
                    role="status"
                  >
                    {weatherSource ? (
                      <CheckCircle2 size={16} />
                    ) : (
                      <AlertTriangle size={16} />
                    )}
                    <span>{weatherMessage}</span>
                  </div>
                )}

                {weatherSource && (
                  <div className="weather-source">
                    <MapPin size={13} />
                    Source: {weatherSource} · Weather-model estimates
                  </div>
                )}

                {weatherTimes && (
                  <div className="weather-times">
                    <span>
                      Current: {new Date(weatherTimes.current).toLocaleString()}
                    </span>
                    <span>
                      Previous: {new Date(weatherTimes.previous).toLocaleString()}
                    </span>
                  </div>
                )}
              </div>

              <div className="form-section-title">
                CURRENT OBSERVATION
              </div>

              <label className="field-label" htmlFor="observedAt">
                Observation date and time
              </label>
              <input
                id="observedAt"
                className="form-input"
                type="datetime-local"
                name="observedAt"
                value={form.observedAt}
                onChange={updateField}
                required
              />

              <div className="form-grid">
                <InputField
                  label="Temperature (°C)"
                  name="temperature"
                  value={form.temperature}
                  onChange={updateField}
                  min="-100"
                  max="70"
                />
                <InputField
                  label="Dew point (°C)"
                  name="dewPoint"
                  value={form.dewPoint}
                  onChange={updateField}
                  min="-100"
                  max="70"
                />
                <InputField
                  label="Humidity (%)"
                  name="humidity"
                  value={form.humidity}
                  onChange={updateField}
                  min="0"
                  max="100"
                />
                <InputField
                  label="Wind speed (m/s)"
                  name="windSpeed"
                  value={form.windSpeed}
                  onChange={updateField}
                  min="0"
                />
                <InputField
                  label="Wind direction (°)"
                  name="windDirection"
                  value={form.windDirection}
                  onChange={updateField}
                  min="0"
                  max="359.999"
                />
              </div>

              <div className="form-section-title previous-title">
                PREVIOUS OBSERVATION
                <span>3 HOURS EARLIER</span>
              </div>

              <div className="form-grid">
                <InputField
                  label="Temperature (°C)"
                  name="previousTemperature"
                  value={form.previousTemperature}
                  onChange={updateField}
                  min="-100"
                  max="70"
                />
                <InputField
                  label="Dew point (°C)"
                  name="previousDewPoint"
                  value={form.previousDewPoint}
                  onChange={updateField}
                  min="-100"
                  max="70"
                />
                <InputField
                  label="Humidity (%)"
                  name="previousHumidity"
                  value={form.previousHumidity}
                  onChange={updateField}
                  min="0"
                  max="100"
                />
                <InputField
                  label="Wind speed (m/s)"
                  name="previousWindSpeed"
                  value={form.previousWindSpeed}
                  onChange={updateField}
                  min="0"
                />
              </div>

              <div className="input-note">
                <AlertTriangle size={15} />
                <span>
                  Weather values are provider estimates. Review both
                  observations before requesting a prediction.
                </span>
              </div>

              <button
                className="predict-button"
                type="submit"
                disabled={loading || health !== "online"}
              >
                {loading ? (
                  <>
                    <RefreshCw className="spin" size={18} />
                    ANALYZING CONDITIONS...
                  </>
                ) : (
                  <>
                    GENERATE RISK PREDICTION
                    <ArrowUpRight size={18} />
                  </>
                )}
              </button>
            </form>
          </section>

          <div className="results-column">
            <section className="panel result-panel">
              <div className="panel-heading">
                <div>
                  <div className="eyebrow">PREDICTION OUTPUT</div>
                  <h2>Visibility risk assessment</h2>
                </div>
                <Activity size={20} />
              </div>

              {!result && !error && (
                <div className="empty-result">
                  <div className="empty-icon">
                    <CloudFog size={38} />
                  </div>
                  <h3>Awaiting analysis</h3>
                  <p>
                    Fetch weather observations or enter valid measurements
                    to generate an experimental visibility-risk prediction.
                  </p>
                </div>
              )}

              {error && (
                <div className="error-result">
                  <AlertTriangle size={26} />
                  <h3>Prediction unavailable</h3>
                  <p>{error}</p>
                </div>
              )}

              {result && (
                <div className={`risk-result ${riskClass}`}>
                  <div className="risk-label">PREDICTED RISK LEVEL</div>
                  <div className="risk-name">{result.predicted_risk}</div>
                  <div className="risk-description">
                    Three-hour-ahead visibility-risk classification
                  </div>
                  <div className="result-confirmation">
                    <CheckCircle2 size={16} />
                    Prediction returned successfully
                  </div>
                </div>
              )}
            </section>

            <section className="panel chart-panel">
              <div className="panel-heading">
                <div>
                  <div className="eyebrow">MODEL OUTPUT</div>
                  <h2>Class probability scores</h2>
                </div>
              </div>

              {result ? (
                <ResponsiveContainer width="100%" height={225}>
                  <BarChart
                    data={probabilityData}
                    layout="vertical"
                    margin={{ top: 5, right: 20, left: 15, bottom: 5 }}
                  >
                    <CartesianGrid
                      stroke="var(--chart-grid)"
                      strokeDasharray="3 3"
                      horizontal={false}
                    />
                    <XAxis
                      type="number"
                      domain={[0, 100]}
                      stroke="var(--chart-text)"
                      tick={{ fontSize: 11 }}
                      unit="%"
                    />
                    <YAxis
                      type="category"
                      dataKey="name"
                      stroke="var(--chart-text)"
                      tick={{ fontSize: 11 }}
                      width={85}
                    />
                    <Tooltip
                      formatter={(value) => [`${value}%`, "Model score"]}
                      contentStyle={{
                        background: "var(--tooltip-bg)",
                        border: "1px solid var(--border-color)",
                        borderRadius: "8px",
                        color: "var(--text-primary)",
                      }}
                    />
                    <Bar
                      dataKey="probability"
                      fill="#55b8b9"
                      radius={[0, 5, 5, 0]}
                      barSize={24}
                    />
                  </BarChart>
                </ResponsiveContainer>
              ) : (
                <div className="chart-placeholder">
                  <Activity size={30} />
                  <p>Probability scores will appear after prediction.</p>
                </div>
              )}

              <p className="chart-disclaimer">
                Model scores are not calibrated real-world probabilities.
              </p>
            </section>
          </div>
        </div>

        <footer className="dashboard-footer">
          <span>FOGGUARD AI · WEATHER INTELLIGENCE</span>
          <span>
            EXPERIMENTAL PROTOTYPE · NOT FOR ROAD-SAFETY DECISIONS
          </span>
        </footer>
      </main>
    </div>
  );
}

export default App;
