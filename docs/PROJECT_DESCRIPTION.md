# Project description (for the submission form)

**Title:** ScamLens: think before you pay

**Track:** Cybersecurity & Deepfakes (scams, phishing, UPI and online fraud prevention)

**Team:** NeuralNova, Srashti Choudhary (solo)

**One line:** An explainable, privacy-first scam checker that shows Indian UPI users exactly which words in a message are risky, in English or Hindi, before they pay.

**Short description (about 100 words):**
Indians reported losing about ₹22,845 crore to cyber financial fraud in 2024 (Ministry of Home Affairs). ScamLens gives a second opinion at the moment of decision. Paste a suspicious SMS, WhatsApp or email message, or a link. ScamLens then:
- marks the exact phrases behind each warning, such as a fake KYC deadline, an OTP request, a "digital arrest" threat or a UPI "enter PIN to receive money" trap
- explains each one in English or Hindi
- lists safe next steps and Indian reporting channels (1930, cybercrime.gov.in)

Links are analysed as text and never opened. It uses transparent rules, not an AI model, runs locally with an offline browser fallback, stores nothing, and never calls a message "safe".

**Measured result (synthetic):** On 40 held-out synthetic messages, it flagged 18 of 20 scams and 1 of 20 genuine messages. Small synthetic test only; not real-world accuracy.

**Built with:** Python, FastAPI, vanilla HTML/CSS/JavaScript, Node test runner. Free and open-source tools only; no paid or external APIs.
