# Aiseptor Vigil QA Assignment

QA review and API test submission for the fictional Vigil exam client. Section 2 of the supplied assignment PDF is treated as the sole product specification. The sandbox is used only to validate behavior against that specification.

## Results at a glance

- Reviewed all 20 AI-written cases and added three specification-derived cases.
- Executed six independent sandbox scenarios: **6 passed, 0 failed**.
- No genuine sandbox/specification contradiction was observed in the executed scenarios.
- Candidate keys and session/rejoin tokens are redacted from generated evidence.

## Repository map

| Path | Contents |
|---|---|
| `assignment.pdf` | Original 17-page assignment brief, including spec, cases, and sandbox instructions. |
| `assignment_analysis/extracted_assignment.txt` | Text extraction of every PDF page, with page boundaries retained. |
| `assignment_analysis/specification_notes.md` | Derived rules, times, states, and API error expectations from Section 2. |
| `assignment_analysis/execution_plan.md` | Stages and execution checklist used for the work. |
| `scripts/config.py` | Sandbox URL and non-secret defaults; reads the candidate key from the environment. |
| `scripts/sandbox_client.py` | Reusable `requests` API client, IST-to-UTC conversion, simulated-time headers, and secret-redacted exchange logging. |
| `scripts/conftest.py` | Pytest fixture and redacted JSON evidence writer. |
| `scripts/test_sandbox.py` | Six executable sandbox scenarios. |
| `scripts/generate_report.py` | Generates the editable DOCX and PDF report from review data and Part C/D content. |
| `report/part_a_review.md` | Individual verdicts for TC-01 through TC-20 and three proposed missing tests. |
| `report/part_c_bug_reports.md` | Highest-risk passing test report and release decision (no actual bugs found). |
| `report/part_d_ai_usage.md` | Genuine example of AI-assisted review and verification. |
| `report/part_e_video_outline.md` | Separate under-three-minute demo outline. |
| `report/video_presentation_script.md` | Rehearsal-ready narration and on-screen cues for the demo. |
| `report/Aiseptor_QA_Final_Report.docx` | Editable final report containing Parts A-D. |
| `report/Aiseptor_QA_Final_Report.pdf` | PDF final report containing Parts A-D. |
| `evidence/sandbox_test_results.json` | Actual redacted sandbox exchanges and six-test summary. |
| `evidence/redacted_requests_responses.md` | Human-readable expected-versus-actual results. |
| `.env.example` | Empty environment-variable template; contains no key. |

## Requirements

- Python 3.10+
- Dependencies in `requirements.txt`
- A personal sandbox key obtained using the assignment's signup instructions

## Run the API tests (PowerShell)

From this directory:

```powershell
python -m pip install -r requirements.txt
$secret = Read-Host 'Enter your Vigil key' -AsSecureString
$ptr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secret)
$env:VIGIL_CANDIDATE_KEY = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($ptr)
[Runtime.InteropServices.Marshal]::ZeroFreeBSTR($ptr)
Remove-Variable secret, ptr
python -m pytest -v scripts\test_sandbox.py
Remove-Item Env:\VIGIL_CANDIDATE_KEY
```

The test suite resets the sandbox before each scenario. A successful run ends with `6 passed`. It updates `evidence/sandbox_test_results.json` with redacted request/response exchanges.

### Scenarios covered

1. Successful join and rejoin.
2. Rejoin after the 4.2.0 rejoin window has expired.
3. Rejoin token replay within the replay-safe interval.
4. Rejoin from a mismatched device.
5. Three countable rejoins followed by the limit-triggered LOCKED response.
6. Rejoin after a proctor terminates the attempt.

The sandbox simulates UTC time using `X-Sim-Time`. The client converts IST timestamps when requested, and scenario requests use UTC ISO-8601 timestamps ending in `Z`.

## Regenerate the final report

After installing dependencies, run:

```powershell
python scripts\generate_report.py
```

The generated DOCX and PDF include Parts A-D. Part E remains separate for use while recording the demo.

## Security and handling

- Never commit `.env`, candidate keys, session tokens, or rejoin tokens.
- Set `VIGIL_CANDIDATE_KEY` only in the local environment when running tests.
- All recorded request headers and token fields are redacted before evidence is written.
- Keep this repository private: the attached assignment contains candidate-facing material and personal sandbox evidence.
- The candidate key is not needed to read the reports or regenerate the DOCX/PDF.

## Findings and caveats

The six executed tests matched the cited v1.4 requirements. Two original cases remain UNCLEAR because the specification does not settle exact disconnect-threshold processing order or define a measurable "no data is lost" criterion. These are documented in Part A rather than resolved by sandbox behavior.
