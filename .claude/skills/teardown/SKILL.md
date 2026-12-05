---
name: teardown
description: Delete everything the ReviewBot demo created in AWS and check that nothing is left running. Use when the user is done with the deployed demo.
disable-model-invocation: true
---

# Tear down the ReviewBot demo

This deletes real resources. Show the user the list from step 1 and get a clear "yes" before step 2.

1. **Show what exists:**
   - `agentcore status` (from the project root)
   - `cd infra && terraform state list`
2. **Delete the agent runtime:** `agentcore remove all --yes && agentcore deploy --yes`
   (the second command sees the empty project and deletes the `AgentCore-ReviewBot-default` stack).
3. **Delete the infrastructure:** `cd infra && terraform destroy`
   (EC2, Elastic IP, CloudFront, VPC, secret, IAM roles). CloudFront takes ~5-10 minutes to disable and delete.
4. **Check nothing is left** (all should be empty):
   - `aws resourcegroupstaggingapi get-resources --tag-filters Key=Project,Values=reviewbot --query 'ResourceTagMappingList[].ResourceARN'`
   - `aws bedrock-agentcore-control list-agent-runtimes --query 'agentRuntimes[].agentRuntimeName'`
   - `aws ec2 describe-addresses --filters Name=tag:Project,Values=reviewbot` (Elastic IPs cost money when idle)
   Tag-based search can lag by a few minutes after deletion.
5. **Tell the user** what was deleted, anything left over, and to check Cost Explorer tomorrow.
   The CDK bootstrap (`CDKToolkit` stack and `cdk-hnb659fds-*` resources) is intentionally kept: it is shared by every CDK deploy in the account and costs almost nothing.
