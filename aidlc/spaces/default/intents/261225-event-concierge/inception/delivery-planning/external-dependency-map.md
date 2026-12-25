# External Dependency Map

A Bolt is one build pass over a piece of the work, ending in something that runs.

| Dependency | Owner | Lead time | Blocks Bolt | If it slips |
|---|---|---|---|---|
| Permission for a firewall in us-east-1 | AWS account administrator | unknown | 1 | stop; decide how to protect the app |
| Access to the AI model in us-east-2 | AWS account | unknown | 1 | stop; choose another model or region |
| `STAGING_TEST_TOKEN` (after the first deploy) | you | minutes, lasts at most a day | 1 to 4 | AI security tests fail and block production |
| First organizer added in AWS | you | minutes | 2 | organizer screens cannot be shown |
| GitHub token and findings stack in us-east-2 | you | under an hour | 4 | alarms open no issues |
| Approval of the `production` environment | you | at your choice | release of each Bolt | changes stay in staging |

The deploy role (`AWS_DEPLOY_ROLE_ARN`) is already set.
