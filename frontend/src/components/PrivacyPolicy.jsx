function PrivacyPolicy({ onHome }) {
  return (
    <main className="legal-page">
      <div className="legal-container">
        <button className="legal-back" onClick={onHome}>
          ← Back to PDFTranslate
        </button>

        <div className="legal-heading">
          <span className="legal-badge">LEGAL</span>
          <h1>Privacy <span>Policy</span></h1>
          <p>Effective Date: December 13, 2026</p>
        </div>

        <section className="legal-content">
          <h2>1. Introduction</h2>
          <p>
            Welcome to PDFTranslate. This Privacy Policy explains how we
            collect, use, process, and protect information when you use
            our PDF translation service.
          </p>
          <p>
            PDFTranslate is operated by Tushar Ansal (individual proprietor operating under the Ansallabs brand).
            By using our website, you acknowledge the practices described
            in this policy.
          </p>

          <h2>2. Information We Collect</h2>

          <h3>Account Information</h3>
          <p>
            When you register, we collect information such as your email
            address, account authentication information, and account-related
            details.
          </p>

          <h3>Subscription and Billing Information</h3>
          <p>
            We process subscription details such as your selected plan,
            subscription status, billing periods, and payment transaction
            references. Payments are processed by Paddle, our Merchant of
            Record. We do not intentionally store complete payment card
            numbers or card security codes on our application servers.
          </p>

          <h3>Uploaded PDFs and Extracted Text</h3>
          <p>
            Uploaded PDF documents are temporarily processed in memory to
            extract text, detect language, translate content, and generate
            translated documents. We do not intentionally retain uploaded
            PDF files as permanent documents on our application servers.
          </p>

          <h3>Translation Cache</h3>
          <p>
            To improve translation speed and reduce repeated processing,
            we use a SQLite translation cache. It may contain original text
            extracted from documents, corresponding translated text, and
            target-language information.
          </p>
          <p>
            Our current cache is stored on temporary server storage and
            does not use a persistent disk. Cached information may be lost
            when the application restarts, is redeployed, or its server
            environment is replaced. We do not guarantee a fixed deletion
            period for individual cached entries.
          </p>

          <h3>Technical Information</h3>
          <p>
            Our website and hosting infrastructure may process technical
            information such as IP addresses, browser and device information,
            request timestamps, and diagnostic information for security,
            troubleshooting, and service operation.
          </p>

          <h2>3. How We Use Information</h2>
          <p>We use information to:</p>
          <ul>
            <li>Create and manage user accounts.</li>
            <li>Provide PDF translation and language detection.</li>
            <li>Generate translated PDF documents.</li>
            <li>Manage translation usage limits and subscriptions.</li>
            <li>Process payments and subscription changes.</li>
            <li>Improve processing efficiency through translation caching.</li>
            <li>Maintain security and troubleshoot technical issues.</li>
            <li>Respond to support requests and comply with legal obligations.</li>
          </ul>
          <p>We do not sell users' personal information or uploaded document content.</p>

          <h2>4. Third-Party Services</h2>

          <h3>Google Cloud Translation</h3>
          <p>
            We use Google Cloud Translation API to translate text extracted
            from uploaded PDFs. Text submitted for translation is sent to
            Google's infrastructure for processing. Google's documentation
            states that Cloud Translation content is not used to train or
            improve its translation features.
          </p>

          <h3>Paddle</h3>
          <p>
            Paddle processes payments and manages subscriptions. It may
            process payment, billing, customer, and subscription information
            necessary to provide these services.
          </p>

          <h3>Render</h3>
          <p>
            Our backend is hosted by Render. Render's infrastructure
            processes information necessary to operate our application.
            Our current translation cache uses temporary server storage.
          </p>

          <h3>Vercel</h3>
          <p>
            Our frontend website is hosted by Vercel. Technical information
            may be processed to deliver the website and maintain its security.
          </p>

          <h2>5. Data Retention</h2>
          <p>
            Account information is retained while your account is active
            and for a reasonable period afterward where necessary for
            security, dispute resolution, or legal compliance.
          </p>
          <p>
            Subscription and transaction records may be retained as necessary
            for billing, accounting, dispute resolution, and legal obligations.
          </p>
          <p>
            Uploaded PDF files are processed temporarily in memory and are
            not intentionally retained as permanent documents on our
            application servers.
          </p>
          <p>
            Extracted text and translations may remain in the temporary
            translation cache until its storage is replaced or lost.
            Individual cache entries do not currently have a guaranteed
            deletion schedule.
          </p>

          <h2>6. Data Security</h2>
          <p>
            We take reasonable measures intended to protect information
            processed through PDFTranslate. These include application
            access controls, authenticated account access, and the use
            of third-party infrastructure providers.
          </p>
          <p>
            However, no internet-based service can guarantee absolute
            security. Please avoid uploading documents containing highly
            confidential or sensitive information unless you are comfortable
            with the processing described in this policy.
          </p>

          <h2>7. Your Privacy Rights</h2>
          <p>
            Depending on applicable law, you may have rights to request
            access to, correction of, or deletion of your personal
            information, subject to applicable legal retention requirements.
            You may also raise concerns about how your information is handled.
          </p>
          <p>
            Contact us using the email address in the Contact section to
            submit a privacy-related request. We may need to verify your
            identity before responding.
          </p>

          <h2>8. Cookies and Similar Technologies</h2>
          <p>
            Our website and hosting infrastructure may use essential
            technologies necessary for website operation, authentication,
            security, and service functionality.
          </p>

          <h2>9. Children's Privacy</h2>
          <p>
            PDFTranslate is not intended for children who cannot legally
            consent to the processing of their personal information under
            applicable law. We do not knowingly seek to collect children's
            personal information in violation of applicable requirements.
          </p>

          <h2>10. International Data Processing</h2>
          <p>
            Our third-party providers may process information in different
            countries. Information necessary to provide the service may
            therefore be processed outside your country, subject to
            applicable data protection requirements.
          </p>

          <h2>11. Changes to This Policy</h2>
          <p>
            We may update this Privacy Policy to reflect changes in our
            services, technology, business practices, or legal requirements.
            The Effective Date at the top will be updated when changes
            are made.
          </p>

          <h2>12. Contact Us</h2>
          <p>
            For privacy questions or requests, contact us:
          </p>
          <p>
            <strong>Service:</strong> PDFTranslate<br />
            <strong>Website:</strong> ansallabs.xyz<br />
            <strong>Operator:</strong> Tushar Ansal (individual proprietor operating under the Ansallabs brand)<br />
            <strong>Email:</strong> support@ansallabs.xyz
          </p>
        </section>
      </div>
    </main>
  );
}

export default PrivacyPolicy;
