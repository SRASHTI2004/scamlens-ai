# Research

Research was time-boxed and then cut short when the Round 1 PPT deadline took priority. What follows is what was actually checked.
Content from sources is paraphrased.

## Problem size (India)

| Fact | Source |
|---|---|
| Citizens reported losing about Rs 22,845 crore to cyber financial fraud in 2024, up 206% from about Rs 7,465 crore in 2023 | Ministry of Home Affairs reply in the Lok Sabha (July 2025), reported by [Times of India](https://timesofindia.indiatimes.com/business/cybersecurity/indias-cyber-fraud-epidemic-rs-22845-crore-lost-in-just-a-year-206-jump-from-previous-year-says-government/articleshow/122840099.cms) and [Economic Times](https://ai.economictimes.com/news/india/citizens-lost-over-rs-22845-crore-to-cyber-criminals-in-2024-govt/articleshow/122834896.cms) |
| Over 36 lakh financial cyber-fraud complaints in 2024 | Same MHA reply, same reports |
| "Digital arrest" style cases roughly tripled to about 1.23 lakh in 2024, with about Rs 1,935 crore reported defrauded | [ET Government](https://government.economictimes.indiatimes.com/news/secure-india/digital-arrests-cybercrimes-tripled-during-2022-24-over-1935-crore-defrauded-govt/118959050), citing government data |

These are reported amounts from complaint portals (NCRP / CFCFRMS). They are not audited losses.

## Existing tools checked

| Tool | What it does (from its own documentation) | Gap ScamLens targets |
|---|---|---|
| Google Messages spam and scam protection | On-device ML flags spam from unknown senders. URLs in messages are uploaded to Google to check ([Google help](https://support.google.com/messages/answer/9327903)) | Sends link data off the device. Shows a warning without explaining which words triggered it. |
| Pixel Scam Detection for chat apps | Pixel only. The help page lists India as a region, but its language list does not include Hindi ([Google help](https://support.google.com/pixelphone/answer/16704479)) | Device-limited. No Hindi listed at the time of checking. |
| Truecaller | Caller and SMS labels based on community reports | Reputation-based, not an explanation of the message content |
| Government reporting (1930, cybercrime.gov.in, Sanchar Saathi) | Reporting after the fact | ScamLens points users to these. It does not replace them. |

Not verified: detailed behaviour of other Indian bank and UPI app warnings, or of browser-extension phishing scanners.

## Differentiation conclusion

The new part is the combination of:
1. Explanations tied to the exact words, in Hindi as well as English.
2. India-specific UPI patterns, such as "you need a PIN to receive money".
3. Links judged without being opened or sent anywhere.
4. A teaching layer through the practice scenarios.

Detection quality is **not** claimed to beat any existing product. That was not measured.
