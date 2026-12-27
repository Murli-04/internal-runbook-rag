# Deploy Rollback

## When to roll back
Roll back if the error rate stays above 5 percent for 10 minutes after a deploy, or if a critical function like login or payment is broken. Do not wait for a full investigation first; restoring service comes first.

## How to roll back
Open the deployment pipeline and select the previous successful version. Start the rollback and watch the health checks. A normal rollback takes about 5 minutes.

## After the rollback
Confirm the error rate is back to normal and test login manually. Write a short note in the incident channel with the version rolled back from, the version rolled back to, and the symptoms seen.

## Follow-up
The team that deployed must create an incident report within one working day explaining the cause and how it will be prevented next time.
