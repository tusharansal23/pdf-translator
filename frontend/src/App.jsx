import { useState, useEffect } from "react";
import { initializePaddle } from "@paddle/paddle-js";

import Header from "./components/Header";
import FileUpload from "./components/FileUpload";
import LanguageSelector from "./components/LanguageSelector";
import PDFViewer from "./components/PDFViewer";
import Login from "./components/Login";
import Register from "./components/Register";
import { useAuth } from "./context/AuthContext";
import Pricing from "./components/Pricing";
import PrivacyPolicy from "./components/PrivacyPolicy";
import TermsOfService from "./components/TermsOfService";
import RefundPolicy from "./components/RefundPolicy";

import "./App.css";

function App() {
  const getPageFromPath = () => {
    const path = window.location.pathname.replace(/\/+$/, "") || "/";

    const routes = {
      "/": "home",
      "/pricing": "pricing",
      "/privacy": "privacy",
      "/terms": "terms",
      "/refund-policy": "refund",
    };

    return routes[path] || "home";
  };
  function navigateTo(nextPage) {
    const routes = {
      home: "/",
      pricing: "/pricing",
      privacy: "/privacy",
      terms: "/terms",
      refund: "/refund-policy",
    };

    window.history.pushState({}, "", routes[nextPage] || "/");
    setPage(nextPage);
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  useEffect(() => {
    function handlePopState() {
      setPage(getPageFromPath());
    }

    window.addEventListener("popstate", handlePopState);

    return () => {
      window.removeEventListener("popstate", handlePopState);
    };
  }, []);

  const [page, setPage] = useState(getPageFromPath);

  const [file, setFile] = useState(null);
  const [targetLanguage, setTargetLanguage] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [sourceLanguage, setSourceLanguage] = useState(null);
  const [detecting, setDetecting] = useState(false);
  const [currentPage, setCurrentPage] = useState(1);
  const [zoom, setZoom] = useState(1);
  const [rotation, setRotation] = useState(0);
  const [scrollTop, setScrollTop] = useState(0);
  const { token, isAuthenticated } = useAuth();
  const { getUsage } = useAuth();
  const [translatedPdfUrl, setTranslatedPdfUrl] = useState(null);

  const API_URL = import.meta.env.VITE_API_BASE_URL;

  useEffect(() => {
    return () => {
      if (translatedPdfUrl) {
        window.URL.revokeObjectURL(translatedPdfUrl);
      }
    };
  }, [translatedPdfUrl]);

  function goHome() {
    navigateTo("home");
  }

  function handleAuthSuccess() {
    setPage("home");
    setError("");
    window.scrollTo({ top: 0, behavior: "smooth" });
  }


  async function handleSelectPlan(plan) {
    if (plan === "free") {
      if (isAuthenticated) {
        goHome();
      } else {
        setPage("register");
      }
      return;
    }

    if (!isAuthenticated || !token) {
      setPage("login");
      return;
    }

    if (!["pro", "business"].includes(plan)) {
      return;
    }

    try {
      const clientToken = import.meta.env.VITE_PADDLE_CLIENT_TOKEN;

      if (!clientToken) {
        throw new Error("Paddle client token is missing.");
      }

      if (!window.pdfTranslatePaddlePromise) {
        window.pdfTranslatePaddlePromise = initializePaddle({
          environment: "production",
          token: clientToken,
        }).catch((err) => {
          window.pdfTranslatePaddlePromise = null;
          throw err;
        });
      }

      const paddle = await window.pdfTranslatePaddlePromise;

      if (!paddle) {
        throw new Error("Unable to initialize Paddle checkout.");
      }

      const response = await fetch(`${API_URL}/paddle/create-checkout`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({ plan }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Unable to create checkout.");
      }

      if (data.action === "updated") {
        alert(
          "Your plan change was accepted by Paddle. Your account details will update shortly."
        );
        goHome();
        return;
      }

      if (data.action === "unchanged") {
        alert(data.message || "You are already subscribed to this plan.");
        return;
      }

      if (data.action !== "checkout" || !data.transaction_id) {
        throw new Error("Unable to process your subscription request.");
      }

      paddle.Checkout.open({
        transactionId: data.transaction_id,
      });
    } catch (err) {
      console.error("Paddle checkout error:", err);
      alert(err.message || "Unable to open checkout. Please try again.");
    }
  }


  async function handleFileChange(selectedFile) {
    setError("");
    setSuccess("");
    setSourceLanguage(null);
    setTranslatedPdfUrl(null);
    setRotation(0);
    setScrollTop(0);

    if (!selectedFile) {
      setFile(null);
      return;
    }

    if (
      selectedFile.type !== "application/pdf" &&
      !selectedFile.name.toLowerCase().endsWith(".pdf")
    ) {
      setError("Please select a PDF file.");
      setFile(null);
      return;
    }

    if (selectedFile.size > 20 * 1024 * 1024) {
      setError("File size must not exceed 20 MB.");
      setFile(null);
      return;
    }

    setFile(selectedFile);
    setCurrentPage(1);
    setZoom(1);
    setDetecting(true);

    try {
      const formData = new FormData();
      formData.append("file", selectedFile);

      const response = await fetch(
        `${API_URL}/detect-language`,
        {
          method: "POST",
          body: formData,
        }
      );

      if (!response.ok) {
        throw new Error("Language detection failed.");
      }

      const result = await response.json();
      setSourceLanguage(result);
    } catch (err) {
      setError(err.message);
    } finally {
      setDetecting(false);
    }
  }

  async function handleTranslate() {
    if (!isAuthenticated) {
      setPage("login");
      return;
    }
    
    if (!file || !targetLanguage) {
      setError("Please upload a PDF and select a language.");
      return;
    }

    setLoading(true);
    setError("");
    setSuccess("");

    try {
      const formData = new FormData();

      formData.append("file", file);
      formData.append("target_language", targetLanguage);

      const response = await fetch(
        `${API_URL}/translate-pdf/download`,
        {
          method: "POST",
          headers: {
            Authorization: `Bearer ${token}`,
          },
          body: formData,
        }
      );

      if (!response.ok) {
        let message = "Translation failed.";

        try {
          const result = await response.json();
          message = result.detail || message;
        } catch {
          // Keep default message.
        }

        throw new Error(message);
      }

      const blob = await response.blob();

      if (blob.size === 0) {
        throw new Error("The generated PDF is empty.");
      }

      const previewUrl = window.URL.createObjectURL(blob);

      setTranslatedPdfUrl(previewUrl);

      const link = document.createElement("a");
      link.href = previewUrl;
      link.download = `translated_${file.name}`;

      document.body.appendChild(link);
      link.click();
      link.remove();

      setSuccess("Your translated PDF is ready and has been downloaded!");

      try {
        await getUsage();
      } catch (usageError) {
        console.error("Could not refresh translation usage:", usageError);
      }
    } catch (err) {
      setError(err.message || "Something went wrong.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app">
      <Header
        onLogin={() => navigateTo("login")}
        onRegister={() => navigateTo("register")}
        onPricing={() => navigateTo("pricing")}
      />

      {page === "login" && (
        <main className="auth-section">
          <Login
            onSwitch={() => setPage("register")}
            onSuccess={handleAuthSuccess}
          />
        </main>
      )}

      {page === "register" && (
        <main className="auth-section">
          <Register
            onSwitch={() => setPage("login")}
            onSuccess={handleAuthSuccess}
          />
        </main>
      )}


      {page === "pricing" && (
        <Pricing
          onSelectPlan={handleSelectPlan}
          onHome={goHome}
        />
      )}


      {page === "home" && (
        <main className="main-container">
          <section className="hero">
            <div className="hero-badge">
              ✦ Smart PDF Translation
            </div>

            <h1>
              Your documents,
              <br />
              <span>in every language.</span>
            </h1>

            <p>
              Translate PDF documents while keeping their original
              formatting, structure and style.
            </p>
          </section>

          <section className="translator-card">
            <div className="card-heading">
              <div>
                <h2>Translate your PDF</h2>
                <p>Upload your document and choose a language.</p>
              </div>

              <div className="secure-badge">
                🔒 Secure upload
              </div>
            </div>

            <FileUpload
              file={file}
              onFileChange={handleFileChange}
            />

            <LanguageSelector
              targetLanguage={targetLanguage}
              setTargetLanguage={setTargetLanguage}
              sourceLanguage={sourceLanguage}
              detecting={detecting}
            />

            <button
              className="translate-button"
              onClick={handleTranslate}
              disabled={
                !file ||
                !targetLanguage ||
                loading ||
                detecting ||
                !sourceLanguage?.code
              }
            >
              {loading
                ? "Translating your PDF..."
                : "✦ Translate PDF"}
            </button>

            {loading && (
              <div className="loading-message">
                <div className="spinner"></div>
                <p>
                  Translating your document. This may take a moment.
                </p>
              </div>
            )}

            {error && (
              <div className="message error-message">
                {error}
              </div>
            )}

            {success && (
              <div className="message success-message">
                ✓ {success}
              </div>
            )}

            <p className="privacy-note">
              Your document is processed securely.
            </p>
          </section>

          {file && (
            <section className="preview-section">
              <div className="preview-heading">
                <div>
                  <h2>Document Preview</h2>
                  <p>
                    Preview your original document and compare it with
                    the translated version.
                  </p>
                </div>
              </div>

              <div
                className={`preview-grid ${
                  translatedPdfUrl ? "has-translation" : ""
                }`}
              >
                <div className="preview-column">
                  <PDFViewer
                    file={file}
                    title="Original PDF"
                    pageNumber={currentPage}
                    setPageNumber={setCurrentPage}
                    scale={zoom}
                    setScale={setZoom}
                    rotation={rotation}
                    setRotation={setRotation}
                    scrollTop={scrollTop}
                    setScrollTop={setScrollTop}
                  />
                </div>

                {translatedPdfUrl && (
                  <div className="preview-column">
                    <PDFViewer
                      file={translatedPdfUrl}
                      title="Translated PDF"
                      pageNumber={currentPage}
                      setPageNumber={setCurrentPage}
                      scale={zoom}
                      setScale={setZoom}
                      rotation={rotation}
                      setRotation={setRotation}
                      scrollTop={scrollTop}
                      setScrollTop={setScrollTop}
                    />
                  </div>
                )}
              </div>

              {!translatedPdfUrl && (
                <p className="preview-hint">
                  Your translated PDF preview will appear here after translation.
                </p>
              )}
            </section>
          )}

          <section className="features" id="features">
            <div>
              <span>01</span>
              <h3>Smart Translation</h3>
              <p>
                Translate documents using Google Cloud Translation.
              </p>
            </div>

            <div>
              <span>02</span>
              <h3>Style Preservation</h3>
              <p>
                Retain font sizes, colours, bold and italic styling.
              </p>
            </div>

            <div>
              <span>03</span>
              <h3>Quick Download</h3>
              <p>
                Download your translated document as a PDF.
              </p>
            </div>
          </section>
        </main>
      )}

      {page === "privacy" && (
        <PrivacyPolicy onHome={goHome} />
      )}

      {page === "terms" && (
        <TermsOfService onHome={goHome} />
      )}

      {page === "refund" && (
        <RefundPolicy onHome={goHome} />
      )}


      <footer>
        <span>© 2026 PDFTranslate. All rights reserved.</span>

        <div className="footer-links">
          <button onClick={() => navigateTo("privacy")}>
            Privacy Policy
          </button>
          <button onClick={() => navigateTo("terms")}>
            Terms of Service
          </button>
          <button onClick={() => navigateTo("refund")}>
            Refund Policy
          </button>
        </div>
      </footer>
    </div>
  );
}

export default App;