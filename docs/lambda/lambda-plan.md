# Lambda Plan

| Field | Details |
|---|---|
| Team | Team 9
| Project name | Khmer Intelligent Identity Resolution Platform (K-ID) |
| Team repository URL | https://github.com/SokhomPanha/team9-cloud-computing.git |
| Lab session date | 15/12/2026 |
| Members present | Yi Monirom Thou laiheng  Sokhom Panha Soth Pichpanha Prave Vinuth | 
| Report written by | Soth Pichpanha |

## 1. Our app and where Lambda fits

K-ID helps authorized users manage Khmer identity records, compare Khmer and Latin names, and review possible duplicates. A background function can check the structure of an uploaded CSV and save a validation summary so users can check it before approving an import. Human reviewers remain responsible for identity decisions.

## 2. Event inventory

Now means an S3 event like Lab 6. Later events need an API or schedule and are not part of the first build.

| # | When | Event source | Function name | What it does | Result goes to | Now / Later |
|---|---|---|---|---|---|---|
| 1 | An administrator uploads an identity CSV for validation | S3 ObjectCreated:Put, incoming/ prefix, .csv suffix | teamN-validate-identity-import | Check required columns and values | S3 reports/ JSON summary | Now |
| 2 | A reviewer submits a justified duplicate decision | API Gateway request after backend authorization (proposed) | teamN-record-review-event | Record a review event reference for downstream processing | Audit event store | Later |
| 3 | An administrator approves a validated import | API Gateway request after backend authorization (proposed) | teamN-record-import-event | Record the approved import job reference | Import job store | Later |
| 4 | The daily maintenance time arrives | EventBridge scheduled rule | teamN-count-import-reports | Count validation reports for operational monitoring | CloudWatch Logs | Later |

The API events are proposed extensions. The backend remains responsible for permissions, identity writes and review decisions.

## 3. The first function we will build

| Item | Our answer |
|---|---|
| Function name | teamN-validate-identity-import |
| User story | As an administrator, I want a CSV validation summary so I can review errors before approving an identity import. |
| Trigger | Bucket: teamN-identity-imports-ACCOUNT_ID · Event type: s3:ObjectCreated:Put · Prefix: incoming/ · Suffix: .csv |
| What it reads from the event | Each record's bucket name, URL-decoded object key, ETag and version ID if present. |
| What it does | 1. Check the key and object size. 2. Read the CSV and check required columns and values. 3. Write a summary with counts and a status. |
| What it writes, and where | A JSON summary under reports/ in the same bucket. It contains counts and status only. It does not insert identity records. |
| Runtime | Python 3.12 |
| Execution role | LabRole, subject to permission to read incoming objects, write reports and write logs. |
| Memory and timeout | 256 MB, 15 seconds. The prototype limits each CSV to 1 MiB and performs a small validation pass. Measure runtime in the lab. |
| CloudWatch Logs | A validation completion line with status and row counts, without names or file keys. |
| What happens if it fails | An unhandled service error can be retried by Lambda's asynchronous invocation mechanism. Check CloudWatch for errors and configure failure handling before production. Invalid CSVs receive a report when readable. |

### Loop check

Yes, it writes to the triggering bucket. The trigger only watches incoming/ and .csv, while output is under reports/ with a .json suffix. Repeated events write the same report key for the same object version or ETag.

## 4. Event flow

```mermaid
flowchart LR
    A[Administrator uploads CSV] --> B[S3 incoming/]
    B -->|ObjectCreated Put| C[Lambda validation]
    C --> D[S3 reports/ JSON]
    C --> E[CloudWatch Logs]
```

The application can retrieve the summary through the authorized backend in a later integration.

## 5. Test plan

| # | What we do | What we expect to see |
|---|---|---|
| 1 | Upload a fictional valid CSV to incoming/ | One report with status valid and correct counts, plus a completion log. |
| 2 | Upload a .txt file or a CSV outside incoming/ | The configured trigger does not invoke the function. |
| 3 | Upload a CSV with a missing required column | A report with status invalid_header and no identity data. |
| 4 | Replay the same event | The same report key is written again without creating another report. |

## 6. Evidence

The prototype has only been tested locally with a fake S3 client. AWS trigger and CloudWatch screenshots are still needed after deployment. Save actual screenshots in docs/lambda/images/ as 01-trigger.png and 02-logs.png.

## 7. Who did what

## 7. Who did what

| Member | Part of the work today |
|---|---|
| SOKHOM PANHA | Organized the team’s work, combined the report sections, and checked the report against the teacher’s instructions. |
| YI MONIROM | Defined the required CSV columns and the rules for handling missing headers and empty values. |
| PRAVE VINUTH | Drew the event-flow diagram showing how an S3 upload triggers Lambda and where the validation report is saved. |
| THOU LAIHENG | Prepared the sample CSV and S3 test event and tested the function locally with valid and invalid files. |
| SOTH PICHPANHA | Planned the S3 trigger and Lambda settings and explained how writing reports to a separate folder prevents a trigger loop. |


## 8. Answer

1. The CSV check can run after the upload without keeping the web request open. Lambda can start when S3 receives the file and write a summary. The web server can continue handling users.
2. The reviewer decision event is marked Later because it needs an authorized API integration and an audit event store. The decision itself must stay under the backend's human review workflow.
3. S3 can send events for the uploads, and Lambda can run multiple invocations subject to concurrency limits. An EC2 server would need to accept and queue the work or scale its workers to handle the burst. The team should monitor throttling and retries.