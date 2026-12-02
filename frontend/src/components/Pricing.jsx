function Pricing({ onSelectPlan, onHome }) {
  const plans = [
    {
      name: "Free",
      price: "0",
      period: "forever",
      description: "Explore PDFTranslate with essential features.",
      features: [
        "5 translations",
        "PDF files up to 20 MB",
        "PDF preview",
        "Formatting preservation",
        "Standard processing",
      ],
      button: "Get Started Free",
      popular: false,
      plan: "free",
    },
    {
      name: "Pro",
      price: "9",
      period: "per month",
      description: "For individuals who regularly work with PDFs.",
      features: [
        "100 translations per month",
        "PDF files up to 50 MB",
        "PDF preview",
        "Advanced formatting preservation",
        "Priority processing",
        "Translation history",
      ],
      button: "Choose Pro",
      popular: true,
      plan: "pro",
    },
    {
      name: "Business",
      price: "29",
      period: "per month",
      description: "For teams and businesses with larger workloads.",
      features: [
        "500 translations per month",
        "PDF files up to 100 MB",
        "PDF preview",
        "Advanced formatting preservation",
        "Priority processing",
        "Translation history",
        "Business support",
      ],
      button: "Choose Business",
      popular: false,
      plan: "business",
    },
  ];

  return (
    <main className="pricing-page">
      <section className="pricing-hero">
        <span className="pricing-eyebrow">SIMPLE & TRANSPARENT PRICING</span>

        <h1>
          Choose the right plan for <span>your documents</span>
        </h1>

        <p>
          Translate PDFs while preserving their original layout and formatting.
          Start for free and upgrade whenever you need more.
        </p>

        <div className="pricing-billing-note">
          <span className="billing-dot"></span>
          Flexible plans for individuals and businesses
        </div>
      </section>

      <section className="pricing-grid">
        {plans.map((plan) => (
          <article
            className={`pricing-card ${plan.popular ? "popular-plan" : ""}`}
            key={plan.plan}
          >
            {plan.popular && (
              <div className="popular-label">MOST POPULAR</div>
            )}

            <div className="pricing-card-heading">
              <h2>{plan.name}</h2>
              <p>{plan.description}</p>
            </div>

            <div className="pricing-amount">
              <span className="currency">$</span>
              <span className="price">{plan.price}</span>
              <span className="period">/{plan.period}</span>
            </div>

            <button
              className={`pricing-button ${
                plan.popular ? "pricing-button-primary" : ""
              }`}
              onClick={() => onSelectPlan(plan.plan)}
            >
              {plan.button}
            </button>

            <div className="pricing-divider"></div>

            <h3>What's included</h3>

            <ul className="pricing-features">
              {plan.features.map((feature) => (
                <li key={feature}>
                  <span className="feature-check">✓</span>
                  {feature}
                </li>
              ))}
            </ul>
          </article>
        ))}
      </section>

      <section className="pricing-footer">
        <h2>Not sure which plan to choose?</h2>
        <p>
          Start with the Free plan. You can upgrade as your translation needs
          grow.
        </p>
        <button onClick={onHome}>Back to PDF Translator</button>
      </section>
    </main>
  );
}

export default Pricing;