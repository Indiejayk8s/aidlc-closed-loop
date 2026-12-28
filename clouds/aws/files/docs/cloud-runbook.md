# AWS runbook

Install the add-on first: `scripts/use-cloud.sh aws`. Then follow [the runbook](runbook.md),
which sends you here for the AWS steps.

**You need:** one AWS account in `us-east-2`, the AWS and SAM CLIs
(`brew install awscli aws-sam-cli`) and a sign-in (`aws configure sso`). A Paid plan account
with Free Tier credits enables the 30-day GuardDuty trial; Free plan accounts run everything
except GuardDuty. The bootstrap stack adds a budget alert (default $20/month; AWS WAF alone
costs about $9/month).

## 3. AWS bootstrap (once)
```bash
scripts/bootstrap-aws.sh <github-user> <your-email>      # OIDC role, CloudTrail, budget
gh variable set AWS_DEPLOY_ROLE_ARN --body '<role ARN printed above>'
```
Confirm the budget email subscription AWS sends you.

## 3a. Before the first app deploy (once)

1. **Web ACL.** Creates the one CloudFront firewall both stages share, in `us-east-1`, and
   stores its ARN in `us-east-2` (parameter `/aidlc-closed-loop/web-acl-arn`) for your app
   template to reference. If AWS refuses, stop and resolve that first.
   ```bash
   scripts/create-web-acl.sh
   ```
2. **Lambda concurrency.** A new account may allow only 10 runs at once. To ask for more:
   ```bash
   aws service-quotas request-service-quota-increase --region us-east-2 \
     --service-code lambda --quota-code L-B99A9384 --desired-value 1000
   ```
3. **Closed loop.** Do step 4 below.

## 4. Closed loop (once)
1. Create a fine-grained GitHub token: repository access **only** `aidlc-closed-loop`,
   permission **Issues: read and write**, 90-day expiry.
2. Store it and deploy. `ALERT_EMAIL` is the address emailed when the loop itself fails; type it
   here and never commit it. To also turn on GuardDuty (Paid plan accounts), add `true` after the
   username:
```bash
read -rs GH_TOKEN && aws ssm put-parameter --region us-east-2 --name /aidlc-closed-loop/github-token \
  --type SecureString --value "$GH_TOKEN" --overwrite && unset GH_TOKEN
ALERT_EMAIL=<your-email> scripts/deploy-closed-loop.sh <github-user>
```
3. **Confirm the email.** Open the subscription message AWS sends and follow its link. This must
   then show an ARN, not `PendingConfirmation`; until it does, failures are emailed to nobody:
```bash
aws sns list-subscriptions-by-topic --region us-east-2 \
  --topic-arn "arn:aws:sns:us-east-2:$(aws sts get-caller-identity --query Account --output text):aidlc-closed-loop-alerts" \
  --query 'Subscriptions[].SubscriptionArn' --output text
```
4. Smoke test. An issue labeled `closed-loop` should appear within a minute. Close it.
```bash
aws cloudwatch set-alarm-state --region us-east-2 --alarm-name aidlc-closed-loop-loop-test \
  --state-value ALARM --state-reason "closed-loop smoke test"
```
5. **After the app is deployed**, set up the firewall alarm, then check every production alarm:
```bash
scripts/create-waf-alarm.sh
scripts/check-alarms.sh <github-user>
```
The first creates the us-east-1 alarm, forwarding role and rule; the second fires each alarm and
waits up to 5 minutes. The first is safe to run again. If AWS refuses any of its steps it stops: ask before going on.
The second needs `gh` signed in; it names every alarm that got no issue and ends with an error.
Close the test issues. Run it again after any change to the forwarding: a forwarding failure
emails nobody. Staging security scans hit the same firewall, so they may raise its alarm.

**After a merge that changes the loop** (`ops/feedback/` or `infra/closed-loop/`), pull `main`
and run the deploy command of step 2 again. The pipeline never deploys the loop.

**When the loop emails you** (`closed-loop-feedback-errors` or `closed-loop-feedback-dlq`), read
the log group `/aidlc-closed-loop/feedback` (one line per signal) and fix the cause. Then replay
each kept signal, one at a time, with the block below. It deletes the message only when the
function ran without an error; otherwise the signal stays in the queue (`jq` fails when the queue
is empty). The queue alarm emails once and stays on until the queue is empty, so empty it.
```bash
export AWS_REGION=us-east-2
mkdir -p .aws-sam
QUEUE=$(aws sqs get-queue-url --queue-name aidlc-closed-loop-feedback-dlq --query QueueUrl --output text)
aws sqs receive-message --queue-url "$QUEUE" --visibility-timeout 300 --output json > .aws-sam/kept.json &&
  jq -e -r '.Messages[0].Body' .aws-sam/kept.json > .aws-sam/kept-event.json &&
  ERROR=$(aws lambda invoke --function-name aidlc-closed-loop-feedback \
    --cli-binary-format raw-in-base64-out --payload file://.aws-sam/kept-event.json \
    --query FunctionError --output text .aws-sam/replay.json) &&
  cat .aws-sam/replay.json &&
  [ "$ERROR" = "None" ] &&
  aws sqs delete-message --queue-url "$QUEUE" \
    --receipt-handle "$(jq -r '.Messages[0].ReceiptHandle' .aws-sam/kept.json)"
```
A replay that fails can be tried again after 5 minutes. To discard every kept signal instead,
when none of them matters any more:
```bash
aws sqs purge-queue --region us-east-2 \
  --queue-url "$(aws sqs get-queue-url --region us-east-2 --queue-name aidlc-closed-loop-feedback-dlq \
    --query QueueUrl --output text)"
```
Two identical signals arriving at the same moment can open two issues; close the extra one.

**Stop the loop writing** (for example when it opens wrong issues). Signals are then kept in the
queue and you are emailed about them:
```bash
aws lambda put-function-concurrency --region us-east-2 \
  --function-name aidlc-closed-loop-feedback --reserved-concurrent-executions 0
```
Once fixed and deployed, allow it again, then replay the kept signals as above:
```bash
aws lambda delete-function-concurrency --region us-east-2 --function-name aidlc-closed-loop-feedback
```
**Rollback is to fix forward.** Never redeploy the function as it was before this behaviour: it
published the account number in public issues.

## After the app is deployed
The first deploy needs step 3a. After it, run `scripts/create-waf-alarm.sh` and
`scripts/check-alarms.sh <github-user>` (step 4).

If your app has a sign-in or an AI agent, the staging tests in `tests/` need a test user. For
a Cognito app: `tests/ai-security/get-test-token.sh <user-pool-id> <app-client-id> | gh secret set STAGING_TEST_TOKEN`

## 9. Roll back a bad release
There is no automatic rollback. Redeploy the last good build by hand (builds are kept 90 days).
```bash
gh run list --workflow deploy.yml --status success        # pick the last good run
gh run download <run-id> --name app-build --dir .aws-sam/rollback
gh attestation verify .aws-sam/rollback/app-build.tar.gz --repo <github-user>/aidlc-closed-loop \
  --signer-workflow <github-user>/aidlc-closed-loop/.github/workflows/deploy.yml
tar -xzf .aws-sam/rollback/app-build.tar.gz -C .aws-sam/rollback
sam deploy --template-file .aws-sam/rollback/build/template.yaml --region us-east-2 \
  --stack-name aidlc-closed-loop-app-production --resolve-s3 --no-confirm-changeset \
  --capabilities CAPABILITY_IAM CAPABILITY_NAMED_IAM CAPABILITY_AUTO_EXPAND \
  --parameter-overrides Stage=production \
  --tags project=aidlc-closed-loop stage=production
```
Add any other parameters your template needs. Then check that the app answers, and fix `main`
so the next deploy is good.

## 10. Tear down (stop all cost)
Empty any buckets your app stacks created first, including old object versions.
```bash
for s in app-production app-staging feedback bootstrap; do
  aws cloudformation delete-stack --stack-name aidlc-closed-loop-$s; done
```
The firewall alarm, its forwarding rule and its role are not in any stack. Remove them:
```bash
aws events remove-targets --region us-east-1 --rule aidlc-closed-loop-forward-waf --ids default-bus
aws events delete-rule --region us-east-1 --name aidlc-closed-loop-forward-waf
aws cloudwatch delete-alarms --region us-east-1 --alarm-names aidlc-closed-loop-waf-blocked-spike
aws iam delete-role-policy --role-name aidlc-closed-loop-forward-waf --policy-name put-events
aws iam delete-role --role-name aidlc-closed-loop-forward-waf
```
The CloudTrail bucket is retained by design; delete it by hand if you want. After the app
stacks are gone, delete the web ACL `aidlc-closed-loop-web` in the WAF console (CloudFront
scope) and the parameter `/aidlc-closed-loop/web-acl-arn`.
