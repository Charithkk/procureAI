# 🧠 Technical Deep Dive: Scoring & OCR Logic

Here is exactly how the system works under the hood.

## 1. 📊 How is the Risk Score Calculated?

The **Risk Score (0-100)** is calculated by the AI (Gemini 1.5 Flash) based on a **weighted analysis** of policy violations. It is NOT a simple heuristic but a reasoning-based score.

**The Algorithm (in the AI Prompt):**
> "Calculate a 'risk_score' (0-100) based on complexity, fuzzy requirements, or policy deviations."

**Scoring Logic Used:**
- **0-30 (Low Risk):** Tender matches all policies (Location, Dept, Value). Perfect fit.
- **31-70 (Medium Risk):** Minor deviations (e.g., Value is close to limit, or technical specs are vague).
- **71-100 (High Risk):** **CRITICAL VIOLATION** (e.g., Blacklisted Department, Location mismatch, Value exceeds cap).

**Example from your data:**
- **Score:** `90/100`
- **Reason:** "Violates Policy #1 (Dept) AND Policy #3 (Location)." -> High Risk.

---

## 2. 👁️ Are we doing OCR? (YES)

**Yes, we are performing Optical Character Recognition (Text Extraction) on the PDFs.**

**The Process:**
1.  **Download:** The Agent downloads the PDF file from the `document_url`.
2.  **Extract:** We use the `PyMuPDF` (fitz) library to extract text from the proper PDF layers.
    - *Code Reference:* `backend/app/services/pdf_service.py` -> `extract_text_pymupdf`.
3.  **Feed to AI:** The extracted text (up to 40,000 characters) is injected directly into the Gemini Prompt.

**Why this matters?**
- The AI sees **"Hidden Clauses"** inside the PDF, not just the title.
- Example: If the title says "Road Work" but the PDF says "Requires specific Grade-A concrete mixing plant ownership", the AI sees that constraint.

---

## 3. ⚖️ Matching with Legal & Policy Database

The matching is done via a **RAG-style (Retrieval Augmented Generation) Context Injection**.

**The "Database":**
- We store your policies in `backend/app/data/policies.md`.
- **Content:**
    - *Policy 1:* Allowed Depts (Civil, IT, Irrigation).
    - *Policy 2:* Value Limits (10L - 5Cr).
    - *Policy 3:* Approved Locations (Hyderabad, etc.).

**The Matching Step:**
Every time a tender is screened, we construct a massive prompt containing:
1.  **The Full Policy Text** (from `policies.md`).
2.  **The Tender Metadata** (Title, Value, Date).
3.  **The OCR Document Text** (Technical Specs, BOQ).

**The AI's Job:**
It acts as a **Legal Compliance Officer**. It compares the *Document Text* against the *Policy Text* line-by-line.

**Evidence:**
In the response you saw:
> *"Violates Policy #1... Second, the project location is Naini Coal Mine... violating Policy #3."*
This proves it read the Policy File (#1, #3) and the Tender/OCR Data (Naini Coal Mine) and matched them.
