import { useAuth } from "../context/AuthContext";

function Header({ onLogin, onRegister, onHome, onPricing }) {
  const {
    user,
    usage,
    usageLoading,
    isAuthenticated,
    logout,
  } = useAuth();

  function handleLogout() {
    logout();
    onHome();
  }

  return (
    <header className="header">
      <div className="logo" onClick={onHome} style={{ cursor: "pointer" }}>
        <div className="logo-icon">P</div>
        <span>
          PDF<span className="accent">Translate</span>
        </span>
      </div>

      <nav>
        <a href="#features">Features</a>
        <a href="#how-it-works">How it works</a>
        <button className="pricing-nav-link" onClick={onPricing}>
          Pricing
        </button>
      </nav>

      <div className="header-actions">
        {isAuthenticated ? (
          <>
            <div className="usage-badge">
              <span className="usage-plan">
                {usage?.plan
                  ? usage.plan.charAt(0).toUpperCase() + usage.plan.slice(1)
                  : "Account"}{" "}
                Plan
              </span>

              <span className="usage-count">
                {usageLoading
                  ? "Loading usage..."
                  : usage
                    ? `${usage.translations_used}/${usage.translation_limit} used`
                    : "Usage unavailable"}
              </span>
            </div>

            <span className="user-greeting">
              Hi, {user?.name?.split(" ")[0]}
            </span>

            <button className="header-button" onClick={handleLogout}>
              Logout
            </button>
          </>
        ) : (
          <>
            <button className="header-login" onClick={onLogin}>
              Login
            </button>

            <button className="header-button" onClick={onRegister}>
              Get Started
            </button>
          </>
        )}
      </div>
    </header>
  );
}

export default Header;