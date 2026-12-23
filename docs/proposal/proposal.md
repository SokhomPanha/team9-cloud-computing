# Proposal and Architecture Design

- **Team:** Team 9
- **App name:** Khmer Intelligent Identity Resolution Platform (K-ID)
- **Team repository URL:** https://github.com/SokhomPanha/team9-cloud-computing.git
- **Report written by:** Soth Pichpanha
- **Date:** 23 December 2026

## 1. The problem and the users

K-ID helps authorized staff manage identity records whose Khmer and Latin names may be written with different spellings or romanisation choices. Staff need to search records, compare names and review possible duplicates before making an identity decision. The platform uses cloud infrastructure so the web application, API, matching service, database and file-validation workflow can be reached reliably and scaled across availability zones. Human reviewers remain responsible for approving identity decisions, and the demonstration uses fictional records.

## 2. Features

### Minimum features (we commit to these)

| # | User story | How we will show it works in the demo |
|---|---|---|
| 1 | As an authorized user, I want to sign in so that I can access permitted identity records. | Sign in through the web application and show that an authorized session can reach the API. |
| 2 | As a staff member, I want to manage identity records so that records stay current. | Create, view, update and delete a fictional identity record through the application and verify it in PostgreSQL. |
| 3 | As a viewer, I want to search Khmer and Latin names so that spelling variations can be found. | Search using Khmer and Latin forms and show the matching records returned by the API. |
| 4 | As a reviewer, I want to compare names and inspect possible duplicates so that I can make a justified decision. | Submit two fictional names, show the matching result from the NLP service, and record the review decision. |

### Stretch goals (only after the minimum works)

- Validate an uploaded identity CSV asynchronously and show the validation report before import approval.
- Improve availability and operational monitoring with two application instances in separate Availability Zones and CloudWatch logs.

## 3. Architecture

[Explore the architecture in Archboard](https://archboard.rathpisey.site/share/18DszjStPSqWYBKYQA-Xfw)

![Architecture diagram](../architecture/architecture.svg)

### How a request moves through it

User story 1 follows a staff member signing in to view permitted records. The planned flow is:

1. The browser loads the sign-in page from `team9-web` and sends the sign-in request to `team9-alb` over HTTPS.
2. `team9-alb` forwards the request to a healthy API instance, either `team9-backend-a` or `team9-backend-b`.
3. The API looks up the staff account in `team9-db`, verifies the credentials and establishes a session if they are valid.
4. The browser requests the record list using that session. The API checks the user's permissions and returns the records the staff member may view.

**Event flow.** When an administrator uploads a CSV to `team9-imports`, it triggers the Lambda function `team9-csv-ingest`, which validates the file and sends matching/import work to `team9-match-queue` for the matching workers.

### Design decisions

| Decision | Why | What we give up |
|---|---|---|
| Two Availability Zones | The load balancer can route traffic to the healthy backend instance if one Availability Zone fails. | Two instances and duplicated NLP capacity cost more and require coordinated configuration. |
| Private application subnets behind a public ALB | Only the ALB needs to accept public web traffic; the API, NLP service and database are isolated from direct internet access. | The design needs security groups, routing and health checks to be configured correctly. |
| PostgreSQL on private RDS | Relational storage fits identity records and gives the backend a managed database service with backups and standard SQL access. | A single database deployment can still be a regional availability bottleneck unless a higher-availability option is selected. |
| S3 plus Lambda for CSV validation | Uploads are durable in S3 and validation runs asynchronously without holding a web request open. | The workflow is eventually consistent from the user's point of view and needs retry and failure handling. |

### If one Availability Zone fails

The backend and NLP instance in the failed Availability Zone stop serving requests, so the ALB health checks remove those targets. The corresponding instance in the other Availability Zone can continue serving the application, but the single database deployment may still be unavailable if its own Availability Zone fails.

## 4. AWS services

| Service | Block name(s) in the diagram | What it does in our app | Why this service (one line) |
|---|---|---|---|
| Amazon VPC | `team9-vpc` | Provides the network boundary for the application. | Separates public entry points from private application resources. |
| Availability Zones and subnets | `us-east-1a`, `us-east-1b`, `team9-public-a`, `team9-app-a`, `team9-app-b` | Separate public load-balancer access from private compute and provide failure isolation. | Supports a two-AZ application layout. |
| Application Load Balancer | `team9-alb` | Receives browser API requests and routes them to healthy backend instances. | Provides one public entry point and health-based routing. |
| Amazon EC2 | `team9-backend-a`, `team9-backend-b`, `team9-nlp-a`, `team9-nlp-b` | Runs the NestJS API and FastAPI name-matching services. | Supports the team's existing containerized application stack. |
| Amazon RDS for PostgreSQL | `team9-db` | Stores identity records and application data. | Provides managed relational storage compatible with the application. |
| Amazon S3 | `team9-web`, `team9-imports` | Stores web assets and staged fictional CSV uploads. | Provides durable object storage for static files and imports. |
| AWS Lambda | `team9-csv-ingest` | Validates uploaded CSV structure and produces a validation result. | Runs upload processing without a continuously running worker. |
| Amazon SQS | `team9-match-queue` | Buffers matching/import work from the upload workflow. | Decouples file validation from downstream processing and absorbs bursts. |

## 5. Cost estimate

The [shared AWS Pricing Calculator estimate](https://calculator.aws/#/estimate?id=09e6121b25002a04aa02a1fb05d45476b6b27927) totals **$93.85 USD for one month** in `us-east-1`, assuming the EC2 and database instances run continuously. The three largest costs are:

| Item | Settings | Monthly cost (USD) |
|---|---|---:|
| Amazon EC2 | Four Linux t3.small instances, shared tenancy, On-Demand at 100% utilization | 60.74 |
| Amazon RDS for PostgreSQL | One Single-AZ db.t3.micro, On-Demand at 100% utilization, 30 GB gp2 storage | 16.59 |
| Application Load Balancer | One load balancer for the month | 16.49 |

S3 accounts for the remaining $0.03. The estimate excludes NAT gateways.

![Pricing Calculator estimate summary](images/01-cost-estimate.png)

Each Learner Lab account has 50 USD. At the end of every session, stop or delete running EC2 instances and RDS, delete the ALB and NAT gateways if they are not needed, and remove temporary S3 data after the required evidence is collected. Check the lab cost view for any remaining resources.

## 6. Team and roles

| Member | Student ID | Role | Owns in the diagram | Backup for |
|---|---|---|---|---|
| SOTH PICHPANHA | e20221330 | Infrastructure | VPC, subnets, load balancer and instances | Quality and documents |
| YI MONIROM | e20220407 | Backend | API, database and Lambda integration | Infrastructure |
| PRAVE VINUTH | e20220507 | Frontend | Website and how it calls the API | Backend |
| SOKHOM PANHA | e20220343 | Quality and documents | Diagram file, README and this report | Frontend |

## 7. Risks

| Risk | What we will do if it happens |
|---|---|
| Learner Lab permissions may restrict a service such as the ALB, NAT gateway or Lambda integration. | Check permissions early, use the smallest permitted design, and record any blocker for the instructor. |
| The API and NLP internal endpoint may remain incompatible. | Align the routes, test the complete comparison flow locally, and capture the failing request as evidence if it cannot be fixed. |
| A running RDS instance, ALB or NAT gateway may exceed the lab budget. | Monitor the cost view and stop or delete nonessential resources after each evidence session. |
| Identity data could be exposed before authentication and network controls pass acceptance. | Use fictional records, keep private services behind security groups, and do not commit credentials or secrets. |

## 8. Plan until the next milestone

| Task | Owner | Done when | Due |
|---|---|---|---|
| Review the cost assumptions | Infrastructure | The team has checked disk sizes and whether the private subnets need NAT gateways against the estimate | Before submission |
| Fix comparison and search integration | Backend | End-to-end QA scenarios pass | Next lab session |
| Deploy and verify the AWS tiers | Infrastructure and Backend | Both ALB targets are healthy and the site responds | Next milestone |
| Test the CSV Lambda workflow | Backend | Valid and invalid files produce reports and logs | Next lab session |
| Review the report and diagram | All members | Every member agrees and repository checks show Ready | Before leader sends |

## AI note (optional)

An AI suggestion was to keep CSV validation reports and logs free of identity values. The team should verify this with fictional valid and invalid CSV files before using the workflow in AWS.

