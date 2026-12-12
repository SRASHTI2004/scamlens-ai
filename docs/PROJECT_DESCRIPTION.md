# Submission description

**Project** ScamLens AI

**Team** NeuralNova, Srashti Choudhary (solo)

**Track** Cybersecurity & Deepfakes, focused on scams and digital-payment safety

<!-- public-release -->
[GitHub Repository](https://github.com/SRASHTI2004/scamlens-ai) · [Live Demo](https://srashti2004.github.io/scamlens-ai/)
<!-- /public-release -->

ScamLens AI helps Indian digital-payment users assess suspicious texts and links before acting. It checks English, Hindi and Hinglish messages, highlights the phrases that triggered warnings, and offers English or Hindi explanations and safe next steps. Users can rehearse how to respond in an interactive practice simulator. The browser build uses deterministic rules, needs no account or trained model, and never opens submitted links.

**Evidence** On 40 developer-written synthetic messages, the medium-or-high risk threshold produced 92.5% accuracy (37/40), 90% scam recall (18/20) and a 5% false-positive rate (1/20). Real-world accuracy is unknown.

**Concise pitch**

A message says you need a UPI PIN to receive a refund. ScamLens AI marks the words that make that request risky, explains them in English or Hindi, and gives you a concrete way to verify before paying. Its rules run without paid services, and its practice scenarios let you learn common tricks before encountering them.

**Tools** Python, FastAPI, Uvicorn, HTML/CSS/JavaScript, pytest and the Node test runner. Kiro assisted the original implementation and Codex assisted the takeover and verification.
