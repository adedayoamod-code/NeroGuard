# NeroGuard Test Report 01 — File Deletion Alert

**Test date:** 15 December 2026  
**Project:** NeroGuard  
**Test environment:** Windows 11 laptop  
**Test type:** Local file monitoring and email notification  
**Observed result:** Successful for the deletion event tested

## 1. Objective

Verify that NeroGuard detects a file deletion in the monitored folder and sends an email notification containing the event details.

## 2. Test procedure

1. Started NeroGuard on the Windows 11 laptop.
2. Used the monitored `Company Files` folder.
3. Deleted a test file from that folder.
4. Checked the email inbox for a NeroGuard alert.
5. Reviewed the alert for the event type, filename, and timestamp.

## 3. Observed results

| Test item | Observed result |
|---|---|
| File event | Deletion |
| Event type in alert | `DELETED` |
| File shown in alert | `Bank Login Details.txt` |
| Timestamp | Present |
| Email notification | Received |

## 4. Evidence

A screenshot of the received alert was captured during the test. Before publishing the screenshot, redact the computer name, logged-in username, MAC address, local IP address, and public IP address. Keep only the relevant alert subject, event type, test filename, and timestamp visible.

The redacted screenshot is stored at `docs/evidence/neroguard-deletion-alert-redacted.png`. Device and network identifiers were removed before publication.

## 5. Conclusion

The tested local NeroGuard build detected the file deletion event and delivered an email alert containing the event type, file path, and timestamp.

This result confirms only the deletion-alert workflow exercised in this test. It does not establish that every event type, restart behavior, or all operating conditions have been tested.

## 6. Scope and authorization

The test was performed on the author's own laptop and a folder under the author's control.

## 7. Next tests

- Verify file creation alerts.
- Verify file modification alerts.
- Verify behavior after restarting the laptop.
- Confirm that logs are stored locally and that email alerts contain only the intended information.
- Repeat the tests against the exact public repository version before making claims about that version.
