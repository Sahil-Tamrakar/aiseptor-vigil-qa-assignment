# Simple Video Presentation Script

**Length:** about 45-60 seconds
**Screen:** Keep one PowerShell terminal visible. Do not open the JSON evidence file, `.env`, or any token values.

## What to show

1. Open PowerShell in the assignment folder.
2. Start the recording, then run:

   ```powershell
   python -m pytest -v -s scripts\test_sandbox.py
   ```

3. Keep the terminal on screen while the tests run. The rejoin-limit test prints the four actual rejoin statuses and counts; the run ends with `6 passed`.
4. Stop recording after the summary. Do not show `.env` or type the candidate key on screen.

## Say

> Hi, I'm Sahil. I reviewed all 20 AI-written test cases against Section 2 of the Vigil v1.4 specification.
>
> This terminal shows six tests running against the sandbox. I'm focusing on the rejoin limit. Section 2.5.3(c) allows three countable rejoins, then requires the next disconnected rejoin to return 423 ATTEMPT_LOCKED.
>
> The actual output shows the first three rejoins returning 200 with counts one, two, and three. The fourth returns HTTP 423 with ATTEMPT_LOCKED, matching the specification. A successful fourth rejoin would have failed this test.
>
> All six selected tests passed. I found no confirmed specification violation, so I recommend a controlled release for these tested flows, not a full-product sign-off.

**Privacy:** Keep the candidate key, session token, and rejoin tokens private. The test output shown here redacts them.
