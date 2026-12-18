# Capstone Progress Report 1

| Field | Details |
|---|---|
| Team | Team 9 |
| Project name | Khmer Intelligent Identity Resolution Platform (K-ID) |
| Team repository URL | https://github.com/SokhomPanha/team9-cloud-computing.git |
| Period covered | Week 12 proposal to end of Week 13, [add dates] |
| Report written by | Soth Pichpanha |
| Overall status | At risk |

## 1. Team and roles

| Member | Student ID | Role | Backup for |
|---|---|---|---|
| SOTH PICHPANHA| e20221330 | Infrastructure | None |
| YI MONIROM | e20220407 | Backend | None |
| PRAVE VINUTH | e20220507  | Frontend | None |
| SOKHOM PANHA | e20220343 | Quality and documents | None |

## 2. Summary

The available QA baseline says the React frontend, NestJS API, PostgreSQL and FastAPI service are available locally. Name matching and romanisation work independently, but end-to-end comparison is blocked by an internal endpoint mismatch. Search failed QA, and authentication, complete identity management and review acceptance remain unfinished. AWS deployment and the minimum requirements need further verification before the team can confirm the schedule.

## 3. Minimum features

These are proposed minimum stories derived from the overview. Confirm them against the original proposal.

| # | User story | Status | Evidence |
|---|---|---|---|
| 1 | As an authorized user, I want to sign in so that I can access permitted records. | Not started | Authentication missing in the tested baseline. |
| 2 | As a staff member, I want to manage identity records so that records stay current. | In progress | Identity-list API implemented; complete CRUD incomplete. [Add commit or PR] |
| 3 | As a viewer, I want to search Khmer and Latin names so that spelling variations can be found. | In progress | Search failed QA. [Add QA evidence] |
| 4 | As a reviewer, I want to compare names and inspect possible duplicates so that I can make a justified decision. | In progress | Independent NLP matching works locally; end-to-end comparison is blocked and review is partial. [Add commit or PR] |

## 4. Architecture now

The following is the local baseline described in the project overview. The AWS deployment in section 5 is a proposal.

```mermaid
flowchart TD
    U[Browser] --> W[Nginx and React]
    W --> B[NestJS API]
    B --> D[(PostgreSQL)]
    B --> N[FastAPI NLP]
    N --> M[XGBoost and Khmer dictionary]
```

| Change | Why |
|---|---|
| Proposed AWS deployment with an ALB and two application instances | Makes the web entry point available across two Availability Zones. Deployment has not been verified. |
| Proposed S3 and Lambda CSV validation | Lets the team check uploaded files in the background before import approval. |

### Proposed AWS architecture

```mermaid
flowchart TD
    U[Browser] --> A[Public ALB]
    A --> E[EC2 app in AZ A]
    A --> F[EC2 app in AZ B]
    E --> D[(Private RDS PostgreSQL)]
    F --> D
    U --> S[Private S3 via authorized upload]
    S --> L[Lambda CSV validation]
    L --> R[S3 reports]
    L --> C[CloudWatch Logs]
```

Each EC2 host runs Nginx, React, NestJS and FastAPI containers. The proposed upload must be authorized by the backend before a short-lived S3 upload URL is issued. This integration is not yet verified.

## 5. AWS services

| Service | What it does in our app | Status | Section in docs/build-steps.md |
|---|---|---|---|
| NAT gateways | Provide private instance outbound access | Planned | 1 |
| VPC and security groups | Separate public entry and private services | Planned | 1 |
| Application Load Balancer | Route web requests to healthy instances in two AZs | Planned | 2 |
| EC2 | Run the web, backend and NLP containers | Planned | 3 |
| RDS PostgreSQL | Store identity and application data privately | Planned | 4 |
| S3 | Store staged fictional CSVs and validation reports | Planned | 5 |
| Lambda | Validate staged CSV uploads | Planned | 6 |
| CloudWatch | View function and application logs where configured | Planned | 6 |

## 6. Evidence from AWS

### Website

Missing. Capture the browser address bar and working site after the first AWS deployment.

### API call

Missing. Capture a successful API response after the backend is deployed.

### Load balancer targets

Missing. Capture healthy targets in two Availability Zones after both instances pass health checks.

### Data in the database

Missing. Capture a fictional record written by the app after database integration is tested.

### Event-triggered function

Missing. Capture the Lambda log after uploading a fictional CSV during the next lab session.

### Security groups

Missing. Capture the instance inbound rule with the load balancer security group as source after configuring networking.

Save screenshots under docs/progress/images/ using the course's required names. Record actual capture dates and owners when available.

## 7. Build steps

See docs/build-steps.md for the proposed rebuild sequence. It is a draft and must be updated with actual resource settings after the console build.

Resources built but not yet documented — AWS build status has not been verified.

Last rebuild of a tier from the steps alone — Not yet performed.

What was missing or wrong — The team must test the draft and record fixes.

## 8. Cost and the Learner Lab

| Member | Learner Lab spend so far (USD) |
|---|---|
| [Name] | [Read actual lab budget] |

Demo account — [Add lab owner, without credentials].

Resources that may cost money while they exist include the ALB, running EC2 instances, RDS, stored S3 data and any NAT gateway if used. Use teamN- prefixes where supported and Project=teamN tags. Two proposed NAT gateways also incur ongoing charges. The proposed shutdown list is in docs/network.md and must be run after screenshots.

## 9. Security

- [ ] Confirm no keys, passwords, .pem or .env files are committed and check .gitignore.
- [ ] Confirm RDS is private and has no internet access.
- [ ] Confirm only the ALB accepts public web traffic and private services accept approved sources.
- [ ] Confirm instances and functions use LabInstanceProfile or LabRole without embedded access keys.

These checks await AWS verification. Use fictional data until authentication, permissions and security controls pass acceptance.

## 10. Who did what

| Member | Work done this period | Evidence |
|---|---|---|
| [Name] | [Add actual work] | [Commit or PR link] |

## 11. Problems and blockers

| Problem | What we tried | Help we need |
|---|---|---|
| Comparison endpoint mismatch | The QA baseline reports the end-to-end call is blocked | Align the NestJS and FastAPI routes and retest |
| Search failed QA | Review the failed scenarios | Agree on expected search results and fix the failing cases |

## 12. Plan until the next report

| Task | Owner | Done when | Due |
|---|---|---|---|
| Fix comparison and search | [Name] | QA scenarios pass | [Date] |
| Deploy the AWS tiers | [Name] | Both targets are healthy and the site responds | [Date] |
| Test CSV Lambda | [Name] | Valid and invalid files produce reports and logs | [Date] |
| Capture evidence and update build steps | [Name] | Screenshots and rebuild instructions are reviewed | [Date] |

## 13. Risks

| Risk | What we will do if it happens |
|---|---|
| Learner Lab permissions may restrict a service | Check permissions early and record the blocker for the instructor. |
| A service is only understood by one member | Have the backup member rebuild it using the documented steps. |
| Identity data could be exposed before security is ready | Use fictional records and keep the database and NLP service private. |

## 14. Questions

1. Separating the NLP service from the main API is the biggest trade-off in the current architecture. It lets the team develop and test matching independently. It adds an internal endpoint that must stay compatible with the backend, and the current mismatch blocks end-to-end comparison.
2. In the proposed two-AZ design, an instance in the failed AZ would stop serving traffic. The ALB could route to the healthy instance in the other AZ. A single-AZ RDS database could still be unavailable if its AZ failed, so database availability needs separate planning.
3. A running RDS instance or an ALB can create significant ongoing charges, depending on the selected sizes, traffic and region. The team should check the lab cost view and delete the ALB after evidence collection, stop or remove instances and the database as appropriate, and check for retained resources.

## AI note

An AI suggestion was to keep CSV validation reports free of identity values. Check the prototype output and logs with fictional test files before using it in AWS.