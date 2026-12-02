const languages = [
  { code: "hi", name: "Hindi" },
  { code: "pa", name: "Punjabi" },
  { code: "fr", name: "French" },
  { code: "de", name: "German" },
  { code: "es", name: "Spanish" },
  { code: "ar", name: "Arabic" },
  { code: "ja", name: "Japanese" },
  { code: "zh", name: "Chinese" },
  { code: "en", name: "English" }
];

function LanguageSelector({
  targetLanguage,
  setTargetLanguage,
  sourceLanguage,
  detecting
}) {
  return (
    <div className="language-section">

      <div className="language-box">
        <label>Translate from</label>

        <div className="language-value">
          <span>🌐</span>

          <span>
            {detecting
              ? "Detecting language..."
              : sourceLanguage?.language || "Upload a PDF"}
          </span>
        </div>
      </div>

      <div className="language-arrow">→</div>

      <div className="language-box">
        <label>Translate to</label>

        <select
          value={targetLanguage}
          onChange={(event) =>
            setTargetLanguage(event.target.value)
          }
        >
          <option value="">Select language</option>

          {languages.map((language) => (
            <option key={language.code} value={language.code}>
              {language.name}
            </option>
          ))}
        </select>
      </div>

    </div>
  );
}

export default LanguageSelector;