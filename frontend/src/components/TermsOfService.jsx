function TermsOfService({ onHome }) {
  return (
    <main className="legal-page">
      <div className="legal-container">
        <button className="legal-back" onClick={onHome}>
          ← Back to Home
        </button>

        <h1>Terms of Service</h1>
        <p>Effective Date: December 13, 2026</p>

        <section>
          <h2>1. Acceptance of Terms</h2>
          <p>
            By accessing or using PDFTranslate, you agree to these Terms of
            Service. If you do not agree, please do not use the service.
          </p>
        </section>

        <section>
          <h2>2. About PDFTranslate</h2>
          <p>
            PDFTranslate allows users to upload PDF documents, translate
            document text into a selected language, preview the result and
            download a translated PDF. Formatting preservation is provided
            where technically possible and is not guaranteed for every document.
          </p>
        </section>

        <section>
          <h2>3. User Accounts</h2>
          <p>
            You are responsible for providing accurate account information,
            maintaining the confidentiality of your login credentials and
            activities carried out through your account. You must notify us
            if you suspect unauthorized access.
          </p>
        </section>

        <section>
          <h2>4. Plans and Usage Limits</h2>
          <p>
            PDFTranslate offers Free, Pro and Business plans. Each plan has
            its own translation limits and file-size restrictions, which are
            displayed on our pricing page and may be updated from time to time.
          </p>
          <p>
            Translation limits apply according to the applicable billing
            period. Unused translations do not necessarily carry forward to
            the next billing period.
          </p>
        </section>

        <section>
          <h2>5. Payments and Subscriptions</h2>
          <p>
            Paid subscriptions are processed by Paddle, our payment service
            provider and Merchant of Record. Applicable prices, taxes and
            billing details are displayed during checkout.
          </p>
          <p>
            Subscriptions may renew automatically according to the billing
            terms presented at checkout. You can manage or cancel your
            subscription using the available subscription-management options.
          </p>
        </section>

        <section>
          <h2>6. Acceptable Use</h2>
          <p>You agree not to:</p>
          <ul>
            <li>Use the service for unlawful or fraudulent activities.</li>
            <li>Upload documents that you do not have the right to use.</li>
            <li>Attempt to disrupt, damage or gain unauthorized access to the service.</li>
            <li>Abuse translation limits or attempt to bypass plan restrictions.</li>
            <li>Reverse engineer or misuse the service or its infrastructure.</li>
          </ul>
        </section>

        <section>
          <h2>7. Your Documents and Content</h2>
          <p>
            You retain ownership of the documents you upload. You are
            responsible for ensuring that you have the necessary rights and
            permissions to upload and translate those documents.
          </p>
          <p>
            You authorize PDFTranslate to process document content as needed
            to provide the translation service. Uploaded documents and
            extracted text may be processed by third-party services as
            described in our Privacy Policy.
          </p>
        </section>

        <section>
          <h2>8. Translation Accuracy</h2>
          <p>
            Machine translation may contain errors, omissions or formatting
            differences. You are responsible for reviewing translated
            documents before relying on them, particularly for legal,
            medical, financial or other important purposes.
          </p>
        </section>

        <section>
          <h2>9. Service Availability</h2>
          <p>
            We aim to keep PDFTranslate available and functioning reliably.
            However, we do not guarantee uninterrupted or error-free
            availability. Maintenance, technical problems or third-party
            service interruptions may affect the service.
          </p>
        </section>

        <section>
          <h2>10. Intellectual Property</h2>
          <p>
            The PDFTranslate website, software, branding and related
            materials are protected by applicable intellectual property
            laws. These Terms do not transfer ownership of those materials
            to you.
          </p>
        </section>

        <section>
          <h2>11. Suspension and Termination</h2>
          <p>
            We may suspend or restrict access to accounts that violate these
            Terms, misuse the service or create security or operational risks.
            You may stop using the service at any time.
          </p>
        </section>

        <section>
          <h2>12. Limitation of Liability</h2>
          <p>
            To the extent permitted by applicable law, PDFTranslate is not
            liable for indirect or consequential losses, loss of data,
            business interruption or decisions made in reliance on
            machine-translated content.
          </p>
          <p>
            Nothing in these Terms excludes liability that cannot legally
            be excluded under applicable law.
          </p>
        </section>

        <section>
          <h2>13. Changes to These Terms</h2>
          <p>
            We may update these Terms from time to time. Updated Terms will
            be published on this page with a revised effective date.
          </p>
        </section>

        <section>
          <h2>14. Contact</h2>
          <p>
            For questions about these Terms, contact:
            support@ansallabs.xyz
          </p>
          <p>
            Service operator: Tushar Ansal (individual proprietor operating under the Ansallabs brand)
          </p>
        </section>
      </div>
    </main>
  );
}

export default TermsOfService;
