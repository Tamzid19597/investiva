# Building Investiva: Step 2 - SageMaker Serverless Deployment

We'll deploy a SageMaker Serverless endpoint that will generate embeddings for Investiva's knowledge base. It converts text into numerical vectors that can be searched and compared.

## What We're Building

We'll deploy:
- A SageMaker model that automatically downloads `all-MiniLM-L6-v2` from HuggingFace Hub
- A serverless endpoint that scales automatically
- Infrastructure as Code using Terraform

## Prerequisites

Before starting:
- Complete [1_permissions.md](1_permissions.md) 
- Have Terraform installed

## Step 1: Configure Terraform Variables

First, let's set up the Terraform configuration for this guide:

```bash
# Navigate to the SageMaker terraform directory
cd terraform/sagemaker

# Copy the example variables file
cp terraform.tfvars.example terraform.tfvars
```

Edit `terraform.tfvars` and set your AWS region (should match your DEFAULT_AWS_REGION):
```hcl
aws_region = "ca-central-1"  # Use your DEFAULT_AWS_REGION from .env
```

## Step 2: Deploy with Terraform

Now let's deploy the SageMaker infrastructure. With the HuggingFace approach, the model will be downloaded automatically from HuggingFace Hub!

```bash
# Initialize Terraform (creates local state file)
terraform init

# Deploy the SageMaker infrastructure
terraform apply
```

When prompted, type `yes` to confirm the deployment. This will create:
- IAM role for SageMaker
- SageMaker model configuration (with HuggingFace model ID)
- Serverless endpoint

## Step 3: Understanding What Was Created

Terraform created several resources:

1. **IAM Role**: Gives SageMaker permissions it needs
2. **SageMaker Model**: Configuration pointing to HuggingFace model `sentence-transformers/all-MiniLM-L6-v2`
3. **Serverless Endpoint**: The API endpoint for generating embeddings

After deployment, Terraform will display important outputs including setup instructions.

### Save Your Configuration

**Important**: Update your `.env` file with the endpoint name:

1. Note the endpoint name from Terraform output (should be `investiva-embedding-endpoint`)
2. Edit `.env` in Cursor
3. Update this line:
   ```
   # Part 2 - SageMaker
   SAGEMAKER_ENDPOINT=investiva-embedding-endpoint
   ```

💡 **Tip**: Terraform outputs are shown at the end of `terraform apply`. You can also view them anytime with:
```bash
terraform output
```

## Step 4: Test the Endpoint

Let's verify the endpoint works with a simple test:

On Mac or Linux:

```bash
# Navigate to backend directory where test payload is located
cd ../../backend

# Invoke the endpoint and output directly to console
aws sagemaker-runtime invoke-endpoint --endpoint-name investiva-embedding-endpoint --content-type application/json --body fileb://vectorize_me.json --output json /dev/stdout
```

On Windows:

```bash
# Navigate to backend directory where test payload is located
cd ../../backend

# Invoke the endpoint and output directly to console
aws sagemaker-runtime invoke-endpoint --endpoint-name "investiva-embedding-endpoint" --content-type "application/json" --body "fileb://vectorize_me.json" --output json output.json

# Then print the contents of output.json
cat output.json
```

You'll see a JSON array with 384 floating-point numbers - that's the text "vectorize me" converted into a vector embedding!

**Note**: The first request to a serverless endpoint can take 10-60 seconds (cold start). Subsequent requests will be much faster.


## Troubleshooting

If the endpoint invocation fails:

1. **Check endpoint status**:
```bash
aws sagemaker describe-endpoint --endpoint-name investiva-embedding-endpoint
```
Status should be "InService"

2. **Check CloudWatch logs**:
```bash
aws logs tail /aws/sagemaker/Endpoints/investiva-embedding-endpoint --follow
```

3. **Verify the HuggingFace model ID**:
Check that the endpoint is configured with the correct model:
```bash
aws sagemaker describe-model --model-name investiva-embedding-model --query 'PrimaryContainer.Environment'
```
Should show: `{"HF_MODEL_ID": "sentence-transformers/all-MiniLM-L6-v2", "HF_TASK": "feature-extraction"}`

**Note**: If you're not in the default region, add `--region your-region` to these commands.

4. **Check Your Endpoint**:
   - Click "Inference" → "Endpoints"
   - Find `investiva-embedding-endpoint`
   - Click on it to see metrics, configuration, and monitoring options
   - Notice the "Data capture" option for model monitoring

### Try This: Check Model Metrics

While your endpoint is running, check its CloudWatch metrics:

```bash
# View invocation metrics
aws cloudwatch get-metric-statistics --namespace "AWS/SageMaker" --metric-name "Invocations" --dimensions Name=EndpointName,Value=investiva-embedding-endpoint --start-time ((Get-Date).ToUniversalTime().AddHours(-1).ToString("yyyy-MM-ddTHH:mm:ss")) --end-time ((Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ss")) --period 300 --statistics Sum --region (aws configure get region)
```

This shows how SageMaker automatically tracks model usage!

## Troubleshooting

### Endpoint Already Exists Error

If you see "Cannot create already existing endpoint" error during `terraform apply`, this means the endpoint was created but Terraform lost track of it (usually because the apply was interrupted). To fix:

**Option 1: Import the existing endpoint** (recommended)
```bash
terraform import aws_sagemaker_endpoint.embedding_endpoint investiva-embedding-endpoint
terraform apply
```

**Option 2: Delete and recreate**
```bash
aws sagemaker delete-endpoint --endpoint-name investiva-embedding-endpoint
# Wait for deletion to complete (check with describe-endpoint)
terraform apply
```

### Terraform Apply Takes Forever

SageMaker serverless endpoints can take 3-5 minutes to create. Be patient and don't interrupt the process! If you do interrupt it, see "Endpoint Already Exists Error" above.

### Endpoint Creation Fails with IAM Role Error

If you see an error about the IAM role being invalid during `terraform apply`, this is due to a known issue with IAM propagation delays. The Terraform configuration includes a workaround that adds a 15-second delay before creating the endpoint to allow the IAM role to fully propagate.

If you still encounter issues:
1. Run `terraform destroy` to clean up
2. Wait a minute for IAM to fully propagate
3. Run `terraform apply` again

The error message may be misleading - it often indicates quota limits or propagation delays rather than actual IAM issues.

## Clean Up (Optional)

If you need to tear down just the SageMaker infrastructure:

```bash
cd terraform/sagemaker
terraform destroy
```

⚠️ This will only remove the SageMaker resources from this part, not other parts!

Congratulations!

Your SageMaker endpoint is ready and waiting. Let's continue building Investiva! 🎉