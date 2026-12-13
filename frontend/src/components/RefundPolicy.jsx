function RefundPolicy({ onHome }) {
  return (
    <main className="legal-page">
      <div className="legal-container">
        <button className="legal-back" onClick={onHome}>
          ← Back to Home
        </button>

        <h1>Refund Policy</h1>
        <p>Effective Date: December 13, 2026</p>

        <section>
          <h2>1. Overview</h2>
          <p>
            PDFTranslate offers Free, Pro and Business subscription plans.
            This Refund Policy explains how refund requests for paid
            subscriptions are handled.
          </p>
        </section>

        <section>
          <h2>2. Payment Processing</h2>
          <p>
            Payments for PDFTranslate subscriptions are processed by Paddle,
            which acts as our Merchant of Record. Paddle may appear on your
            payment statement and handles applicable payment processing,
            taxes and refund administration.
          </p>
        </section>

        <section>
          <h2>3. Refund Requests</h2>
          <p>
            If you experience an accidental purchase, duplicate charge,
            unauthorized transaction or significant technical issue that
            prevents you from using the service, please contact us or submit
            a refund request through Paddle.
          </p>
          <p>
            Refund requests are reviewed individually, taking into account
            applicable consumer protection laws and the circumstances of
            the purchase.
          </p>
        </section>

        <section>
          <h2>4. Subscription Cancellation</h2>
          <p>
            You may cancel your subscription using the available
            subscription-management options. Cancellation generally stops
            future renewals but does not automatically refund a payment
            that has already been processed.
          </p>
          <p>
            Your access to paid features may continue until the end of the
            current billing period, depending on the subscription terms.
          </p>
        </section>

        <section>
          <h2>5. Duplicate or Incorrect Charges</h2>
          <p>
            If you believe you have been charged more than once or charged
            incorrectly, contact us with the relevant transaction details
            so the issue can be investigated.
          </p>
        </section>

        <section>
          <h2>6. Technical Issues</h2>
          <p>
            If a technical problem prevents a paid feature from working,
            contact our support team. We will investigate the issue and
            work toward an appropriate resolution, which may include a
            refund where applicable.
          </p>
        </section>

        <section>
          <h2>7. How to Request a Refund</h2>
          <p>
            You can contact our support team at:
            support@ansallabs.xyz
          </p>
          <p>
            Please include your account email address, transaction
            reference and a brief description of the issue. Do not send
            complete payment card details.
          </p>
          <p>
            You may also use the refund or support options provided by
            Paddle for your transaction.
          </p>
        </section>

        <section>
          <h2>8. Applicable Consumer Rights</h2>
          <p>
            This policy does not limit any mandatory refund or cancellation
            rights you may have under applicable consumer protection laws.
            Where applicable law provides stronger rights, those rights
            will take precedence.
          </p>
        </section>

        <section>
          <h2>9. Changes to This Policy</h2>
          <p>
            We may update this Refund Policy from time to time. Any changes
            will be published on this page with a revised effective date.
          </p>
        </section>

        <section>
          <h2>10. Contact</h2>
          <p>
            Service operator: Tushar Ansal (individual proprietor operating under the Ansallabs brand)
          </p>
          <p>
            Support email: support@ansallabs.xyz
          </p>
        </section>
      </div>
    </main>
  );
}

export default RefundPolicy;
